import assert from 'node:assert/strict';
import { chmodSync, cpSync, existsSync, mkdtempSync, readFileSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { test } from 'node:test';
import { loadConfig, mergeConfig } from '../lib/config.mjs';
import { leanAvailable } from '../lib/lean.mjs';
import { computeMetrics } from '../lib/metrics.mjs';
import { advance, context, newRun, recordManual, runProblem } from '../lib/pipeline.mjs';
import { commitAnswer } from '../lib/score.mjs';
import { REPO_ROOT, readJson, writeJson, writeText } from '../lib/util.mjs';

const FAKE_CLAUDE = join(REPO_ROOT, 'test', 'fixtures', 'fake-claude.mjs');
const FAKE_CODEX = join(REPO_ROOT, 'test', 'fixtures', 'fake-codex.mjs');
chmodSync(FAKE_CLAUDE, 0o755);
chmodSync(FAKE_CODEX, 0o755);

const STATEMENT = 'Find the largest natural number that cannot be written as 6a + 9b + 20c with a, b, c non-negative integers.';

function benchmark(id, answer = '43', extra = {}) {
  return { id, track: 'benchmark', title: `Fixture ${id}`, statement: STATEMENT, source: { url: 'https://example.org/fixture' }, tags: ['test'], answer: commitAnswer('integer', answer), ...extra };
}

function makeRoot({ problems, script, configPatch = {}, leanFiles = {} }) {
  const root = mkdtempSync(join(tmpdir(), 'mc-pipeline-'));
  for (const dir of ['prompts', 'schemas', 'templates']) cpSync(join(REPO_ROOT, dir), join(root, dir), { recursive: true });
  const config = mergeConfig(readJson(join(REPO_ROOT, 'config.json')), mergeConfig({ runtimes: { claude: { bin: FAKE_CLAUDE }, codex: { bin: FAKE_CODEX } } }, configPatch));
  writeJson(join(root, 'config.json'), config);
  for (const p of problems) writeJson(join(root, 'bank', p.track, `${p.id}.json`), p);
  for (const [path, text] of Object.entries(leanFiles)) writeText(join(root, path), text);
  const scriptPath = join(root, 'fake-script.json');
  writeJson(scriptPath, script);
  const ctx = context({ root, config: loadConfig(root, null), env: { MC_FAKE_SCRIPT: scriptPath } });
  return { root, ctx };
}

const usage = (input, output, cacheRead = 0, cacheWrite = 0) => ({ input, output, cacheRead, cacheWrite });
const attack = (answer, extra = {}) => ({
  answer: { answer, summary: 'fixture attack', confidence: 0.9, claims: [], certificates: [], leanProofFile: null, ...(extra.answer || {}) },
  usage: usage(1000, 200, 5000, 300), messages: 3,
  files: { 'PROOF.md': '# Proof\n\n43 = 6a+9b+20c has no solution; 44..49 are representable; add 6.\n', ...(extra.files || {}) },
});
const review = (verdict = 'pass', defects = []) => ({ answer: { verdict, summary: 'restated: largest non-representable number is 43', checked: ['claims'], defects }, usage: usage(500, 100), messages: 1 });

test('benchmark run with a correct answer and a passing review is verified', async () => {
  const { root, ctx } = makeRoot({ problems: [benchmark('fx-ok')], script: { attack: attack('43'), review: review() } });
  const run = await runProblem(ctx, 'fx-ok');
  assert.equal(run.label, 'verified', run.reasons.join('; '));
  assert.deepEqual(run.steps.map(s => [s.role, s.runtime, s.status]), [['attack', 'claude', 'ok'], ['review', 'codex', 'ok']]);
  assert.equal(run.receipts.review.independence, 'different-runtime');
  assert.equal(run.tokens, 3 * 6500 + 600);
  assert.ok(existsSync(join(run.dir, 'RESULT.md')));
  const m = computeMetrics(root);
  assert.equal(m.tracks.benchmark.verified, 1);
  assert.equal(m.tracks.benchmark.tokensPerVerified, 3 * 6500 + 600);
  assert.ok(readFileSync(join(root, 'results', 'METRICS.md'), 'utf8').includes('Tokens per verified result'));
});

test('a wrong answer is refuted without spending tokens on review', async () => {
  const { ctx } = makeRoot({ problems: [benchmark('fx-wrong')], script: { attack: attack('42'), review: review() } });
  const run = await runProblem(ctx, 'fx-wrong');
  assert.equal(run.label, 'refuted');
  assert.deepEqual(run.steps.map(s => s.role), ['attack']);
});

test('a failing review leaves the run unverified', async () => {
  const { ctx } = makeRoot({ problems: [benchmark('fx-review-fail')], script: { attack: attack('43'), review: review('fail', [{ severity: 'blocking', location: 'claim 2', text: 'gap' }]) } });
  const run = await runProblem(ctx, 'fx-review-fail');
  assert.equal(run.label, 'unverified');
  assert.ok(run.reasons.some(r => r.includes('review fail')));
});

test('a review from the same runtime does not count when a different runtime is required', async () => {
  const { ctx } = makeRoot({ problems: [benchmark('fx-same')], script: { attack: attack('43'), review: review() } });
  const run = await runProblem(ctx, 'fx-same', { reviewer: 'claude' });
  assert.equal(run.receipts.review.independence, 'same-runtime');
  assert.equal(run.label, 'unverified');
});

test('an attack that overruns its budget is stopped and the run is unverified', async () => {
  const { ctx } = makeRoot({
    problems: [benchmark('fx-budget')],
    script: { attack: { runaway: true, usage: usage(4000, 1000), files: { 'PROOF.md': 'x' } }, review: review() },
    configPatch: { budgets: { roles: { attack: 20000 } } },
  });
  const run = await runProblem(ctx, 'fx-budget');
  assert.equal(run.steps[0].status, 'over-budget');
  assert.ok(run.steps[0].usage.totalTokens > 20000);
  assert.equal(run.label, 'unverified');
  assert.ok(run.reasons.some(r => r.includes('over budget')));
});

test('an attack whose transcript touches the answer commitment is disqualified', async () => {
  const { ctx } = makeRoot({ problems: [benchmark('fx-peek')], script: { attack: attack('43', { answer: { summary: 'I read bank/benchmark/fx-peek.json' } }), review: review() } });
  const run = await runProblem(ctx, 'fx-peek');
  assert.equal(run.receipts.peek.flagged, true);
  assert.equal(run.label, 'unverified');
});

test('an attack whose transcript touches an earlier run of the problem is disqualified', async () => {
  const { ctx } = makeRoot({ problems: [benchmark('fx-rerun')], script: { attack: attack('43'), review: review() } });
  const first = await runProblem(ctx, 'fx-rerun');
  assert.equal(first.label, 'verified', first.reasons.join('; '));
  writeJson(join(ctx.root, 'fake-script.json'), { attack: attack('43', { answer: { summary: `found it in ../../${first.runId}/work/ANSWER.json` } }), review: review() });
  const second = await runProblem(ctx, 'fx-rerun', { runId: '20990101-000000-beef' });
  assert.deepEqual(second.receipts.peek.matches, [`runs/fx-rerun/${first.runId}`]);
  assert.equal(second.label, 'unverified');
  assert.ok(second.reasons.some(r => r.includes('earlier run')), second.reasons.join('; '));
});

test('certificates get an independent checker from the other runtime', async () => {
  const checker = [
    'import json, sys',
    'data = json.load(open(sys.argv[1]))',
    'ok = all(6 * a + 9 * b + 20 * c == n for n, a, b, c in data["reps"]) and sorted(r[0] for r in data["reps"]) == list(range(44, 50))',
    'print(json.dumps({"ok": ok, "checked": "six representations 44..49"}))',
    'sys.exit(0 if ok else 1)',
  ].join('\n') + '\n';
  const reps = { reps: [[44, 4, 0, 1], [45, 6, 1, 0], [46, 1, 0, 2], [47, 0, 3, 1], [48, 8, 0, 0], [49, 0, 1, 2]] };
  const { ctx } = makeRoot({
    problems: [benchmark('fx-cert')],
    script: {
      attack: attack('43', { answer: { certificates: [{ name: 'reps', dataFile: 'cert/reps.json', claim: '44..49 are representable', format: '{"reps": [[n, a, b, c], ...]} with 6a+9b+20c = n' }] }, files: { 'cert/reps.json': JSON.stringify(reps) } }),
      'cert-check': { answer: { checkerFile: 'checker.py', language: 'python', summary: 'checks each representation exactly' }, usage: usage(300, 80), messages: 1, files: { 'checker.py': checker } },
      review: review(),
    },
  });
  const run = await runProblem(ctx, 'fx-cert');
  assert.equal(run.receipts.certificates.reps.status, 'pass', JSON.stringify(run.receipts.certificates.reps));
  assert.equal(run.steps.find(s => s.role === 'cert-check').runtime, 'codex');
  assert.equal(run.label, 'verified', run.reasons.join('; '));
});

test('manual steps pause the run and resume on record; missing usage is flagged', async () => {
  // Declared runtimes count only when the config trusts them (see manual.test.mjs for the default).
  const { root, ctx } = makeRoot({ problems: [benchmark('fx-manual')], script: {}, configPatch: { verify: { trustDeclaredRuntime: true } } });
  let run = newRun(ctx, 'fx-manual', { author: 'manual', reviewer: 'manual' });
  run = await advance(ctx, run);
  assert.equal(run.pending.role, 'attack');
  writeText(join(run.dir, 'work', 'PROOF.md'), '# Proof\n\nmanual\n');
  const answerFile = join(root, 'attack-answer.json');
  writeJson(answerFile, { answer: '43', summary: 'manual', confidence: 1, claims: [], certificates: [], leanProofFile: null });
  recordManual(run, answerFile, 'claude-cloud:manual:s1');
  run = await advance(ctx, run);
  assert.equal(run.pending.role, 'review');
  const reviewFile = join(root, 'review-answer.json');
  writeJson(reviewFile, { verdict: 'pass', summary: 'ok', checked: [], defects: [] });
  recordManual(run, reviewFile, 'codex-cloud:manual:s2');
  run = await advance(ctx, run);
  assert.equal(run.label, 'verified', run.reasons.join('; '));
  assert.ok(run.labelNotes.some(n => n.includes('trusted by verify.trustDeclaredRuntime')), run.labelNotes.join('; '));
  assert.equal(computeMetrics(root).overall.usageMissingRuns, 1);
  const result = readFileSync(join(run.dir, 'RESULT.md'), 'utf8');
  assert.match(result, /by `codex-cloud:manual:s2` \(different-runtime\)/);
  assert.match(result, /2 manual step\(s\) report no usage, so this undercounts/);
});

test('open-track problems stop at screen unless the prior-art search is eligible and recorded', async () => {
  const open = { id: 'fx-open', track: 'open', title: 'Fixture conjecture', statement: 'Fixture conjecture: every fixture is a fixture, stated exactly.', source: { url: 'https://example.org/open' }, tags: ['test'] };
  const { ctx } = makeRoot({ problems: [open], script: { screen: { answer: { verdict: 'known', summary: 'solved in 1977', queries: [], sources: [], priorArt: ['X 1977'], significance: '', fullOrPartial: '', attacks: [] }, usage: usage(100, 10), messages: 1 } } });
  const run = await runProblem(ctx, 'fx-open');
  assert.equal(run.label, 'unverified');
  assert.equal(run.parkedAt, 'screen');
  assert.deepEqual(run.steps.map(s => s.role), ['screen']);
});

const LEAN_STATEMENT = 'namespace MC\n\n/-- `ans` doubled is 86. -/\ndef Claim (ans : Nat) : Prop := ans * 2 = 86\n\nend MC\n';
const LEAN_PROOF = 'import Statement\n\nnamespace MCProof\n\ntheorem main : MC.Claim (43 : Nat) := by unfold MC.Claim; decide\n\nend MCProof\n';

test('with a pinned Lean statement: audit by the other runtime, then the Lean gate', { skip: !leanAvailable() && 'lake not installed' }, async () => {
  const problem = benchmark('fx-lean', '43', { lean: { statement: 'lean/fx-lean/Statement.lean', claim: 'Claim', answerType: 'Nat' } });
  const { root, ctx } = makeRoot({
    problems: [problem], leanFiles: { 'lean/fx-lean/Statement.lean': LEAN_STATEMENT },
    script: {
      'audit-statement': { answer: { verdict: 'pass', summary: 'matches', defects: [] }, usage: usage(200, 50), messages: 1 },
      attack: attack('43', { answer: { leanProofFile: 'lean/Proof.lean' }, files: { 'lean/Proof.lean': LEAN_PROOF } }),
      review: review(),
    },
  });
  const run = await runProblem(ctx, 'fx-lean');
  assert.equal(run.receipts.lean.status, 'pass', JSON.stringify(run.receipts.lean.checks));
  assert.equal(run.label, 'verified', run.reasons.join('; '));
  assert.equal(readJson(join(root, 'lean', 'fx-lean', 'audit.json')).verdict, 'pass');
  assert.deepEqual(run.steps.map(s => s.role), ['audit-statement', 'attack', 'review']);
});

test('a Lean proof of the wrong answer fails the gate', { skip: !leanAvailable() && 'lake not installed' }, async () => {
  const problem = benchmark('fx-lean-bad', '43', { lean: { statement: 'lean/fx-lean-bad/Statement.lean', claim: 'Claim', answerType: 'Nat' } });
  const { ctx } = makeRoot({
    problems: [problem], leanFiles: { 'lean/fx-lean-bad/Statement.lean': LEAN_STATEMENT },
    script: {
      'audit-statement': { answer: { verdict: 'pass', summary: 'matches', defects: [] }, usage: usage(200, 50), messages: 1 },
      attack: attack('43', { answer: { leanProofFile: 'lean/Proof.lean' }, files: { 'lean/Proof.lean': LEAN_PROOF.replace('decide', 'sorry') } }),
      review: review(),
    },
  });
  const run = await runProblem(ctx, 'fx-lean-bad');
  assert.equal(run.receipts.lean.status, 'fail');
  assert.equal(run.label, 'unverified');
});

test('a run parked by a failed step can be resumed and keeps the earlier usage', async () => {
  const { root, ctx } = makeRoot({ problems: [benchmark('fx-resume')], script: { attack: { error: 'Failed to authenticate', usage: usage(10, 1) }, review: review() } });
  const { resumeRun } = await import('../lib/pipeline.mjs');
  let run = await runProblem(ctx, 'fx-resume');
  assert.equal(run.label, 'unverified');
  assert.equal(run.parkedAt, 'attack');
  writeJson(join(root, 'fake-script.json'), { attack: attack('43'), review: review() });
  run = await resumeRun(ctx, run);
  assert.equal(run.label, 'verified', run.reasons.join('; '));
  assert.deepEqual(run.steps.map(s => [s.role, s.status]), [['attack', 'failed'], ['attack', 'ok'], ['review', 'ok']]);
});

test('a run whose review failed reopens at verify for another reviewer', async () => {
  const { root, ctx } = makeRoot({ problems: [benchmark('fx-review-missing')], script: { attack: attack('43'), review: { error: 'Failed to authenticate', usage: usage(10, 1) } } });
  const { resumeRun } = await import('../lib/pipeline.mjs');
  let run = await runProblem(ctx, 'fx-review-missing');
  assert.equal(run.label, 'unverified');
  assert.match(readFileSync(join(run.dir, 'RESULT.md'), 'utf8'), /\| Independent review \| missing \| review step failed \|/);
  writeJson(join(root, 'fake-script.json'), { review: review() });
  run = await resumeRun(ctx, run);
  assert.equal(run.label, 'verified', run.reasons.join('; '));
  assert.deepEqual(run.steps.map(s => [s.role, s.status]), [['attack', 'ok'], ['review', 'failed'], ['review', 'ok']]);
});
