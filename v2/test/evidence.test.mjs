import assert from 'node:assert/strict';
import { cpSync, mkdtempSync, readFileSync, rmSync, symlinkSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { test } from 'node:test';
import { evidenceSummary } from '../lib/certs.mjs';
import { computeMetrics, metricsMarkdown } from '../lib/metrics.mjs';
import { advance, computeLabel, context, newRun, runProblem } from '../lib/pipeline.mjs';
import { commitAnswer } from '../lib/score.mjs';
import { REPO_ROOT, readJson, writeJson, writeText } from '../lib/util.mjs';

const cert = { name: 'sum', dataFile: 'cert/sum.txt', claim: '1 + 2 = 3', format: 'one integer' };
const computed = { id: 'C1', statement: cert.claim, status: 'computed', evidence: 'cert:sum exact sum' };
const checker = `import sys, json
ok = int(open(sys.argv[1]).read()) == 1 + 2
print(json.dumps({"ok": ok, "checked": "sum"}))
sys.exit(0 if ok else 1)
`;

function fixture(t, { certificates = [cert], claims = [computed], value = '3' } = {}) {
  const root = mkdtempSync(join(tmpdir(), 'mc-evidence-'));
  t.after(() => rmSync(root, { recursive: true, force: true }));
  for (const dir of ['prompts', 'schemas', 'templates']) cpSync(join(REPO_ROOT, dir), join(root, dir), { recursive: true });
  const config = readJson(join(REPO_ROOT, 'config.json'));
  for (const runtime of ['claude', 'codex']) config.runtimes[runtime].bin = join(REPO_ROOT, 'test', 'fixtures', 'fake-' + runtime + '.mjs');
  const problem = { id: 'fx-sum', title: 'Sum', track: 'benchmark', statement: 'What is the sum of one and two?', source: { url: 'https://example.org/sum' }, tags: ['test'], answer: commitAnswer('integer', '3') };
  writeJson(join(root, 'bank', 'benchmark', problem.id + '.json'), problem);
  const script = writeJson(join(root, 'script.json'), {
    attack: { answer: { answer: '3', summary: 'sum', claims, certificates, confidence: 1, leanProofFile: null }, files: { 'PROOF.md': 'Add one and two.', [cert.dataFile]: value } },
    'cert-check': { answer: { checkerFile: 'checker.py', language: 'python', summary: 'exact' }, files: { 'checker.py': checker } },
    review: { answer: { verdict: 'pass', checked: ['C1'], summary: 'ok', defects: [] } },
  });
  return { problem, ctx: context({ root, config, env: { MC_FAKE_SCRIPT: script } }) };
}

test('missing evidence blocks a correct answer before spending on checkers or review', async t => {
  for (const [opts, expected] of [
    [{ certificates: [] }, /computed claim C1/],
    [{ claims: [computed, { ...computed, id: 'C2', evidence: 'cert:other' }] }, /computed claim C2/],
    [{ certificates: [{ ...cert, dataFile: 'absent' }], claims: [] }, /regular data file/],
    [{ certificates: [{ ...cert, dataFile: 'cert' }] }, /regular data file/],
    [{ certificates: [{ ...cert, dataFile: '../state.json' }] }, /regular data file/],
    [{ certificates: [{ ...cert, claim: '  ' }] }, /needs a claim/],
    [{ certificates: [cert, { ...cert, name: 'SUM' }] }, /duplicate name/],
    [{ certificates: [cert, { ...cert, name: 'bad/name' }] }, /invalid/],
  ]) {
    const { problem, ctx } = fixture(t, opts);
    const run = await runProblem(ctx, problem.id);
    assert.equal(run.receipts.score.ok, true);
    assert.equal(run.label, 'unverified');
    assert.match(run.reasons.join(' '), expected);
    assert.deepEqual(run.steps.map(s => s.role), ['attack']);
    assert.equal(evidenceSummary(run).certificates, 'incomplete');
  }
});

test('an intermediate symlink cannot supply certificate data', async t => {
  const { problem, ctx } = fixture(t, { certificates: [{ ...cert, dataFile: 'escape/state.json' }] });
  const run = await advance(ctx, newRun(ctx, problem.id), { until: 'screen' });
  writeText(join(run.dir, 'work', 'marker'), '');
  symlinkSync(run.dir, join(run.dir, 'work', 'escape'), 'dir');
  await advance(ctx, run);
  assert.equal(run.label, 'unverified');
  assert.match(run.reasons.join(' '), /regular data file/);
});

test('one rejected checker stops later checks and review, retaining the failure', async t => {
  const { ctx, problem } = fixture(t, { certificates: [cert, { ...cert, name: 'second' }], value: '4' });
  const run = await runProblem(ctx, problem.id);
  assert.equal(run.label, 'unverified');
  assert.equal(run.receipts.certificates.sum.status, 'fail');
  assert.equal(run.receipts.certificates.second.status, 'skipped');
  assert.deepEqual(run.steps.map(s => s.role), ['attack', 'cert-check']);
});

test('the label checks the manifest and the exact data, checker, claim and receipt after review', async t => {
  const { ctx, problem } = fixture(t);
  const run = await runProblem(ctx, problem.id);
  assert.equal(run.label, 'verified', run.reasons.join(' '));
  const receipt = run.receipts.certificates.sum;
  const answer = readJson(join(run.dir, 'work', 'ANSWER.json'));
  assert.equal(answer.certificates[0].dataSha, receipt.dataSha);
  assert.match(answer.certificates[0].claim, /\[C1\] 1 \+ 2 = 3/);
  assert.deepEqual(computeMetrics(ctx.root).overall.verifiedEvidence, { certificates: 1, lean: 0, either: 1, answerOnly: 0, incompleteCertificates: 0 });
  const why = () => computeLabel(ctx, run, problem).reasons.join(' ');
  delete run.receipts.certificates.sum;
  assert.match(why(), /missing receipt/);
  run.receipts.certificates.sum = { ...receipt, claimSha: 'wrong' };
  assert.match(why(), /stale or incomplete/);
  run.receipts.certificates.sum = receipt;
  writeText(join(run.dir, 'work', cert.dataFile), '4');
  assert.match(why(), /data missing or changed/);
  writeText(join(run.dir, 'work', cert.dataFile), '3');
  writeText(join(run.dir, 'checkers', 'sum', 'checker.py'), '# swapped');
  assert.match(why(), /stale or incomplete/);
  run.attack.certificates = [];
  assert.match(why(), /manifest missing or changed/);
});

test('a changed answer after the attack cannot inherit its evidence', async t => {
  const { ctx, problem } = fixture(t);
  const run = await runProblem(ctx, problem.id, { until: 'attack' });
  const path = join(run.dir, 'work', 'ANSWER.json');
  const answer = readJson(path);
  answer.claims[0].statement = 'A stronger and unsupported conclusion';
  writeJson(path, answer);
  await advance(ctx, run);
  assert.equal(run.label, 'unverified');
  assert.match(run.reasons.join(' '), /answer changed/);
  assert.deepEqual(run.steps.map(s => s.role), ['attack']);
});

test('old and new runs distinguish answer checks from certificate and Lean checks', async t => {
  const { ctx, problem } = fixture(t, { certificates: [], claims: [] });
  const run = await runProblem(ctx, problem.id);
  assert.equal(run.label, 'verified');
  assert.match(readFileSync(join(run.dir, 'RESULT.md'), 'utf8'), /No certificate submitted/);
  const m = computeMetrics(ctx.root);
  assert.equal(m.overall.verifiedEvidence.answerOnly, 1);
  assert.equal(m.overall.verifiedEvidence.either, 0);
  assert.match(metricsMarkdown(m), /Machine checks on verified runs/);
  assert.equal(evidenceSummary({ receipts: {} }).certificates, 'unknown');
  assert.equal(evidenceSummary({ attack: { certificates: [cert] }, receipts: { certificates: { sum: { status: 'pass' } } } }).certificates, 'incomplete');
});
