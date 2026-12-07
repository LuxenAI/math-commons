import assert from 'node:assert/strict';
import { chmodSync, cpSync, mkdtempSync, readFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { test } from 'node:test';
import { loadConfig, mergeConfig } from '../lib/config.mjs';
import { appendLesson, parseLessons, postmortem, selectLessons } from '../lib/lessons.mjs';
import { computeMetrics } from '../lib/metrics.mjs';
import { context, runProblem } from '../lib/pipeline.mjs';
import { commitAnswer } from '../lib/score.mjs';
import { REPO_ROOT, readJson, writeJson, writeText } from '../lib/util.mjs';

const FAKE_CLAUDE = join(REPO_ROOT, 'test', 'fixtures', 'fake-claude.mjs');
const FAKE_CODEX = join(REPO_ROOT, 'test', 'fixtures', 'fake-codex.mjs');
chmodSync(FAKE_CLAUDE, 0o755);
chmodSync(FAKE_CODEX, 0o755);

const entry = (problem, lines, extra = {}) => `## x ${problem}\n<!-- lesson ${JSON.stringify({ problem, track: 'benchmark', tags: ['nt'], ...extra })} -->\n- Worked: stuff\n${lines.join('\n')}\n`;
const problem = (id, extra = {}) => ({ id, track: 'benchmark', title: `Fixture ${id}`, statement: 'Find the largest natural number not of the form 6a+9b+20c.', source: { url: 'https://example.org' }, tags: ['nt'], answer: commitAnswer('integer', '43'), ...extra });

test('lessons for a problem leave out its own post-mortems and lines that name it', () => {
  const text = [
    entry('p-own', ['- Lesson (attack): the answer to p-own is 43']),
    entry('p-other', ['- Lesson (attack): try small cases first', '- Lesson (review): recompute every table', '- Lesson (attack): p-target looked like p-other']),
  ].join('\n');
  const entries = parseLessons(text);
  assert.equal(entries.length, 2);
  const got = selectLessons(entries, { role: 'attack', problem: { id: 'p-own', tags: ['nt'], track: 'benchmark' } });
  assert.deepEqual(got.map(l => l.text), ['try small cases first', 'p-target looked like p-other']);
  const target = selectLessons(entries, { role: 'attack', problem: { id: 'p-target', tags: [], track: 'open' } });
  assert.ok(!target.some(l => l.text.includes('p-target')));
  assert.ok(target.some(l => l.text === 'the answer to p-own is 43'));
  assert.deepEqual(selectLessons(entries, { role: 'review', problem: { id: 'p-own', tags: [] } }).map(l => l.text), ['recompute every table']);
});

test('lesson selection prefers shared tags and stops at the token cap', () => {
  const text = [
    entry('a', ['- Lesson (attack): ' + 'x'.repeat(400)], { tags: ['other'], track: 'open' }),
    entry('b', ['- Lesson (attack): tagged advice'], { tags: ['nt'] }),
  ].join('\n');
  const got = selectLessons(parseLessons(text), { role: 'attack', problem: { id: 'c', tags: ['nt'], track: 'benchmark' }, maxTokens: 50 });
  assert.deepEqual(got.map(l => l.text), ['tagged advice']);
});

function makeRoot({ problems, script, configPatch = {} }) {
  const root = mkdtempSync(join(tmpdir(), 'mc-lessons-'));
  for (const dir of ['prompts', 'schemas', 'templates']) cpSync(join(REPO_ROOT, dir), join(root, dir), { recursive: true });
  const config = mergeConfig(readJson(join(REPO_ROOT, 'config.json')), mergeConfig({ runtimes: { claude: { bin: FAKE_CLAUDE }, codex: { bin: FAKE_CODEX } } }, configPatch));
  writeJson(join(root, 'config.json'), config);
  for (const p of problems) writeJson(join(root, 'bank', p.track, `${p.id}.json`), p);
  const scriptPath = join(root, 'fake-script.json');
  writeJson(scriptPath, script);
  return { root, ctx: context({ root, config: loadConfig(root, null), env: { MC_FAKE_SCRIPT: scriptPath } }) };
}
const usage = { input: 1000, output: 200, cacheRead: 0, cacheWrite: 0 };
const attack = { answer: { answer: '43', summary: 'fixture', confidence: 0.9, claims: [{ id: 'C1', statement: 'x', status: 'cited', evidence: 'a paper' }], certificates: [], leanProofFile: null }, usage, files: { 'PROOF.md': '# Proof\n' } };
const review = { answer: { verdict: 'pass', summary: 'restated', checked: ['claims'], defects: [] }, usage };

test('the attack packet carries other problems\' lessons and the step records where they came from', async () => {
  const { root, ctx } = makeRoot({ problems: [problem('fx-l1'), problem('fx-l2')], script: { attack, review } });
  writeText(join(root, 'lessons', 'LESSONS.md'), [entry('fx-l1', ['- Lesson (attack): secret about fx-l1']), entry('fx-l2', ['- Lesson (attack): write the claims table first'])].join('\n'));
  const run = await runProblem(ctx, 'fx-l1');
  const step = run.steps.find(s => s.role === 'attack');
  assert.deepEqual(step.lessons, ['fx-l2']);
  const prompt = readFileSync(join(run.dir, step.dir, 'prompt.md'), 'utf8');
  assert.ok(prompt.includes('## Lessons from earlier runs'));
  assert.ok(prompt.includes('write the claims table first'));
  assert.ok(!prompt.includes('secret about fx-l1'));
});

test('lessons can be switched off by config', async () => {
  const { root, ctx } = makeRoot({ problems: [problem('fx-off')], script: { attack, review }, configPatch: { lessons: { enabled: false } } });
  writeText(join(root, 'lessons', 'LESSONS.md'), entry('other', ['- Lesson (attack): anything']));
  const run = await runProblem(ctx, 'fx-off');
  assert.deepEqual(run.steps[0].lessons, []);
});

test('a label earned under a relaxed policy says so, and cited-only results are flagged', async () => {
  const { root, ctx } = makeRoot({ problems: [problem('fx-policy')], script: { attack, review } });
  ctx.config.verify.requireDifferentRuntime = false;
  const run = await runProblem(ctx, 'fx-policy', { reviewer: 'claude', tag: 'r9' });
  assert.equal(run.receipts.review.independence, 'same-runtime');
  assert.equal(run.label, 'verified', run.reasons.join('; '));
  assert.equal(run.policy.requireDifferentRuntime, false);
  assert.ok(run.labelNotes.some(n => n.includes('same runtime')));
  assert.ok(run.labelNotes.some(n => n.includes('every claim is cited')));
  const result = readFileSync(join(run.dir, 'RESULT.md'), 'utf8');
  assert.ok(result.includes('--allow-same-runtime'));
  const m = computeMetrics(root);
  assert.equal(m.tags.r9.verified, 1);
  assert.equal(m.runs[0].sameRuntimeAllowed, true);
  assert.ok(readFileSync(join(root, 'results', 'METRICS.md'), 'utf8').includes('same-runtime review allowed'));
  const pm = postmortem(run, problem('fx-policy'), { worked: 'w', lessons: [{ roles: ['attack'], text: 'generic' }] });
  appendLesson(root, pm);
  const parsed = parseLessons(readFileSync(join(root, 'lessons', 'LESSONS.md'), 'utf8'));
  assert.equal(parsed.at(-1).meta.problem, 'fx-policy');
  assert.deepEqual(parsed.at(-1).lessons, [{ roles: ['attack'], text: 'generic' }]);
});

test('a benchmark attack runs closed book: no web tools, and the step says so', async () => {
  const { root, ctx } = makeRoot({ problems: [problem('fx-closed'), { ...problem('fx-open-web'), track: 'open', answer: undefined }], script: { attack, review } });
  const logPath = join(root, 'calls.jsonl');
  ctx.env.MC_FAKE_LOG = logPath;
  const run = await runProblem(ctx, 'fx-closed');
  const step = run.steps.find(s => s.role === 'attack');
  assert.equal(step.closedBook, true);
  assert.deepEqual(run.receipts.web, { closedBook: true, searches: 0, fetches: 0, shell: 0, targets: [] });
  const attackPrompt = readFileSync(join(run.dir, step.dir, 'prompt.md'), 'utf8');
  assert.ok(!attackPrompt.includes('example.org'), 'benchmark attack packet must not carry the source URL');
  assert.ok(attackPrompt.includes('Closed book'));
  assert.ok(!readFileSync(join(run.dir, 'work', 'PROBLEM.md'), 'utf8').includes('example.org'));
  const reviewStep = run.steps.find(s => s.role === 'review');
  const reviewPrompt = readFileSync(join(run.dir, reviewStep.dir, 'prompt.md'), 'utf8');
  assert.ok(reviewPrompt.includes('example.org'), 'the reviewer still sees the source');
  assert.ok(!reviewPrompt.includes('matches the sealed answer'), 'the reviewer is not told the answer matched');
  const calls = readFileSync(logPath, 'utf8').trim().split('\n').map(l => JSON.parse(l));
  const tools = c => c.argv[c.argv.indexOf('--tools') + 1];
  const attackCall = calls.find(c => c.role === 'attack');
  assert.ok(!tools(attackCall).includes('WebSearch') && !tools(attackCall).includes('WebFetch'), tools(attackCall));
  assert.ok(tools(attackCall).includes('Bash'));
  const reviewCall = calls.find(c => c.role === 'review');
  assert.ok(!reviewCall || reviewCall.runtime !== 'claude' || tools(reviewCall).includes('WebSearch'));
});

test('web use is counted from the transcript', async () => {
  const { webUse } = await import('../lib/pipeline.mjs');
  const stream = [
    JSON.stringify({ type: 'assistant', message: { content: [{ type: 'tool_use', name: 'WebSearch', input: { query: 'erdos 473 solved' } }, { type: 'text', text: 'hi' }] } }),
    JSON.stringify({ type: 'assistant', message: { content: [{ type: 'tool_use', name: 'WebFetch', input: { url: 'https://example.org/x' } }] } }),
    JSON.stringify({ type: 'assistant', message: { content: [{ type: 'tool_use', name: 'Bash', input: { command: 'ls' } }] } }),
    JSON.stringify({ type: 'assistant', message: { content: [{ type: 'tool_use', name: 'Bash', input: { command: 'curl -s https://raw.githubusercontent.com/x/y.lean' } }] } }),
    'not json "tool_use"',
  ].join('\n');
  assert.deepEqual(webUse(stream), { searches: 1, fetches: 1, shell: 1, targets: ['erdos 473 solved', 'https://example.org/x', 'curl -s https://raw.githubusercontent.com/x/y.lean'] });
});
