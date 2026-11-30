import assert from 'node:assert/strict';
import { chmodSync, existsSync, mkdirSync, mkdtempSync, readFileSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { dirname, join } from 'node:path';
import { test } from 'node:test';
import { fileURLToPath } from 'node:url';
import { doctor, runRole } from '../lib/runtimes.mjs';

const here = dirname(fileURLToPath(import.meta.url));
const FAKE_CLAUDE = join(here, 'fixtures', 'fake-claude.mjs');
const FAKE_CODEX = join(here, 'fixtures', 'fake-codex.mjs');
chmodSync(FAKE_CLAUDE, 0o755);
chmodSync(FAKE_CODEX, 0o755);

const SCHEMA = { type: 'object', additionalProperties: false, required: ['verdict'], properties: { verdict: { type: 'string' } } };
const UUID = '[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}';
const prompt = role => `<!-- mc-role: ${role} -->\nDo the ${role} step.\n`;

function setup(script) {
  const root = mkdtempSync(join(tmpdir(), 'mc-runtimes-'));
  const cwd = join(root, 'work');
  mkdirSync(cwd);
  const scriptPath = join(root, 'script.json');
  writeFileSync(scriptPath, JSON.stringify(script));
  const log = join(root, 'calls.jsonl');
  return {
    cwd, runDir: join(root, 'run'), env: { MC_FAKE_SCRIPT: scriptPath, MC_FAKE_LOG: log },
    calls: () => readFileSync(log, 'utf8').trim().split('\n').map(line => JSON.parse(line))
  };
}

const run = (t, runtime, role, options = {}) => runRole({
  runtime, prompt: prompt(role), schema: SCHEMA, cwd: t.cwd, runDir: t.runDir, env: t.env,
  ...options, settings: { bin: runtime === 'claude' ? FAKE_CLAUDE : FAKE_CODEX, ...options.settings }
});

test('claude ok: real usage from the result, structured answer, files and run records', async () => {
  const t = setup({ attack: { answer: { verdict: 'proved' }, usage: { input: 100, output: 50, cacheRead: 1000, cacheWrite: 200 },
    messages: 3, repeat: 2, costUsd: 0.25, files: { 'PROOF.md': '# Proof\n', 'out/ANSWER.json': { n: 7 } } } });
  const result = await run(t, 'claude', 'attack', { settings: { model: 'opus', effort: 'high', tools: ['Read', 'Write'], allowedTools: ['Read'], maxBudgetUsd: 2 } });
  assert.equal(result.status, 'ok', result.detail);
  assert.deepEqual(result.answer, { verdict: 'proved' });
  assert.deepEqual(result.usage, { inputTokens: 300, cacheWriteTokens: 600, cacheReadTokens: 3000, outputTokens: 150, totalTokens: 4050,
    costUsd: 0.25, model: 'opus', turns: 3, source: 'result.modelUsage' });
  assert.match(result.identity, new RegExp(`^claude:opus:${UUID}$`));
  assert.equal(readFileSync(join(t.cwd, 'PROOF.md'), 'utf8'), '# Proof\n');
  assert.deepEqual(JSON.parse(readFileSync(join(t.cwd, 'out/ANSWER.json'), 'utf8')), { n: 7 });
  for (const name of ['prompt.md', 'schema.json', 'stream.jsonl', 'usage.json', 'answer.json']) assert.ok(existsSync(join(t.runDir, name)), name);
  assert.equal(readFileSync(join(t.runDir, 'prompt.md'), 'utf8'), prompt('attack'));
  assert.equal(readFileSync(join(t.runDir, 'stream.jsonl'), 'utf8').trim().split('\n').length, 1 + 3 * 2 + 1);
  assert.deepEqual(JSON.parse(readFileSync(join(t.runDir, 'answer.json'), 'utf8')), { verdict: 'proved' });
  assert.equal(JSON.parse(readFileSync(join(t.runDir, 'usage.json'), 'utf8')).identity, result.identity);

  const { argv } = t.calls()[0];
  const after = flag => argv[argv.indexOf(flag) + 1];
  assert.equal(argv[0], '-p');
  assert.equal(after('--output-format'), 'stream-json');
  assert.ok(argv.includes('--verbose') && argv.includes('--no-session-persistence') && argv.includes('--strict-mcp-config') && argv.includes('--disable-slash-commands'));
  assert.deepEqual(JSON.parse(after('--json-schema')), SCHEMA);
  assert.equal(after('--session-id'), result.identity.split(':')[2]);
  assert.equal(after('--max-turns'), '60');
  assert.equal(after('--permission-mode'), 'bypassPermissions');
  assert.equal(after('--mcp-config'), '{"mcpServers":{}}');
  assert.equal(after('--setting-sources'), 'project');
  assert.equal(after('--model'), 'opus');
  assert.equal(after('--effort'), 'high');
  assert.equal(after('--tools'), 'Read,Write');
  assert.equal(after('--allowedTools'), 'Read');
  assert.equal(after('--max-budget-usd'), '2');
});

test('claude: lean-context flags switch off; answer can come from JSON in the result text', async () => {
  const t = setup({ screen: { answer: { verdict: 'eligible' }, answerAs: 'text', usage: { input: 10, output: 5 } } });
  const result = await run(t, 'claude', 'screen', { settings: { strictMcpConfig: false, settingSources: false, disableSlashCommands: false, maxTurns: 7, permissionMode: 'dontAsk' } });
  assert.equal(result.status, 'ok', result.detail);
  assert.deepEqual(result.answer, { verdict: 'eligible' });
  assert.match(result.identity, new RegExp(`^claude:claude-fake:${UUID}$`));
  const { argv } = t.calls()[0];
  for (const flag of ['--strict-mcp-config', '--mcp-config', '--setting-sources', '--disable-slash-commands', '--model']) assert.ok(!argv.includes(flag), flag);
  assert.equal(argv[argv.indexOf('--max-turns') + 1], '7');
  assert.equal(argv[argv.indexOf('--permission-mode') + 1], 'dontAsk');
});

test('claude: repeated events for one message are counted once', async () => {
  // 3 messages x 200 tokens = 600 once deduplicated; 1800 if every repeat counted.
  const t = setup({ x: { answer: { verdict: 'ok' }, usage: { input: 100, output: 100 }, messages: 3, repeat: 3, resultUsage: false } });
  const result = await run(t, 'claude', 'x', { budgetTokens: 1000 });
  assert.equal(result.status, 'ok', result.detail);
  assert.equal(result.usage.totalTokens, 600);
  assert.equal(result.usage.source, 'stream');
  assert.equal(result.usage.costUsd, null);
  assert.equal(result.usage.cacheReadTokens, 0);
});

test('claude: crossing the budget kills the run and reports the usage so far', async () => {
  const t = setup({ x: { runaway: true, delayMs: 5, usage: { input: 100, output: 100 } } });
  const started = Date.now();
  const result = await run(t, 'claude', 'x', { budgetTokens: 1000 });
  assert.equal(result.status, 'over-budget', result.detail);
  assert.ok(Date.now() - started < 10_000);
  assert.ok(result.usage.totalTokens > 1000 && result.usage.totalTokens < 20_000, String(result.usage.totalTokens));
  assert.equal(result.usage.source, 'stream');
  assert.equal(result.answer, undefined);
  assert.equal(JSON.parse(readFileSync(join(t.runDir, 'usage.json'), 'utf8')).status, 'over-budget');
  assert.ok(!existsSync(join(t.runDir, 'answer.json')));
});

test('codex ok: thread identity, usage from turn.completed, answer from the last message', async () => {
  const t = setup({ review: { answer: { verdict: 'pass' }, usage: { input: 500, output: 100, cacheRead: 2000 }, messages: 2,
    threadId: 'thread-fake-1', files: { 'REVIEW.md': 'looks right\n' } } });
  const result = await run(t, 'codex', 'review', { settings: { model: 'gpt-fake', effort: 'high', extraArgs: ['-c', 'x=1'] } });
  assert.equal(result.status, 'ok', result.detail);
  assert.deepEqual(result.answer, { verdict: 'pass' });
  assert.deepEqual(result.usage, { inputTokens: 1000, cacheWriteTokens: null, cacheReadTokens: 4000, outputTokens: 200, totalTokens: 5200,
    costUsd: null, model: 'gpt-fake', turns: 1, source: 'turn.completed' });
  assert.equal(result.identity, 'codex:gpt-fake:thread-fake-1');
  assert.ok(existsSync(join(t.cwd, 'REVIEW.md')));
  assert.deepEqual(JSON.parse(readFileSync(join(t.runDir, 'answer.json'), 'utf8')), { verdict: 'pass' });
  for (const name of ['prompt.md', 'schema.json', 'stream.jsonl', 'usage.json']) assert.ok(existsSync(join(t.runDir, name)), name);
  const { argv } = t.calls()[0];
  const after = flag => argv[argv.indexOf(flag) + 1];
  assert.equal(argv[0], 'exec');
  for (const flag of ['--json', '--ephemeral', '--skip-git-repo-check']) assert.ok(argv.includes(flag), flag);
  assert.equal(after('--color'), 'never');
  assert.equal(after('--sandbox'), 'workspace-write');
  assert.equal(after('--output-schema'), join(t.runDir, 'schema.json'));
  assert.equal(after('--output-last-message'), join(t.runDir, 'answer.json'));
  assert.equal(after('-m'), 'gpt-fake');
  assert.ok(argv.includes('model_reasoning_effort="high"') && argv.includes('x=1'));
  assert.equal(argv.at(-1), '-');
});

test('codex: a usage event over the budget kills the run; an over-budget finish is flagged too', async () => {
  const t = setup({ x: { runaway: true, delayMs: 5, usage: { input: 100, output: 100 } }, y: { answer: { verdict: 'pass' }, usage: { input: 3000, output: 100 } } });
  const started = Date.now();
  const killed = await run(t, 'codex', 'x', { budgetTokens: 1000 });
  assert.equal(killed.status, 'over-budget', killed.detail);
  assert.ok(Date.now() - started < 10_000);
  assert.ok(killed.usage.totalTokens > 1000 && killed.usage.totalTokens < 20_000, String(killed.usage.totalTokens));
  assert.equal(killed.usage.source, 'turn.completed');
  assert.match(killed.identity, new RegExp(`^codex:default:${UUID}$`));

  const finished = await run(t, 'codex', 'y', { budgetTokens: 1000 });
  assert.equal(finished.status, 'over-budget', finished.detail);
  assert.equal(finished.usage.totalTokens, 3100);
});

test('timeout returns the usage so far, escalating to SIGKILL when SIGTERM is ignored', async () => {
  const t = setup({ x: { runaway: true, usage: { input: 10, output: 10 } }, stubborn: { runaway: true, ignoreSigterm: true, usage: { input: 10, output: 10 } } });
  const result = await run(t, 'claude', 'x', { timeoutMs: 400 });
  assert.equal(result.status, 'timeout', result.detail);
  assert.ok(result.usage.totalTokens > 0);
  assert.equal(result.usage.source, 'stream');

  const started = Date.now();
  const stubborn = await run(t, 'claude', 'stubborn', { timeoutMs: 300, settings: { killGraceMs: 200 } });
  assert.equal(stubborn.status, 'timeout', stubborn.detail);
  assert.ok(Date.now() - started < 5000);

  const codex = await run(t, 'codex', 'x', { timeoutMs: 300 });
  assert.equal(codex.status, 'timeout', codex.detail);
});

test('missing binary fails with an install hint', async () => {
  const t = setup({});
  for (const runtime of ['claude', 'codex']) {
    const result = await run(t, runtime, 'x', { settings: { bin: join(t.cwd, `no-such-${runtime}`) } });
    assert.equal(result.status, 'failed');
    assert.match(result.detail, /was not found\. Install/);
    assert.equal(result.usage.totalTokens, null);
  }
});

test('runtime errors and missing answers are surfaced', async () => {
  const t = setup({
    loggedOut: { error: 'Not logged in · Please run /login' },
    turns: { subtype: 'error_max_turns', resultText: 'stopped', usage: { input: 5, output: 5 } },
    silent: { resultText: 'I could not finish.', usage: { input: 5, output: 5 } }
  });
  const loggedOut = await run(t, 'claude', 'loggedOut');
  assert.equal(loggedOut.status, 'failed');
  assert.match(loggedOut.detail, /exited 1: success: Not logged in/);
  const turns = await run(t, 'claude', 'turns');
  assert.equal(turns.status, 'failed');
  assert.match(turns.detail, /error_max_turns/);
  const silent = await run(t, 'claude', 'silent');
  assert.equal(silent.status, 'failed');
  assert.match(silent.detail, /no structured answer/);

  const codexFail = await run(t, 'codex', 'loggedOut');
  assert.equal(codexFail.status, 'failed');
  assert.match(codexFail.detail, /Not logged in/);
  const codexSilent = await run(t, 'codex', 'silent');
  assert.equal(codexSilent.status, 'failed');
  assert.match(codexSilent.detail, /no structured answer/);
  assert.ok(!existsSync(join(t.runDir, 'answer.json')));
  assert.equal(readFileSync(join(t.runDir, 'last-message.txt'), 'utf8'), 'I could not finish.');
});

test('manual writes the packet and returns pending', async () => {
  const t = setup({});
  const result = await runRole({ runtime: 'manual', prompt: prompt('attack'), schema: SCHEMA, cwd: t.cwd, runDir: t.runDir });
  assert.equal(result.status, 'pending');
  assert.match(result.detail, /answer\.json/);
  assert.match(result.detail, /mc record/);
  assert.equal(readFileSync(join(t.runDir, 'prompt.md'), 'utf8'), prompt('attack'));
  assert.deepEqual(JSON.parse(readFileSync(join(t.runDir, 'schema.json'), 'utf8')), SCHEMA);
  assert.match(result.identity, new RegExp(`^manual:default:${UUID}$`));
});

test('doctor runs version checks and codex login status only', async () => {
  const report = await doctor({ claude: { bin: FAKE_CLAUDE }, codex: { bin: FAKE_CODEX } });
  assert.deepEqual(report.claude, { ok: true, version: '2.1.261 (Claude Code) [fake]', detail: 'claude found; login is checked on the first run' });
  assert.equal(report.codex.ok, true);
  assert.equal(report.codex.version, 'codex-cli 0.160.0 (fake)');
  assert.match(report.codex.detail, /Logged in/);

  const loggedOut = await doctor({ claude: { bin: '/no/such/claude' }, codex: { bin: FAKE_CODEX, env: { MC_FAKE_LOGGED_OUT: '1' } } });
  assert.equal(loggedOut.claude.ok, false);
  assert.match(loggedOut.claude.detail, /was not found/);
  assert.equal(loggedOut.codex.ok, false);
  assert.match(loggedOut.codex.detail, /Not logged in/);
});
