import test from 'node:test';
import assert from 'node:assert/strict';
import { execFileSync, spawn } from 'node:child_process';
import { existsSync, mkdirSync, mkdtempSync, readdirSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';
import { claim, complete, enqueue, gitSync, listTasks, reclaimExpired, release } from '../lib/queue.mjs';

const tmp = () => mkdtempSync(join(tmpdir(), 'mcq-'));
const here = dirname(fileURLToPath(import.meta.url));
const git = (cwd, ...a) => execFileSync('git', a, { cwd, encoding: 'utf8', stdio: ['ignore', 'pipe', 'pipe'] });

test('enqueue, list, claim, complete', () => {
  const root = tmp();
  const t = enqueue(root, { problem: 'p1', createdBy: 'ish' });
  assert.match(t.id, /^p1-[0-9a-f]{6}$/);
  assert.equal(listTasks(root, 'open').length, 1);
  const c = claim(root, { worker: 'w1' });
  assert.equal(c.id, t.id);
  assert.equal(c.claimedBy, 'w1');
  assert.equal(listTasks(root, 'open').length, 0);
  assert.equal(listTasks(root)[0].state, 'claimed');
  assert.throws(() => complete(root, t.id, { worker: 'w2' }), /claimed by w1/);
  assert.equal(listTasks(root, 'claimed').length, 1);
  const d = complete(root, t.id, { worker: 'w1', result: { label: 'ok' } });
  assert.equal(d.state, 'done');
  assert.ok(d.finishedAt);
  assert.equal(listTasks(root, 'done')[0].result.label, 'ok');
  assert.equal(claim(root, { worker: 'w1' }), null);
  const f = enqueue(root, { problem: 'p2' });
  claim(root, { worker: 'w1' });
  assert.equal(complete(root, f.id, { worker: 'w1', outcome: 'failed' }).state, 'failed');
  assert.equal(listTasks(root, 'failed').length, 1);
});

test('release returns task to open', () => {
  const root = tmp();
  const t = enqueue(root, { problem: 'p' });
  claim(root, { worker: 'w1' });
  assert.throws(() => release(root, t.id, { worker: 'w2', reason: 'x' }));
  release(root, t.id, { worker: 'w1', reason: 'nope' });
  const o = listTasks(root, 'open');
  assert.equal(o.length, 1);
  assert.equal(o[0].claimedBy, undefined);
  assert.deepEqual(o[0].history.map(h => h.event), ['claim', 'release']);
});

test('priority then createdAt order, and problem filter', () => {
  const root = tmp();
  const a = enqueue(root, { problem: 'a', priority: 1 });
  const b = enqueue(root, { problem: 'b', priority: 5 });
  const c = enqueue(root, { problem: 'c', priority: 5 });
  assert.equal(claim(root, { worker: 'w' }).id, b.id);
  assert.equal(claim(root, { worker: 'w' }).id, c.id);
  assert.equal(claim(root, { worker: 'w', problem: 'zzz' }), null);
  assert.equal(claim(root, { worker: 'w', problem: 'a' }).id, a.id);
});

test('duplicate refusal', () => {
  const root = tmp();
  enqueue(root, { problem: 'p' });
  assert.throws(() => enqueue(root, { problem: 'p' }), /already has open/);
  claim(root, { worker: 'w' });
  assert.throws(() => enqueue(root, { problem: 'p' }), /already has claimed/);
  assert.ok(enqueue(root, { problem: 'p' }, { allowDuplicate: true }));
});

test('expiry and reclaim', () => {
  const root = tmp();
  const t = enqueue(root, { problem: 'p' });
  const t0 = '2026-01-01T00:00:00.000Z';
  const c = claim(root, { worker: 'w', ttlMinutes: 10, nowIso: t0 });
  assert.equal(c.expiresAt, '2026-01-01T00:10:00.000Z');
  assert.deepEqual(reclaimExpired(root, { nowIso: '2026-01-01T00:09:00.000Z' }), []);
  assert.deepEqual(reclaimExpired(root, { nowIso: '2026-01-01T00:10:00.000Z' }), [t.id]);
  assert.equal(listTasks(root, 'open').length, 1);
  assert.equal(claim(root, { worker: 'w2' }).claimedBy, 'w2');
});

test('8 concurrent processes claim each of 3 tasks exactly once', async () => {
  const root = tmp();
  const ids = ['a', 'b', 'c'].map(p => enqueue(root, { problem: p }).id);
  const startAt = Date.now() + 1500;
  const runs = Array.from({ length: 8 }, (_, i) => new Promise((resolve, reject) => {
    const p = spawn(process.execPath, [join(here, 'fixtures/queue-claimer.mjs'), root, `w${i}`, String(startAt)]);
    let out = '', err = '';
    p.stdout.on('data', d => { out += d; }); p.stderr.on('data', d => { err += d; });
    p.on('close', code => code === 0 ? resolve(JSON.parse(out)) : reject(new Error(err)));
  }));
  const all = (await Promise.all(runs)).flat();
  assert.deepEqual(all.sort(), [...ids].sort());
  assert.equal(listTasks(root, 'claimed').length, 3);
  assert.equal(listTasks(root, 'open').length, 0);
  assert.deepEqual(readdirSync(join(root, 'claimed')).filter(n => n.startsWith('.')), []);
});

test('gitSync: second clone detects the competing claim', async () => {
  const base = tmp();
  const bare = join(base, 'remote.git');
  git(base, 'init', '--bare', '-b', 'main', bare);
  const clone = name => {
    const d = join(base, name);
    git(base, 'clone', bare, d);
    git(d, 'config', 'user.email', `${name}@example.com`);
    git(d, 'config', 'user.name', name);
    return d;
  };
  const A = clone('A'), B = clone('B');
  git(A, 'checkout', '-B', 'main');
  writeFileSync(join(A, 'README'), 'x');
  git(A, 'add', '-A'); git(A, 'commit', '-m', 'init');
  const qa = join(A, 'queue');
  const t = enqueue(qa, { problem: 'p' });
  let r = await gitSync({ cwd: A, message: 'enqueue' });
  assert.equal(r.pushed, true, r.detail);
  git(B, 'pull', 'origin', 'main');
  git(B, 'checkout', '-B', 'main', 'origin/main');
  const qb = join(B, 'queue');
  assert.equal(listTasks(qb, 'open').length, 1);
  // both claim the same task offline
  claim(qa, { worker: 'wA' });
  claim(qb, { worker: 'wB' });
  r = await gitSync({ cwd: A, message: 'claim A' });
  assert.equal(r.pushed, true, r.detail);
  r = await gitSync({ cwd: B, message: 'claim B' });
  assert.equal(r.conflict, true, r.detail);
  assert.equal(r.pushed, false);
  // rebase was aborted: B's tree is clean and its claim is its own local commit
  assert.equal(git(B, 'status', '--porcelain').trim(), '');
  assert.ok(!existsSync(join(B, '.git', 'rebase-merge')));
  // after dropping B's local claim and pulling, the task is visibly claimed by A
  git(B, 'reset', '--hard', 'origin/main');
  const seen = listTasks(qb, 'claimed');
  assert.equal(seen.length, 1);
  assert.equal(seen[0].claimedBy, 'wA');
  assert.equal(claim(qb, { worker: 'wB' }), null);
});
