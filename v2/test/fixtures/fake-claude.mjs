#!/usr/bin/env node
// Stands in for `claude -p --output-format stream-json --verbose` in tests and
// speaks its stdout protocol: a system/init event, assistant events carrying
// message usage, then one result event.
//
// MC_FAKE_SCRIPT names a JSON file mapping role -> spec ("*" is the fallback).
// The role comes from a `<!-- mc-role: ROLE -->` line in the prompt on stdin.
// Spec fields (all optional):
//   answer         structured answer, sent as result.structured_output; "{{cwd}}" in any
//                  string of it becomes the working directory (an absolute path)
//   answerAs       "text": send the answer as fenced JSON in result.result instead
//   resultText     result.result when there is no answer (default "Done.")
//   usage          { input, output, cacheRead, cacheWrite } tokens PER assistant message
//   messages       number of assistant messages (default 1); result totals = messages x usage
//   repeat         print each assistant message this many times, as Claude Code does
//                  once per content block (same message id, same usage; default 1)
//   files          { relativePath: content } written relative to cwd right after init
//                  (non-string content is written as JSON)
//   model          reported model (default: --model, else "claude-fake")
//   costUsd        result.total_cost_usd (default 0)
//   resultUsage    false: leave usage, modelUsage and total_cost_usd out of the result
//   error          print an is_error result with this text and exit 1
//   subtype        result subtype (default "success")
//   noResult       exit without a result event (exit 1 unless exitCode is set)
//   exitCode       process exit code
//   stderr         text written to stderr
//   delayMs        pause between messages (default 0, or 10 with runaway)
//   runaway        keep printing messages until killed (gives up after runawayLimitMs, default 30000)
//   ignoreSigterm  ignore SIGTERM, so only SIGKILL stops it
// MC_FAKE_LOG, if set, gets one JSON line per call: { runtime, role, argv, cwd }.
import { randomUUID } from 'node:crypto';
import { appendFileSync, mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { dirname, resolve } from 'node:path';

const argv = process.argv.slice(2);
const option = name => { const i = argv.indexOf(name); return i === -1 ? undefined : argv[i + 1]; };
const emit = event => process.stdout.write(JSON.stringify(event) + '\n');
const sleep = ms => new Promise(done => setTimeout(done, ms));

async function main() {
  if (argv.includes('--version')) { process.stdout.write('2.1.261 (Claude Code) [fake]\n'); return 0; }
  const prompt = readFileSync(0, 'utf8');
  const role = (/<!--\s*mc-role:\s*([\w.:-]+)\s*-->/.exec(prompt) || [])[1] || null;
  const script = process.env.MC_FAKE_SCRIPT ? JSON.parse(readFileSync(process.env.MC_FAKE_SCRIPT, 'utf8')) : {};
  const spec = (role && script[role]) || script['*'] || null;
  if (spec?.answer !== undefined) spec.answer = JSON.parse(JSON.stringify(spec.answer).replaceAll('{{cwd}}', JSON.stringify(process.cwd()).slice(1, -1)));
  if (process.env.MC_FAKE_LOG) appendFileSync(process.env.MC_FAKE_LOG, JSON.stringify({ runtime: 'claude', role, argv, cwd: process.cwd() }) + '\n');

  const sessionId = option('--session-id') || randomUUID();
  const model = spec?.model || option('--model') || 'claude-fake';
  emit({ type: 'system', subtype: 'init', session_id: sessionId, model, cwd: process.cwd(), tools: [], mcp_servers: [], permissionMode: option('--permission-mode') || 'default' });
  if (!spec) {
    emit({ type: 'result', subtype: 'success', is_error: true, session_id: sessionId, num_turns: 0, result: `fake-claude: no script entry for role ${role}` });
    return 1;
  }
  if (spec.ignoreSigterm) process.on('SIGTERM', () => {});
  if (spec.stderr) process.stderr.write(spec.stderr);
  for (const [path, content] of Object.entries(spec.files || {})) {
    const target = resolve(process.cwd(), path);
    mkdirSync(dirname(target), { recursive: true });
    writeFileSync(target, typeof content === 'string' ? content : JSON.stringify(content, null, 2) + '\n');
  }

  const per = { input: 0, output: 0, cacheRead: 0, cacheWrite: 0, ...spec.usage };
  const total = { input: 0, output: 0, cacheRead: 0, cacheWrite: 0 };
  const delayMs = spec.delayMs ?? (spec.runaway ? 10 : 0);
  const started = Date.now();
  let turns = 0;
  while (spec.runaway ? Date.now() - started < (spec.runawayLimitMs ?? 30_000) : turns < (spec.messages ?? 1)) {
    turns++;
    const message = { id: `msg_fake_${turns}`, type: 'message', role: 'assistant', model, stop_reason: null,
      content: [{ type: 'text', text: `step ${turns}` }],
      usage: { input_tokens: per.input, cache_creation_input_tokens: per.cacheWrite, cache_read_input_tokens: per.cacheRead, output_tokens: per.output } };
    for (let k = 0; k < (spec.repeat ?? 1); k++) emit({ type: 'assistant', message, parent_tool_use_id: null, session_id: sessionId });
    for (const key of Object.keys(total)) total[key] += per[key];
    if (delayMs) await sleep(delayMs);
  }
  if (spec.noResult) return spec.exitCode ?? 1;

  const isError = Boolean(spec.error);
  const text = isError ? spec.error
    : spec.answerAs === 'text' && spec.answer !== undefined ? `Here is the answer.\n\n\`\`\`json\n${JSON.stringify(spec.answer, null, 2)}\n\`\`\`\n`
      : spec.resultText ?? 'Done.';
  const result = { type: 'result', subtype: spec.subtype || 'success', is_error: isError, duration_ms: Date.now() - started,
    duration_api_ms: Date.now() - started, num_turns: turns, result: text, session_id: sessionId };
  if (spec.resultUsage !== false) {
    Object.assign(result, {
      total_cost_usd: spec.costUsd ?? 0,
      usage: { input_tokens: total.input, cache_creation_input_tokens: total.cacheWrite, cache_read_input_tokens: total.cacheRead, output_tokens: total.output },
      modelUsage: { [model]: { inputTokens: total.input, outputTokens: total.output, cacheReadInputTokens: total.cacheRead,
        cacheCreationInputTokens: total.cacheWrite, webSearchRequests: 0, costUSD: spec.costUsd ?? 0 } }
    });
  }
  if (!isError && spec.answer !== undefined && spec.answerAs !== 'text') result.structured_output = spec.answer;
  emit(result);
  return spec.exitCode ?? (isError ? 1 : 0);
}

// Set exitCode instead of calling process.exit so piped stdout drains first.
main().then(code => { process.exitCode = code; }, error => { process.stderr.write(`fake-claude: ${error.stack}\n`); process.exitCode = 2; });
