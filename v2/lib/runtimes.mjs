import { spawn } from 'node:child_process';
import { randomUUID } from 'node:crypto';
import { appendFileSync, existsSync, renameSync, rmSync, writeFileSync } from 'node:fs';
import { join, resolve } from 'node:path';
import { StringDecoder } from 'node:string_decoder';
import { McError, ensureDir, now, readText, writeJson, writeText } from './util.mjs';

// One role run = one fresh, non-persistent CLI session. Usage comes only from
// numbers the runtime itself prints; a field it does not report stays null.

const INSTALL_HINTS = {
  claude: 'Install Claude Code (npm install -g @anthropic-ai/claude-code, or scripts/setup-cloud.sh), log in with `claude` or set CLAUDE_CODE_OAUTH_TOKEN / ANTHROPIC_API_KEY, or point settings.bin at the binary.',
  codex: 'Install the Codex CLI (npm install -g @openai/codex, or scripts/setup-cloud.sh), run `codex login` or set OPENAI_API_KEY, or point settings.bin at the binary.'
};
const EMPTY_MCP = '{"mcpServers":{}}';
const KILL_GRACE_MS = 5000;

const count = value => (Number.isSafeInteger(value) && value >= 0 ? value : null);
const sum = c => (c.input ?? 0) + (c.cacheWrite ?? 0) + (c.cacheRead ?? 0) + (c.output ?? 0);
const list = value => (Array.isArray(value) ? value.join(',') : String(value));
const plainObject = value => Boolean(value) && typeof value === 'object' && !Array.isArray(value);
const usableModel = value => typeof value === 'string' && value.trim() !== '' && !value.startsWith('<');

function makeUsage({ input = null, cacheWrite = null, cacheRead = null, output = null, costUsd = null, model = null, turns = null, source = 'none' } = {}) {
  const parts = [input, cacheWrite, cacheRead, output];
  const totalTokens = parts.every(part => part === null) ? null : parts.reduce((total, part) => total + (part ?? 0), 0);
  return { inputTokens: input, cacheWriteTokens: cacheWrite, cacheReadTokens: cacheRead, outputTokens: output, totalTokens, costUsd, model, turns, source };
}

function parseLine(line) {
  if (!line.trim()) return null;
  try {
    const event = JSON.parse(line);
    return plainObject(event) && typeof event.type === 'string' ? event : null;
  } catch { return null; }
}

// A structured answer: the whole text as JSON, a fenced JSON block, or the outermost {...}.
function parseJsonText(text) {
  if (typeof text !== 'string') return undefined;
  const attempts = [text.trim()];
  const fence = /```(?:json)?[ \t]*\n([\s\S]*?)```/i.exec(text);
  if (fence) attempts.push(fence[1].trim());
  const first = text.indexOf('{'), last = text.lastIndexOf('}');
  if (first !== -1 && last > first) attempts.push(text.slice(first, last + 1));
  for (const attempt of attempts) {
    try { const value = JSON.parse(attempt); if (plainObject(value)) return value; } catch { /* next */ }
  }
  return undefined;
}

const stderrTail = text => (text || '').trim().split('\n').map(line => line.trim()).filter(Boolean).slice(-3).join(' | ').slice(-600);

// Spawns bin, feeds stdin, hands each stdout line to onLine(line, kill), and
// stops the child with SIGTERM then SIGKILL on timeout or when onLine asks.
function runProcess({ bin, args, cwd, input = '', env = {}, timeoutMs = Infinity, streamPath = null, onLine = () => {}, killGraceMs = KILL_GRACE_MS }) {
  return new Promise(resolve => {
    const state = { stdout: '', stderr: '', killedFor: null, startError: null, code: null, signal: null };
    let child, killTimer = null, timer = null, settled = false, buffer = '';
    const decoder = new StringDecoder('utf8');
    const settle = () => {
      if (settled) return;
      settled = true;
      clearTimeout(timer); clearTimeout(killTimer);
      resolve(state);
    };
    try {
      child = spawn(bin, args, { cwd, env: { ...process.env, ...env }, stdio: ['pipe', 'pipe', 'pipe'] });
    } catch (error) { state.startError = error; settle(); return; }
    const kill = reason => {
      if (state.killedFor || settled) return;
      state.killedFor = reason;
      try { child.kill('SIGTERM'); } catch { /* already gone */ }
      killTimer = setTimeout(() => { try { child.kill('SIGKILL'); } catch { /* already gone */ } }, killGraceMs);
    };
    const lines = text => {
      buffer += text;
      let newline;
      while ((newline = buffer.indexOf('\n')) !== -1) {
        const line = buffer.slice(0, newline);
        buffer = buffer.slice(newline + 1);
        onLine(line, kill);
      }
    };
    if (Number.isFinite(timeoutMs)) timer = setTimeout(() => kill('timeout'), Math.min(timeoutMs, 2 ** 31 - 1));
    child.stdout.on('data', chunk => {
      if (streamPath) appendFileSync(streamPath, chunk);
      state.stdout = (state.stdout + chunk.toString('utf8')).slice(-20_000);
      lines(decoder.write(chunk));
    });
    child.stderr.on('data', chunk => { state.stderr = (state.stderr + chunk.toString('utf8')).slice(-20_000); });
    child.stdout.on('error', () => {});
    child.stderr.on('error', () => {});
    child.stdin.on('error', () => {});
    child.on('error', error => {
      if (child.pid === undefined || error.code === 'ENOENT') { state.startError = error; settle(); }
    });
    child.once('exit', (code, signal) => {
      state.code = code; state.signal = signal;
      const finish = () => {
        lines(decoder.end());
        if (buffer) { onLine(buffer, kill); buffer = ''; }
        settle();
      };
      // A grandchild can hold stdout open after the CLI exits; do not wait on it forever.
      const drain = setTimeout(() => { child.stdout.destroy(); child.stderr.destroy(); finish(); }, 2000);
      child.once('close', () => { clearTimeout(drain); finish(); });
    });
    child.stdin.end(input);
  });
}

async function runClaude({ settings, prompt, schemaText, cwd, runDir, budgetTokens, timeoutMs, env }) {
  const sessionId = randomUUID();
  const args = ['-p', '--output-format', 'stream-json', '--verbose', '--json-schema', schemaText,
    '--session-id', sessionId, '--no-session-persistence',
    '--max-turns', String(settings.maxTurns || 60),
    '--permission-mode', settings.permissionMode || 'bypassPermissions'];
  if (settings.model) args.push('--model', settings.model);
  if (settings.effort) args.push('--effort', settings.effort);
  if (settings.tools !== undefined && settings.tools !== null) args.push('--tools', list(settings.tools));
  if (settings.allowedTools?.length) args.push('--allowedTools', list(settings.allowedTools));
  if (settings.maxBudgetUsd) args.push('--max-budget-usd', String(settings.maxBudgetUsd));
  // Lean context by default: no user MCP servers, project settings only, no skills.
  if (settings.strictMcpConfig !== false) args.push('--strict-mcp-config', '--mcp-config', EMPTY_MCP);
  const sources = settings.settingSources === undefined ? 'project' : settings.settingSources;
  if (sources) args.push('--setting-sources', list(sources));
  if (settings.disableSlashCommands !== false) args.push('--disable-slash-commands');

  // Claude Code prints one assistant event per content block, each repeating the
  // message's usage. Keep the largest value per field per message id, then sum.
  const messages = new Map();
  const transcript = [];
  let streamTotal = 0, result = null, model = null, anonymous = 0;
  const onLine = (line, kill) => {
    transcript.push(line);
    const event = parseLine(line);
    if (!event) return;
    if (event.type === 'system' && event.subtype === 'init' && usableModel(event.model)) model ||= event.model;
    if (event.type === 'result') { result = event; return; }
    const message = event.type === 'assistant' ? event.message : null;
    if (!plainObject(message?.usage)) return;
    if (usableModel(message.model)) model ||= message.model;
    const key = message.id || `anonymous-${anonymous++}`;
    const before = messages.get(key) || { input: 0, cacheWrite: 0, cacheRead: 0, output: 0 };
    const u = message.usage;
    const next = {
      input: Math.max(before.input, count(u.input_tokens) ?? 0),
      cacheWrite: Math.max(before.cacheWrite, count(u.cache_creation_input_tokens) ?? 0),
      cacheRead: Math.max(before.cacheRead, count(u.cache_read_input_tokens) ?? 0),
      output: Math.max(before.output, count(u.output_tokens) ?? 0)
    };
    streamTotal += sum(next) - sum(before);
    messages.set(key, next);
    if (streamTotal > budgetTokens) kill('over-budget');
  };
  const exit = await runProcess({ bin: settings.bin || 'claude', args, cwd, input: prompt, env, timeoutMs,
    streamPath: join(runDir, 'stream.jsonl'), onLine, killGraceMs: settings.killGraceMs ?? KILL_GRACE_MS });

  const usage = claudeUsage({ result, messages, model: model || settings.model || null });
  let answer;
  if (result) answer = plainObject(result.structured_output) ? result.structured_output : parseJsonText(result.result);
  const failed = Boolean(result) && (result.is_error === true || result.subtype !== 'success');
  return { exit, usage, answer, failed, error: failed ? claudeError(result) : null, sessionId, transcript: transcript.join('\n') };
}

// result.modelUsage covers the main agent and its subagents; result.usage only
// the main agent. Never add them together. If the streamed messages add up to
// more than the result reports (a crash can zero the result), keep the stream.
function claudeUsage({ result, messages, model }) {
  const streamed = { input: 0, cacheWrite: 0, cacheRead: 0, output: 0 };
  for (const m of messages.values()) for (const key of Object.keys(streamed)) streamed[key] += m[key];
  let counts = null, source = 'none';
  const perModel = plainObject(result?.modelUsage) ? Object.values(result.modelUsage) : [];
  const fields = ['inputTokens', 'cacheCreationInputTokens', 'cacheReadInputTokens', 'outputTokens'];
  if (perModel.length && perModel.every(c => fields.every(key => count(c?.[key]) !== null))) {
    counts = { input: 0, cacheWrite: 0, cacheRead: 0, output: 0 };
    for (const c of perModel) {
      counts.input += c.inputTokens; counts.cacheWrite += c.cacheCreationInputTokens;
      counts.cacheRead += c.cacheReadInputTokens; counts.output += c.outputTokens;
    }
    source = 'result.modelUsage';
  } else if (plainObject(result?.usage) && count(result.usage.input_tokens) !== null && count(result.usage.output_tokens) !== null) {
    const u = result.usage;
    counts = { input: u.input_tokens, cacheWrite: count(u.cache_creation_input_tokens), cacheRead: count(u.cache_read_input_tokens), output: u.output_tokens };
    source = 'result.usage';
  }
  if (messages.size && (!counts || sum(counts) < sum(streamed))) { counts = streamed; source = 'stream'; }
  // A crash can print zeroed counters; do not certify that as zero use.
  if (counts && sum(counts) === 0) { counts = null; source = 'none'; }
  const costUsd = typeof result?.total_cost_usd === 'number' && result.total_cost_usd >= 0 ? result.total_cost_usd : null;
  const turns = count(result?.num_turns) ?? (messages.size || null);
  return makeUsage({ ...(counts || {}), costUsd, model, turns, source });
}

function claudeError(result) {
  const texts = [typeof result.result === 'string' ? result.result : '',
    ...(Array.isArray(result.errors) ? result.errors.map(e => (typeof e === 'string' ? e : JSON.stringify(e))) : [])]
    .map(text => text.trim()).filter(Boolean);
  return `${result.subtype || 'error'}${texts.length ? `: ${texts.join(' | ').slice(0, 600)}` : ''}`;
}

async function runCodex({ settings, prompt, schemaPath, cwd, runDir, budgetTokens, timeoutMs, env }) {
  const answerPath = join(runDir, 'answer.json');
  const args = ['exec', '--json', '--ephemeral', '--skip-git-repo-check', '--color', 'never',
    '--sandbox', settings.sandbox || 'workspace-write', '--output-schema', schemaPath, '--output-last-message', answerPath];
  if (settings.model) args.push('-m', settings.model);
  if (settings.effort) args.push('-c', `model_reasoning_effort="${settings.effort}"`);
  args.push(...(settings.extraArgs || []), '-');

  // codex exec reports cumulative thread totals (turn.completed); each usage
  // event supersedes the previous one. It does not report per-message usage.
  let threadId = null, snapshot = null, turns = 0, model = null, lastMessage = null, turnFailed = false;
  const errors = [], transcript = [];
  const onLine = (line, kill) => {
    transcript.push(line);
    const event = parseLine(line);
    if (!event) return;
    if (event.type === 'thread.started' && typeof event.thread_id === 'string' && event.thread_id.trim()) threadId ||= event.thread_id;
    if (usableModel(event.model)) model ||= event.model;
    if (event.type === 'turn.completed') turns++;
    if (event.type === 'item.completed' && event.item?.type === 'agent_message' && typeof event.item.text === 'string') lastMessage = event.item.text;
    if (event.type === 'turn.failed') { turnFailed = true; errors.push(event.error?.message || 'turn failed'); }
    if (event.type === 'error' && event.message) errors.push(String(event.message));
    const u = event.usage;
    // All-zero is also what codex prints when usage is unavailable, so it is not a reading.
    if (plainObject(u) && count(u.input_tokens) !== null && count(u.output_tokens) !== null && u.input_tokens + u.output_tokens > 0) {
      snapshot = u;
      if (sum(codexCounts(u)) > budgetTokens) kill('over-budget');
    }
  };
  const exit = await runProcess({ bin: settings.bin || 'codex', args, cwd, input: prompt, env, timeoutMs,
    streamPath: join(runDir, 'stream.jsonl'), onLine, killGraceMs: settings.killGraceMs ?? KILL_GRACE_MS });

  let answer;
  const written = readText(answerPath);
  if (written !== null) {
    answer = parseJsonText(written);
    if (!answer) renameSync(answerPath, join(runDir, 'last-message.txt')); // answer.json only when parsed
  }
  if (!answer && lastMessage) answer = parseJsonText(lastMessage);
  const usage = makeUsage({ ...(snapshot ? codexCounts(snapshot) : {}), model: model || settings.model || null,
    turns: turns || null, source: snapshot ? 'turn.completed' : 'none' });
  return { exit, usage, answer, failed: turnFailed, error: errors.length ? errors.join(' | ').slice(0, 600) : null, sessionId: threadId || randomUUID(), transcript: transcript.join('\n') };
}

// input_tokens includes cached input; split it so the four fields add up.
function codexCounts(u) {
  const cacheRead = count(u.cached_input_tokens);
  const cacheWrite = count(u.cache_write_input_tokens);
  return { input: Math.max(0, u.input_tokens - (cacheRead ?? 0) - (cacheWrite ?? 0)), cacheWrite, cacheRead, output: u.output_tokens };
}

function classify({ runtime, bin, run, budgetTokens, timeoutMs }) {
  const { exit, usage } = run;
  if (exit.startError) {
    if (exit.startError.code === 'NO_CWD') return { status: 'failed', detail: exit.startError.message };
    return { status: 'failed', detail: exit.startError.code === 'ENOENT'
      ? `${runtime} binary "${bin}" was not found. ${INSTALL_HINTS[runtime]}`
      : `${runtime} could not start (${exit.startError.message}). ${INSTALL_HINTS[runtime]}` };
  }
  if (exit.killedFor === 'over-budget') return { status: 'over-budget', detail: `${runtime} stopped at ${usage.totalTokens} tokens, over the ${budgetTokens}-token budget` };
  if (exit.killedFor === 'timeout') return { status: 'timeout', detail: `${runtime} timed out after ${timeoutMs} ms` };
  if (usage.totalTokens !== null && usage.totalTokens > budgetTokens) return { status: 'over-budget', detail: `${runtime} finished at ${usage.totalTokens} tokens, over the ${budgetTokens}-token budget` };
  const reason = run.error || stderrTail(exit.stderr);
  if (exit.code !== 0 || run.failed) return { status: 'failed', detail: `${runtime} exited ${exit.code ?? exit.signal}${reason ? `: ${reason}` : ''}` };
  if (!run.answer) return { status: 'failed', detail: `${runtime} returned no structured answer${reason ? `: ${reason}` : ''}` };
  return { status: 'ok', detail: null };
}

/**
 * Run one model role. Returns { status, answer, usage, identity, detail, transcript } with
 * status 'ok' | 'failed' | 'over-budget' | 'timeout' | 'pending' (manual). transcript is
 * the worker's stdout as the harness read it: stream.jsonl is a copy for humans that the
 * worker can rewrite, so checks scan this one. A manual step has none.
 */
export async function runRole({ runtime, settings = {}, prompt, schema, cwd, runDir, budgetTokens = Infinity, timeoutMs = 2_700_000, env = {} }) {
  budgetTokens ??= Infinity; timeoutMs ??= 2_700_000;
  runDir = resolve(runDir); // codex resolves --output-schema and --output-last-message against its own cwd
  const schemaObject = typeof schema === 'string' ? JSON.parse(schema) : schema;
  if (!plainObject(schemaObject)) throw new McError('BAD_SCHEMA', 'runRole needs a JSON schema object');
  ensureDir(runDir);
  writeText(join(runDir, 'prompt.md'), prompt);
  const schemaPath = writeJson(join(runDir, 'schema.json'), schemaObject);

  if (runtime === 'manual') {
    return { status: 'pending', answer: undefined, usage: makeUsage({ source: 'manual' }), identity: `manual:${settings.model || 'default'}:${randomUUID()}`,
      detail: `Prompt written to ${join(runDir, 'prompt.md')}. Do the step, write a JSON answer matching ${schemaPath} to ${join(runDir, 'answer.json')}, then run \`mc record\`.` };
  }
  if (runtime !== 'claude' && runtime !== 'codex') {
    return { status: 'failed', answer: undefined, usage: makeUsage(), identity: `${runtime}:default:none`, detail: `Unknown runtime "${runtime}" (use claude, codex or manual)` };
  }

  const bin = settings.bin || runtime;
  rmSync(join(runDir, 'answer.json'), { force: true }); // never mistake a stale answer for this run's
  writeFileSync(join(runDir, 'stream.jsonl'), '');
  const startedAt = now();
  const run = !existsSync(cwd)
    ? { exit: { startError: Object.assign(new Error(`working directory ${cwd} does not exist`), { code: 'NO_CWD' }), stderr: '' }, usage: makeUsage(), sessionId: randomUUID(), transcript: '' }
    : runtime === 'claude'
      ? await runClaude({ settings, prompt, schemaText: JSON.stringify(schemaObject), cwd, runDir, budgetTokens, timeoutMs, env })
      : await runCodex({ settings, prompt, schemaPath, cwd, runDir, budgetTokens, timeoutMs, env });
  const finishedAt = now();
  const { status, detail } = classify({ runtime, bin, run, budgetTokens, timeoutMs });
  const identity = `${runtime}:${run.usage.model || 'default'}:${run.sessionId}`;
  if (run.exit.stderr?.trim()) writeText(join(runDir, 'stderr.txt'), run.exit.stderr);
  writeJson(join(runDir, 'usage.json'), { ...run.usage, runtime, identity, status, startedAt, finishedAt });
  if (run.answer) writeJson(join(runDir, 'answer.json'), run.answer);
  return { status, answer: run.answer, usage: run.usage, identity, detail, transcript: run.transcript };
}

/** Version checks only (plus `codex login status`); never starts a model session. */
export async function doctor(settingsByRuntime = {}) {
  const out = {};
  for (const runtime of ['claude', 'codex']) {
    const settings = settingsByRuntime?.[runtime] || {};
    const bin = settings.bin || runtime;
    const version = await runProcess({ bin, args: ['--version'], env: settings.env, timeoutMs: 20_000 });
    if (version.startError) {
      out[runtime] = { ok: false, version: null, detail: version.startError.code === 'ENOENT' ? `"${bin}" was not found. ${INSTALL_HINTS[runtime]}` : version.startError.message };
      continue;
    }
    const text = (version.stdout.trim() || version.stderr.trim()).split('\n')[0] || null;
    if (version.code !== 0) { out[runtime] = { ok: false, version: text, detail: `${bin} --version ${version.killedFor ? 'timed out' : `exited ${version.code ?? version.signal}`}: ${stderrTail(version.stderr)}` }; continue; }
    if (runtime === 'codex') {
      const login = await runProcess({ bin, args: ['login', 'status'], env: settings.env, timeoutMs: 20_000 });
      const said = [login.stdout, login.stderr].map(s => s.trim()).filter(Boolean).join(' | ');
      out.codex = { ok: login.code === 0, version: text, detail: said || `codex login status exited ${login.code ?? login.signal}` };
    } else {
      out.claude = { ok: true, version: text, detail: 'claude found; login is checked on the first run' };
    }
  }
  return out;
}
