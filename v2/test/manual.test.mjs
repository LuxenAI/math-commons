// The manual (interactive) path: declared runtimes, run selection, and answer schemas.
import assert from 'node:assert/strict';
import { spawnSync } from 'node:child_process';
import { chmodSync, cpSync, existsSync, mkdtempSync, readFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { test } from 'node:test';
import { certify, checkedIndependence, independence } from '../lib/certs.mjs';
import { loadConfig, mergeConfig } from '../lib/config.mjs';
import { advance, computeLabel, context, loadRun, newRun, pendingRuns, recordManual, runProblem } from '../lib/pipeline.mjs';
import { commitAnswer } from '../lib/score.mjs';
import { REPO_ROOT, readJson, schemaErrors, writeJson, writeText } from '../lib/util.mjs';

const FAKE_CLAUDE = join(REPO_ROOT, 'test', 'fixtures', 'fake-claude.mjs');
const FAKE_CODEX = join(REPO_ROOT, 'test', 'fixtures', 'fake-codex.mjs');
chmodSync(FAKE_CLAUDE, 0o755);
chmodSync(FAKE_CODEX, 0o755);
const MC = join(REPO_ROOT, 'bin', 'mc.mjs');

const benchmark = id => ({ id, track: 'benchmark', title: `Fixture ${id}`, statement: 'Find the largest natural number not of the form 6a + 9b + 20c.', source: { url: 'https://example.org/fixture' }, tags: ['test'], answer: commitAnswer('integer', '43') });

function makeRoot({ problems, script = {}, configPatch = {} }) {
  const root = mkdtempSync(join(tmpdir(), 'mc-manual-'));
  for (const dir of ['prompts', 'schemas', 'templates']) cpSync(join(REPO_ROOT, dir), join(root, dir), { recursive: true });
  writeJson(join(root, 'config.json'), mergeConfig(readJson(join(REPO_ROOT, 'config.json')), mergeConfig({ runtimes: { claude: { bin: FAKE_CLAUDE }, codex: { bin: FAKE_CODEX } } }, configPatch)));
  for (const p of problems) writeJson(join(root, 'bank', p.track, `${p.id}.json`), p);
  const scriptPath = writeJson(join(root, 'fake-script.json'), script);
  return { root, ctx: context({ root, config: loadConfig(root, null), env: { MC_FAKE_SCRIPT: scriptPath } }) };
}

const ATTACK = { answer: '43', summary: 'manual', confidence: 1, claims: [], certificates: [], leanProofFile: null };
const REVIEW = { verdict: 'pass', summary: 'restated and rechecked', checked: ['every step'], defects: [] };
const CRITICAL = { verdict: 'pass', defects: [{ severity: 'critical', text: 'proof is wrong' }] };
const fakeAttack = { answer: ATTACK, usage: { input: 100, output: 20 }, files: { 'PROOF.md': '# Proof\n\n44..49 are representable; add 6.\n' } };
const AUTHOR = 'claude:claude-opus-5-5:a1';

// A manual run whose attack is recorded by `author`, now waiting on its review.
async function pendingReview(ctx, root, id, author = 'claude-cloud:manual:s1') {
  const run = await advance(ctx, newRun(ctx, id, { author: 'manual', reviewer: 'manual' }));
  writeText(join(run.dir, 'work', 'PROOF.md'), '# Proof\n\nmanual\n');
  recordManual(run, writeJson(join(root, `attack-${run.runId}.json`), ATTACK), author);
  return advance(ctx, run);
}

test('the schema validator covers the subset the role schemas use', () => {
  const schema = { type: 'object', additionalProperties: false, required: ['a', 'b'], properties: {
    a: { type: ['string', 'null'] }, b: { type: 'array', items: { type: 'string', enum: ['x', 'y'] } },
    n: { type: 'number' }, i: { type: 'integer' }, f: { type: 'boolean' } } };
  assert.deepEqual(schemaErrors(schema, { a: null, b: ['x'] }), []);
  assert.deepEqual(schemaErrors(schema, { a: 'q', b: [], n: 0.5, i: 3, f: false }), []);
  assert.deepEqual(schemaErrors(schema, { b: ['x', 'z', 1], c: 1, n: '1', i: 1.5, f: 0 }), [
    '$: missing "a"', '$.b[1]: "z" is not one of "x", "y"', '$.b[2]: expected string, got number',
    '$: unexpected "c"', '$.n: expected number, got string', '$.i: expected integer, got number', '$.f: expected boolean, got number',
  ]);
  assert.deepEqual(schemaErrors(schema, []), ['$: expected object, got array']);
  const review = readJson(join(REPO_ROOT, 'schemas', 'review.json'));
  assert.deepEqual(schemaErrors(review, REVIEW), []);
  assert.deepEqual(schemaErrors(readJson(join(REPO_ROOT, 'schemas', 'attack.json')), ATTACK), []);
  assert.deepEqual(schemaErrors(review, CRITICAL), ['$: missing "summary"', '$: missing "checked"', '$.defects[0]: missing "location"', '$.defects[0].severity: "critical" is not one of "blocking", "major", "minor"']);
});

test('a manual answer that breaks the role schema is refused and nothing is recorded', async () => {
  const { root, ctx } = makeRoot({ problems: [benchmark('fx-schema')] });
  const run = await pendingReview(ctx, root, 'fx-schema');
  assert.equal(run.pending.role, 'review');
  const state = readFileSync(join(run.dir, 'state.json'), 'utf8');
  const bad = writeJson(join(root, 'bad.json'), CRITICAL);
  assert.throws(() => recordManual(run, bad, 'codex-cloud:manual:s2'), e => e.code === 'BAD_ANSWER' && /schemas\/review\.json/.test(e.message) && /"critical" is not one of/.test(e.message));
  assert.equal(readFileSync(join(run.dir, 'state.json'), 'utf8'), state);
  const step = run.steps.find(s => s.n === run.pending.n);
  assert.equal(step.status, 'pending');
  assert.ok(!existsSync(join(run.dir, step.dir, 'answer.json')));
});

test('a model answer parsed from text that breaks the role schema fails the step', async () => {
  const { ctx } = makeRoot({ problems: [benchmark('fx-text')], script: { attack: fakeAttack, review: { answer: CRITICAL, answerAs: 'text', usage: { input: 50, output: 10 } } } });
  const run = await runProblem(ctx, 'fx-text');
  const review = run.steps.find(s => s.role === 'review');
  assert.equal(review.status, 'failed');
  assert.match(review.detail, /answer does not match schemas\/review\.json: .*"critical" is not one of/);
  assert.equal(run.receipts.review.verdict, 'missing');
  assert.equal(run.label, 'unverified');
});

test('a declared runtime never counts as a different runtime unless the config trusts it', () => {
  assert.equal(independence('claude-cloud:manual:S', 'codex-cloud:manual:s'), 'same-session');
  assert.deepEqual(checkedIndependence(AUTHOR, 'codex-cloud:manual:s2'), { independence: 'same-runtime', declared: 'codex-cloud' });
  assert.deepEqual(checkedIndependence(AUTHOR, 'codex-cloud:manual:s2', { trustDeclared: true }), { independence: 'different-runtime', declared: 'codex-cloud' });
  assert.deepEqual(checkedIndependence(AUTHOR, 'claude:manual:s2', { trustDeclared: true }), { independence: 'same-runtime', declared: 'claude' });
  assert.deepEqual(checkedIndependence('codex-cloud:manual:s1', 'codex:gpt-6.1-sol:b2'), { independence: 'same-runtime', authorDeclared: 'codex-cloud' });
  assert.deepEqual(checkedIndependence(AUTHOR, 'codex:gpt-6.1-sol:b2'), { independence: 'different-runtime' });
});

test('a manual review declared as another runtime does not verify under the default policy', async () => {
  const { root, ctx } = makeRoot({ problems: [benchmark('fx-declared')] });
  let run = await pendingReview(ctx, root, 'fx-declared');
  recordManual(run, writeJson(join(root, 'review.json'), REVIEW), 'codex-cloud:manual:s2');
  run = await advance(ctx, run);
  assert.equal(run.receipts.review.independence, 'same-runtime');
  assert.equal(run.receipts.review.declared, 'codex-cloud');
  assert.equal(run.label, 'unverified');
  assert.deepEqual(run.reasons, ['review came from the same runtime']);
  assert.ok(run.labelNotes.some(n => /^review: runtime declared with mc record --as, not observed, so it counts as the same runtime$/.test(n)), run.labelNotes.join('; '));
});

test('a manual check from the author session, or with a malformed identity, is refused', async () => {
  const { root, ctx } = makeRoot({ problems: [benchmark('fx-self')] });
  const run = await pendingReview(ctx, root, 'fx-self', 'claude-cloud:manual:same');
  const review = writeJson(join(root, 'review.json'), REVIEW);
  assert.throws(() => recordManual(run, review, 'codex-cloud:manual:SAME'), { code: 'SAME_SESSION' });
  assert.throws(() => recordManual(run, review, 'codex:gpt:manual:s2'), { code: 'BAD_IDENTITY' });
  assert.throws(() => recordManual(run, review, 'codex-cloud:manual:s2', { role: 'attack' }), { code: 'WRONG_ROLE' });
  assert.equal(loadRun(root, 'fx-self', run.runId).pending.role, 'review');
});

test('the label rechecks review and certificate independence under the current policy', () => {
  const verify = { requireReview: true, requireDifferentRuntime: true, requireLeanWhenStated: true };
  const strict = { config: { verify } }, relaxed = { config: { verify: { ...verify, requireDifferentRuntime: false } } }, trusting = { config: { verify: { ...verify, trustDeclaredRuntime: true } } };
  const review = { verdict: 'pass', author: AUTHOR, reviewer: 'codex:gpt-6.1-sol:b2', independence: 'different-runtime', checked: ['x'], defects: [] };
  const problem = { track: 'benchmark', answer: { kind: 'integer' } };
  const run = (receipts = {}) => ({ dir: '/nonexistent', stage: 'writeup', steps: [], receipts: { score: { ok: true }, review, ...receipts } });
  assert.equal(computeLabel(strict, run(), problem).label, 'verified');
  const sameRuntime = { c: { status: 'pass', authorIdentity: AUTHOR, checkerIdentity: 'claude:claude-sonnet-5-5:c3', independence: 'same-runtime' } };
  assert.deepEqual(computeLabel(strict, run({ certificates: sameRuntime }), problem).reasons, ['certificate c was checked by the same runtime']);
  const allowed = computeLabel(relaxed, run({ certificates: sameRuntime }), problem);
  assert.equal(allowed.label, 'verified');
  assert.ok(allowed.labelNotes.includes('certificate c checked by the same runtime (allowed by policy for this label)'));
  // Receipts that stored a declared runtime as 'different-runtime' (recorded before this rule).
  const declaredCert = { c: { status: 'pass', authorIdentity: AUTHOR, checkerIdentity: 'codex-cloud:manual:s9', independence: 'different-runtime' } };
  assert.deepEqual(computeLabel(strict, run({ certificates: declaredCert }), problem).reasons, ['certificate c was checked by the same runtime']);
  const declaredReview = { review: { ...review, reviewer: 'codex-cloud:manual:s9' } };
  assert.deepEqual(computeLabel(strict, run(declaredReview), problem).reasons, ['review came from the same runtime']);
  const trusted = computeLabel(trusting, run(declaredReview), problem);
  assert.equal(trusted.label, 'verified');
  assert.equal(trusted.policy.trustDeclaredRuntime, true);
  const sameSession = { c: { status: 'pass', authorIdentity: 'claude-cloud:manual:s1', checkerIdentity: 'codex-cloud:manual:s1', independence: 'different-runtime' } };
  assert.ok(computeLabel(trusting, run({ certificates: sameSession }), problem).reasons.includes('certificate c was checked from the author session'));
});

test('a cert-check receipt does not trust a declared checker runtime', async () => {
  const dir = mkdtempSync(join(tmpdir(), 'mc-manual-cert-'));
  const args = { dataFile: writeJson(join(dir, 'data.json'), { n: 1 }), checkerFile: writeText(join(dir, 'check.py'), 'print(\'{"ok": true, "checked": "n"}\')\n'),
    language: 'python', claimText: 'n is 1', authorIdentity: AUTHOR, checkerIdentity: 'codex-cloud:manual:s2' };
  const receipt = await certify(args);
  assert.equal(receipt.status, 'not-independent');
  assert.equal(receipt.independence, 'same-runtime');
  assert.equal(receipt.declared, 'codex-cloud');
  const trusted = await certify({ ...args, trustDeclaredRuntime: true });
  assert.equal(trusted.independence, 'different-runtime');
  assert.notEqual(trusted.status, 'not-independent');
});

test('mc record picks the one run waiting on a manual step and refuses to guess', async () => {
  const { root, ctx } = makeRoot({ problems: [benchmark('fx-two')], script: { attack: fakeAttack } });
  const a = await advance(ctx, newRun(ctx, 'fx-two', { author: 'claude', reviewer: 'manual', runId: '20261207-000001-aaaa' }));
  const b = await advance(ctx, newRun(ctx, 'fx-two', { author: 'claude', reviewer: 'manual', runId: '20261207-000002-bbbb' }));
  assert.deepEqual([a.pending.role, b.pending.role], ['review', 'review']);
  const review = writeJson(join(root, 'review.json'), REVIEW);
  const mc = (...argv) => spawnSync(process.execPath, [MC, ...argv, '--root', root], { encoding: 'utf8' });
  let r = mc('record', 'fx-two', review, '--as', 'codex', '--session', 'cli-1');
  assert.notEqual(r.status, 0);
  assert.match(r.stderr, /AMBIGUOUS_RUN: 2 runs of fx-two wait on a manual step \(20261207-000001-aaaa: review, 20261207-000002-bbbb: review\); pass --run RUN/);
  assert.ok(loadRun(root, 'fx-two', a.runId).pending && loadRun(root, 'fx-two', b.runId).pending);
  r = mc('record', 'fx-two', review, '--run', a.runId, '--role', 'attack', '--as', 'codex', '--session', 'cli-1');
  assert.match(r.stderr, /WRONG_ROLE/);
  r = mc('record', 'fx-two', review, '--run', a.runId, '--as', 'codex');
  assert.match(r.stderr, /NO_SESSION/);
  assert.ok(loadRun(root, 'fx-two', a.runId).pending);
  r = mc('record', 'fx-two', review, '--run', a.runId, '--role', 'review', '--as', 'codex', '--session', 'cli-1');
  assert.equal(r.status, 0, r.stderr);
  const recorded = loadRun(root, 'fx-two', a.runId);
  assert.equal(recorded.receipts.review.independence, 'same-runtime');
  assert.equal(recorded.label, 'unverified');
  // A newer run that is not waiting (another process may be driving it) is never picked.
  const busy = newRun(ctx, 'fx-two', { author: 'claude', reviewer: 'codex', runId: '20261207-000003-cccc' });
  r = mc('record', 'fx-two', review, '--as', 'codex', '--session', 'cli-2');
  assert.equal(r.status, 0, r.stderr);
  assert.match(r.stdout, /^fx-two\/20261207-000002-bbbb: stage done/);
  assert.deepEqual(loadRun(root, 'fx-two', busy.runId).steps, []);
  r = mc('record', 'fx-two', review, '--as', 'codex', '--session', 'cli-3');
  assert.match(r.stderr, /AMBIGUOUS_RUN: 0 runs of fx-two wait on a manual step; pass --run RUN/);
});

test('mc step leaves a run it is not waiting on alone and starts a manual run', () => {
  const { root, ctx } = makeRoot({ problems: [benchmark('fx-step')] });
  const busy = newRun(ctx, 'fx-step', { author: 'claude', reviewer: 'codex', runId: '20991231-235959-busy' });
  const step = () => spawnSync(process.execPath, [MC, 'step', 'fx-step', '--root', root], { encoding: 'utf8' });
  let r = step();
  assert.equal(r.status, 0, r.stderr);
  const untouched = loadRun(root, 'fx-step', busy.runId);
  assert.equal(untouched.stage, 'scout');
  assert.deepEqual(untouched.steps, []);
  const waiting = pendingRuns(root, 'fx-step');
  assert.equal(waiting.length, 1);
  assert.equal(waiting[0].pending.role, 'attack');
  r = step();
  assert.equal(r.status, 0, r.stderr);
  assert.match(r.stdout, new RegExp(`^fx-step/${waiting[0].runId}: stage attack`));
  assert.equal(pendingRuns(root, 'fx-step').length, 1);
});
