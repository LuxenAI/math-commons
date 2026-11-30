// File-per-task queue: root/{open,claimed,done,failed}/<id>.json.
// Claiming is an atomic rename of open/<id>.json to a hidden lock file; only one process can win.
import { execFileSync } from 'node:child_process';
import { existsSync, readdirSync, renameSync, statSync, unlinkSync } from 'node:fs';
import { join } from 'node:path';
import { McError, ensureDir, now, randomHex, readJson, writeJson } from './util.mjs';

const STATES = ['open', 'claimed', 'done', 'failed'];
const STALE_LOCK_MS = 10 * 60 * 1000;
const dir = (root, state) => join(root, state);
const file = (root, state, id) => join(root, state, `${id}.json`);

function init(root) { for (const s of STATES) ensureDir(dir(root, s)); }

const isTaskFile = name => name.endsWith('.json') && !name.startsWith('.');

export function listTasks(root, state = null) {
  const out = [];
  for (const s of state ? [state] : STATES) {
    if (!existsSync(dir(root, s))) continue;
    for (const name of readdirSync(dir(root, s)).filter(isTaskFile)) {
      const task = readJson(join(dir(root, s), name), null);
      if (task) out.push({ ...task, state: s });
    }
  }
  const order = Object.fromEntries(STATES.map((s, i) => [s, i]));
  return out.sort((a, b) => order[a.state] - order[b.state] || b.priority - a.priority
    || String(a.createdAt).localeCompare(String(b.createdAt)) || a.id.localeCompare(b.id));
}

export function enqueue(root, { problem, priority = 0, budget = null, createdBy = 'unknown', note = null } = {}, { allowDuplicate = false } = {}) {
  if (!problem) throw new McError('BAD_TASK', 'problem is required');
  init(root);
  if (!allowDuplicate) {
    const dup = listTasks(root).find(t => t.problem === problem && (t.state === 'open' || t.state === 'claimed'));
    if (dup) throw new McError('DUPLICATE', `Problem "${problem}" already has ${dup.state} task ${dup.id}`);
  }
  const id = `${problem}-${randomHex(3)}`;
  const task = { id, problem, priority, budget, createdBy, createdAt: now(), note, history: [] };
  writeJson(file(root, 'open', id), task);
  return { ...task, state: 'open' };
}

export function claim(root, { worker, ttlMinutes = 180, problem = null, nowIso = new Date().toISOString() } = {}) {
  if (!worker) throw new McError('BAD_WORKER', 'worker is required');
  init(root);
  const candidates = listTasks(root, 'open').filter(t => !problem || t.problem === problem);
  for (const cand of candidates) {
    const lock = join(dir(root, 'claimed'), `.${cand.id}.${worker}.lock`);
    try { renameSync(file(root, 'open', cand.id), lock); } catch (error) {
      if (error.code === 'ENOENT') continue; // someone else won
      throw error;
    }
    const task = readJson(lock);
    const expiresAt = new Date(Date.parse(nowIso) + ttlMinutes * 60000).toISOString();
    Object.assign(task, { claimedBy: worker, claimedAt: nowIso, expiresAt });
    task.history = [...(task.history || []), { at: nowIso, event: 'claim', worker, expiresAt }];
    writeJson(lock, task);
    renameSync(lock, file(root, 'claimed', task.id));
    return { ...task, state: 'claimed' };
  }
  return null;
}

// Take exclusive ownership of a claimed task by renaming it to a hidden lock.
function lockClaimed(root, taskId, worker) {
  const path = file(root, 'claimed', taskId);
  const lock = join(dir(root, 'claimed'), `.${taskId}.fin.lock`);
  try { renameSync(path, lock); } catch (error) {
    if (error.code === 'ENOENT') throw new McError('NOT_CLAIMED', `Task ${taskId} is not claimed`);
    throw error;
  }
  const task = readJson(lock);
  if (task.claimedBy !== worker) {
    renameSync(lock, path);
    throw new McError('NOT_OWNER', `Task ${taskId} is claimed by ${task.claimedBy}, not ${worker}`);
  }
  return { task, lock };
}

export function complete(root, taskId, { worker, outcome = 'done', result = null } = {}) {
  if (!['done', 'failed'].includes(outcome)) throw new McError('BAD_OUTCOME', `outcome must be done or failed, got "${outcome}"`);
  const { task, lock } = lockClaimed(root, taskId, worker);
  const finishedAt = now();
  Object.assign(task, { finishedAt, result });
  task.history = [...(task.history || []), { at: finishedAt, event: outcome, worker }];
  writeJson(lock, task);
  renameSync(lock, file(root, outcome, taskId));
  return { ...task, state: outcome };
}

function reopen(task) {
  delete task.claimedBy; delete task.claimedAt; delete task.expiresAt;
  return task;
}

export function release(root, taskId, { worker, reason = null } = {}) {
  const { task, lock } = lockClaimed(root, taskId, worker);
  task.history = [...(task.history || []), { at: now(), event: 'release', worker, reason }];
  writeJson(lock, reopen(task));
  renameSync(lock, file(root, 'open', taskId));
  return { ...task, state: 'open' };
}

export function reclaimExpired(root, { nowIso = new Date().toISOString() } = {}) {
  init(root);
  const ids = [];
  for (const task of listTasks(root, 'claimed')) {
    if (!(Date.parse(task.expiresAt) <= Date.parse(nowIso))) continue;
    const path = file(root, 'claimed', task.id);
    const lock = join(dir(root, 'claimed'), `.${task.id}.reclaim.lock`);
    try { renameSync(path, lock); } catch (error) { if (error.code === 'ENOENT') continue; throw error; }
    const t = readJson(lock);
    t.history = [...(t.history || []), { at: nowIso, event: 'reclaim', worker: t.claimedBy }];
    writeJson(lock, reopen(t));
    renameSync(lock, file(root, 'open', t.id));
    ids.push(t.id);
  }
  // A claimer that crashed mid-claim leaves its full task in a hidden lock file; restore old ones.
  const cdir = dir(root, 'claimed');
  for (const name of readdirSync(cdir)) {
    if (!name.startsWith('.') || !name.endsWith('.lock')) continue;
    if (Date.now() - statSync(join(cdir, name)).mtimeMs < STALE_LOCK_MS) continue;
    try {
      const t = readJson(join(cdir, name));
      renameSync(join(cdir, name), file(root, 'open', t.id));
      const back = readJson(file(root, 'open', t.id));
      writeJson(file(root, 'open', t.id), reopen(back));
      ids.push(t.id);
    } catch { /* another process handled it */ }
  }
  return ids;
}

const isConflict = text => /conflict|could not apply|unmerged/i.test(text);
const gitTry = (cwd, args) => {
  try { return { ok: true, out: execFileSync('git', args, { cwd, encoding: 'utf8', stdio: ['ignore', 'pipe', 'pipe'] }) }; } catch (e) {
    return { ok: false, out: `${e.stdout || ''}${e.stderr || ''}` };
  }
};

export async function gitSync({ cwd, message, remote = 'origin', branch = null, queueDir = 'queue' } = {}) {
  const git = (...args) => gitTry(cwd, args);
  const br = branch || git('rev-parse', '--abbrev-ref', 'HEAD').out.trim();
  const abort = detail => { git('rebase', '--abort'); return { pushed: false, conflict: true, detail }; };
  const pull = () => {
    const r = git('pull', '--rebase', '--autostash', remote, br);
    if (r.ok) return null;
    if (/couldn't find remote ref/i.test(r.out)) return null; // brand-new remote branch
    if (isConflict(r.out)) return abort(r.out.trim());
    return { pushed: false, conflict: false, detail: r.out.trim() };
  };
  // Commit local queue changes first so untracked task files cannot block the pull.
  const add = git('add', '-A', '--', queueDir);
  if (!add.ok) return { pushed: false, conflict: false, detail: add.out.trim() };
  const changed = !git('diff', '--cached', '--quiet', '--', queueDir).ok;
  if (changed) {
    const c = git('commit', '-m', message || 'queue update', '--', queueDir);
    if (!c.ok) return { pushed: false, conflict: false, detail: c.out.trim() };
  }
  let bad = pull();
  if (bad) return bad;
  let push = git('push', remote, `HEAD:${br}`);
  if (!push.ok) {
    bad = pull();
    if (bad) return bad;
    push = git('push', remote, `HEAD:${br}`);
    if (!push.ok) return { pushed: false, conflict: false, detail: push.out.trim() };
  }
  return { pushed: changed, conflict: false, detail: changed ? push.out.trim() : 'nothing to push' };
}
