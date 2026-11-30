// Lean gate. A proof passes only if, at the template's pinned toolchain:
//   the statement is scanned, unchanged since it was pinned, and audited by someone
//   other than the prover; the proof is free of escape hatches; a fresh project with
//   a gate-written Check.lean builds; and `#print axioms mc_check` lists only allowed
//   axioms. Check.lean is the contract:
//     import Statement
//     import Proof
//     theorem mc_check : MC.Claim <answer-term> := MCProof.main
//     #print axioms mc_check
// Nothing is built unless both source scans are clean, because elaboration can run
// code. Proofs may not declare global instances (they would change how the answer
// term in Check.lean elaborates). Axioms are read from `lean --json Check.lean`, so
// output printed while building Proof.lean cannot be mistaken for them.
import { spawn, spawnSync } from 'node:child_process';
import { copyFileSync, existsSync, readdirSync, rmSync, statSync } from 'node:fs';
import { join, resolve } from 'node:path';
import { McError, REPO_ROOT, ensureDir, now, readText, sha256, writeText } from './util.mjs';

export const DEFAULT_AXIOMS = ['propext', 'Classical.choice', 'Quot.sound'];
export const TEMPLATES = { core: join(REPO_ROOT, 'templates', 'lean'), mathlib: join(REPO_ROOT, 'templates', 'lean-mathlib') };
export const CHECK_NAMES = ['lake', 'statement-scan', 'fingerprint', 'audit', 'proof-scan', 'build', 'axioms'];

const MARKER = '.mc-lean-gate';
const ATTRS = '(?:@\\[[^\\]\\n]*\\][ \\t]*)*';
const MODIFIERS = '(?:(?:private|protected|noncomputable|partial|nonrec|unsafe|public|meta)[ \\t]+)*';
const DECL = new RegExp(`^[ \\t]*${ATTRS}${MODIFIERS}(def|abbrev|theorem|lemma|instance|structure|inductive|class|opaque|axiom|example)\\b[ \\t]*([^\\s:({\\[]*)`);

// Error rules for both files, matched against code with comments and strings blanked.
export const SOURCE_RULES = [
  { rule: 'sorry', pattern: /\bsorry\b/ },
  { rule: 'admit', pattern: /\badmit\b/ },
  { rule: 'axiom-declaration', pattern: /^[ \t]*(?:@\[[^\]\n]*\]\s*)*(?:(?:private|protected|noncomputable|unsafe)\s+)*axiom\s/m },
  { rule: 'native-decide', pattern: /\bnative_decide\b|\bdecide\s*\+native\b|\bofReduce(?:Bool|Nat)\b|\btrustCompiler\b/ },
  { rule: 'implemented-by', pattern: /\bimplemented_by\b|\bextern\b/ },
  { rule: 'unsafe', pattern: /\bunsafe\b/ },
  { rule: 'skip-kernel', pattern: /debug\.skipKernelTC|Kernel\.(?:enableDiag|skip)/ },
  { rule: 'exit-command', pattern: /^[ \t]*#exit\b/m },
  // Code that runs during elaboration could rewrite Check.lean or forge output.
  { rule: 'run-code', pattern: /#eval\b|\brun_(?:cmd|elab|meta|tac)\b|\b(?:builtin_)?initialize\b/ },
  // Custom syntax could change how the gate's own Check.lean parses.
  { rule: 'syntax-extension', pattern: /^[ \t]*(?:@\[[^\]\n]*\]\s*)*(?:(?:local|scoped)\s+)?(?:macro_rules|macro|syntax|declare_syntax_cat|elab_rules|elab|notation3|notation|infixl|infixr|infix|prefix|postfix|simproc|dsimproc)\b/m },
  { rule: 'meta-attribute', pattern: /(?:@|\battribute\s*)\[[^\]]*\b(?:init|builtin_\w+|(?!elab_as_elim\b|elab_without_expected_type\b)\w*elab\w*|tactic|macro|delab|app_unexpander|env_extension|simproc|dsimproc|command_parser)\b/ }
];

// Extra rules for proof files. A proof's instances stay active in Check.lean, so
// `instance : OfNat Nat 9 := ⟨8⟩` would let a proof of `MC.Claim 8` pass as the
// answer 9. Proofs may use local instances (haveI, letI) only.
export const PROOF_RULES = [
  { rule: 'instance', pattern: /\binstance\b|\bdefault_instance\b|\bunif_hint\b/ }
];

// Lean lexer pass: comments become spaces (newlines kept, so lengths and line numbers
// match the source); strings are blanked unless keepStrings. It follows Lean's own
// tokenizer where a mismatch could hide code: identifiers (isIdFirst/isIdRest, so `x'`
// is a name but `1'"'` is a number then a char), «guillemet» names, numbers, raw
// strings r#"..."#, char literals, nested block comments, and the `/--` doc opener.
// A string containing `{` might be interpolated (s!, m!, throwError), where Lean
// lexes the braces as code, so scans report it ('string-brace') instead of guessing.
const isLetterLike = cp => (cp >= 0x3b1 && cp <= 0x3c9 && cp !== 0x3bb) || (cp >= 0x391 && cp <= 0x3a9 && cp !== 0x3a0 && cp !== 0x3a3)
  || (cp >= 0x3ca && cp <= 0x3fb) || (cp >= 0x1f00 && cp <= 0x1ffe) || (cp >= 0x2100 && cp <= 0x214f) || (cp >= 0x1d49c && cp <= 0x1d59f);
const isSubAlnum = cp => (cp >= 0x2080 && cp <= 0x2089) || (cp >= 0x2090 && cp <= 0x209c) || (cp >= 0x1d62 && cp <= 0x1d6a);
const isIdFirst = cp => (cp >= 65 && cp <= 90) || (cp >= 97 && cp <= 122) || cp === 95 || isLetterLike(cp);
const isIdRest = cp => isIdFirst(cp) || (cp >= 48 && cp <= 57) || cp === 39 || cp === 33 || cp === 63 || isSubAlnum(cp);
const NUMBER = /^(?:0[xX][0-9a-fA-F]+|0[bB][01]+|0[oO][0-7]+|[0-9]+(?:\.[0-9]+)?(?:[eE][+-]?[0-9]+)?)/;

function lex(source, keepStrings) {
  let out = '', i = 0;
  const n = source.length, braces = [];
  const blank = text => text.replace(/[^\n]/g, ' ');
  const stop = () => ({ code: out + blank(source.slice(i)), unterminated: true, braces });
  while (i < n) {
    const c = source[i], two = source.slice(i, i + 2), cp = source.codePointAt(i);
    if (two === '--') {
      const end = source.indexOf('\n', i);
      const to = end === -1 ? n : end;
      out += blank(source.slice(i, to)); i = to; continue;
    }
    if (two === '/-') {
      let depth = 1, j = i + (source[i + 2] === '-' || source[i + 2] === '!' ? 3 : 2);
      while (j < n && depth) {
        const pair = source.slice(j, j + 2);
        if (pair === '/-') { depth++; j += 2; } else if (pair === '-/') { depth--; j += 2; } else j++;
      }
      if (depth) return stop();
      out += blank(source.slice(i, j)); i = j; continue;
    }
    if (c === '«') {
      const end = source.indexOf('»', i + 1);
      if (end === -1) return stop();
      out += source.slice(i, end + 1); i = end + 1; continue;
    }
    const raw = c === 'r' ? source.slice(i, i + 260).match(/^r(#*)"/) : null;
    if (raw) {
      const close = '"' + raw[1], start = i + raw[0].length, end = source.indexOf(close, start);
      if (end === -1) return stop();
      const body = source.slice(start, end);
      out += raw[0] + (keepStrings ? body : blank(body)) + close; i = end + close.length; continue;
    }
    if (isIdFirst(cp)) {
      let j = i;
      while (j < n && isIdRest(source.codePointAt(j))) j += source.codePointAt(j) > 0xffff ? 2 : 1;
      out += source.slice(i, j); i = j; continue;
    }
    if (cp >= 48 && cp <= 57) { const number = source.slice(i, i + 400).match(NUMBER)[0]; out += number; i += number.length; continue; }
    if (c === '"') {
      let j = i + 1;
      while (j < n && source[j] !== '"') j += source[j] === '\\' ? 2 : 1;
      if (j >= n) return stop();
      const body = source.slice(i + 1, j);
      if (body.includes('{')) braces.push(i);
      out += '"' + (keepStrings ? body : blank(body)) + '"'; i = j + 1; continue;
    }
    if (c === "'") {
      const literal = source.slice(i, i + 12).match(/^'(?:\\(?:x[0-9a-fA-F]{2}|u[0-9a-fA-F]{4}|.)|[^\\'\n])'/u);
      if (literal) { out += keepStrings ? literal[0] : `'${blank(literal[0].slice(1, -1))}'`; i += literal[0].length; continue; }
    }
    out += c; i++;
  }
  return { code: out, unterminated: false, braces };
}

export const stripComments = (source, { keepStrings = false } = {}) => lex(String(source), keepStrings).code;

// Comment-free source with blank lines dropped, trailing whitespace removed and runs
// of spaces between tokens collapsed. Leading indentation is kept, because Lean
// layout is column-sensitive. Strings are kept, so a changed literal changes the hash.
export function normaliseLean(text) {
  return stripComments(String(text).replace(/\r\n?/g, '\n'), { keepStrings: true })
    .split('\n')
    .map(line => line.replace(/(\S)[ \t]+/g, '$1 ').replace(/[ \t]+$/, ''))
    .filter(line => line.trim())
    .join('\n');
}

export function statementFingerprint(statementText, toolchain) {
  return `sha256:${sha256(`toolchain ${String(toolchain ?? '').trim()}\n${normaliseLean(statementText)}\n`)}`;
}

export function templateToolchain(template = 'core') {
  const dir = TEMPLATES[template];
  if (!dir) throw new McError('LEAN_CONFIG', `Unknown Lean template "${template}" (use core or mathlib)`);
  const text = readText(join(dir, 'lean-toolchain'));
  if (!text?.trim()) throw new McError('LEAN_CONFIG', `${dir}/lean-toolchain is missing`);
  return text.trim();
}

function ruleFindings(code, text, ruleSet = SOURCE_RULES) {
  const lines = text.split('\n');
  const out = [];
  for (const { rule, pattern } of ruleSet) {
    const global = new RegExp(pattern.source, pattern.flags.includes('g') ? pattern.flags : `${pattern.flags}g`);
    for (const match of code.matchAll(global)) {
      const line = code.slice(0, match.index + Math.max(match[0].length - 1, 0)).split('\n').length;
      out.push({ rule, line, text: (lines[line - 1] || '').trim().slice(0, 160) });
    }
  }
  return out;
}

// Named declarations with the namespace they land in (approximate scope tracking:
// namespace/section/mutual push, end pops). Lean's own build is the final word.
function declarations(code) {
  const scopes = [], decls = [];
  code.split('\n').forEach((raw, index) => {
    let match;
    if ((match = raw.match(/^[ \t]*namespace[ \t]+(\S+)/))) { scopes.push(match[1].replace(/^_root_\./, '').split('.')); return; }
    if (/^[ \t]*(?:(?:noncomputable|public)[ \t]+)*section\b/.test(raw) || /^[ \t]*mutual\b/.test(raw)) { scopes.push([]); return; }
    if (/^[ \t]*end\b/.test(raw)) { scopes.pop(); return; }
    if ((match = raw.match(DECL))) {
      const [, kind, name] = match;
      const namespace = scopes.flat().join('.');
      const full = !name ? null : name.startsWith('_root_.') ? name.slice(7) : namespace ? `${namespace}.${name}` : name;
      decls.push({ line: index + 1, kind, name: name || null, full, namespace });
    }
  });
  return decls;
}

const inMC = name => name === 'MC' || name.startsWith('MC.');
const lineOf = (text, line) => (text.split('\n')[line - 1] || '').trim().slice(0, 160);

function commonFindings(text) {
  const { code, unterminated, braces } = lex(text, false);
  const findings = ruleFindings(code, text);
  if (unterminated) findings.push({ rule: 'unterminated', line: null, text: 'unterminated comment, string or «name»' });
  for (const index of braces) {
    const line = text.slice(0, index).split('\n').length;
    findings.push({ rule: 'string-brace', line, text: lineOf(text, line) });
  }
  return { code, findings };
}

/** Problems with a statement file: it must define Claim in namespace MC and prove nothing. */
export function scanStatement(text) {
  if (typeof text !== 'string') return [{ rule: 'unreadable', line: null, text: 'statement text is missing' }];
  const { code, findings } = commonFindings(text);
  const decls = declarations(code);
  for (const decl of decls) {
    if (['theorem', 'lemma', 'example'].includes(decl.kind)) findings.push({ rule: 'theorem', line: decl.line, text: lineOf(text, decl.line) });
    else if (!inMC(decl.full ?? decl.namespace)) findings.push({ rule: 'outside-namespace', line: decl.line, text: lineOf(text, decl.line) });
  }
  if (!decls.some(decl => ['def', 'abbrev'].includes(decl.kind) && decl.full === 'MC.Claim')) {
    findings.push({ rule: 'claim-missing', line: null, text: 'define `def Claim` (a Prop, or a function of the answer) inside `namespace MC`' });
  }
  return findings;
}

/** Violations in a proof file, as { rule, line, text }. */
export function scanProof(text) {
  if (typeof text !== 'string') return [{ rule: 'unreadable', line: null, text: 'proof text is missing' }];
  const { code, findings } = commonFindings(text);
  findings.push(...ruleFindings(code, text, PROOF_RULES));
  if (!/^[ \t]*import[ \t]+Statement[ \t]*$/m.test(code)) findings.push({ rule: 'missing-import', line: null, text: 'the proof must `import Statement`' });
  code.split('\n').forEach((raw, index) => {
    if (/^[ \t]*namespace[ \t]+(?:_root_\.)?MC(?:\.|\s|$)/.test(raw)) findings.push({ rule: 'mc-namespace', line: index + 1, text: lineOf(text, index + 1) });
    if (/^[ \t]*export\b/.test(raw)) findings.push({ rule: 'export', line: index + 1, text: lineOf(text, index + 1) });
  });
  const decls = declarations(code);
  for (const decl of decls) {
    if (decl.full && /(?:^|\.)Claim$/.test(decl.full)) findings.push({ rule: 'claim-redefinition', line: decl.line, text: lineOf(text, decl.line) });
    else if (inMC(decl.full ?? decl.namespace)) findings.push({ rule: 'mc-namespace', line: decl.line, text: lineOf(text, decl.line) });
  }
  if (!decls.some(decl => decl.full === 'MCProof.main' && ['theorem', 'lemma', 'def', 'abbrev'].includes(decl.kind))) {
    findings.push({ rule: 'main-missing', line: null, text: 'declare `theorem main` inside `namespace MCProof`' });
  }
  return findings;
}

function balanced(text) {
  const stack = [];
  for (const ch of text) {
    if (ch === '(' || ch === '[') stack.push(ch);
    else if (ch === ')' || ch === ']') { if (stack.pop() !== (ch === ')' ? '(' : '[')) return false; }
  }
  return !stack.length;
}

/**
 * `(<answerLean> : <answerType>)`, or null for a Prop-valued Claim. answerLean may only
 * contain digits, minus signs (directly before a digit), commas, spaces, brackets,
 * parentheses and the words true/false; answerType only identifiers, dots, spaces,
 * parentheses and ×. Anything else throws LEAN_ANSWER.
 */
export function answerTerm(answerLean, answerType) {
  const bad = message => new McError('LEAN_ANSWER', message);
  if (answerLean === null || answerLean === undefined) {
    if (answerType) throw bad(`answerType ${answerType} is set but answerLean is missing`);
    return null;
  }
  const value = String(answerLean).trim();
  if (!value || value.length > 4096) throw bad('answerLean must be 1 to 4096 characters');
  const residue = value.replace(/\b(?:true|false)\b/g, '');
  if (!/^[0-9, \-[\]()]*$/.test(residue)) throw bad(`answerLean ${JSON.stringify(value.slice(0, 80))} has characters outside the whitelist (digits, minus, commas, spaces, brackets, parentheses, true, false)`);
  if (value.replace(/(^|[ ([,])-(?=\d)/g, '$1').includes('-')) throw bad('a minus sign in answerLean must directly precede a digit and start a number');
  if (!balanced(value)) throw bad('answerLean has unbalanced brackets or parentheses');
  const type = String(answerType ?? '').trim();
  if (!type) throw bad('answerLean needs an answerType');
  if (type.length > 200 || !/^[A-Za-z(][A-Za-z0-9_. ()×]*$/.test(type) || !balanced(type)) throw bad(`answerType ${JSON.stringify(type.slice(0, 80))} is not a plain type expression`);
  return `(${value} : ${type})`;
}

export const checkSource = term => `import Statement\nimport Proof\n\ntheorem mc_check : MC.Claim${term ? ` ${term}` : ''} := MCProof.main\n\n#print axioms mc_check\n`;
const PRINT_LINE = 6;

export function leanAvailable(lake = 'lake') {
  try { return spawnSync(lake, ['--version'], { stdio: 'ignore', timeout: 60_000 }).status === 0; } catch { return false; }
}

function run(command, args, { cwd, timeoutMs }) {
  return new Promise(done => {
    let child;
    try { child = spawn(command, args, { cwd, detached: true, stdio: ['ignore', 'pipe', 'pipe'] }); }
    catch (error) { done({ code: null, error: error.message, output: '' }); return; }
    const chunks = [];
    let bytes = 0, timedOut = false;
    const capture = chunk => { bytes += chunk.length; if (bytes <= 8 << 20) chunks.push(chunk); };
    child.stdout.on('data', capture);
    child.stderr.on('data', capture);
    const timer = setTimeout(() => {
      timedOut = true;
      try { process.kill(-child.pid, 'SIGKILL'); } catch { child.kill('SIGKILL'); }
    }, Math.max(1000, timeoutMs));
    const output = () => Buffer.concat(chunks).toString('utf8');
    child.once('error', error => { clearTimeout(timer); done({ code: null, error: error.message, output: output() }); });
    child.once('close', (code, signal) => { clearTimeout(timer); done({ code, signal, timedOut, output: output() }); });
  });
}

// The directory must be empty, or one this gate made before (marker file). Everything
// except .lake/packages (dependency cache) is removed, so no stale build output,
// lakefile.lean or manifest can influence the result.
function freshProject(workDir, templateDir) {
  const root = resolve(workDir);
  if (existsSync(root)) {
    if (!statSync(root).isDirectory()) throw new McError('LEAN_WORKDIR', `${root} is not a directory`);
    const entries = readdirSync(root);
    if (entries.length && !entries.includes(MARKER)) throw new McError('LEAN_WORKDIR', `${root} is not empty and was not created by the Lean gate`);
    for (const name of entries) {
      const path = join(root, name);
      if (name === '.lake' && statSync(path).isDirectory()) {
        for (const inner of readdirSync(path)) if (inner !== 'packages') rmSync(join(path, inner), { recursive: true, force: true });
      } else if (name !== MARKER) rmSync(path, { recursive: true, force: true });
    }
  }
  ensureDir(root);
  writeText(join(root, MARKER), 'Owned by the math-commons Lean gate: wiped (except .lake/packages) on every run.\n');
  for (const name of readdirSync(templateDir)) {
    if (statSync(join(templateDir, name)).isFile()) copyFileSync(join(templateDir, name), join(root, name));
  }
  return root;
}

function jsonMessages(output) {
  const out = [];
  for (const line of output.split('\n')) {
    if (!line.startsWith('{')) continue;
    try { const message = JSON.parse(line); if (message && typeof message.severity === 'string') out.push(message); } catch { /* not a message */ }
  }
  return out;
}

function readAxioms(messages) {
  for (const message of messages) {
    if (message.severity !== 'information' || message.pos?.line !== PRINT_LINE || typeof message.data !== 'string') continue;
    const data = message.data.trim();
    if (data === "'mc_check' does not depend on any axioms") return [];
    const match = data.match(/^'mc_check' depends on axioms: \[([\s\S]*)\]$/);
    if (match) return match[1].split(',').map(name => name.trim()).filter(Boolean);
  }
  return null;
}

const tail = (text, lines = 40) => String(text || '').trimEnd().split('\n').slice(-lines).join('\n');
const describe = list => list.map(item => (item.line ? `${item.rule} at line ${item.line}: ${item.text}` : `${item.rule}: ${item.text}`)).join('; ');
const prefixed = hex => `sha256:${hex}`;

function auditVerdict(audit, fingerprint, proverIdentity) {
  if (!audit || typeof audit !== 'object') return [false, 'no statement audit receipt'];
  if (audit.verdict !== 'pass') return [false, `audit verdict is ${JSON.stringify(audit.verdict ?? null)}, not "pass"`];
  if (!fingerprint || audit.fingerprint !== fingerprint) return [false, `audit is bound to ${audit.fingerprint ?? 'no fingerprint'}, not the current statement ${fingerprint}`];
  const auditor = String(audit.identity ?? '').trim();
  const prover = String(proverIdentity ?? '').trim();
  if (!auditor) return [false, 'audit has no identity'];
  if (!prover) return [false, 'prover identity is missing, so audit independence cannot be checked'];
  if (auditor === prover) return [false, `audit was issued by the prover itself (${auditor})`];
  return [true, `audited by ${auditor}; prover is ${prover}`];
}

/**
 * Run the Lean gate. workDir layout after a build: lean-toolchain, lakefile.toml (from
 * the template), Statement.lean, Proof.lean, Check.lean, .lake/. Never throws for a bad
 * proof or statement (those fail checks); throws McError for bad configuration.
 */
export async function leanGate({
  workDir, statementFile, proofFile, answerLean = null, answerType = null, pin = null, audit = null, proverIdentity = null,
  allowedAxioms = DEFAULT_AXIOMS, lake = 'lake', timeoutMs = 600000, template = 'core'
} = {}) {
  if (!workDir || !statementFile || !proofFile) throw new McError('LEAN_CONFIG', 'leanGate needs workDir, statementFile and proofFile');
  const toolchain = templateToolchain(template);
  const deadline = Date.now() + timeoutMs;
  const remaining = () => deadline - Date.now();
  const checks = [];
  const check = (name, ok, detail) => { checks.push({ name, ok: Boolean(ok), detail }); return Boolean(ok); };
  const statementText = readText(statementFile);
  const proofText = readText(proofFile);
  const fingerprint = statementText === null ? null : statementFingerprint(statementText, toolchain);
  const receipt = {
    status: 'fail', ok: false, checks, fingerprint,
    statementSha: statementText === null ? null : prefixed(sha256(statementText)),
    proofSha: proofText === null ? null : prefixed(sha256(proofText)),
    axioms: null, toolchain, template, answerTerm: null, logTail: '', checkedAt: null
  };

  const lakeOk = leanAvailable(lake);
  check('lake', lakeOk, lakeOk ? `${lake} is available` : `${lake} is not available; the Lean gate is skipped`);

  const statementProblems = statementText === null ? [{ rule: 'unreadable', line: null, text: `cannot read ${statementFile}` }] : scanStatement(statementText);
  check('statement-scan', !statementProblems.length, statementProblems.length ? describe(statementProblems) : 'Claim is defined in namespace MC; no theorems or escape hatches');

  const pinned = pin?.fingerprint ?? null;
  check('fingerprint', Boolean(fingerprint) && pinned === fingerprint,
    !pinned ? 'no pinned statement fingerprint' : !fingerprint ? 'statement unreadable'
      : pinned === fingerprint ? `statement matches pin ${pinned}` : `statement changed since it was pinned: now ${fingerprint}, pinned ${pinned}`);

  check('audit', ...auditVerdict(audit, fingerprint, proverIdentity));

  const proofViolations = proofText === null ? [{ rule: 'unreadable', line: null, text: `cannot read ${proofFile}` }] : scanProof(proofText);
  check('proof-scan', !proofViolations.length, proofViolations.length ? describe(proofViolations) : 'no escape hatches; imports Statement; declares MCProof.main');

  let term = null, termError = null;
  try { term = answerTerm(answerLean, answerType); } catch (error) { termError = error.message; }
  receipt.answerTerm = term;

  // Untrusted code is only built once both scans are clean.
  const blockers = [
    !lakeOk && 'lake is not available',
    statementProblems.length && 'statement scan failed',
    proofViolations.length && 'proof scan failed',
    termError && `answer term rejected: ${termError}`
  ].filter(Boolean);
  let axioms = null;
  if (blockers.length) {
    check('build', false, `not run: ${blockers.join('; ')}`);
  } else {
    const root = freshProject(workDir, TEMPLATES[template]);
    const written = { 'Statement.lean': statementText, 'Proof.lean': proofText, 'Check.lean': checkSource(term) };
    for (const [name, text] of Object.entries(written)) writeText(join(root, name), text);
    const frozen = Object.fromEntries(['Statement.lean', 'Proof.lean', 'Check.lean', 'lakefile.toml', 'lean-toolchain'].map(name => [name, sha256(readText(join(root, name)) ?? '')]));
    const drift = () => Object.entries(frozen).filter(([name, hash]) => sha256(readText(join(root, name)) ?? '') !== hash).map(([name]) => name);
    const logs = [];
    const failed = (result, what) => (result.timedOut ? `${what} timed out after ${timeoutMs} ms` : result.error ? `${what} could not start: ${result.error}` : `${what} failed (exit ${result.code ?? result.signal})`);
    if (template === 'mathlib') logs.push((await run(lake, ['exe', 'cache', 'get'], { cwd: root, timeoutMs: remaining() })).output);
    const build = await run(lake, ['build', 'Statement', 'Proof'], { cwd: root, timeoutMs: remaining() });
    logs.push(build.output);
    if (build.code !== 0) {
      const firstError = build.output.split('\n').find(line => /error/i.test(line));
      check('build', false, `${failed(build, 'lake build Statement Proof')}${firstError ? `: ${firstError.trim().slice(0, 300)}` : ''}`);
    } else if (drift().length) {
      check('build', false, `files changed during the build: ${drift().join(', ')}`);
    } else {
      const result = await run(lake, ['env', 'lean', '--json', 'Check.lean'], { cwd: root, timeoutMs: remaining() });
      logs.push(result.output);
      const messages = jsonMessages(result.output);
      const errors = messages.filter(message => message.severity === 'error');
      const changed = drift();
      if (result.code !== 0 || errors.length || changed.length) {
        const reason = changed.length ? `files changed during the check: ${changed.join(', ')}`
          : errors.length ? `Check.lean:${errors[0].pos?.line ?? '?'}: ${String(errors[0].data).trim().slice(0, 400)}` : failed(result, 'lean Check.lean');
        check('build', false, reason);
      } else {
        check('build', true, `built Statement and Proof; mc_check : MC.Claim${term ? ` ${term}` : ''} := MCProof.main elaborated`);
        axioms = readAxioms(messages);
      }
    }
    receipt.logTail = tail(logs.filter(Boolean).join('\n'));
  }

  if (!checks.at(-1).ok) check('axioms', false, 'not run: no successful build');
  else if (axioms === null) check('axioms', false, 'could not read the #print axioms output for mc_check');
  else {
    const extra = axioms.filter(axiom => !allowedAxioms.includes(axiom));
    check('axioms', !extra.length, extra.length ? `disallowed axioms: ${extra.join(', ')} (allowed: ${allowedAxioms.join(', ')})` : `axioms [${axioms.join(', ')}] are all allowed`);
  }
  receipt.axioms = axioms;
  receipt.status = !lakeOk ? 'skipped' : checks.every(item => item.ok) ? 'pass' : 'fail';
  receipt.ok = receipt.status === 'pass';
  receipt.checkedAt = now();
  return receipt;
}
