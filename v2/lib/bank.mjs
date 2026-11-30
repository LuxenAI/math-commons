import { existsSync, readdirSync } from 'node:fs';
import { join } from 'node:path';
import { McError, assertId, readJson, readText, sha256 } from './util.mjs';

export const TRACKS = ['benchmark', 'open'];
const ANSWER_KINDS = ['integer', 'rational', 'integer-set', 'integer-tuple', 'boolean', 'text'];

export function problemPath(root, id) {
  for (const track of TRACKS) {
    const path = join(root, 'bank', track, `${id}.json`);
    if (existsSync(path)) return path;
  }
  return null;
}

export function listProblems(root) {
  const out = [];
  for (const track of TRACKS) {
    const dir = join(root, 'bank', track);
    if (!existsSync(dir)) continue;
    for (const name of readdirSync(dir).sort()) {
      if (name.endsWith('.json')) out.push(readJson(join(dir, name)));
    }
  }
  return out;
}

export function validateProblem(problem, root = null) {
  const errors = [];
  try { assertId(problem.id); } catch (error) { errors.push(error.message); }
  if (!TRACKS.includes(problem.track)) errors.push(`track must be one of ${TRACKS.join(', ')}`);
  if (!problem.title) errors.push('title is required');
  if (!problem.statement || problem.statement.trim().length < 20) errors.push('statement must be the exact problem text');
  if (!problem.source?.url && !problem.source?.citation) errors.push('source.url or source.citation is required');
  if (problem.track === 'benchmark') {
    const answer = problem.answer;
    if (!answer) errors.push('benchmark problems need an answer commitment');
    else if (!ANSWER_KINDS.includes(answer.kind)) errors.push(`answer.kind must be one of ${ANSWER_KINDS.join(', ')}`);
    else if (!/^sha256:[0-9a-f]{64}$/.test(answer.commitment || '') || !answer.salt) errors.push('answer needs salt and commitment (use mc bank commit)');
  }
  if (problem.track === 'open' && problem.answer) errors.push('open problems have no answer commitment');
  if (problem.lean) {
    if (!problem.lean.statement) errors.push('lean.statement path is required when lean is set');
    else if (root && !existsSync(join(root, problem.lean.statement))) errors.push(`missing ${problem.lean.statement}`);
  }
  return errors;
}

export function loadProblem(root, id) {
  const path = problemPath(root, assertId(id));
  if (!path) throw new McError('NO_PROBLEM', `No problem "${id}" in bank/benchmark or bank/open`);
  const problem = readJson(path);
  const errors = validateProblem(problem, root);
  if (errors.length) throw new McError('BAD_PROBLEM', `${id}: ${errors.join('; ')}`);
  return { ...problem, path };
}

// What a run pins in the scout stage: the exact text a result is about.
export const statementSha = problem => sha256(`${problem.statement}\n--\n${problem.source?.url || problem.source?.citation || ''}`);

export function leanInfo(root, problem) {
  if (!problem.lean) return null;
  const dir = join(root, problem.lean.statement, '..');
  return {
    statementFile: join(root, problem.lean.statement),
    pinFile: join(dir, 'pin.json'),
    auditFile: join(dir, 'audit.json'),
    answerType: problem.lean.answerType || null,
    template: problem.lean.mathlib ? 'mathlib' : 'core',
    text: readText(join(root, problem.lean.statement), ''),
  };
}
