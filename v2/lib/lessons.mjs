import { join } from 'node:path';
import { listProblems } from './bank.mjs';
import { commitAnswer, scoreAnswer } from './score.mjs';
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

const idPattern = id => new RegExp(`(^|[^a-z0-9-])${id.replace(/[^a-z0-9-]/gi, '')}($|[^a-z0-9-])`, 'i');
// Title words too common to name a problem on their own.
const GENERIC = new Set(['problem', 'problems', 'number', 'numbers', 'integer', 'integers', 'smallest', 'largest', 'least', 'most', 'with', 'without', 'that', 'there', 'every', 'which', 'than', 'from', 'some', 'many', 'prime', 'primes', 'positive', 'natural', 'conjecture', 'theorem']);
const fold = text => String(text || '').normalize('NFKD').replace(/\p{M}/gu, '').toLowerCase();
const words = text => fold(text).match(/[\p{L}\p{N}]+/gu) || [];
const escape = text => text.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');

// The other ways a line can name a problem: the id's trailing number as a whole
// word (540 for fc-erdos-540), the Lean declaration and its identifier-like parts
// (Erdos540, erdos_540), and the title words that are not generic and that no
// other bank problem's title shares.
function otherNames(problem, bank = []) {
  const out = [];
  const number = /(\d+)$/.exec(problem.id)?.[1];
  if (number) out.push(number);
  const declaration = problem.formal?.declaration;
  if (typeof declaration === 'string' && declaration) out.push(declaration, ...declaration.split('.').filter(p => /[\d_]/.test(p)));
  const shared = new Set(bank.filter(p => p && p.id !== problem.id).flatMap(p => words(p.title)));
  out.push(...words(problem.title).filter(w => (w.length >= 4 || /^\d{2,}$/.test(w)) && !GENERIC.has(w) && !shared.has(w)));
  const names = [...new Set(out.map(fold))].filter(Boolean);
  return names.length ? new RegExp(`(^|[^\\p{L}\\p{N}_])(${names.map(escape).join('|')})($|[^\\p{L}\\p{N}_])`, 'u') : null;
}

// The notes for one role on one problem: newest entries first, entries sharing a
// tag or the track ahead of the rest, the problem's own entries and any line that
// names the problem (by id, number, Lean declaration or distinctive title word)
// left out, capped at maxTokens. `bank` lists the other problems, so title words
// they share do not count as names.
export function selectLessons(entries, { role, problem, maxTokens = 600, bank = [] }) {
  const tags = new Set(problem.tags || []);
  const relevance = e => ((e.meta.tags || []).some(t => tags.has(t)) ? 2 : 0) + (e.meta.track === problem.track ? 1 : 0);
  const ordered = entries
    .map((e, i) => ({ e, i }))
    .filter(({ e }) => e.meta.problem !== problem.id)
    .sort((a, b) => relevance(b.e) - relevance(a.e) || b.i - a.i);
  const names = idPattern(problem.id), others = otherNames(problem, bank);
  const out = [], seen = new Set();
  let tokens = 0;
  for (const { e } of ordered) {
    for (const l of e.lessons) {
      if (!l.roles.includes(role) && !l.roles.includes('all')) continue;
      if (names.test(l.text) || others?.test(fold(l.text)) || seen.has(l.text)) continue;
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
  let bank = [];
  try { bank = listProblems(root); } catch { /* without the bank every non-generic title word counts as a name */ }
  return selectLessons(parseLessons(text), { role, problem, bank, maxTokens: settings.maxTokens ?? 600 });
}

// Lesson text must stay generic. Why `text` may not go into LESSONS.md: it names a
// bank problem id, or, for a non-boolean benchmark, a number, fraction or set in it
// matches the post-mortem's own sealed answer. Only the run's own problem is
// tested, so a refusal tells the writer nothing they did not already know.
const NUMBER = /[+-]?\d+(?:\s*\/\s*[+-]?\d+|\.\d+)?/g;
const GROUPED = /\d{1,3}(?:,\d{3})+/g;
const LIST = /[{([]\s*[+-]?\d+(?:\s*,\s*[+-]?\d+)*\s*[})\]]/g;
function answerCandidates(kind, text) {
  const numbers = (text.match(NUMBER) || []).map(t => t.replace(/\s+/g, ''));
  const plain = [...numbers, ...numbers.map(t => t.replace(/^[+-]/, '')), ...(text.match(GROUPED) || []).map(t => t.replace(/,/g, ''))];
  const lists = (text.match(LIST) || []).map(t => t.replace(/\s+/g, '').slice(1, -1));
  if (kind === 'integer-set') return [...lists, ...plain].map(t => `{${t}}`);
  if (kind === 'integer-tuple') return [...lists, ...plain].map(t => `(${t})`);
  return plain;
}

// The answer test compares the text with the answers runs of the problem submitted
// (their score receipts' canonical form), never with the sealed commitment, so its
// outcome does not depend on the sealed answer and a worker learns nothing by calling
// it. A correct run's submitted answer is the sealed answer, so a post-mortem of a
// solved problem still cannot quote it.
export function lessonLeaks(text, problem, bankIds = [], submitted = []) {
  const out = [];
  const named = bankIds.filter(id => idPattern(id).test(text));
  if (named.length) out.push(`names bank problem ${named.join(', ')}`);
  const kind = problem.track === 'benchmark' ? problem.answer?.kind : null;
  if (kind && kind !== 'boolean') {
    const specs = [...new Set(submitted.filter(v => typeof v === 'string' && v))].flatMap(v => { try { return [commitAnswer(kind, v)]; } catch { return []; } });
    const tokens = [...new Set(answerCandidates(kind, String(text)))];
    if (specs.some(spec => tokens.some(t => scoreAnswer(spec, t).ok))) out.push(`contains an answer submitted for ${problem.id}`);
  }
  return out;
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
