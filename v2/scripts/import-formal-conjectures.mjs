#!/usr/bin/env node
// Seed the problem bank from a local clone of google-deepmind/formal-conjectures (Apache-2.0).
// Usage: node scripts/import-formal-conjectures.mjs <fc-clone> [--benchmark N] [--open N]
// Deterministic: sorted paths, first N clean candidates. Anything it cannot parse cleanly is skipped.
import { execFileSync } from 'node:child_process';
import { existsSync, readFileSync, readdirSync, statSync } from 'node:fs';
import { join, relative, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { commitAnswer } from '../lib/score.mjs';
import { validateProblem } from '../lib/bank.mjs';
import { writeJson } from '../lib/util.mjs';

const ROOT = resolve(fileURLToPath(new URL('..', import.meta.url)));
const REPO = 'google-deepmind/formal-conjectures';
const LICENSE = 'Apache-2.0 (formal-conjectures)';

function walk(dir) {
  const out = [];
  for (const name of readdirSync(dir).sort()) {
    const p = join(dir, name);
    if (statSync(p).isDirectory()) out.push(...walk(p)); else if (name.endsWith('.lean')) out.push(p);
  }
  return out;
}

// Every `/-- doc -/ @[attrs] theorem name` triple in a Lean file.
export function parseDecls(text) {
  const out = [];
  let i = 0;
  while ((i = text.indexOf('/--', i)) !== -1) {
    const end = text.indexOf('-/', i + 3);
    if (end === -1) break;
    const doc = text.slice(i + 3, end).trim();
    const m = /^\s*@\[([\s\S]*?)\]\s*(theorem|lemma)\s+([^\s:(]+)/.exec(text.slice(end + 2, end + 1500));
    i = end + 2;
    if (!m) continue;
    const attrs = m[1].replace(/\s+/g, ' ');
    const after = text.slice(end + 2 + m[0].length, end + 2 + 2500);
    out.push({ doc, attrs, name: m[3], body: after.split(':= by')[0].replace(/^[^:]*?:/, '').trim() });
  }
  return out;
}

const norm = s => s.replace(/\r/g, '').replace(/^\s*\*\*Erd[őo]s Problem \d+\*\*\s*(\[[^\]]*\])?\s*:?[ \t]*/, '').replace(/[ \t]+\n/g, '\n').trim();
// Drop a leading bold heading such as "**Erdős Problem 599** (...)".
const paragraphs = doc => norm(doc).split(/\n\s*\n/).map(p => p.trim()).filter(Boolean).filter((p, k) => !(k === 0 && /^\*\*[^\n]*$/.test(p)));
const slug = s => s.toLowerCase().replace(/[^a-z0-9]+/g, '-').replace(/^-+|-+$/g, '');
const QUESTION = /^(Is|Are|Does|Do|Must|Can|Could|Should|Will|Would|Has|Have|Was|Were|Did)\b|\b(must there|does there|do there|is there|are there|can we|is it true)\b/i;
const ANSWER = /\b[Tt]he answer is\s+(?:\*\*)?(yes|no)\b/;

// Benchmark candidate: solved yes/no question; the answer is read from the docstring and must agree
// with the shape of the Lean theorem (a leading negation means "no" for the positively stated question).
function benchmarkCandidate(d) {
  if (!/category research solved/.test(d.attrs) || !/\bquestion\b/.test(d.attrs)) return null;
  if (/\bvariants?\b/.test(d.name)) return null;
  if (/(\.variants|\.parts)/.test(d.name)) return null;
  const paras = paragraphs(d.doc);
  const ai = paras.findIndex(p => ANSWER.test(p));
  if (ai < 1) return null;
  const answer = ANSWER.exec(paras[ai])[1] === 'yes';
  const qi = paras.findIndex((p, k) => k < ai && /\?\s*$/.test(p) && QUESTION.test(p.split('\n').slice(-3).join(' ')));
  if (qi === -1 || qi !== ai - 1) return null;
  const neg = /^¬/.test(d.body.trim());
  if (neg === answer) return null; // theorem shape disagrees with the docstring
  const stmt = paras.slice(0, qi + 1).join('\n\n');
  if (/\banswer\b/i.test(stmt) || /\bHow (many|much)\b/.test(stmt)) return null; // would leak the answer, or is multi-part
  if (/\b(assum|conditional|under the|GRH|Riemann hypothesis)/i.test(paras[ai])) return null; // answer is not unconditional
  if (stmt.length < 60 || stmt.length > 1400) return null;
  if (/\b(proved|disproved|proof|counterexample|Alon|Prikry)\b/.test(stmt)) return null;
  return { stmt, answer };
}

function openCandidate(d) {
  if (!/category research open/.test(d.attrs)) return null;
  if (/\.variants|\.parts/.test(d.name)) return null;
  const paras = paragraphs(d.doc);
  const stmt = paras.join('\n\n');
  if (stmt.length < 60 || stmt.length > 1600) return null;
  if (/\banswer\b|\bEstimate\b|\bFor which\b|\bWhat (are|is)\b/.test(stmt) || !/\?/.test(stmt)) return null; // open-ended or fill-in-the-answer
  return { stmt };
}

function main() {
  const args = process.argv.slice(2);
  const clone = args.find(a => !a.startsWith('--') && !/^\d+$/.test(a));
  const num = (flag, def) => { const k = args.indexOf(flag); return k === -1 ? def : Number(args[k + 1]); };
  const nBench = num('--benchmark', 10), nOpen = num('--open', 10);
  if (!clone || !existsSync(join(clone, 'FormalConjectures'))) {
    console.error('usage: import-formal-conjectures.mjs <fc-clone> [--benchmark N] [--open N]');
    process.exit(2);
  }
  const commit = execFileSync('git', ['-C', clone, 'rev-parse', 'HEAD'], { encoding: 'utf8' }).trim();
  const files = ['ErdosProblems', 'Wikipedia'].flatMap(d => existsSync(join(clone, 'FormalConjectures', d)) ? walk(join(clone, 'FormalConjectures', d)) : []);
  // Erdős files sort numerically by problem number, Wikipedia after; spread Erdős picks over the range.
  const erdosNum = f => Number((/ErdosProblems\/(\d+)\.lean$/.exec(f) || [])[1]);
  files.sort((a, b) => (isNaN(erdosNum(a)) - isNaN(erdosNum(b))) || (erdosNum(a) - erdosNum(b)) || (a < b ? -1 : 1));
    const benchAll = [], openAll = [];
  for (const file of files) {
    const rel = relative(clone, file).split('\\').join('/');
    let text; try { text = readFileSync(file, 'utf8'); } catch { continue; }
    const isErdos = rel.includes('ErdosProblems/');
    const n = isErdos ? erdosNum(file) : null;
    const used = new Set();
    for (const d of parseDecls(text)) {
      const ns = /^namespace\s+(\S+)/m.exec(text)?.[1];
      const decl = ns ? `${ns}.${d.name}` : d.name;
      const base = { rel, decl, isErdos, n, name: d.name };
      if (benchAll.length < 400) { const c = benchmarkCandidate(d); if (c && !used.has(file)) { benchAll.push({ ...base, ...c }); used.add(file); } }
      if (isErdos && openAll.length < 400) { const c = openCandidate(d); if (c && !used.has(file + 'o')) { openAll.push({ ...base, ...c }); used.add(file + 'o'); } }
    }
  }
  const sel = (list, n) => {
    if (list.length <= n) return list;
    const stride = Math.floor(list.length / n);
    return Array.from({ length: n }, (_, k) => list[k * stride]);
  };
  const mk = (c, track) => {
    const title = c.isErdos ? `Erdős Problem ${c.n}` : `${c.rel.split('/').pop().replace('.lean', '')} (formal-conjectures)`;
    const id = c.isErdos ? `fc-erdos-${c.n}` : `fc-${slug(c.rel.replace(/^FormalConjectures\//, '').replace('.lean', ''))}`.slice(0, 80);
    const citation = (c.isErdos ? `Erdős Problem #${c.n}, erdosproblems.com/${c.n}; ` : '') + `google-deepmind/formal-conjectures, ${c.rel}`;
    const statement = c.stmt;
    const rec = {
      id, track, title, statement,
      source: { url: `https://github.com/${REPO}/blob/${commit}/${c.rel}`, citation, license: LICENSE },
      tags: [c.isErdos ? 'erdos-problems' : 'wikipedia', 'formal-conjectures'],
      formal: { repo: REPO, commit, file: c.rel, declaration: c.decl },
    };
    if (track === 'benchmark') { rec.title = `${title} (yes/no)`; rec.answer = commitAnswer('boolean', c.answer); }
    return rec;
  };
  const written = [];
  for (const [list, n, track] of [[benchAll, nBench, 'benchmark'], [openAll, nOpen, 'open']]) {
    for (const c of sel(list, n)) {
      const rec = mk(c, track);
      const errors = validateProblem(rec, ROOT);
      if (errors.length) { console.error(`skip ${rec.id}: ${errors.join('; ')}`); continue; }
      writeJson(join(ROOT, 'bank', track, `${rec.id}.json`), rec);
      written.push(`${track}/${rec.id}`);
    }
  }
  console.log(`commit ${commit}\ncandidates: benchmark ${benchAll.length}, open ${openAll.length}\nwrote ${written.length}:\n${written.join('\n')}`);
}

if (process.argv[1] && resolve(process.argv[1]) === fileURLToPath(import.meta.url)) main();
