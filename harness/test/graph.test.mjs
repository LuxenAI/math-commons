import assert from 'node:assert/strict';
import { spawnSync } from 'node:child_process';
import { mkdirSync } from 'node:fs';
import { join } from 'node:path';
import { test } from 'node:test';
import { proofHash } from '../lib/campaign.mjs';
import { certificateStatus, hashTree } from '../lib/certificate.mjs';
import { campaignGraph, formatGraph } from '../lib/graph.mjs';
import { resolveLocator } from '../lib/sections.mjs';
import { appendJsonl, writeJson, writeText } from '../lib/util.mjs';
import { eulerCampaign, HERE, tempConfig } from './helpers.mjs';

const fixture = () => eulerCampaign(tempConfig(), { formal: false });
const focus = (c, node, page = 1) => campaignGraph(c, { node, page });
const ids = view => view.links.map(link => [link.relation, link.id]);

function proof(c, rows, sections = '') {
  writeText(c.paths.proof, `**Main claim:** C1\n\n## Claims\n\n| ID | Statement | Status | Depends on | Evidence |\n|---|---|---|---|---|\n${rows}\n\n${sections}`);
}

test('overview and stable pagination bound both graph formats for a large cyclic proof', () => {
  const c = fixture();
  const parents = Array.from({ length: 15 }, (_, i) => `L${i}`);
  const rows = parents.map(id => `| ${id} | ${'wide'.repeat(500)} | open | C1 | | `).join('\n');
  proof(c, `| C1 | Main | proved | ${parents.join(',')} | |\n${rows}`, '### C1. The target\nThe details stay here.\n');
  const overview = campaignGraph(c);
  assert.equal(overview.main.id, 'claim:C1');
  assert.deepEqual(overview.collections.find(item => item.id === 'claims'), { id: 'claims', count: 16 });
  assert.doesNotMatch(JSON.stringify(overview), /wide|details stay here/);
  const first = focus(c, 'claim:C1');
  assert.equal(first.links.length, 8);
  assert.equal(first.total, 31);
  assert.equal(first.pages, 4);
  assert.equal(first.node.status, 'declared proved');
  const all = Array.from({ length: first.pages }, (_, i) => ids(focus(c, 'claim:C1', i + 1))).flat();
  assert.equal(new Set(all.map(link => link.join('/'))).size, first.total);
  assert.ok(all.some(([rel, id]) => rel === 'needed by' && id === 'claim:L11'));
  assert.ok(all.some(([rel, id]) => rel === 'depends on' && id === 'claim:L11'));
  assert.match(resolveLocator(c.config.root, first.node.locator).text, /details stay here/);
  assert.match(formatGraph(first), /--page 2/);
  assert.deepEqual(focus(c, 'claims', 2), focus(c, 'claims', 2));
  assert.throws(() => focus(c, 'claims', 3), /has 2 page/);
  assert.throws(() => focus(c, 'claim:missing'), /Unknown graph node/);
});

test('missing artifacts, superseded entries and remapped directions retain their distinct origins', () => {
  const c = fixture();
  const map = (at, title, status) => ({ at, directions: [{ id: 'D1', title, status, milestone: title + ' milestone' }] });
  writeJson(join(c.dir, 'directions-1.json'), map('2020-01-01', 'old route', 'killed'));
  writeJson(c.paths.directions, map('2020-03-01', 'new route', 'open'));
  writeText(c.paths.ledger, '\n');
  const item = { id: 'D1-001', direction: 'D1', at: '2020-02-01', status: 'promising', file: 'attempts/D1/001.md' };
  appendJsonl(c.paths.ledger, item);
  appendJsonl(c.paths.ledger, { ...item, id: 'D1-001-x', supersedes: 'D1-001', at: '2020-04-02', status: 'killed' });
  appendJsonl(c.paths.ledger, { ...item, id: 'D1-003', at: '2020-04-02', file: 'attempts/D1/003.md' });
  appendJsonl(c.paths.ledger, { ...item, id: 'legacy', at: undefined, file: '.runs/run/answer.json' });
  writeText(join(c.dir, 'attempts/D1/003.md'), 'Full retained report');
  assert.deepEqual(ids(focus(c, 'attempt:D1-001')), [['attempted', 'direction:D1'], ['superseded by', 'attempt:D1-001-x']]);
  assert.match(focus(c, 'direction:D1').node.status, /archived/);
  assert.match(focus(c, 'attempt:D1-001').node.locator, /ledger.jsonl:L2$/);
  assert.match(focus(c, 'attempt:D1-001').node.status, /report unavailable/);
  assert.deepEqual(ids(focus(c, 'attempt:D1-003')), [['attempted', 'direction:D1@2']]);
  assert.equal(resolveLocator(c.config.root, focus(c, 'attempt:D1-003').node.locator).text, 'Full retained report');
  assert.deepEqual(ids(focus(c, 'direction:D1@2')), [['attempt', 'attempt:D1-003']]);
  assert.equal(focus(c, 'direction:D1@2').detail.milestone, 'new route milestone');
  assert.equal(focus(c, 'attempt:legacy').links.length, 0);
  assert.match(focus(c, 'attempt:legacy').node.status, /ambiguous/);
  assert.doesNotMatch(JSON.stringify(focus(c, 'attempt:legacy')), /\.runs/);
});

test('certificate focus checks one receipt on disk and exposes navigable missing evidence', () => {
  const c = fixture();
  proof(c, '| C1 | Exact value | computed | C404 | certificates/check |');
  const dir = join(c.paths.certificates, 'check');
  writeJson(join(dir, 'manifest.json'), { claim: 'exact value', notClaimed: 'universal identity' });
  writeJson(join(dir, 'provenance.json'), { generator: { attempt: 'D1-001' } });
  writeJson(join(dir, 'receipt.json'), { status: 'pass', files: hashTree(dir) });
  // A different malformed receipt is never parsed or hashed for this query.
  writeText(join(c.paths.certificates, 'other', 'receipt.json'), 'unreadable JSON');
  assert.equal(focus(c, 'certificate:check').node.status, 'pass');
  assert.deepEqual(ids(focus(c, 'certificate:check')), [['cited by', 'claim:C1'], ['generated by', 'attempt:D1-001']]);
  writeText(join(dir, 'new.txt'), 'changed since certification');
  assert.match(focus(c, 'certificate:check').node.status, /stale/);
  assert.match(focus(c, 'certificate:check').artifacts.manifest, /manifest.json$/);
  assert.equal(focus(c, 'claim:C404').node.status, 'missing');
  assert.deepEqual(ids(focus(c, 'claim:C404')), [['needed by', 'claim:C1']]);
  assert.equal(focus(c, 'attempt:D1-001').node.locator, null);
  writeJson(join(dir, 'receipt.json'), { status: 'pass' });
  assert.equal(certificateStatus(c, 'check').check.ok, false);
  assert.match(focus(c, 'certificate:check').node.status, /unbound/);
});

test('review receipts distinguish the reviewed proof from stale and legacy evidence', () => {
  const c = fixture();
  const rows = '| C1 | exact statement | proved | — |  |';
  proof(c, rows);
  const review = { proofSha256: proofHash(c), certificatesKey: '{}', checkedClaims: ['C1'], verdict: 'pass' };
  writeJson(join(c.paths.reviews, 'review-001.json'), review);
  writeText(join(c.paths.reviews, 'review-001.md'), 'Full review report retained');
  assert.match(focus(c, 'evidence:review-001').node.status, /current proof and receipt set/);
  assert.equal(resolveLocator(c.config.root, focus(c, 'evidence:review-001').artifacts.report).text, 'Full review report retained');
  assert.deepEqual(ids(focus(c, 'evidence:review-001')), [['lists claim', 'claim:C1'], ['reviews same proof hash', 'evidence:proof']]);
  const { certificatesKey: ignored, ...legacy } = review;
  writeJson(join(c.paths.reviews, 'review-002.json'), legacy);
  assert.match(focus(c, 'evidence:review-002').node.status, /legacy certificate binding absent/);
  proof(c, rows, '### C1\nA revised proof.');
  assert.match(focus(c, 'evidence:review-001').node.status, /stale or unbound/);
  assert.deepEqual(ids(focus(c, 'evidence:review-001')), []);
});

test('CLI starts on a fresh campaign and supports focused JSON, text and invalid queries', () => {
  const c = fixture();
  // A directory at runs.jsonl catches accidental attempts to load runtime history.
  mkdirSync(c.paths.runs);
  const run = (...args) => spawnSync(process.execPath, [join(HERE, '../bin/discover.mjs'), 'graph', c.slug, ...args], {
    encoding: 'utf8', env: { ...process.env, DISCOVER_ROOT: c.config.root }
  });
  assert.match(run().stdout, /Expand: discover graph/);
  const view = JSON.parse(run('--node', 'claims', '--json').stdout);
  assert.equal(view.total, 0);
  assert.equal(view.pages, 1);
  assert.match(run('--node', 'evidence:statement').stdout, /STATEMENT.md/);
  for (const args of [['--node'], ['--node', 'no-such-node'], ['--page'], ['--page', '1.2'], ['--page', '2']]) {
    assert.notEqual(run(...args).status, 0);
  }
});

test('a proof-only CLI review binds each page to its manuscript and never opens operator evidence', () => {
  const c = fixture();
  const rows = Array.from({ length: 9 }, (_, index) => `| L${index} | Lemma | open | C1 | | `);
  proof(c, ['| C1 | Target | computed | L0 | certificates/private-check |', ...rows].join('\n'), '### C1\nThe argument\n');
  const hash = proofHash(c);
  for (const file of [c.paths.state, c.paths.screenJson, c.paths.ledger, c.paths.directions,
    join(c.paths.certificates, 'private-check/manifest.json'), join(c.paths.reviews, 'review-001.json')]) {
    writeText(file, 'invalid private operator data');
  }
  const run = (...args) => spawnSync(process.execPath, [join(HERE, '../bin/discover.mjs'), 'graph', c.slug, '--proof-only', ...args], {
    encoding: 'utf8', env: { ...process.env, DISCOVER_ROOT: c.config.root }
  });
  const json = (...args) => {
    const result = run('--proof-sha', hash, ...args, '--json');
    assert.equal(result.status, 0, result.stderr);
    return JSON.parse(result.stdout);
  };
  assert.deepEqual(json().collections, [{ id: 'claims', count: 10 }]);
  const view = json('--node', 'claim:C1');
  assert.equal(view.proofSha256, hash);
  assert.equal(view.detail.evidence, 'certificates/private-check');
  assert.ok(ids(view).some(([rel, id]) => rel === 'depends on' && id === 'claim:L0'));
  assert.ok(ids(view).some(([rel, id]) => rel === 'needed by' && id === 'claim:L0'));
  assert.doesNotMatch(JSON.stringify(view.links), /certificate:|review-|private operator/);
  assert.equal(json('--node', 'claims', '--page', '2').links.length, 2);
  assert.match(run('--node', 'claims').stdout, new RegExp(`--proof-only --proof-sha ${hash} --node claims --page 2`));
  assert.equal(json('--node', 'evidence:proof').node.locator, 'campaigns/euler-poly/PROOF.md');
  for (const node of ['directions', 'evidence', 'evidence:review-001', 'certificate:private-check', 'claim:unknown']) {
    assert.notEqual(run('--node', node).status, 0);
  }
  proof(c, '| C1 | Revised | open | — | |');
  const stale = run('--node', 'claims', '--proof-sha', hash);
  assert.notEqual(stale.status, 0);
  assert.match(stale.stderr, /STALE_PROOF/);
  assert.equal(stale.stdout, '');
  assert.notEqual(run('--proof-sha', 'short').status, 0);
});
