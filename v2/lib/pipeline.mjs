import { cpSync, existsSync, lstatSync, readdirSync, realpathSync } from 'node:fs';
import { isAbsolute, join, normalize, relative, resolve, sep } from 'node:path';
import { attackLead } from './atlas.mjs';
import { leanInfo, loadProblem, statementSha } from './bank.mjs';
import { certify, checkedIndependence, declaredRuntime, independence } from './certs.mjs';
import { changedFiles, digestFiles, isolatedDir, keepOutputs } from './isolation.mjs';
import { leanGate, scanStatement, statementFingerprint } from './lean.mjs';
import { lessonsFor } from './lessons.mjs';
import { coverage, reusableScreen } from './screens.mjs';
import { buildPacket } from './packet.mjs';
import { runRole } from './runtimes.mjs';
import { answerToLean, canonicalAnswer, scoreAnswer } from './score.mjs';
import { McError, REPO_ROOT, appendJsonl, canonicalJson, ensureDir, fileSha256, now, randomHex, readJson, readText, rel, relInside, schemaErrors, sha256, writeJson, writeText } from './util.mjs';
import { writeResult } from './writeup.mjs';

export const STAGES = ['scout', 'screen', 'attack', 'verify', 'writeup', 'done'];

// ---------- runs ----------

export function runDir(root, problemId, runId) { return join(root, 'runs', problemId, runId); }

export function newRun(ctx, problemId, opts = {}) {
  const problem = loadProblem(ctx.root, problemId);
  const stamp = new Date().toISOString().replace(/[-:]/g, '').replace(/\..*/, '').replace('T', '-');
  const runId = opts.runId || `${stamp}-${randomHex(2)}`;
  const run = {
    problem: problem.id, track: problem.track, runId,
    createdAt: now(), stage: 'scout', status: 'running',
    routing: { author: opts.author || ctx.config.routing.author, reviewer: opts.reviewer || ctx.config.routing.reviewer },
    budget: { problem: opts.budget || problem.budget?.tokens || ctx.config.budgets.problem },
    statementSha: null, steps: [], receipts: {}, label: null, reasons: [], pending: null,
    fixture: (problem.tags || []).includes('fixture'),
    tag: opts.tag || null,
  };
  run.dir = runDir(ctx.root, problem.id, runId);
  saveRun(run);
  return run;
}

export function saveRun(run) {
  const { dir, ...state } = run;
  writeJson(join(dir, 'state.json'), state);
}

export function loadRun(root, problemId, runId) {
  const dir = runDir(root, problemId, runId);
  const state = readJson(join(dir, 'state.json'));
  if (!state) throw new McError('NO_RUN', `No run ${problemId}/${runId}`);
  return { ...state, dir };
}

export function runIds(root, problemId) {
  const dir = join(root, 'runs', problemId);
  if (!existsSync(dir)) return [];
  return readdirSync(dir).filter(name => existsSync(join(dir, name, 'state.json'))).sort();
}

export function latestRun(root, problemId) {
  const ids = runIds(root, problemId);
  return ids.length ? loadRun(root, problemId, ids.at(-1)) : null;
}

// Runs waiting on a manual step. Only these may be touched by mc step and mc record: a
// running run without a pending step may be advancing in another process.
export function pendingRuns(root, problemId) {
  return runIds(root, problemId).map(id => loadRun(root, problemId, id)).filter(run => run.pending);
}

// The other runs of the same problem, newest first. A state.json that another
// process is writing right now reads as null rather than failing this run.
function otherRuns(run) {
  const dir = join(run.dir, '..');
  return readdirSync(dir, { withFileTypes: true })
    .filter(d => d.isDirectory() && d.name !== run.runId)
    .map(d => d.name).sort().reverse()
    .map(id => { let state = null; try { state = readJson(join(dir, id, 'state.json')); } catch { /* mid-write */ } return { id, state }; });
}

export const spentTokens = run => run.steps.reduce((sum, s) => sum + (s.usage?.totalTokens || 0), 0);

// ---------- routing and model steps ----------

export function routeRole(ctx, run, role) {
  const choice = ctx.config.routing.roles[role] || 'author';
  if (choice === 'author') return run.routing.author;
  if (choice === 'reviewer') return run.routing.reviewer;
  return choice;
}

const WEB_TOOLS = ['WebSearch', 'WebFetch'];
// Shell commands that reach the network: closed book bars them too, so the receipt counts them.
const NETWORK_COMMAND = /\b(curl|wget|aria2c|lynx|w3m|nc|ssh|scp|rsync)\b|\bgit\s+(clone|fetch|pull|ls-remote)\b|\bgh\s+(api|repo|release)\b|\bpip\d?\s+(install|download)\b|\bnpm\s+(install|view|i)\b|https?:\/\/|urllib|requests\.(get|post)|\bfetch\(/;

export function runtimeSettings(ctx, runtime, role, problem = null) {
  const base = ctx.config.runtimes?.[runtime] || {};
  const model = base.roleModels?.[role] || base.model || null;
  const settings = { ...base, model };
  // Closed book: a benchmark answer that is published online can be looked up, which
  // measures search, not solving. The attack on a benchmark problem gets no web tools.
  if (role === 'attack' && problem?.track === 'benchmark' && ctx.config.attack?.closedBookBenchmark && settings.tools) {
    const tools = (Array.isArray(settings.tools) ? settings.tools : String(settings.tools).split(',')).map(t => t.trim()).filter(t => t && !WEB_TOOLS.includes(t));
    settings.tools = tools.join(',');
    settings.closedBook = true;
  }
  return settings;
}

// Web use read from the worker's own transcript (Claude stream-json tool_use blocks).
export function webUse(streamText) {
  const out = { searches: 0, fetches: 0, shell: 0, targets: [] };
  for (const line of String(streamText || '').split('\n')) {
    if (!line.includes('"tool_use"')) continue;
    let event;
    try { event = JSON.parse(line); } catch { continue; }
    for (const block of event?.message?.content || []) {
      if (block?.type !== 'tool_use') continue;
      let target;
      if (block.name === 'Bash') {
        const command = String(block.input?.command || '');
        if (!NETWORK_COMMAND.test(command)) continue;
        out.shell++; target = command;
      } else if (WEB_TOOLS.includes(block.name)) {
        if (block.name === 'WebSearch') out.searches++; else out.fetches++;
        target = String(block.input?.query ?? block.input?.url ?? '');
      } else continue;
      target = target.slice(0, 160);
      if (target && out.targets.length < 20 && !out.targets.includes(target)) out.targets.push(target);
    }
  }
  return out;
}

// Both streamed and manual reviewers use the same strict schema. Preserve
// benchmark compatibility and require a separate scope decision for open work.
function roleSchema(root, role, track) {
  const schema = readJson(join(root, 'schemas', `${role}.json`));
  if (schema && role === 'review' && track === 'open') {
    schema.properties.scope = { type: 'string', enum: ['full', 'partial', 'undetermined'] };
    schema.required.push('scope');
  }
  return schema;
}

async function modelStep(ctx, run, role, { files = [], notes = [], cwd, prepare = null, boundTo = null }) {
  const runtime = routeRole(ctx, run, role);
  const settings = runtimeSettings(ctx, runtime, role, loadProblem(ctx.root, run.problem));
  const n = run.steps.length + 1;
  const dir = join(run.dir, 'steps', `${String(n).padStart(2, '0')}-${role}`);
  ensureDir(dir); ensureDir(cwd);
  if (prepare) prepare(cwd);
  const remaining = run.budget.problem - spentTokens(run);
  const budgetTokens = Math.max(0, Math.min(ctx.config.budgets.roles[role] ?? Infinity, remaining));
  const problem = loadProblem(ctx.root, run.problem);
  const lessons = lessonsFor(ctx.root, { role, problem, config: ctx.config });
  const packet = buildPacket({ role, problem, statementSha: run.statementSha, files, notes, lessons, budgetTokens, cwd, config: ctx.config, root: ctx.root });
  const schema = roleSchema(ctx.root, role, run.track);
  const step = { n, stage: run.stage, role, runtime, model: settings.model, budgetTokens, packetTokensEstimate: packet.tokens, lessons: lessons.map(l => l.from), closedBook: !!settings.closedBook, dir: rel(run.dir, dir), cwd: relInside(run.dir, cwd), startedAt: now() };
  // The hash of the files this packet shows. A manual step is answered later, so the
  // verdict binds to what the packet showed, not to the files present at record time.
  if (boundTo) step.boundTo = boundTo;
  ctx.log?.(`step ${n}: ${role} on ${runtime}${settings.model ? ` (${settings.model})` : ''}, budget ${budgetTokens.toLocaleString('en-US')} tokens`);
  if (packet.overCap) {
    Object.assign(step, { status: 'packet-too-large', usage: null, identity: null, detail: 'Required context exceeds packet.maxTokens even without file previews', finishedAt: now() });
    run.steps.push(step); saveRun(run);
    return { step, answer: null };
  }
  if (budgetTokens <= 0) {
    Object.assign(step, { status: 'over-budget', usage: null, identity: null, detail: 'problem budget already spent', finishedAt: now() });
    run.steps.push(step); saveRun(run);
    return { step, answer: null };
  }
  const result = await runRole({
    runtime, settings, prompt: packet.prompt, schema, cwd, runDir: dir, budgetTokens,
    timeoutMs: (settings.timeoutMinutes || ctx.config.budgets.stepTimeoutMinutes || 45) * 60_000,
    env: ctx.env || {},
  });
  // A CLI's structured output follows the schema; an answer parsed from text may not.
  const invalid = result.status === 'ok' ? schemaErrors(schema, result.answer) : [];
  if (invalid.length) Object.assign(result, { status: 'failed', detail: `answer does not match schemas/${role}.json: ${invalid.slice(0, 5).join('; ')}` });
  Object.assign(step, { status: result.status, identity: result.identity || null, usage: result.usage || null, detail: result.detail || null, finishedAt: now() });
  run.steps.push(step);
  appendJsonl(join(run.dir, 'usage.jsonl'), { n, role, runtime, model: settings.model, status: result.status, usage: result.usage || null, at: step.finishedAt });
  if (result.status === 'pending') run.pending = { n, role, cwd: relInside(run.dir, cwd), ...(boundTo ? { boundTo } : {}) };
  saveRun(run);
  return { step, answer: result.status === 'ok' ? result.answer : null, transcript: result.transcript };
}

const MANUAL_IDENTITY = /^[a-z0-9][a-z0-9._-]*:manual:[a-z0-9][a-z0-9._-]*$/i;
// The identity a manual record must not share a session with: the author of what it
// checks, or for an attack, the statement auditor the Lean gate relies on.
const counterpart = (run, role) => (role === 'attack' ? run.receipts?.audit?.identity : run.attack?.identity) || null;

// Manual or interactive-session steps: the operator wrote answer.json for the
// pending step. Usage is unknown, so it stays null and the metric flags it. Every
// check runs before anything is written, so a refused record leaves the run as it was.
export function recordManual(run, answerFile, identity, { root = join(run.dir, '..', '..', '..'), role = null } = {}) {
  if (!run.pending) throw new McError('NOTHING_PENDING', `${run.problem}/${run.runId} has no pending manual step`);
  const step = run.steps.find(s => s.n === run.pending.n);
  if (role && role !== step.role) throw new McError('WRONG_ROLE', `${run.problem}/${run.runId} is waiting for ${step.role}, not ${role}`);
  if (!MANUAL_IDENTITY.test(identity || '')) throw new McError('BAD_IDENTITY', `"${identity}" is not <declared>:manual:<session> (letters, digits, dot, dash, underscore)`);
  const answer = readJson(answerFile);
  if (!answer || typeof answer !== 'object' || Array.isArray(answer)) throw new McError('BAD_ANSWER', `${answerFile} is not a JSON object`);
  const schema = roleSchema(root, step.role, run.track);
  if (!schema) throw new McError('NO_SCHEMA', `schemas/${step.role}.json not found under ${root}`);
  const errors = schemaErrors(schema, answer);
  if (errors.length) throw new McError('BAD_ANSWER', `${answerFile} does not match schemas/${step.role}.json: ${errors.join('; ')}`);
  const other = counterpart(run, step.role);
  if (other && independence(other, identity) === 'same-session') throw new McError('SAME_SESSION', `the ${step.role} cannot come from the session of ${other}; record it from another session`);
  writeJson(join(run.dir, step.dir, 'answer.json'), answer);
  Object.assign(step, { status: 'ok', identity, usage: null, detail: 'recorded manually; usage not reported', finishedAt: now(), manualAnswer: true });
  run.pending = null;
  saveRun(run);
  return { step, answer };
}

const stepAnswer = (run, step) => readJson(join(run.dir, step.dir, 'answer.json'));

// Re-use the answer of a step that was recorded manually after a pending run.
function resumable(run, role) {
  const step = [...run.steps].reverse().find(s => s.role === role && s.stage === run.stage);
  if (step?.status === 'ok' && step.manualAnswer && !step.consumed) { step.consumed = true; return { step, answer: stepAnswer(run, step) }; }
  return null;
}

async function roleOnce(ctx, run, role, opts) {
  return resumable(run, role) || modelStep(ctx, run, role, opts);
}

// Review and cert-check work in a fresh directory outside the repository holding only
// their copied inputs, so the attack's work and transcript are not one `..` away. A
// pending manual step keeps that directory until mc record; then what the step left
// there replaces keep, in the run directory, and the temporary directory is removed.
async function isolatedRole(ctx, run, role, keep, opts) {
  const resumed = resumable(run, role);
  const cwd = resumed ? resolve(run.dir, resumed.step.cwd) : isolatedDir(role);
  const out = resumed || await modelStep(ctx, run, role, { ...opts, cwd });
  if (out.step.status !== 'pending') keepOutputs(cwd, keep);
  return out;
}

// ---------- stages ----------

function leanToolchain(root) {
  return (readText(join(root, 'templates', 'lean', 'lean-toolchain'), '') || '').trim();
}

async function stageScout(ctx, run, problem) {
  // Bank records are complete, so scouting a run is pinning the exact text.
  run.statementSha = statementSha(problem);
  run.receipts.scout = { statementSha: run.statementSha, source: problem.source, pinnedAt: now(), tokens: 0 };
  return { next: 'screen' };
}

async function ensureStatementAudit(ctx, run, problem) {
  const lean = leanInfo(ctx.root, problem);
  if (!lean) return { ok: true };
  const problems = scanStatement(lean.text);
  if (problems.length) return { ok: false, reason: `Lean statement rejected: ${problems.map(p => p.rule || p).join(', ')}` };
  const fingerprint = statementFingerprint(lean.text, leanToolchain(ctx.root));
  const pin = readJson(lean.pinFile);
  if (!pin || pin.fingerprint !== fingerprint) writeJson(lean.pinFile, { fingerprint, statementFile: problem.lean.statement, toolchain: leanToolchain(ctx.root), pinnedAt: now() });
  run.receipts.leanPin = { fingerprint };
  let audit = readJson(lean.auditFile);
  // A failed audit is final for its fingerprint: the statement has to change before it
  // can pass, so a new audit of the same text only costs tokens or shops for a pass.
  // ctx.reaudit (mc run --reaudit) asks for one on purpose.
  if (audit?.fingerprint === fingerprint && audit.verdict !== 'pass' && !ctx.reaudit) {
    run.receipts.audit = audit;
    return { ok: false, reason: `statement audit failed earlier for this fingerprint (${audit.run}): ${audit.summary || 'fail'}` };
  }
  if (!audit || audit.fingerprint !== fingerprint || audit.verdict !== 'pass') {
    const cwd = join(run.dir, 'audit');
    const { step, answer } = await roleOnce(ctx, run, 'audit-statement', {
      cwd,
      prepare: dir => cpSync(lean.statementFile, join(dir, 'Statement.lean')),
      files: [{ label: 'Lean statement', path: lean.statementFile, display: 'Statement.lean' }],
      notes: [`The answer type is ${lean.answerType || 'none (Claim is a Prop)'}.`, 'The informal statement above is authoritative.'],
    });
    if (step.status === 'pending') return { pending: true };
    if (!answer) return { ok: false, reason: `statement audit did not finish (${step.status})` };
    const declared = declaredRuntime(step.identity); // a manual auditor's runtime is only declared
    audit = { verdict: answer.verdict, fingerprint, identity: step.identity, ...(declared ? { declared } : {}), defects: answer.defects || [], summary: answer.summary || '', run: `${run.problem}/${run.runId}`, at: now() };
    writeJson(lean.auditFile, audit);
    if (audit.verdict !== 'pass') writeJson(join(run.dir, 'receipts', 'audit-failed.json'), audit);
  }
  run.receipts.audit = audit;
  return audit.verdict === 'pass' ? { ok: true } : { ok: false, reason: `statement audit: ${audit.summary || 'fail'}` };
}

// An eligible screen that met the gate is kept in its run's receipt with the statement
// hash it covers. This run's own receipt (a resume) or the newest such receipt of another
// run of the problem is reused, so the prior-art search is paid for once per statement.
// The gate is re-checked against the current config, and a screen older than
// config.screen.reuseDays is searched again.
function priorScreen(ctx, run, problem) {
  const records = [run.receipts.screen];
  for (const { id, state } of otherRuns(run)) {
    const screen = state?.receipts?.screen;
    if (screen) records.push({ ...screen, reusedFrom: screen.reusedFrom || `${run.problem}/${id}` });
  }
  return reusableScreen(ctx.root, problem, run.statementSha, records, ctx.config.screen);
}

async function stageScreen(ctx, run, problem) {
  if (problem.track === 'open') {
    const answered = run.steps.some(s => s.role === 'screen' && s.manualAnswer && !s.consumed);
    const prior = answered || ctx.reaudit ? null : priorScreen(ctx, run, problem);
    if (prior) run.receipts.screen = prior;
    else {
      const { step, answer } = await roleOnce(ctx, run, 'screen', { cwd: join(run.dir, 'screen') });
      if (step.status === 'pending') return { pending: true };
      if (!answer) return { park: `screen did not finish (${step.status})` };
      const { queries, sources } = coverage(answer);
      run.receipts.screen = { ...answer, statementSha: run.statementSha, identity: step.identity, at: now() };
      const { minQueries, minSources } = ctx.config.screen;
      if (answer.verdict !== 'eligible') return { park: `screen verdict ${answer.verdict}: ${answer.summary || ''}` };
      if (queries < minQueries || sources < minSources) return { park: `screen recorded ${queries} queries and ${sources} sources (need ${minQueries} and ${minSources})` };
    }
  } else {
    run.receipts.screen = { verdict: 'benchmark', detail: 'known-answer problem; answer committed as a salted hash', tokens: 0 };
  }
  const audit = await ensureStatementAudit(ctx, run, problem);
  if (audit.pending) return { pending: true };
  if (!audit.ok) return { park: audit.reason };
  return { next: 'attack' };
}

// The file a step named, as a path inside work, or null. A relative path resolves
// against work. An absolute path is accepted when, after normalisation, it lies inside
// work or inside ranIn, the directory the step ran in (an isolated step's outputs are
// copied from there to work), and is taken at the same place under work. Either
// directory may also be named by its real path. Anything outside is rejected.
function insideWork(work, path, ranIn = work) {
  if (!path || typeof path !== 'string') return null;
  let inner = path;
  if (isAbsolute(path)) {
    const full = resolve(path);
    const real = dir => { try { return realpathSync(dir); } catch { return resolve(dir); } };
    const base = [work, ranIn].flatMap(dir => [resolve(dir), real(dir)]).find(dir => full.startsWith(dir + sep));
    if (!base) return null;
    inner = relative(base, full);
  }
  const full = resolve(work, normalize(inner));
  return full.startsWith(resolve(work) + sep) ? full : null;
}

// A lexical prefix alone still allows an intermediate link to leave the work tree.
// Never read a directory, pipe or link as certificate data or a checker.
function regularInput(root, path, ranIn = root) {
  const file = insideWork(root, path, ranIn);
  try {
    if (file && lstatSync(file).isFile() && realpathSync(file) === resolve(realpathSync(root), relative(root, file))) return file;
  } catch { /* Missing or inaccessible. */ }
  return null;
}

function certificateManifest(work, answer) {
  const certificates = [], errors = [], names = new Set();
  for (const [i, cert] of (answer.certificates || []).entries()) {
    const name = cert?.name;
    if (typeof name !== 'string' || !/^[a-z0-9][a-z0-9_-]{0,39}$/i.test(name) || names.has(name.toLowerCase())) {
      errors.push(`certificate #${i + 1} has an invalid or duplicate name`);
      continue;
    }
    names.add(name.toLowerCase());
    const data = regularInput(work, cert.dataFile);
    if (!data || !cert.claim?.trim()) {
      errors.push(`certificate ${name} needs a claim and a regular data file inside work`);
      continue;
    }
    certificates.push({ name, dataFile: rel(work, data), dataSha: 'sha256:' + fileSha256(data), claim: cert.claim, format: cert.format || '' });
  }
  for (const claim of answer.claims || []) {
    if (claim.status !== 'computed') continue;
    const name = /^cert:([a-z0-9_-]+)(?:\s|$)/i.exec(claim.evidence)?.[1];
    const cert = certificates.find(c => c.name === name);
    if (!cert) errors.push(`computed claim ${claim.id} needs evidence starting with cert:<name> for a declared certificate`);
    // The exact proposition, not just its ID or an author's gloss, reaches the
    // checker and is covered by claimSha. One data file can support many claims.
    else cert.claim += `\n[${claim.id}] ${claim.statement}`;
  }
  return { certificates, errors };
}

// Recheck before paying for review and again at write-up, including after a manual pause.
function certificateErrors(run, requireReceipts) {
  if (!run.attack) return [];
  const errors = [...(run.attack.certificateErrors || [])];
  const work = join(run.dir, 'work'), certs = run.attack.certificates || [];
  const receipts = run.receipts.certificates || {};
  const answer = readJson(join(work, 'ANSWER.json'), {});
  const manifest = answer?.certificates;
  if (run.attack.answerSha && run.attack.answerSha !== sha256(canonicalJson(answer))) errors.push('submitted answer changed after the attack');
  if (!run.attack.answerSha && !certs.length && answer.claims?.some(c => c.status === 'computed')) errors.push('computed claim without a certificate');
  if ((certs.length || manifest) && canonicalJson(manifest) !== canonicalJson(certs)) errors.push('certificate manifest missing or changed');
  for (const cert of certs) {
    const c = Object.hasOwn(receipts, cert.name) ? receipts[cert.name] : null;
    const data = regularInput(work, cert.dataFile);
    if (!data || 'sha256:' + fileSha256(data) !== cert.dataSha) errors.push(`certificate ${cert.name}: data missing or changed`);
    if (!c && requireReceipts) errors.push(`certificate ${cert.name}: missing receipt`);
    if (c?.status !== 'pass') continue;
    const checker = regularInput(join(run.dir, 'checkers', cert.name), c.checkerFile);
    if (!checker || 'sha256:' + fileSha256(checker) !== c.checkerSha || c.dataSha !== cert.dataSha ||
        c.claimSha !== 'sha256:' + sha256(cert.claim) || c.authorIdentity !== run.attack.identity ||
        !c.checkerIdentity || c.result?.ok !== true) errors.push(`certificate ${cert.name}: stale or incomplete checker receipt`);
  }
  for (const name of Object.keys(receipts)) if (!certs.some(c => c.name === name)) errors.push(`certificate ${name}: undeclared receipt`);
  return errors;
}

function prepareWork(ctx, run, problem) {
  return dir => {
    const lean = leanInfo(ctx.root, problem);
    const lines = [`# ${problem.title}`, '', problem.statement.trim()];
    if (problem.track === 'benchmark') lines.push('', `Answer kind: ${problem.answer.kind}.`);
    else lines.push('', `Source: ${problem.source?.url || problem.source?.citation}`);
    writeText(join(dir, 'PROBLEM.md'), lines.join('\n') + '\n');
    if (lean) {
      const leanDir = join(dir, 'lean');
      const template = join(ctx.root, 'templates', lean.template === 'mathlib' ? 'lean-mathlib' : 'lean');
      if (existsSync(template)) cpSync(template, leanDir, { recursive: true });
      cpSync(lean.statementFile, join(leanDir, 'Statement.lean'));
    }
  };
}

// The commitment sits in the repo, and so do earlier runs of this problem (their
// ANSWER.json and RESULT.md). An attack whose transcript touches either is
// disqualified. Names and contents both count: the bank path, this problem's salt and
// commitment hex (a printed record), each earlier run id (bare, so relative paths and
// listings count) and its attack session id, which that run's ANSWER.json carries as
// its author. A best-effort scan: a script that prints only a result still evades it.
function peekMatches(run, problem, stream) {
  const matches = stream.match(/bank\/benchmark\/[a-z0-9-]+\.json/g) || [];
  const record = `bank/${problem.track}/${problem.id}.json`;
  if (problem.answer?.salt && stream.includes(problem.answer.salt)) matches.push(`${record} (salt)`);
  const commitment = String(problem.answer?.commitment || '').replace(/^sha256:/, '');
  if (commitment && stream.includes(commitment)) matches.push(`${record} (commitment)`);
  // Earlier runs as listed before the attack, plus any that appeared during it; a
  // session blanked on disk afterwards is kept from the snapshot.
  const prior = new Map();
  for (const { id, session } of [...(run.receipts.priorRuns || []), ...priorRuns(run)]) prior.set(id, prior.get(id) || session || '');
  for (const [id, session] of prior) {
    if (stream.includes(id) || (session.length >= 8 && stream.includes(session))) matches.push(`runs/${run.problem}/${id}`);
  }
  return [...new Set(matches)];
}

// Roles that read LESSONS.md after the attack make it a watched input.
function watchOptions(ctx) {
  const l = ctx.config.lessons || {};
  const after = !Array.isArray(l.roles) || l.roles.some(r => !['attack', 'screen'].includes(r));
  return { lessons: l.enabled !== false && after };
}

// Earlier run ids and their attack session ids, taken before the attack starts: the
// attack can write to runs/, so a list read afterwards could have been edited.
function priorRuns(run) {
  return otherRuns(run).map(({ id, state }) => ({ id, session: String(state?.attack?.identity || '').split(':').at(-1) }));
}

async function stageAttack(ctx, run, problem) {
  const work = join(run.dir, 'work');
  const lean = leanInfo(ctx.root, problem);
  const notes = [
    ...attackLead(ctx.root, problem),
    'For each computed claim start its evidence with cert:<name> followed by a space and the explanation. Declare that certificate with a nonempty mathematical claim and a regular data file inside work. Use unique names of 1–40 letters, digits, underscores or hyphens starting with a letter or digit. Put optional illustrations outside the claims table. Pure proofs need no certificates.',
  ];
  if (problem.track === 'benchmark') notes.push(`Benchmark problem: give the answer as the ${problem.answer.kind} kind. The harness scores it against a sealed commitment.`);
  if (problem.track === 'benchmark' && ctx.config.attack?.closedBookBenchmark) notes.push('Closed book: solve from your own knowledge and computation. Do not use the network in any form (no web tools, curl, wget, git clone, pip or package downloads, HTTP from scripts). The transcript is scanned for network use.');
  if (lean) notes.push(`A pinned Lean statement is in lean/Statement.lean (namespace MC). Prove it in lean/Proof.lean as \`theorem MCProof.main : MC.Claim${lean.answerType ? ` (<your answer> : ${lean.answerType})` : ''}\`, importing Statement. No sorry, axioms or native_decide. \`Claim\` is a def, so \`unfold MC.Claim\` (or \`show\`) before \`decide\` or \`omega\`. Check with \`cd lean && lake build\`.`);
  // Hash what the harness reads after the attack; a pending manual attack keeps its
  // snapshot in the run until mc record. A resumed manual step has no live transcript.
  const resumed = resumable(run, 'attack');
  if (!resumed) { run.receipts.watch = watchOptions(ctx); run.receipts.inputs = digestFiles(ctx.root, problem, run.receipts.watch); run.receipts.priorRuns = priorRuns(run); }
  const { step, answer, transcript } = resumed || await modelStep(ctx, run, 'attack', {
    cwd: work, prepare: existsSync(join(work, 'PROBLEM.md')) ? null : prepareWork(ctx, run, problem),
    notes,
  });
  if (step.status === 'pending') return { pending: true };
  if (run.receipts.inputs) { // absent only for an attack paused before the snapshot existed
    const tampered = [...new Set([...(run.receipts.tamper?.files || []), ...changedFiles(ctx.root, problem, run.receipts.inputs, run.receipts.watch || watchOptions(ctx))])].sort();
    run.receipts.tamper = { flagged: tampered.length > 0, files: tampered };
  }
  if (!answer) return { verifyAnyway: false, park: `attack did not finish (${step.status}${step.detail ? `: ${step.detail}` : ''})` };
  const record = { answer: answer.answer ?? null, kind: problem.answer?.kind || null, summary: answer.summary || '', confidence: answer.confidence ?? null, claims: answer.claims || [], author: step.identity };
  if (problem.track === 'benchmark') {
    try { record.canonical = canonicalAnswer(problem.answer.kind, answer.answer); } catch (error) { record.canonical = null; record.parseError = error.message; }
  }
  const { certificates, errors } = certificateManifest(work, answer);
  // The reviewer sees the exact claims, file names and hashes via ANSWER.json.
  if (certificates.length) record.certificates = certificates;
  writeJson(join(work, 'ANSWER.json'), record);
  // Scan the harness's own copy of the transcript: steps/NN-attack/stream.jsonl sits
  // where the attack can write. Only a manual step, which has no live transcript,
  // falls back to the file.
  const stream = transcript ?? (step.manualAnswer ? readText(join(run.dir, step.dir, 'stream.jsonl'), '') || '' : '');
  const peeks = peekMatches(run, problem, stream);
  run.receipts.peek = { flagged: peeks.length > 0, matches: peeks };
  run.receipts.web = { closedBook: !!step.closedBook, ...webUse(stream) };
  if (!existsSync(join(work, 'PROOF.md'))) writeText(join(work, 'PROOF.md'), `# Proof\n\n${answer.proof || '(the attack step wrote no PROOF.md)'}\n`);
  const leanProof = answer.leanProofFile ? insideWork(work, answer.leanProofFile) : null;
  run.attack = { step: step.n, identity: step.identity, certificates, leanProof: leanProof ? rel(work, leanProof) : (lean && existsSync(join(work, 'lean', 'Proof.lean')) ? 'lean/Proof.lean' : null) };
  run.attack.answerSha = sha256(canonicalJson(record));
  if (errors.length) run.attack.certificateErrors = errors;
  return { next: 'verify' };
}

// Gates that make a run unverifiable whatever a checker or reviewer says; computeLabel
// gives each the same reason. Empty when config.verify.reviewBlockedRuns is set.
function hardBlockers(ctx, run, lean) {
  if (ctx.config.verify.reviewBlockedRuns) return [];
  const r = run.receipts, out = [];
  if (r.tamper?.flagged) out.push('harness files changed during the attack');
  if (r.peek?.flagged) out.push('attack transcript touches the answer commitment or an earlier run');
  for (const [name, c] of Object.entries(r.certificates || {})) if (c.status !== 'pass') out.push(`certificate ${name}: ${c.status}`);
  if (lean && ctx.config.verify.requireLeanWhenStated && r.lean?.status !== 'pass') out.push(`Lean gate ${r.lean?.status || 'missing'}`);
  if (run.steps.some(s => s.status === 'over-budget')) out.push('a step ran over budget');
  return out;
}

const reviewHash = work => sha256(canonicalJson({
  proof: existsSync(join(work, 'PROOF.md')) ? fileSha256(join(work, 'PROOF.md')) : null,
  answer: existsSync(join(work, 'ANSWER.json')) ? fileSha256(join(work, 'ANSWER.json')) : null,
}));

async function stageVerify(ctx, run, problem) {
  const work = join(run.dir, 'work');
  const receiptsDir = join(run.dir, 'receipts');
  const answerDoc = readJson(join(work, 'ANSWER.json'), {});
  const author = run.attack?.identity;

  // 1. Benchmark score: decisive and free, so it runs first.
  if (problem.track === 'benchmark' && !run.receipts.score) {
    const score = scoreAnswer(problem.answer, answerDoc.answer);
    run.receipts.score = { ...score, at: now() };
    writeJson(join(receiptsDir, 'score.json'), run.receipts.score);
    saveRun(run);
  }
  if (run.receipts.score && !run.receipts.score.ok) return { next: 'writeup' };

  // 2. Lean gate against the pinned, audited statement. It costs no tokens, so it runs
  // before the paid checks.
  const lean = leanInfo(ctx.root, problem);
  if (lean && !run.receipts.lean) {
    const proofFile = run.attack?.leanProof ? join(work, run.attack.leanProof) : null;
    if (!proofFile || !existsSync(proofFile)) run.receipts.lean = { status: 'missing', ok: false, detail: 'no Lean proof offered' };
    else {
      const answerLean = lean.answerType ? answerToLean(problem.answer?.kind, answerDoc.canonical) : null;
      run.receipts.lean = await leanGate({
        workDir: join(run.dir, 'lean-check'), statementFile: lean.statementFile, proofFile,
        // The pin and audit captured before the attack, not the files it could have rewritten.
        answerLean, answerType: lean.answerType, pin: run.receipts.leanPin, audit: run.receipts.audit,
        proverIdentity: author, allowedAxioms: ctx.config.verify.allowedAxioms, lake: ctx.config.lean?.lake || 'lake',
        timeoutMs: (ctx.config.lean?.timeoutMinutes || 15) * 60_000, template: lean.template,
      });
    }
    writeJson(join(receiptsDir, 'lean.json'), run.receipts.lean);
    saveRun(run);
  }

  // A run that a hard gate has already made unverifiable gets no paid checker or
  // review, since neither can change its label (config.verify.reviewBlockedRuns
  // buys them anyway). computeLabel still lists each blocker as its own reason.
  let blockers = [...certificateErrors(run, false), ...hardBlockers(ctx, run, lean)];

  // 3. Certificates: checker written by a different agent from the data format only.
  run.receipts.certificates ||= {};
  for (const cert of run.attack?.certificates || []) {
    // Never overwrite a failed check as "skipped" after a manual pause.
    if (Object.hasOwn(run.receipts.certificates, cert.name)) continue;
    if (blockers.length) { run.receipts.certificates[cert.name] = { status: 'skipped', detail: `skipped: ${blockers.join('; ')}` }; continue; }
    const keep = join(run.dir, 'checkers', cert.name);
    const { step, answer } = await isolatedRole(ctx, run, 'cert-check', keep, {
      prepare: dir => cpSync(join(work, cert.dataFile), join(dir, 'data' + (cert.dataFile.match(/\.[a-z0-9]+$/i)?.[0] || ''))),
      notes: [`Certificate "${cert.name}": ${cert.claim}`, `Data format (from the author): ${cert.format || 'see the file'}`, 'You see only the statement, the claim and the data. Write the checker without trusting the author.'],
    });
    if (step.status === 'pending') return { pending: true };
    // A worker may name its checker by absolute path inside the directory it ran in.
    const checker = answer && regularInput(keep, answer.checkerFile, resolve(run.dir, step.cwd || keep));
    if (!checker) {
      const receipt = { status: 'error', detail: `no checker (${step.status})` };
      run.receipts.certificates[cert.name] = receipt;
      writeJson(join(receiptsDir, `cert-${cert.name}.json`), receipt);
      saveRun(run);
      blockers = hardBlockers(ctx, run, lean);
      continue;
    }
    const receipt = await certify({
      dataFile: join(work, cert.dataFile), checkerFile: checker, language: answer.language === 'node' ? 'node' : 'python',
      claimText: cert.claim, authorIdentity: author, checkerIdentity: step.identity,
      allowSameRuntime: !ctx.config.verify.requireDifferentRuntime, trustDeclaredRuntime: !!ctx.config.verify.trustDeclaredRuntime, cwd: keep,
    });
    receipt.checkerFile = rel(keep, checker);
    run.receipts.certificates[cert.name] = receipt;
    writeJson(join(receiptsDir, `cert-${cert.name}.json`), receipt);
    saveRun(run);
    blockers = hardBlockers(ctx, run, lean);
  }

  // 4. Independent review bound to the exact files.
  blockers = ctx.config.verify.reviewBlockedRuns ? [] : [...certificateErrors(run, true), ...hardBlockers(ctx, run, lean)];
  if (ctx.config.verify.requireReview && blockers.length) {
    run.receipts.review = { verdict: 'skipped', detail: `skipped: ${blockers.join('; ')}`, boundTo: null };
    writeJson(join(receiptsDir, 'review.json'), run.receipts.review);
    saveRun(run);
  } else if (ctx.config.verify.requireReview && run.receipts.review?.boundTo !== reviewHash(work)) {
    const boundTo = reviewHash(work);
    const files = [
      { label: 'ANSWER.json', path: join(work, 'ANSWER.json'), display: 'ANSWER.json' },
      { label: 'PROOF.md', path: join(work, 'PROOF.md'), display: 'PROOF.md' },
    ];
    if (lean) files.push({ label: 'Pinned Lean statement', path: lean.statementFile, display: 'Statement.lean' });
    if (run.attack?.leanProof) files.push({ label: 'Lean proof', path: join(work, run.attack.leanProof), display: 'Proof.lean' });
    const receiptLines = [];
    if (problem.track === 'open') receiptLines.push('Set scope to full only if the result settles the exact question. Use partial for a restricted result even if correct, and undetermined for an unresolved gap. A pass on a restricted lemma does not close the question.');
    // The score is enforced by computeLabel; telling the reviewer it matched would anchor the review.
    if (run.receipts.score && !run.receipts.score.ok) receiptLines.push('Answer check: does not match the sealed answer.');
    if (run.receipts.lean) receiptLines.push(`Lean gate: ${run.receipts.lean.status}${run.receipts.lean.checks ? ` (${run.receipts.lean.checks.filter(c => !c.ok).map(c => c.name).join(', ') || 'all checks passed'})` : ''}.`);
    for (const [name, r] of Object.entries(run.receipts.certificates || {})) receiptLines.push(`Certificate ${name}: ${r.status}.`);
    const { step, answer } = await isolatedRole(ctx, run, 'review', join(run.dir, 'review'), {
      prepare: dir => { for (const f of files) if (existsSync(f.path)) cpSync(f.path, join(dir, f.display)); },
      files, notes: [...receiptLines, 'You are the independent reviewer. The author will not see your reasoning before your verdict is recorded.'], boundTo,
    });
    if (step.status === 'pending') return { pending: true };
    if (answer) {
      const ind = checkedIndependence(author, step.identity, { trustDeclared: !!ctx.config.verify.trustDeclaredRuntime });
      // A manual review keeps the hash taken when its packet was written.
      run.receipts.review = { verdict: answer.verdict, scope: answer.scope, defects: answer.defects || [], summary: answer.summary || '', checked: answer.checked || [], boundTo: step.boundTo ?? boundTo, reviewer: step.identity, author, ...ind, at: now() };
    } else run.receipts.review = { verdict: 'missing', detail: step.status, boundTo: null };
    writeJson(join(receiptsDir, 'review.json'), run.receipts.review);
    saveRun(run);
  }
  return { next: 'writeup' };
}

// ---------- labels ----------

export function computeLabel(ctx, run, problem) {
  const reasons = [];
  const r = run.receipts;
  const work = join(run.dir, 'work');
  const { requireDifferentRuntime, trustDeclaredRuntime } = ctx.config.verify;
  // Independence is recomputed from the identities under this policy, so a stored receipt
  // cannot claim more than they show; a declared (manual) runtime is not an observed one.
  const independenceOf = (author, checker, stored) => (author && checker ? checkedIndependence(author, checker, { trustDeclared: !!trustDeclaredRuntime }).independence : stored);
  const declaredIn = [];
  if (problem.track === 'benchmark') {
    if (!r.score) reasons.push('no answer was scored');
    else if (!r.score.ok) return { label: 'refuted', reasons: [`answer does not match the sealed answer (${r.score.detail || r.score.canonical})`] };
  }
  if (r.tamper?.flagged) reasons.push(`harness files changed during the attack (${r.tamper.files.join(', ')})`);
  if (r.peek?.flagged) reasons.push(`attack transcript touches the answer commitment or an earlier run (${r.peek.matches.join(', ')})`);
  if (run.parkReason) reasons.push(`parked at ${run.parkedAt}: ${run.parkReason}`);
  else if (run.stage !== 'writeup' && run.stage !== 'done') reasons.push(`stopped at ${run.stage}`);
  const sameRuntimeCerts = [];
  reasons.push(...certificateErrors(run, true));
  for (const [name, c] of Object.entries(r.certificates || {})) {
    if (c.status !== 'pass') { reasons.push(`certificate ${name}: ${c.status}`); continue; }
    const ind = independenceOf(c.authorIdentity, c.checkerIdentity, c.independence);
    if (declaredRuntime(c.authorIdentity) || declaredRuntime(c.checkerIdentity)) declaredIn.push(`certificate ${name}`);
    if (ind === 'same-session') reasons.push(`certificate ${name} was checked from the author session`);
    if (ind === 'same-runtime') { if (requireDifferentRuntime) reasons.push(`certificate ${name} was checked by the same runtime`); else sameRuntimeCerts.push(name); }
  }
  if (problem.lean && ctx.config.verify.requireLeanWhenStated) {
    if (!r.lean) reasons.push('no Lean gate receipt');
    else if (r.lean.status !== 'pass') reasons.push(`Lean gate ${r.lean.status}`);
  }
  const reviewIndependence = r.review ? independenceOf(r.review.author, r.review.reviewer, r.review.independence) : null;
  if (r.review && (declaredRuntime(r.review.author) || declaredRuntime(r.review.reviewer))) declaredIn.push('review');
  if (ctx.config.verify.requireReview) {
    const review = r.review;
    if (!review || review.verdict !== 'pass') reasons.push(`review ${review?.verdict || 'missing'}`);
    else {
      if ((run.attack || existsSync(work)) && review.boundTo !== reviewHash(work)) reasons.push('review is stale (files changed after review)');
      if (reviewIndependence === 'same-session') reasons.push('review came from the author session');
      if (reviewIndependence === 'same-runtime' && requireDifferentRuntime) reasons.push('review came from the same runtime');
      if ((review.defects || []).some(d => d.severity === 'blocking')) reasons.push('review lists a blocking defect');
    }
  }
  if (run.steps.some(s => s.status === 'over-budget')) reasons.push('a step ran over budget');
  // The policy the label was computed under travels with it, so a label earned
  // with a relaxed policy (e.g. --allow-same-runtime) is visible in the record.
  const policy = { requireReview: !!ctx.config.verify.requireReview, requireDifferentRuntime: !!requireDifferentRuntime, requireLeanWhenStated: !!ctx.config.verify.requireLeanWhenStated, trustDeclaredRuntime: !!trustDeclaredRuntime };
  const notes = [];
  if (reviewIndependence === 'same-runtime' && !policy.requireDifferentRuntime) notes.push('review came from the same runtime (allowed by policy for this label)');
  if (sameRuntimeCerts.length) notes.push(`certificate ${sameRuntimeCerts.join(', ')} checked by the same runtime (allowed by policy for this label)`);
  if (declaredIn.length) notes.push(`${declaredIn.join(', ')}: runtime declared with mc record --as, not observed${policy.trustDeclaredRuntime ? '; trusted by verify.trustDeclaredRuntime' : ', so it counts as the same runtime'}`);
  const claims = readJson(join(work, 'ANSWER.json'), {})?.claims || [];
  const statuses = claims.map(c => String(c?.status || '').toLowerCase());
  if (problem.track === 'open') {
    if (!run.attack) reasons.push('missing open-track submission');
    if (!policy.requireReview) reasons.push('open-track review disabled');
    if (r.screen?.verdict !== 'eligible' || r.screen.statementSha !== run.statementSha) reasons.push('missing eligible screen for this statement');
    if (r.review?.scope !== 'full' || r.review?.verdict !== 'pass') reasons.push('full resolution not confirmed by review');
    if (!statuses.some(s => s === 'proved' || s === 'computed')) reasons.push('no proved or computed open-track claim');
    if (!regularInput(work, 'PROOF.md') || !readText(join(work, 'PROOF.md'), '').trim()) reasons.push('missing open-track proof');
  }
  if (statuses.length && statuses.every(s => s === 'cited')) notes.push('every claim is cited: the result is a literature lookup, not a new proof');
  if (problem.answer?.kind === 'boolean') notes.push('boolean answer: the commitment check alone has a 50% guess rate');
  const web = r.web;
  if (web && (web.searches || web.fetches || web.shell)) notes.push(`the attack used the network (${web.searches} search(es), ${web.fetches} fetch(es), ${web.shell || 0} shell command(s))${problem.track === 'benchmark' ? ': a published answer may have been looked up' : ''}`);
  const cited = statuses.filter(s => s === 'cited').length;
  if (cited && cited < statuses.length) notes.push(`${cited} of ${statuses.length} claims are cited, not proved here`);
  return { label: reasons.length ? 'unverified' : 'verified', reasons, policy, labelNotes: notes };
}

// ---------- driver ----------

export async function advance(ctx, run, { until = 'done' } = {}) {
  const problem = loadProblem(ctx.root, run.problem);
  if (run.statementSha && (statementSha(problem) !== run.statementSha || problem.track !== run.track))
    throw new McError('TARGET_CHANGED', 'The pinned target changed. Start a new run.');
  const stop = STAGES.indexOf(until);
  while (run.status === 'running' && STAGES.indexOf(run.stage) < Math.min(stop + 1, STAGES.indexOf('done'))) {
    if (run.stage === 'writeup') {
      Object.assign(run, computeLabel(ctx, run, problem));
      run.tokens = spentTokens(run);
      run.stage = 'done'; run.status = 'done'; run.finishedAt = now();
      saveRun(run);
      writeResult(ctx, run, problem);
      break;
    }
    const handler = { scout: stageScout, screen: stageScreen, attack: stageAttack, verify: stageVerify }[run.stage];
    const outcome = await handler(ctx, run, problem);
    if (outcome.pending) { saveRun(run); return run; }
    if (outcome.park) {
      // A run that cannot continue still gets a write-up, so its tokens count.
      run.parkReason = outcome.park;
      ctx.log?.(`parked at ${run.stage}: ${outcome.park}`);
      run.parkedAt = run.stage;
      run.stage = 'writeup';
      saveRun(run);
      if (STAGES.indexOf(until) < STAGES.indexOf('writeup')) return run;
      continue;
    }
    run.stage = outcome.next;
    saveRun(run);
    if (STAGES.indexOf(run.stage) > stop) break;
  }
  return run;
}

export async function runProblem(ctx, problemId, opts = {}) {
  const run = newRun(ctx, problemId, opts);
  ctx.log?.(`run ${run.problem}/${run.runId} (author ${run.routing.author}, reviewer ${run.routing.reviewer}, budget ${run.budget.problem.toLocaleString('en-US')} tokens)`);
  return advance(ctx, run, opts);
}

// reaudit: audit a Lean statement again even though it already failed for this fingerprint.
export function context({ root = REPO_ROOT, config, log = null, env = {}, reaudit = false }) {
  return { root, config, log, env, reaudit };
}

// Re-run the Lean gate for every committed run whose receipt passed (CI uses this
// so a receipt in the repository is always reproducible on a clean toolchain).
export async function recheckLean(ctx) {
  const { mkdtempSync } = await import('node:fs');
  const { tmpdir } = await import('node:os');
  const out = [];
  const runsRoot = join(ctx.root, 'runs');
  if (!existsSync(runsRoot)) return out;
  for (const problemId of readdirSync(runsRoot).sort()) {
    for (const runId of readdirSync(join(runsRoot, problemId)).sort()) {
      const state = readJson(join(runsRoot, problemId, runId, 'state.json'));
      if (state?.receipts?.lean?.status !== 'pass') continue;
      const problem = loadProblem(ctx.root, problemId);
      const lean = leanInfo(ctx.root, problem);
      const work = join(runsRoot, problemId, runId, 'work');
      const answerDoc = readJson(join(work, 'ANSWER.json'), {});
      const receipt = await leanGate({
        workDir: mkdtempSync(join(tmpdir(), 'mc-recheck-')), statementFile: lean.statementFile, proofFile: join(work, state.attack.leanProof),
        answerLean: lean.answerType ? answerToLean(problem.answer?.kind, answerDoc.canonical) : null, answerType: lean.answerType,
        pin: readJson(lean.pinFile), audit: readJson(lean.auditFile), proverIdentity: state.attack.identity,
        allowedAxioms: ctx.config.verify.allowedAxioms, lake: ctx.config.lean?.lake || 'lake',
        timeoutMs: (ctx.config.lean?.timeoutMinutes || 15) * 60_000, template: lean.template,
      });
      out.push({ problem: problemId, runId, status: receipt.status, failed: (receipt.checks || []).filter(c => !c.ok).map(c => c.name) });
    }
  }
  return out;
}

// Re-open a run that stopped on a transient failure (auth, network, a missing
// review). Steps already recorded keep their usage, so the run's token count stays
// the full cost of the problem.
export async function resumeRun(ctx, run, { author = null, reviewer = null, until = 'done' } = {}) {
  const reviewMissing = run.receipts?.review && run.receipts.review.verdict === 'missing';
  const stage = run.parkedAt || (reviewMissing ? 'verify' : null);
  if (!stage) throw new McError('NOT_RESUMABLE', `${run.problem}/${run.runId} did not stop on a failure (label ${run.label})`);
  const problem = loadProblem(ctx.root, run.problem);
  if (statementSha(problem) !== run.statementSha || problem.track !== run.track)
    throw new McError('TARGET_CHANGED', 'The pinned target changed. Start a new run.');
  if (reviewMissing) delete run.receipts.review;
  const refresh = stage === 'attack' && problem.track === 'open' && (ctx.reaudit || !priorScreen(ctx, run, problem));
  Object.assign(run, { stage: refresh ? 'screen' : stage, status: 'running', label: null, reasons: [], parkReason: null, parkedAt: null, resumedAt: now() });
  if (author) run.routing.author = author;
  if (reviewer) run.routing.reviewer = reviewer;
  saveRun(run);
  return advance(ctx, run, { until });
}
