#!/usr/bin/env node
// Stands in for `codex exec --json ... -` in tests and speaks its stdout
// protocol: thread.started, turn.started, item.completed events, then
// turn.completed carrying the thread's cumulative usage. The final agent
// message is also written to the --output-last-message file, as codex does.
// It also answers `--version` and `login status` for doctor checks.
//
// MC_FAKE_SCRIPT and the spec format are the same as fake-claude.mjs ("{{cwd}}" in
// the answer included), with:
//   usage.cacheWrite   ignored (codex reports input_tokens including cached
//                      input, cached_input_tokens and output_tokens only)
//   threadId           thread id to report (default: a random uuid)
//   runaway            after every message print turn.completed (cumulative
//                      usage) and a new turn.started, until killed
//   repeat, model, costUsd, subtype are not used.
// MC_FAKE_LOGGED_OUT=1 makes `login status` fail.
import { randomUUID } from 'node:crypto';
import { appendFileSync, mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { dirname, resolve } from 'node:path';

const argv = process.argv.slice(2);
const option = name => { const i = argv.indexOf(name); return i === -1 ? undefined : argv[i + 1]; };
const emit = event => process.stdout.write(JSON.stringify(event) + '\n');
const sleep = ms => new Promise(done => setTimeout(done, ms));

async function main() {
  if (argv.includes('--version')) { process.stdout.write('codex-cli 0.160.0 (fake)\n'); return 0; }
  if (argv[0] === 'login' && argv[1] === 'status') {
    if (process.env.MC_FAKE_LOGGED_OUT) { process.stderr.write('Not logged in\n'); return 1; }
    process.stderr.write('Logged in using ChatGPT (fake)\n');
    return 0;
  }
  if (argv[0] !== 'exec') { process.stderr.write(`fake-codex: unsupported command ${argv[0]}\n`); return 2; }
  const prompt = readFileSync(0, 'utf8');
  const role = (/<!--\s*mc-role:\s*([\w.:-]+)\s*-->/.exec(prompt) || [])[1] || null;
  const script = process.env.MC_FAKE_SCRIPT ? JSON.parse(readFileSync(process.env.MC_FAKE_SCRIPT, 'utf8')) : {};
  const spec = (role && script[role]) || script['*'] || null;
  if (spec?.answer !== undefined) spec.answer = JSON.parse(JSON.stringify(spec.answer).replaceAll('{{cwd}}', JSON.stringify(process.cwd()).slice(1, -1)));
  if (process.env.MC_FAKE_LOG) appendFileSync(process.env.MC_FAKE_LOG, JSON.stringify({ runtime: 'codex', role, argv, cwd: process.cwd() }) + '\n');

  const lastMessagePath = option('--output-last-message') || option('-o');
  emit({ type: 'thread.started', thread_id: spec?.threadId || randomUUID() });
  emit({ type: 'turn.started' });
  if (!spec) {
    emit({ type: 'turn.failed', error: { message: `fake-codex: no script entry for role ${role}` } });
    return 1;
  }
  if (spec.ignoreSigterm) process.on('SIGTERM', () => {});
  if (spec.stderr) process.stderr.write(spec.stderr);
  for (const [path, content] of Object.entries(spec.files || {})) {
    const target = resolve(process.cwd(), path);
    mkdirSync(dirname(target), { recursive: true });
    writeFileSync(target, typeof content === 'string' ? content : JSON.stringify(content, null, 2) + '\n');
  }

  const per = { input: 0, output: 0, cacheRead: 0, ...spec.usage };
  const total = { input: 0, output: 0, cacheRead: 0 };
  const usage = () => ({ input_tokens: total.input + total.cacheRead, cached_input_tokens: total.cacheRead, output_tokens: total.output });
  const delayMs = spec.delayMs ?? (spec.runaway ? 10 : 0);
  const started = Date.now();
  let items = 0;
  while (spec.runaway ? Date.now() - started < (spec.runawayLimitMs ?? 30_000) : items < (spec.messages ?? 1)) {
    items++;
    emit({ type: 'item.completed', item: { id: `item_${items}`, type: 'reasoning', text: `step ${items}` } });
    for (const key of Object.keys(total)) total[key] += per[key];
    if (spec.runaway) { emit({ type: 'turn.completed', usage: usage() }); emit({ type: 'turn.started' }); }
    if (delayMs) await sleep(delayMs);
  }
  if (spec.error) {
    emit({ type: 'error', message: spec.error });
    emit({ type: 'turn.failed', error: { message: spec.error } });
    return spec.exitCode ?? 1;
  }
  if (spec.noResult) return spec.exitCode ?? 1;

  const text = spec.answer === undefined ? spec.resultText ?? 'Done.'
    : spec.answerAs === 'text' ? `Here is the answer.\n\n\`\`\`json\n${JSON.stringify(spec.answer, null, 2)}\n\`\`\`\n`
      : JSON.stringify(spec.answer);
  emit({ type: 'item.completed', item: { id: `item_${items + 1}`, type: 'agent_message', text } });
  if (lastMessagePath) writeFileSync(lastMessagePath, text);
  if (spec.resultUsage !== false) emit({ type: 'turn.completed', usage: usage() });
  return spec.exitCode ?? 0;
}

// Set exitCode instead of calling process.exit so piped stdout drains first.
main().then(code => { process.exitCode = code; }, error => { process.stderr.write(`fake-codex: ${error.stack}\n`); process.exitCode = 2; });
