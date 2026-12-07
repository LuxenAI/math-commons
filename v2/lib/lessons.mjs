import { join } from 'node:path';
import { estimateTokens, readText, writeText } from './util.mjs';

// Lessons are short post-mortems kept in lessons/LESSONS.md. Each entry opens with
// a machine-readable comment and carries "- Lesson (role): ..." lines; only those
// lines reach later packets. An entry never reaches a packet for its own problem,
// because a post-mortem of a benchmark run may name the answer.
//
//   ## 2026-12-07 fc-erdos-473/20261207-050650-34eb: unverified
//   <!-- lesson {"problem":"fc-erdos-473","track":"benchmark","tags":["erdos-problems"],"label":"unverified","tokens":812345,"minutes":21} -->
//   - Worked: ...
//   - Failed: ...
//   - Lesson (attack): ...
//   - Lesson (review): ...

export const LESSONS_FILE = join('lessons', 'LESSONS.md');
const HEADER = /^<!-- lesson (\{.*\}) -->$/;
const LINE = /^- Lesson \(([a-z-]+(?:\s*,\s*[a-z-]+)*)\):\s*(.+)$/;

export function parseLessons(text) {
  const entries = [];
  let current = null;
  for (const raw of String(text || '').split('\n')) {
    const line = raw.trim();
    const head = HEADER.exec(line);
    if (head) {
      let meta;
      try { meta = JSON.parse(head[1]); } catch { meta = null; }
      current = meta && typeof meta.problem === 'string' ? { meta, lessons: [] } : null;
      if (current) entries.push(current);
      continue;
    }
    if (line.startsWith('## ')) { current = null; continue; }
    const lesson = current && LINE.exec(line);
    if (lesson) current.lessons.push({ roles: lesson[1].split(',').map(r => r.trim()), text: lesson[2].trim() });
  }
  return entries;
}

// The notes for one role on one problem: newest entries first, entries sharing a
// tag or the track ahead of the rest, the problem's own entries and any line that
// names the problem left out, capped at maxTokens.
export function selectLessons(entries, { role, problem, maxTokens = 600 }) {
  const tags = new Set(problem.tags || []);
  const relevance = e => ((e.meta.tags || []).some(t => tags.has(t)) ? 2 : 0) + (e.meta.track === problem.track ? 1 : 0);
  const ordered = entries
    .map((e, i) => ({ e, i }))
    .filter(({ e }) => e.meta.problem !== problem.id)
    .sort((a, b) => relevance(b.e) - relevance(a.e) || b.i - a.i);
  const names = new RegExp(`(^|[^a-z0-9-])${problem.id.replace(/[^a-z0-9-]/gi, '')}($|[^a-z0-9-])`, 'i');
  const out = [], seen = new Set();
  let tokens = 0;
  for (const { e } of ordered) {
    for (const l of e.lessons) {
      if (!l.roles.includes(role) && !l.roles.includes('all')) continue;
      if (names.test(l.text) || seen.has(l.text)) continue;
      const cost = estimateTokens(l.text) + 4;
      if (tokens + cost > maxTokens) continue;
      seen.add(l.text); out.push({ from: e.meta.problem, text: l.text }); tokens += cost;
    }
  }
  return out;
}

export function lessonsFor(root, { role, problem, config }) {
  const settings = config?.lessons || {};
  if (settings.enabled === false) return [];
  if (Array.isArray(settings.roles) && !settings.roles.includes(role)) return [];
  const text = readText(join(root, LESSONS_FILE), '');
  return selectLessons(parseLessons(text), { role, problem, maxTokens: settings.maxTokens ?? 600 });
}

// A post-mortem skeleton from the run record: the numbers come from the receipts,
// the judgement lines are the operator's.
export function postmortem(run, problem, { worked = '', failed = '', lessons = [] } = {}) {
  const tokens = (run.steps || []).reduce((s, x) => s + (x.usage?.totalTokens || 0), 0);
  const start = Date.parse(run.createdAt), end = Date.parse(run.finishedAt || run.createdAt);
  const minutes = Number.isFinite(end - start) ? Math.round((end - start) / 60000) : null;
  const manual = (run.steps || []).filter(s => s.manualAnswer).length;
  const meta = { problem: problem.id, run: run.runId, track: problem.track, tags: problem.tags || [], label: run.label, tokens, minutes, manualSteps: manual };
  const lines = [
    `## ${String(run.createdAt || '').slice(0, 10)} ${problem.id}/${run.runId}: ${run.label}`,
    `<!-- lesson ${JSON.stringify(meta)} -->`,
    `- Numbers: ${tokens.toLocaleString('en-US')} runtime-reported tokens${manual ? ` (${manual} manual step(s) not counted)` : ''}, ${minutes ?? 'n/a'} min wall clock; ${(run.steps || []).map(s => `${s.role} ${s.status}`).join(', ')}.`,
  ];
  if (run.reasons?.length) lines.push(`- Why not verified: ${run.reasons.join('; ')}`);
  if (worked) lines.push(`- Worked: ${worked}`);
  if (failed) lines.push(`- Failed: ${failed}`);
  for (const l of lessons) lines.push(`- Lesson (${l.roles.join(', ')}): ${l.text}`);
  return lines.join('\n') + '\n';
}

export function appendLesson(root, entryText) {
  const path = join(root, LESSONS_FILE);
  const existing = readText(path, null) ?? '# Lessons\n\nPost-mortems of v2 runs. Only `- Lesson (role): ...` lines reach later packets, never for the same problem. Keep them generic: no answers.\n';
  writeText(path, `${existing.replace(/\s*$/, '')}\n\n${entryText}`);
  return path;
}
