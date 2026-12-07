import assert from 'node:assert/strict';
import { chmodSync, cpSync, mkdtempSync, readFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { test } from 'node:test';
import { loadConfig, mergeConfig } from '../lib/config.mjs';
import { computeMetrics, metricsMarkdown } from '../lib/metrics.mjs';
import { advance, context, newRun, recordManual, runProblem } from '../lib/pipeline.mjs';
import { commitAnswer } from '../lib/score.mjs';
import { REPO_ROOT, readJson, writeJson } from '../lib/util.mjs';

const FAKE_CLAUDE = join(REPO_ROOT, 'test', 'fixtures', 'fake-claude.mjs');
const FAKE_CODEX = join(REPO_ROOT, 'test', 'fixtures', 'fake-codex.mjs');
chmodSync(FAKE_CLAUDE, 0o755);
chmodSync(FAKE_CODEX, 0o755);

const STATEMENT = 'Find the largest natural number that cannot be written as 6a + 9b + 20c with a, b, c non-negative integers.';
const benchmark = id => ({ id, track: 'benchmark', title: `Fixture ${id}`, statement: STATEMENT, source: { url: 'https://example.org/fixture' }, tags: ['test'], answer: commitAnswer('integer', '43') });

function makeRoot({ problems, script, configPatch = {} }) {
  const root = mkdtempSync(join(tmpdir(), 'mc-metrics-'));
  for (const dir of ['prompts', 'schemas', 'templates']) cpSync(join(REPO_ROOT, dir), join(root, dir), { recursive: true });
  const config = mergeConfig(readJson(join(REPO_ROOT, 'config.json')), mergeConfig({ runtimes: { claude: { bin: FAKE_CLAUDE }, codex: { bin: FAKE_CODEX } } }, configPatch));
  writeJson(join(root, 'config.json'), config);
  for (const p of problems) writeJson(join(root, 'bank', p.track, `${p.id}.json`), p);
  const scriptPath = join(root, 'fake-script.json');
  writeJson(scriptPath, script);
  return { root, ctx: context({ root, config: loadConfig(root, null), env: { MC_FAKE_SCRIPT: scriptPath } }) };
}

const usage = (input, output, cacheRead = 0, cacheWrite = 0) => ({ input, output, cacheRead, cacheWrite });
const ATTACK_TOKENS = 3 * 6500;
const attack = (claims = []) => ({
  answer: { answer: '43', summary: 'fixture attack', confidence: 0.9, claims, certificates: [], leanProofFile: null },
  usage: usage(1000, 200, 5000, 300), messages: 3,
  files: { 'PROOF.md': '# Proof\n\n43 is not representable; 44..49 are; add 6.\n' },
});
const review = (extra = {}) => ({ answer: { verdict: 'pass', summary: 'restated', checked: ['claims'], defects: [] }, usage: usage(500, 100), messages: 1, ...extra });

test('a runtime step stopped before it reports usage is flagged, not counted as zero', async () => {
  // Codex reports usage only at turn end, so a review killed by the timeout has none.
  const { root, ctx } = makeRoot({
    problems: [benchmark('fx-timeout')],
    script: { attack: attack(), review: review({ messages: 200, delayMs: 20 }) },
    configPatch: { runtimes: { codex: { timeoutMinutes: 0.02 } } },
  });
  const run = await runProblem(ctx, 'fx-timeout');
  const step = run.steps.find(s => s.role === 'review');
  assert.equal(step.status, 'timeout');
  assert.equal(step.usage.totalTokens, null);
  const m = computeMetrics(root);
  assert.equal(m.overall.usageMissingRuns, 1);
  assert.equal(m.overall.tokens, ATTACK_TOKENS);
  assert.equal(m.overall.tokensComplete, 0);
  assert.equal(m.overall.byRole.review, undefined);
  assert.equal(m.runs[0].usageMissingSteps, 1);
  assert.match(readFileSync(join(root, 'results', 'METRICS.md'), 'utf8'), /\(\+1 unmetered\)/);
});

test('a quick failed start and the spent-budget skip are not missing usage; a long failure is', () => {
  const { root } = makeRoot({ problems: [], script: {} });
  const at = s => new Date(Date.parse('2026-12-07T00:00:00Z') + s * 1000).toISOString();
  const step = (role, status, startS, endS, extra = {}) => ({ role, status, startedAt: at(startS), finishedAt: at(endS), usage: { totalTokens: null }, ...extra });
  const state = (runId, steps) => ({ problem: 'fx', runId, track: 'benchmark', createdAt: at(0), status: 'done', stage: 'done', label: 'unverified', steps, receipts: {} });
  writeJson(join(root, 'runs', 'fx', 'r1', 'state.json'), state('r1', [
    step('attack', 'failed', 0, 1),
    step('review', 'over-budget', 2, 2, { usage: null, detail: 'problem budget already spent' }),
    { ...step('attack', 'ok', 3, 10), usage: { totalTokens: 1000 } },
  ]));
  writeJson(join(root, 'runs', 'fx', 'r2', 'state.json'), state('r2', [step('attack', 'failed', 0, 600)]));
  const m = computeMetrics(root);
  assert.equal(m.overall.usageMissingRuns, 1);
  assert.deepEqual(m.runs.map(r => r.usageMissingSteps), [0, 1]);
  assert.equal(m.overall.tokens, 1000);
  assert.equal(m.overall.tokensComplete, 1000);
});

test('an unfinished run counts its tokens and stays in the solve-rate denominator, never verified', async () => {
  const { root, ctx } = makeRoot({ problems: [benchmark('fx-done'), benchmark('fx-pending')], script: { attack: attack(), review: review() } });
  const done = await runProblem(ctx, 'fx-done');
  assert.equal(done.label, 'verified', done.reasons.join('; '));
  const pending = await advance(ctx, newRun(ctx, 'fx-pending', { author: 'claude', reviewer: 'manual' }));
  assert.equal(pending.pending.role, 'review');
  const m = computeMetrics(root);
  assert.equal(m.overall.runs, 2);
  assert.equal(m.overall.incomplete, 1);
  assert.equal(m.overall.verified, 1);
  assert.equal(m.overall.solveRate, 0.5);
  assert.equal(m.overall.tokens, done.tokens + ATTACK_TOKENS);
  assert.equal(m.overall.tokensPerVerified, done.tokens + ATTACK_TOKENS);
  assert.equal(m.overall.usageMissingRuns, 0, 'a step still waiting on a manual answer has spent nothing yet');
  const row = m.runs.find(r => r.problem === 'fx-pending');
  assert.equal(row.label, 'incomplete');
  assert.equal(row.tokens, ATTACK_TOKENS);
  const md = metricsMarkdown(m);
  assert.match(md, /fx-pending\/[^/]+\/state\.json\) \| benchmark \|  \| incomplete \| 19,500 /);
  assert.match(md, /unfinished: running at verify, waiting on a manual review/);
  assert.match(md, /1 run\(s\) are unfinished/);
});

test('verified runs with an unmetered review are reported, and the headline is marked as a lower bound', async () => {
  // The manual reviewer's runtime is only declared: trusted for the label, never strict.
  const { root, ctx } = makeRoot({ problems: [benchmark('fx-manual-review')], script: { attack: attack() }, configPatch: { verify: { trustDeclaredRuntime: true } } });
  let run = await advance(ctx, newRun(ctx, 'fx-manual-review', { author: 'claude', reviewer: 'manual' }));
  const reviewFile = join(root, 'review-answer.json');
  writeJson(reviewFile, { verdict: 'pass', summary: 'ok', checked: [], defects: [] });
  recordManual(run, reviewFile, 'codex-cloud:manual:s2');
  run = await advance(ctx, run);
  assert.equal(run.label, 'verified', run.reasons.join('; '));
  const m = computeMetrics(root);
  assert.equal(m.overall.tokensPerVerified, ATTACK_TOKENS, 'the headline number is kept');
  assert.equal(m.overall.verifiedUsageMissing, 1);
  assert.equal(m.overall.verifiedComplete, 0);
  assert.equal(m.overall.tokensPerVerifiedComplete, null);
  assert.equal(m.overall.verifiedStrict, 0, 'a declared runtime is not an observed one');
  const md = readFileSync(join(root, 'results', 'METRICS.md'), 'utf8');
  assert.match(md, /\| all \| 1 \| 1 \| 0 \| 0 \| 0 \| 0 \| 19,500 \| \*\*≥ 19,500\*\* \| n\/a \|/);
  assert.match(md, /1 run\(s\), 1 of them verified, include a step with no reported usage/);
});

test('only a different-runtime review under the default policy with no caveat note is strictly verified', async () => {
  const cited = [{ id: 'C1', statement: 's', status: 'cited', evidence: 'a paper' }];
  const { root, ctx } = makeRoot({ problems: [benchmark('fx-strict'), benchmark('fx-relaxed'), benchmark('fx-cited')], script: { attack: attack(), review: review() } });
  const strict = await runProblem(ctx, 'fx-strict');
  ctx.config.verify.requireDifferentRuntime = false;
  const relaxed = await runProblem(ctx, 'fx-relaxed', { reviewer: 'claude' });
  ctx.config.verify.requireDifferentRuntime = true;
  writeJson(join(root, 'fake-script.json'), { attack: attack(cited), review: review() });
  const lookup = await runProblem(ctx, 'fx-cited');
  for (const run of [strict, relaxed, lookup]) assert.equal(run.label, 'verified', run.reasons.join('; '));
  assert.equal(relaxed.receipts.review.independence, 'same-runtime');
  assert.ok(lookup.labelNotes.some(n => n.includes('every claim is cited')));
  const m = computeMetrics(root);
  assert.equal(m.overall.verified, 3);
  assert.equal(m.overall.verifiedStrict, 1);
  assert.equal(m.overall.tokensPerVerified, Math.round(m.overall.tokens / 3));
  assert.equal(m.overall.tokensPerStrictVerified, m.overall.tokens);
  assert.deepEqual(m.runs.map(r => [r.problem, r.strict]), [['fx-cited', false], ['fx-relaxed', false], ['fx-strict', true]]);
  const md = readFileSync(join(root, 'results', 'METRICS.md'), 'utf8');
  assert.ok(md.includes('| Tokens per verified result | Tokens per strictly verified result |'));
  assert.ok(md.includes(`**${m.overall.tokensPerVerified.toLocaleString('en-US')}** | ${m.overall.tokens.toLocaleString('en-US')} |`));
  assert.match(md, /\| verified \(not strict\) \|/);
});
