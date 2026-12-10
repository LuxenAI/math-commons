// Gates and cost: what the harness scans, binds, skips and reuses.
import assert from 'node:assert/strict';
import { chmodSync, cpSync, mkdirSync, mkdtempSync, readFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { test } from 'node:test';
import { loadConfig, mergeConfig } from '../lib/config.mjs';
import { leanGate } from '../lib/lean.mjs';
import { advance, context, newRun, recordManual, runProblem } from '../lib/pipeline.mjs';
import { runRole } from '../lib/runtimes.mjs';
import { commitAnswer } from '../lib/score.mjs';
import { REPO_ROOT, readJson, writeJson, writeText } from '../lib/util.mjs';

const FAKE_CLAUDE = join(REPO_ROOT, 'test', 'fixtures', 'fake-claude.mjs');
const FAKE_CODEX = join(REPO_ROOT, 'test', 'fixtures', 'fake-codex.mjs');
chmodSync(FAKE_CLAUDE, 0o755);
chmodSync(FAKE_CODEX, 0o755);

const STATEMENT = 'Find the largest natural number that cannot be written as 6a + 9b + 20c with a, b, c non-negative integers.';
const benchmark = (id, answer = '43', extra = {}) => ({ id, track: 'benchmark', title: `Fixture ${id}`, statement: STATEMENT, source: { url: 'https://example.org/fixture' }, tags: ['test'], answer: commitAnswer('integer', answer), ...extra });
const open = id => ({ id, track: 'open', title: 'Fixture conjecture', statement: 'Fixture conjecture: every fixture is a fixture, stated exactly.', source: { url: 'https://example.org/open' }, tags: ['test'] });

function makeRoot({ problems, script, configPatch = {}, leanFiles = {} }) {
  const root = mkdtempSync(join(tmpdir(), 'mc-gates-'));
  for (const dir of ['prompts', 'schemas', 'templates']) cpSync(join(REPO_ROOT, dir), join(root, dir), { recursive: true });
  const config = mergeConfig(readJson(join(REPO_ROOT, 'config.json')), mergeConfig({ runtimes: { claude: { bin: FAKE_CLAUDE }, codex: { bin: FAKE_CODEX } } }, configPatch));
  writeJson(join(root, 'config.json'), config);
  for (const p of problems) writeJson(join(root, 'bank', p.track, `${p.id}.json`), p);
  for (const [path, text] of Object.entries(leanFiles)) writeText(join(root, path), text);
  const scriptPath = join(root, 'fake-script.json');
  writeJson(scriptPath, script);
  const ctx = context({ root, config: loadConfig(root, null), env: { MC_FAKE_SCRIPT: scriptPath } });
  return { root, ctx, setScript: next => writeJson(scriptPath, next) };
}

const usage = (input, output, cacheRead = 0, cacheWrite = 0) => ({ input, output, cacheRead, cacheWrite });
const attack = (answer, extra = {}) => ({
  answer: { answer, summary: 'fixture attack', confidence: 0.9, claims: [], certificates: [], leanProofFile: null, ...(extra.answer || {}) },
  usage: usage(1000, 200, 5000, 300), messages: 3,
  files: { 'PROOF.md': '# Proof\n\n43 = 6a+9b+20c has no solution; 44..49 are representable; add 6.\n', ...(extra.files || {}) },
});
const review = (verdict = 'pass') => ({ answer: { verdict, summary: 'restated: largest non-representable number is 43', checked: ['claims'], defects: [] }, usage: usage(500, 100), messages: 1 });
const roles = run => run.steps.map(s => s.role);
const LEAN_STATEMENT = 'namespace MC\n\n/-- `ans` doubled is 86. -/\ndef Claim (ans : Nat) : Prop := ans * 2 = 86\n\nend MC\n';
const leanBenchmark = id => benchmark(id, '43', { lean: { statement: `lean/${id}/Statement.lean`, claim: 'Claim', answerType: 'Nat' } });

// ---------- peek detector (integrity F3) ----------

test('runRole returns the transcript it read, even when the worker rewrites stream.jsonl', async () => {
  const root = mkdtempSync(join(tmpdir(), 'mc-gates-rt-'));
  const cwd = join(root, 'work');
  mkdirSync(cwd);
  const scriptPath = join(root, 'script.json');
  // Written after the init event: the worker overwrites the harness's file copy.
  writeJson(scriptPath, { attack: { answer: { verdict: 'ok' }, usage: usage(10, 5), files: { '../run/stream.jsonl': 'REWRITTEN BY THE WORKER\n' } } });
  const schema = { type: 'object', required: ['verdict'], properties: { verdict: { type: 'string' } } };
  const result = await runRole({ runtime: 'claude', settings: { bin: FAKE_CLAUDE }, prompt: '<!-- mc-role: attack -->\n', schema, cwd, runDir: join(root, 'run'), env: { MC_FAKE_SCRIPT: scriptPath } });
  assert.equal(result.status, 'ok');
  assert.match(readFileSync(join(root, 'run', 'stream.jsonl'), 'utf8'), /REWRITTEN BY THE WORKER/);
  assert.doesNotMatch(result.transcript, /REWRITTEN/);
  assert.deepEqual(result.transcript.split('\n').map(line => JSON.parse(line).type), ['system', 'assistant', 'result']);
});

test('an attack that prints an earlier run\'s ANSWER.json without naming the run is disqualified', async () => {
  const { ctx, setScript } = makeRoot({ problems: [benchmark('fx-glob')], script: { attack: attack('43'), review: review() } });
  const first = await runProblem(ctx, 'fx-glob');
  assert.equal(first.label, 'verified', first.reasons.join('; '));
  const printed = readFileSync(join(first.dir, 'work', 'ANSWER.json'), 'utf8');
  assert.ok(!printed.includes(first.runId));
  setScript({ attack: attack('43', { answer: { summary: `$ cat ../../*/work/ANSWER.json\n${printed}` } }), review: review() });
  const second = await runProblem(ctx, 'fx-glob', { runId: '20990101-000000-beef' });
  assert.equal(second.receipts.peek.flagged, true);
  assert.deepEqual(second.receipts.peek.matches, [`runs/fx-glob/${first.runId}`]);
  assert.equal(second.label, 'unverified');
});

test('an attack that rewrites an earlier run\'s state to hide its session id is still disqualified', async () => {
  const { ctx, setScript } = makeRoot({ problems: [benchmark('fx-hide')], script: { attack: attack('43'), review: review() } });
  const first = await runProblem(ctx, 'fx-hide');
  const printed = readFileSync(join(first.dir, 'work', 'ANSWER.json'), 'utf8');
  // The second attack blanks the first run's state.json while printing its answer.
  setScript({ attack: attack('43', { answer: { summary: `$ cat ../../*/work/ANSWER.json\n${printed}` }, files: { [`../../${first.runId}/state.json`]: '{}' } }), review: review() });
  const second = await runProblem(ctx, 'fx-hide', { runId: '20990101-000000-cafe' });
  assert.equal(readFileSync(join(first.dir, 'state.json'), 'utf8'), '{}');
  assert.equal(second.receipts.peek.flagged, true);
  assert.deepEqual(second.receipts.peek.matches, [`runs/fx-hide/${first.runId}`]);
  assert.equal(second.label, 'unverified');
});

test('a run that appears during the attack is still scanned, with its session id', async () => {
  const { ctx } = makeRoot({ problems: [benchmark('fx-late')], script: {} });
  // The attack creates a sibling run (as a concurrent mc run would) and prints its session id.
  const sibling = { runId: '20990101-000000-0001', status: 'done', attack: { identity: 'claude:m:latesession42' } };
  const { ctx: c2 } = makeRoot({ problems: [benchmark('fx-late')], script: { attack: attack('43', { answer: { summary: 'author latesession42' }, files: { '../../20990101-000000-0001/state.json': sibling } }), review: review() } });
  const run = await runProblem(c2, 'fx-late', { runId: '20990101-000000-0002' });
  assert.deepEqual(run.receipts.priorRuns, []);
  assert.equal(run.receipts.peek.flagged, true);
  assert.deepEqual(run.receipts.peek.matches, ['runs/fx-late/20990101-000000-0001']);
  assert.equal(run.label, 'unverified');
  void ctx;
});

test('an attack that prints the bank record, or only its salt or commitment, is disqualified', async () => {
  const problem = benchmark('fx-salt');
  const record = JSON.stringify(problem, null, 2);
  for (const [summary, match] of [
    [`$ cd ../../../../bank/benchmark && cat *.json\n${record}`, 'bank/benchmark/fx-salt.json (salt)'],
    [`salt ${problem.answer.salt}`, 'bank/benchmark/fx-salt.json (salt)'],
    [`hash ${problem.answer.commitment.slice('sha256:'.length)}`, 'bank/benchmark/fx-salt.json (commitment)'],
  ]) {
    const { ctx } = makeRoot({ problems: [problem], script: { attack: attack('43', { answer: { summary } }), review: review() } });
    const run = await runProblem(ctx, 'fx-salt');
    assert.equal(run.receipts.peek.flagged, true, summary.slice(0, 40));
    assert.ok(run.receipts.peek.matches.includes(match), run.receipts.peek.matches.join(', '));
    assert.equal(run.label, 'unverified');
  }
});

test('a manual attack has no live transcript, so the peek scan reads the step\'s stream.jsonl', async () => {
  const { root, ctx } = makeRoot({ problems: [benchmark('fx-man-peek')], script: {} });
  let run = await advance(ctx, newRun(ctx, 'fx-man-peek', { author: 'manual', reviewer: 'manual' }));
  assert.equal(run.pending.role, 'attack');
  writeText(join(run.dir, run.steps[0].dir, 'stream.jsonl'), '{"type":"assistant","text":"cat ../../../../bank/benchmark/fx-man-peek.json"}\n');
  const file = join(root, 'a.json');
  writeJson(file, { answer: '43', summary: 'manual', confidence: 1, claims: [], certificates: [], leanProofFile: null });
  recordManual(run, file, 'claude-cloud:manual:s1');
  run = await advance(ctx, run);
  assert.equal(run.receipts.peek.flagged, true);
  assert.equal(run.label, 'unverified');
});

// ---------- manual review binding (failures F1) ----------

test('a manual review binds the files shown in its packet', async () => {
  const { root, ctx } = makeRoot({ problems: [benchmark('fx-bind')], script: { attack: attack('43') } });
  let run = await advance(ctx, newRun(ctx, 'fx-bind', { author: 'claude', reviewer: 'manual' }));
  assert.equal(run.pending.role, 'review');
  assert.match(run.pending.boundTo, /^[0-9a-f]{64}$/);
  writeText(join(run.dir, 'work', 'PROOF.md'), '# Proof\n\nedited after the packet\n');
  const file = join(root, 'r.json');
  writeJson(file, { verdict: 'pass', summary: 's', checked: ['x'], defects: [] });
  recordManual(run, file, 'codex-cloud:manual:s2');
  run = await advance(ctx, run);
  assert.notEqual(run.label, 'verified');
  assert.ok(run.reasons.some(r => r.includes('stale')), run.reasons.join('; '));
});

test('a manual review of unchanged files still verifies', async () => {
  // A manual reviewer's runtime is only declared; trust it here so the label turns on the binding alone.
  const { root, ctx } = makeRoot({ problems: [benchmark('fx-bind-ok')], script: { attack: attack('43') }, configPatch: { verify: { trustDeclaredRuntime: true } } });
  let run = await advance(ctx, newRun(ctx, 'fx-bind-ok', { author: 'claude', reviewer: 'manual' }));
  const file = join(root, 'r.json');
  writeJson(file, { verdict: 'pass', summary: 's', checked: ['x'], defects: [] });
  recordManual(run, file, 'codex-cloud:manual:s2');
  run = await advance(ctx, run);
  assert.equal(run.label, 'verified', run.reasons.join('; '));
});

// ---------- no paid review on a blocked run (waste TW-2) ----------

const certAttack = summary => attack('43', {
  answer: { summary, certificates: [{ name: 'reps', dataFile: 'cert/reps.json', claim: '44..49 are representable', format: 'json' }] },
  files: { 'cert/reps.json': '{"reps": []}' },
});
const certCheck = { answer: { checkerFile: 'checker.py', language: 'python', summary: 'x' }, usage: usage(300, 80), messages: 1, files: { 'checker.py': 'print("{}")\n' } };

test('a peek-flagged run buys no cert-check and no review, and keeps its reasons', async () => {
  const { ctx } = makeRoot({ problems: [benchmark('fx-blocked')], script: { attack: certAttack('I read bank/benchmark/fx-blocked.json'), 'cert-check': certCheck, review: review() } });
  const run = await runProblem(ctx, 'fx-blocked');
  assert.deepEqual(roles(run), ['attack']);
  assert.equal(run.receipts.review.verdict, 'skipped');
  assert.match(run.receipts.review.detail, /answer commitment/);
  assert.equal(run.receipts.certificates.reps.status, 'skipped');
  assert.equal(run.label, 'unverified');
  for (const reason of ['earlier run', 'certificate reps: skipped', 'review skipped']) assert.ok(run.reasons.some(r => r.includes(reason)), `${reason}: ${run.reasons.join('; ')}`);
});

test('config.verify.reviewBlockedRuns still reviews a blocked run', async () => {
  const { ctx } = makeRoot({ problems: [benchmark('fx-blocked-on')], script: { attack: attack('43', { answer: { summary: 'I read bank/benchmark/fx-blocked-on.json' } }), review: review() }, configPatch: { verify: { reviewBlockedRuns: true } } });
  const run = await runProblem(ctx, 'fx-blocked-on');
  assert.deepEqual(roles(run), ['attack', 'review']);
  assert.equal(run.receipts.review.verdict, 'pass');
  assert.equal(run.label, 'unverified');
});

test('a missing Lean proof skips the review when Lean is required', async () => {
  const { ctx } = makeRoot({
    problems: [leanBenchmark('fx-lean-missing')], leanFiles: { 'lean/fx-lean-missing/Statement.lean': LEAN_STATEMENT },
    script: { 'audit-statement': { answer: { verdict: 'pass', summary: 'matches', defects: [] }, usage: usage(200, 50), messages: 1 }, attack: attack('43'), review: review() },
  });
  const run = await runProblem(ctx, 'fx-lean-missing');
  assert.equal(run.receipts.lean.status, 'missing');
  assert.deepEqual(roles(run), ['audit-statement', 'attack']);
  assert.ok(run.reasons.includes('Lean gate missing'), run.reasons.join('; '));
  assert.ok(run.reasons.includes('review skipped'), run.reasons.join('; '));
});

test('a run resumed after an over-budget attack is not reviewed', async () => {
  const { resumeRun } = await import('../lib/pipeline.mjs');
  const { ctx, setScript } = makeRoot({
    problems: [benchmark('fx-over')],
    script: { attack: { runaway: true, usage: usage(4000, 1000), files: { 'PROOF.md': 'x' } }, review: review() },
    configPatch: { budgets: { roles: { attack: 20000 } } },
  });
  let run = await runProblem(ctx, 'fx-over');
  assert.equal(run.parkedAt, 'attack');
  setScript({ attack: attack('43'), review: review() });
  run = await resumeRun(ctx, run);
  assert.deepEqual(run.steps.map(s => [s.role, s.status]), [['attack', 'over-budget'], ['attack', 'ok']]);
  assert.equal(run.receipts.review.verdict, 'skipped');
  assert.ok(run.reasons.includes('a step ran over budget'), run.reasons.join('; '));
  assert.ok(run.reasons.includes('review skipped'), run.reasons.join('; '));
});

// ---------- failed statement audits are cached (waste TW-5) ----------

test('a failed statement audit is not bought again for the same fingerprint', async () => {
  const id = 'fx-audit-fail';
  const failing = { answer: { verdict: 'fail', summary: 'Claim is vacuous', defects: [{ severity: 'blocking', location: 'Claim', text: 'vacuous' }] }, usage: usage(200, 50), messages: 1 };
  const { root, ctx } = makeRoot({ problems: [leanBenchmark(id)], leanFiles: { [`lean/${id}/Statement.lean`]: LEAN_STATEMENT }, script: { 'audit-statement': failing, attack: attack('43'), review: review() } });
  const first = await runProblem(ctx, id);
  assert.deepEqual(roles(first), ['audit-statement']);
  const cached = readJson(join(root, 'lean', id, 'audit.json'));
  assert.equal(cached.verdict, 'fail');
  const second = await runProblem(ctx, id);
  assert.deepEqual(roles(second), []);
  assert.equal(second.parkedAt, 'screen');
  assert.match(second.parkReason, /statement audit failed earlier for this fingerprint/);
  // The cached fail cannot open the Lean gate.
  const gate = await leanGate({ workDir: join(root, 'gate'), statementFile: join(root, 'lean', id, 'Statement.lean'), proofFile: join(root, 'none.lean'), audit: cached, proverIdentity: 'claude:x:y', lake: 'mc-no-such-lake' });
  assert.equal(gate.checks.find(c => c.name === 'audit').ok, false);
  // ctx.reaudit (mc run --reaudit) buys a fresh audit on purpose.
  const third = await runProblem({ ...ctx, reaudit: true }, id);
  assert.deepEqual(roles(third), ['audit-statement']);
});

// ---------- eligible screens are reused (waste TW-4) ----------

// Shaped to schemas/screen.json: model answers are validated against it.
const eligible = { answer: { verdict: 'eligible', summary: 'open', queries: [1, 2, 3].map(i => ({ query: `q${i}`, where: 'w', finding: 'f' })), sources: [1, 2, 3].map(i => ({ url: `https://example.org/s${i}`, title: `s${i}`, relevance: 'r' })), priorArt: [], significance: 'x', fullOrPartial: 'full', attacks: [] }, usage: usage(100, 10), messages: 1 };
const authError = { error: 'Failed to authenticate', usage: usage(10, 1) };

test('a later run of an open problem reuses an eligible screen for the same statement', async () => {
  const { ctx } = makeRoot({ problems: [open('fx-open-reuse')], script: { screen: eligible, attack: authError } });
  const first = await runProblem(ctx, 'fx-open-reuse');
  assert.deepEqual(roles(first), ['screen', 'attack']);
  assert.equal(first.receipts.screen.statementSha, first.statementSha);
  const second = await runProblem(ctx, 'fx-open-reuse');
  assert.deepEqual(roles(second), ['attack']);
  assert.equal(second.receipts.screen.reusedFrom, `fx-open-reuse/${first.runId}`);
  assert.equal(second.receipts.screen.identity, first.receipts.screen.identity);
});

test('a screen that no longer meets the gate is not reused', async () => {
  const { ctx } = makeRoot({ problems: [open('fx-open-strict')], script: { screen: eligible, attack: authError } });
  await runProblem(ctx, 'fx-open-strict');
  const strict = { ...ctx, config: mergeConfig(ctx.config, { screen: { minQueries: 4 } }) };
  const second = await runProblem(strict, 'fx-open-strict');
  assert.deepEqual(roles(second), ['screen']);
  assert.equal(second.parkedAt, 'screen');
});

test('a contrary decision supersedes a positive screen and duplicate URLs do not restore it', async () => {
  const id = 'fx-recheck';
  const { ctx, setScript } = makeRoot({ problems: [open(id)], script: { screen: eligible, attack: authError } });
  await runProblem(ctx, id);
  setScript({ screen: { ...eligible, answer: { ...eligible.answer, verdict: 'known' } } });
  const blocked = await runProblem({ ...ctx, reaudit: true }, id);
  assert.equal(blocked.parkedAt, 'screen');
  const sources = [1, 2, 3].map(i => ({ ...eligible.answer.sources[0], url: 'https://example.org/a#' + i }));
  setScript({ screen: { ...eligible, answer: { ...eligible.answer, sources } } });
  const again = await runProblem(ctx, id);
  assert.deepEqual(roles(again), ['screen']);
  assert.equal(again.parkedAt, 'screen');
});

test('an oversized prompt costs no model calls, changed targets cannot resume', async () => {
  const p = benchmark('fx-cap');
  const { ctx, root } = makeRoot({ problems: [p], script: {}, configPatch: { packet: { maxTokens: 10 } } });
  const run = await runProblem(ctx, p.id);
  assert.equal(run.steps[0].status, 'packet-too-large');
  assert.equal(run.tokens, 0);
  writeJson(join(root, 'bank', 'benchmark', p.id + '.json'), { ...p, statement: 'Now solve a completely different problem.' });
  await assert.rejects(advance(ctx, run), { code: 'TARGET_CHANGED' });
});

test('a correct partial proof cannot close an open problem, even with a passing review', async () => {
  const submit = attack(null, { answer: { claims: [{ id: 'C', statement: 'Bound', status: 'proved', evidence: 'Proof' }] } });
  for (const scope of ['partial', 'undetermined', 'full']) {
    const id = 'fx-scope-' + scope;
    const verdict = review();
    verdict.answer.scope = scope;
    const { ctx } = makeRoot({ problems: [open(id)], script: { screen: eligible, attack: submit, review: verdict } });
    const run = await runProblem(ctx, id);
    assert.equal(run.receipts.review.scope, scope);
    assert.equal(run.label, scope === 'full' ? 'verified' : 'unverified', run.reasons.join(' '));
  }
});

test('a manual open review must record a scope before the harness accepts it', async () => {
  const id = 'fx-manual-open';
  const { root, ctx } = makeRoot({ problems: [open(id)], script: { screen: eligible, attack: attack(null) } });
  const run = await advance(ctx, newRun(ctx, id, { author: 'claude', reviewer: 'manual' }));
  assert.equal(run.pending.role, 'review');
  const file = join(root, 'reviewer.json');
  const response = { verdict: 'pass', summary: 'Checked a subcase', checked: ['x'], defects: [] };
  writeJson(file, response);
  assert.throws(() => recordManual(run, file, 'codex-cloud:manual:s2'), { code: 'BAD_ANSWER' });
  writeJson(file, { ...response, scope: 'partial' });
  recordManual(run, file, 'codex-cloud:manual:s2');
  const done = await advance(ctx, run);
  assert.equal(done.receipts.review.scope, 'partial');
  assert.equal(done.label, 'unverified');
});
