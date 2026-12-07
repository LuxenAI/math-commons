import { cpSync, existsSync, lstatSync, mkdtempSync, readdirSync, realpathSync, rmSync, statSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { dirname, join, resolve } from 'node:path';
import { TRACKS } from './bank.mjs';
import { LESSONS_FILE } from './lessons.mjs';
import { ensureDir, fileSha256 } from './util.mjs';

// The attack can write anywhere in the checkout, so the files the harness reads after
// it returns are hashed before it starts and compared after it ends. A change is
// recorded, never silently restored.

function entries(root, dir) {
  try { return readdirSync(join(root, dir), { withFileTypes: true }); } catch { return []; }
}

// Root-relative paths of the files the harness reads once the attack has finished.
// LESSONS.md is watched only when a role after the attack reads it (watch.lessons):
// otherwise every lesson an operator adds during a parallel attack would flag an
// honest run.
export function watchedFiles(root, problem, { lessons = true } = {}) {
  const files = ['config.json', 'config.local.json', ...(lessons ? [LESSONS_FILE] : []), ...TRACKS.map(track => `bank/${track}/${problem.id}.json`)];
  for (const [dir, ext] of [['prompts', '.md'], ['schemas', '.json']]) {
    files.push(...entries(root, dir).filter(e => !e.isDirectory() && e.name.endsWith(ext)).map(e => `${dir}/${e.name}`));
  }
  // The Lean gate copies the top-level files of a template directory.
  for (const t of entries(root, 'templates').filter(e => e.isDirectory())) {
    files.push(...entries(root, `templates/${t.name}`).filter(e => !e.isDirectory()).map(e => `templates/${t.name}/${e.name}`));
  }
  if (problem.lean?.statement) {
    const dir = dirname(problem.lean.statement);
    files.push(problem.lean.statement, `${dir}/pin.json`, `${dir}/audit.json`);
  }
  return [...new Set(files)].sort();
}

// sha256 of a regular file; a missing file is null, anything else (a directory, a
// FIFO) gets a marker so it is never read.
function digest(path) {
  let stat;
  try { stat = statSync(path); } catch { return null; }
  return stat.isFile() ? fileSha256(path) : 'not-a-regular-file';
}

export function digestFiles(root, problem, watch = {}) {
  const out = {};
  for (const file of watchedFiles(root, problem, watch)) {
    const hash = digest(join(root, file));
    if (hash !== null) out[file] = hash;
  }
  return out;
}

export function changedFiles(root, problem, before = {}, watch = {}) {
  const after = digestFiles(root, problem, watch);
  return [...new Set([...Object.keys(before), ...Object.keys(after)])].filter(file => (before[file] ?? null) !== (after[file] ?? null)).sort();
}

// Review and cert-check run in a fresh directory outside the repository that holds only
// their copied inputs. Its real path is recorded, which is what the worker sees as its
// working directory when the temporary directory sits behind a symbolic link.
export const isolatedDir = role => realpathSync(mkdtempSync(join(tmpdir(), `mc-${role}-`)));

// Replace keep with what the step left in its directory (symbolic links are skipped, so
// nothing in the copy points elsewhere), then remove the temporary directory. A step
// that ran inside keep itself (a run paused before isolation existed) is left alone.
export function keepOutputs(from, keep) {
  if (!existsSync(from) || resolve(from) === resolve(keep)) return;
  rmSync(keep, { recursive: true, force: true });
  ensureDir(keep);
  cpSync(from, keep, { recursive: true, filter: src => !lstatSync(src).isSymbolicLink() });
  rmSync(from, { recursive: true, force: true });
}
