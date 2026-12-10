import { test } from 'node:test';
import assert from 'node:assert/strict';
import { mkdtempSync, rmSync, readFileSync } from 'node:fs';
import { join } from 'node:path';
import { tmpdir } from 'node:os';
import { attackLead, atlas, view } from '../lib/atlas.mjs';
import { loadProblem, statementSha } from '../lib/bank.mjs';
import { enqueue, claim } from '../lib/queue.mjs';
import { REPO_ROOT, writeJson, writeText } from '../lib/util.mjs';

function fixture(t) {
  const root = mkdtempSync(join(tmpdir(), 'mc-atlas-'));
  t.after(() => rmSync(root, { recursive: true, force: true }));
  const p = { id: 'spin', title: 'Spin', statement: 'Test the first excited state of this model.', source: { url: 'https://example.org' }, track: 'open' };
  writeJson(join(root, 'bank/open/spin.json'), p);
  const card = { id: p.id, domain: 'physics', kind: 'local', title: p.title, source: p.source.url, impact: 'Model check', first: 'Count orbits', stop: 'Cut found', evidence: ['research/spin/a.md'], methods: ['cuts'], statementSha: statementSha(p) };
  writeText(join(root, card.evidence[0]), 'report');
  const save = rows => writeJson(join(root, 'research/atlas.json'), rows);
  save([card]);
  return { root, p, card, save };
}

test('the real atlas has valid, pinned targets and a method graph', () => {
  const targets = atlas(REPO_ROOT);
  assert.ok(targets.length >= 13);
  const map = readFileSync(join(REPO_ROOT, 'research/ATLAS.md'), 'utf8');
  assert.ok(map.includes(view(REPO_ROOT, 'graph')), 'Refresh the Mermaid block with mc atlas graph');
  const graph = view(REPO_ROOT, 'graph', null, { method: 'fourier' });
  assert.match(graph, /degree-sensitivity-c37/);
  assert.match(graph, /low-autocorrelation/);
  assert.doesNotMatch(graph, /yang-mills/);
  assert.equal(view(REPO_ROOT, 'next', null, { domain: 'field-theory' }).id, undefined);
  const p = loadProblem(REPO_ROOT, 'degree-sensitivity-c37');
  assert.ok(attackLead(REPO_ROOT, p).length);
});

test('operators can drill down to hashes, workers get bounded hints only for the exact open statement', t => {
  const { root, p, card, save } = fixture(t);
  assert.match(view(root, 'show', p.id).evidence[0].sha256, /^[a-f0-9]{64}$/);
  assert.equal(attackLead(root, p).length, 2);
  assert.ok(!attackLead(root, p).join(' ').includes('a.md'));
  assert.deepEqual(attackLead(root, { ...p, track: 'benchmark' }), []);
  assert.deepEqual(attackLead(root, { ...p, statement: 'Revised' }), []);
  save([{ ...card, kind: 'hold' }]);
  assert.deepEqual(attackLead(root, p), []);
  assert.ok(!view(root, 'next').id);
});

test('avoid duplicate work across queue claims, manual runs, and checked or contrary outcomes', t => {
  const { root, p, card } = fixture(t);
  const write = data => writeJson(join(root, 'runs/spin/x/state.json'), { problem: p.id, statementSha: card.statementSha, ...data });
  assert.equal(view(root, 'next').id, p.id);
  for (const data of [{ status: 'running' }, { status: 'done', label: 'verified' }, { status: 'done', receipts: { screen: { verdict: 'known' } } }]) {
    write(data);
    assert.ok(!view(root, 'next').id);
  }
  write({ status: 'done', label: 'unverified', parkedAt: 'attack' });
  assert.equal(view(root, 'next').activity.state, 'retry');
  const queue = join(root, 'queue');
  enqueue(queue, { problem: p.id });
  assert.ok(!view(root, 'next').id);
  claim(queue, { worker: 'worker-one' });
  assert.equal(view(root, 'show', p.id).activity.worker, 'worker-one');
  assert.ok(!view(root, 'next').id);
});

test('reject ambiguous identity, changed statements and escaping or dead evidence links', t => {
  const { root, card, save } = fixture(t);
  for (const rows of [[card, card], [{ ...card, statementSha: 'stale' }], [{ ...card, evidence: ['research/../config.json'] }], [{ ...card, evidence: ['research/spin/missing.md'] }]]) {
    save(rows);
    assert.throws(() => atlas(root), { code: 'BAD_ATLAS' });
  }
});

test('failed retries do not hide older closures and held records are never suggested', t => {
  const { root, p, card, save } = fixture(t);
  const base = { problem: p.id, statementSha: card.statementSha, status: 'done' };
  writeJson(join(root, 'runs/spin/2/state.json'), { ...base, label: 'unverified' });
  writeJson(join(root, 'runs/spin/1/state.json'), { ...base, label: 'verified' });
  assert.equal(view(root, 'show', p.id).activity.run, '1');
  assert.ok(!view(root, 'next').id);
  save([{ ...card, kind: 'watch' }]);
  assert.match(view(root, 'show', p.id).action, /Paused/);
});
