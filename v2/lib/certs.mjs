// Certificates: identity independence, an exactness lint for checker source,
// a checker runner with a timeout, and receipts bound to the data, checker and claim hashes.
import { spawn } from 'node:child_process';
import { existsSync, readFileSync } from 'node:fs';
import { dirname, resolve } from 'node:path';
import { McError, now, sha256 } from './util.mjs';

const LANGUAGES = ['python', 'node'];
const tag = data => `sha256:${sha256(data)}`;

// ---------- independence

function parseIdentity(identity) {
  if (typeof identity !== 'string') return null;
  const parts = identity.trim().toLowerCase().split(':');
  if (parts.length < 3) return null;
  const runtime = parts[0].trim(), session = parts.at(-1).trim();
  return runtime && session ? { runtime, session } : null;
}

// Identities are runtime:model:session (the model may itself contain colons).
// A missing or malformed identity counts as the same session: fail closed. One
// session tag is one session, whatever runtime names the two identities carry.
export function independence(identityA, identityB) {
  const a = parseIdentity(identityA), b = parseIdentity(identityB);
  if (!a || !b || a.session === b.session) return 'same-session';
  return a.runtime !== b.runtime ? 'different-runtime' : 'same-runtime';
}

// A manual step's identity is <declared>:manual:<session>: its runtime is whatever the
// operator declared (mc record --as), which the harness cannot observe.
export function declaredRuntime(identity) {
  const parts = typeof identity === 'string' ? identity.trim().toLowerCase().split(':') : [];
  return parts.length >= 3 && (parts[1] === 'manual' || parts[0] === 'manual') ? parts[0] : null;
}

// Independence of a checking step (review, cert-check) from the author. A runtime that
// was only declared never earns 'different-runtime' unless trustDeclared is set.
export function checkedIndependence(authorIdentity, checkerIdentity, { trustDeclared = false } = {}) {
  const ind = independence(authorIdentity, checkerIdentity);
  const declared = declaredRuntime(checkerIdentity), authorDeclared = declaredRuntime(authorIdentity);
  const out = { independence: ind };
  if (declared) out.declared = declared;
  if (authorDeclared) out.authorDeclared = authorDeclared;
  if (ind === 'different-runtime' && (declared || authorDeclared) && !trustDeclared) out.independence = 'same-runtime';
  return out;
}

// ---------- exactness lint

const JS_REGEX_KEYWORDS = new Set(['return', 'typeof', 'case', 'do', 'else', 'in', 'of', 'new', 'delete', 'void', 'throw', 'instanceof', 'yield', 'await']);

function regexCanStart(code) {
  let k = code.length - 1;
  while (k >= 0 && /\s/.test(code[k])) k--;
  if (k < 0 || /[(,=:[!&|?{};+\-*%<>~^]/.test(code[k])) return true;
  if (!/[\w$]/.test(code[k])) return false;
  let s = k;
  while (s > 0 && /[\w$]/.test(code[s - 1])) s--;
  return JS_REGEX_KEYWORDS.has(code.slice(s, k + 1));
}

// End index of the literal starting at i, or -1 when a "/" is not a regex after all.
function literalEnd(source, i, quote) {
  const n = source.length;
  let j = i + quote.length;
  if (quote === '/') {
    let inClass = false;
    for (; j < n; j++) {
      const c = source[j];
      if (c === '\\') { j++; continue; }
      if (c === '\n') return -1;
      if (inClass) { if (c === ']') inClass = false; continue; }
      if (c === '[') inClass = true;
      else if (c === '/') {
        j++;
        while (j < n && /[a-z]/i.test(source[j])) j++;
        return j;
      }
    }
    return -1;
  }
  while (j < n) {
    if (source[j] === '\\') { j += 2; continue; }
    if (source.startsWith(quote, j)) return j + quote.length;
    if (source[j] === '\n' && quote.length === 1 && quote !== '`') return j; // unterminated: stop at the line end
    j++;
  }
  return n;
}

const blank = text => text.replace(/[^\n]/g, ' ');

// Blank a literal's contents but keep interpolated code: ${...} in JS templates, {...} in f-strings.
function blankLiteral(body, interp) {
  if (!interp) return blank(body);
  let out = '', k = 0;
  while (k < body.length) {
    if (body[k] === '\\') { out += blank(body.slice(k, k + 2)); k += 2; continue; }
    if (interp === '{' && body.startsWith('{{', k)) { out += '  '; k += 2; continue; }
    if (body.startsWith(interp, k)) {
      let depth = 0, e = k + interp.length - 1;
      for (; e < body.length; e++) {
        if (body[e] === '{') depth++;
        else if (body[e] === '}' && --depth === 0) break;
      }
      out += body.slice(k, e + 1);
      k = e + 1;
      continue;
    }
    out += blank(body[k]);
    k++;
  }
  return out;
}

// Two views with the source's line structure: `bare` drops comments (strings kept, for
// module names in import/require strings); `code` also blanks string contents.
function views(source, python) {
  let bare = '', code = '', i = 0;
  while (i < source.length) {
    const ch = source[i], two = source.slice(i, i + 2);
    let stop = -1;
    if ((python && ch === '#') || (!python && two === '//')) {
      stop = source.indexOf('\n', i);
      if (stop < 0) stop = source.length;
    } else if (!python && two === '/*') {
      stop = source.indexOf('*/', i + 2);
      stop = stop < 0 ? source.length : stop + 2;
    }
    if (stop >= 0) {
      const pad = blank(source.slice(i, stop));
      bare += pad; code += pad; i = stop;
      continue;
    }
    let quote = null;
    if (ch === '"' || ch === "'" || (!python && ch === '`')) quote = python && source.startsWith(ch.repeat(3), i) ? ch.repeat(3) : ch;
    else if (!python && ch === '/' && regexCanStart(code)) quote = '/';
    const end = quote ? literalEnd(source, i, quote) : -1;
    if (end > i) {
      const text = source.slice(i, end);
      const prefix = python ? (/[A-Za-z_]\w*$/.exec(source.slice(Math.max(0, i - 16), i))?.[0] || '').toLowerCase() : '';
      const interp = quote === '`' ? '${' : ['f', 'rf', 'fr'].includes(prefix) ? '{' : null;
      bare += text; code += quote + blankLiteral(text.slice(quote.length), interp); i = end;
      continue;
    }
    bare += ch; code += ch; i++;
  }
  return { bare: bare.split('\n'), code: code.split('\n') };
}

const FLOAT_LITERAL = /(?<![\w$.])(?:\d[\d_]*\.[\d_]*(?:[eE][+-]?\d[\d_]*)?|\.\d[\d_]*(?:[eE][+-]?\d[\d_]*)?|\d[\d_]*[eE][+-]?\d[\d_]*)(?![\w$])/;
const PY_COMPLEX_LITERAL = /(?<![\w.])\d[\d_]*(?:\.[\d_]*)?[jJ](?!\w)/;
const PY_MATH_OK = new Set(['gcd', 'isqrt', 'comb', 'perm', 'factorial', 'prod', 'lcm']);
const PY_FLOAT_MODULES = new Set(['numpy', 'scipy', 'decimal', 'mpmath', 'cmath', 'statistics', 'pandas']);
const PY_NETWORK = new Set(['socket', 'ssl', 'urllib', 'urllib2', 'urllib3', 'requests', 'http', 'httplib', 'httpx', 'aiohttp',
  'ftplib', 'smtplib', 'poplib', 'imaplib', 'telnetlib', 'nntplib', 'xmlrpc', 'socketserver', 'webbrowser', 'websocket', 'websockets', 'paramiko', 'pycurl']);
const PY_SUBPROCESS = new Set(['subprocess', 'pty', 'commands']);
const PY_OS_SPAWN = /^(system|popen\w*|exec\w*|spawn\w*|fork\w*|posix_spawn\w*|startfile|\*)$/;
const PY_OS_SPAWN_CALL = /\bos\s*\.\s*(system|popen\w*|exec\w*|spawn\w*|fork\w*|posix_spawn\w*|startfile)\b/;
const PY_DYNAMIC = /(?<![\w.])(__import__|eval|exec)\s*\(/;

function lintPython({ code }, flag) {
  const mathNames = ['math'];
  const checkModule = (module, names, line) => {
    const top = module.replace(/^\.+/, '').split('.')[0];
    if (!top) return;
    if (PY_FLOAT_MODULES.has(top)) flag('float-module', line);
    if (PY_NETWORK.has(top)) flag('network', line);
    if (PY_SUBPROCESS.has(top)) flag('subprocess', line);
    if (top === 'importlib') flag('dynamic-code', line);
    if (top === 'math' && names.some(name => !PY_MATH_OK.has(name))) flag('float-function', line);
    if (top === 'os' && names.some(name => PY_OS_SPAWN.test(name))) flag('subprocess', line);
  };
  code.forEach((text, line) => {
    for (const statement of text.split(';')) {
      let m = /^\s*import\s+(.+)$/.exec(statement);
      if (m) {
        for (const part of m[1].split(',')) {
          const [module, alias] = part.trim().split(/\s+as\s+/);
          checkModule(module.trim(), [], line);
          if (module.trim() === 'math' && /^[A-Za-z_]\w*$/.test(alias?.trim() || '')) mathNames.push(alias.trim());
        }
        continue;
      }
      m = /^\s*from\s+(\S+)\s+import\s+(.*)$/.exec(statement);
      if (!m) continue;
      let names = m[2];
      if (names.includes('(') && !names.includes(')')) {
        for (let k = line + 1; k < code.length; k++) { names += ` ${code[k]}`; if (code[k].includes(')')) break; }
      }
      checkModule(m[1], names.replace(/[()\\]/g, ' ').split(',').map(s => s.trim().split(/\s+as\s+/)[0].trim()).filter(Boolean), line);
    }
  });
  // Without Fraction in play, "/" and negative powers on ints silently produce floats.
  const exactDivision = /\bFraction\b/.test(code.join('\n'));
  const mathUse = new RegExp(`(?<![\\w.])(?:${mathNames.join('|')})\\s*\\.\\s*([A-Za-z_]\\w*)`, 'g');
  code.forEach((text, line) => {
    if (/\b(float|complex)\s*\(/.test(text)) flag('float-function', line);
    for (const m of text.matchAll(mathUse)) if (!PY_MATH_OK.has(m[1])) flag('float-function', line);
    if (FLOAT_LITERAL.test(text) || PY_COMPLEX_LITERAL.test(text)) flag('float-literal', line);
    if (!exactDivision && (/(?<!\/)\/(?!\/)/.test(text) || /\*\*\s*-/.test(text))) flag('float-operator', line);
    if (PY_OS_SPAWN_CALL.test(text)) flag('subprocess', line);
    if (PY_DYNAMIC.test(text)) flag('dynamic-code', line);
  });
}

const JS_MODULE = /(?:\brequire\s*\(\s*|\bimport\s*\(\s*|\bfrom\s*|\bimport\s+)(['"`])([^'"`\n]+)\1/g;
const JS_NETWORK = new Set(['http', 'https', 'http2', 'net', 'dgram', 'tls', 'dns', 'undici', 'axios', 'node-fetch', 'ws']);
const JS_SUBPROCESS = new Set(['child_process']);
const JS_FLOAT_CALL = /\bMath\s*\.\s*(sqrt|cbrt|pow|exp|expm1|log|log2|log10|log1p|hypot|sin|cos|tan|asin|acos|atan|atan2|sinh|cosh|tanh|asinh|acosh|atanh|random|fround)\b|\bparseFloat\b|\bFloat(32|64)Array\b|\.\s*(toFixed|toPrecision|toExponential)\s*\(/;

function lintNode({ bare, code }, flag) {
  code.forEach((text, line) => {
    for (const m of bare[line].matchAll(JS_MODULE)) {
      const spec = m[2].replace(/^node:/, '');
      const root = spec.startsWith('@') ? spec.split('/').slice(0, 2).join('/') : spec.split('/')[0];
      if (JS_SUBPROCESS.has(root)) flag('subprocess', line);
      if (JS_NETWORK.has(root)) flag('network', line);
    }
    if (JS_FLOAT_CALL.test(text)) flag('float-function', line);
    if (FLOAT_LITERAL.test(text)) flag('float-literal', line);
    if (/\bfetch\s*\(|\b(XMLHttpRequest|WebSocket|EventSource)\b/.test(text)) flag('network', line);
    if (/\bprocess\s*\.\s*(binding|_linkedBinding|dlopen)\b/.test(text)) flag('subprocess', line);
    if (/(?<![\w$.])eval\s*\(|\bFunction\s*\(|\b(require|import)\s*\(\s*(?!['"])/.test(text)) flag('dynamic-code', line);
  });
}

// Findings are {rule, line (1-based), text (the source line)}; an empty list is clean.
// Rules: float-literal, float-function, float-module, float-operator, network, subprocess, dynamic-code.
export function lintChecker(source, language) {
  if (!LANGUAGES.includes(language)) throw new McError('BAD_LANGUAGE', `Checker language must be ${LANGUAGES.join(' or ')}, got ${language}`);
  const text = Buffer.isBuffer(source) ? source.toString('utf8') : source;
  if (typeof text !== 'string') throw new McError('BAD_SOURCE', 'lintChecker needs the checker source as a string');
  const lines = text.split('\n');
  const found = new Map();
  const flag = (rule, index) => {
    const key = `${index}:${rule}`;
    if (!found.has(key)) found.set(key, { rule, line: index + 1, text: lines[index].trim().slice(0, 200) });
  };
  const python = language === 'python';
  (python ? lintPython : lintNode)(views(text, python), flag);
  return [...found.values()].sort((a, b) => a.line - b.line || a.rule.localeCompare(b.rule));
}

// ---------- runner

const KEEP_BYTES = 1 << 20, TAIL_CHARS = 4000, KILL_GRACE_MS = 2000;

function keeper() {
  const chunks = [];
  let size = 0;
  return {
    add(chunk) {
      chunks.push(chunk);
      size += chunk.length;
      while (chunks.length > 1 && size - chunks[0].length >= KEEP_BYTES) size -= chunks.shift().length;
    },
    text: () => Buffer.concat(chunks).toString('utf8'),
  };
}

const tail = text => (text.length > TAIL_CHARS ? text.slice(-TAIL_CHARS) : text);

function parseVerdict(stdout) {
  const last = stdout.trimEnd().split(/\r?\n/).at(-1)?.trim();
  if (!last) return null;
  try {
    const value = JSON.parse(last);
    if (value && typeof value === 'object' && !Array.isArray(value) && typeof value.ok === 'boolean' && typeof value.checked === 'string') return value;
  } catch { /* not a verdict line */ }
  return null;
}

// Minimal environment: no NODE_OPTIONS preloads; python -I already ignores PYTHON* variables.
function checkerEnv() {
  const env = {};
  for (const key of ['PATH', 'HOME', 'TMPDIR', 'TEMP', 'TMP', 'LANG', 'LC_ALL', 'SYSTEMROOT']) {
    if (process.env[key] !== undefined) env[key] = process.env[key];
  }
  return env;
}

// python: python3 -I <checker> <data>; node: node <checker> <data>. The last stdout line
// must be {"ok": bool, "checked": "..."}; ok needs that verdict and exit code 0.
export async function runChecker({ checkerFile, language, dataFile, cwd, timeoutMs = 600000 } = {}) {
  if (!LANGUAGES.includes(language)) throw new McError('BAD_LANGUAGE', `Checker language must be ${LANGUAGES.join(' or ')}, got ${language}`);
  if (!Number.isFinite(timeoutMs) || timeoutMs <= 0) throw new McError('BAD_TIMEOUT', `timeoutMs must be a positive number, got ${timeoutMs}`);
  const checker = resolve(checkerFile), data = resolve(dataFile);
  for (const [label, path] of [['checker', checker], ['data', data]]) {
    if (!existsSync(path)) throw new McError('NO_FILE', `${label} file not found: ${path}`);
  }
  const [command, args] = language === 'python' ? ['python3', ['-I', checker, data]] : [process.execPath, [checker, data]];
  return new Promise(done => {
    const started = performance.now();
    const out = keeper(), err = keeper();
    let exitCode = null, timedOut = false, spawnError = null, finished = false, grace = null;
    const child = spawn(command, args, { cwd: cwd ? resolve(cwd) : dirname(checker), env: checkerEnv(), stdio: ['ignore', 'pipe', 'pipe'] });
    const finish = () => {
      if (finished) return;
      finished = true;
      clearTimeout(timer);
      clearTimeout(grace);
      child.stdout.destroy();
      child.stderr.destroy();
      const stdout = out.text();
      let stderr = err.text();
      const note = message => { stderr += `${stderr && !stderr.endsWith('\n') ? '\n' : ''}[runner] ${message}\n`; };
      if (spawnError) note(spawnError);
      if (timedOut) note(`killed after ${timeoutMs} ms`);
      const verdict = parseVerdict(stdout);
      done({
        ok: !timedOut && !spawnError && exitCode === 0 && verdict?.ok === true,
        exitCode, verdict, stdoutTail: tail(stdout), stderrTail: tail(stderr),
        durationMs: Math.round(performance.now() - started), timedOut,
      });
    };
    const timer = setTimeout(() => {
      timedOut = true;
      child.kill('SIGKILL');
      grace = setTimeout(finish, KILL_GRACE_MS); // a grandchild may still hold the pipes open
    }, Math.min(timeoutMs, 2 ** 31 - 1));
    child.stdout.on('data', chunk => out.add(chunk));
    child.stderr.on('data', chunk => err.add(chunk));
    child.once('error', error => { spawnError = error.message; finish(); });
    child.once('exit', code => { exitCode = code; });
    child.once('close', code => { if (code !== null) exitCode = code; finish(); });
  });
}

// ---------- receipts

function readBytes(label, path) {
  try { return readFileSync(path); } catch (error) {
    throw new McError('NO_FILE', `${label} file not readable: ${path} (${error.code || error.message})`);
  }
}

function statusOf(result) {
  if (result.ok) return 'pass';
  if (!result.timedOut && result.verdict?.ok === false) return 'fail';
  return 'error'; // timeout, crash, no verdict line, or a verdict that disagrees with the exit code
}

// Order: independence, then lint, then run. The receipt binds the bytes hashed before the run;
// a checker that edits either file during the run gets status "error".
export async function certify({ dataFile, checkerFile, language, claimText, authorIdentity, checkerIdentity, allowSameRuntime = false, trustDeclaredRuntime = false, timeoutMs, cwd } = {}) {
  if (!LANGUAGES.includes(language)) throw new McError('BAD_LANGUAGE', `Checker language must be ${LANGUAGES.join(' or ')}, got ${language}`);
  if (typeof claimText !== 'string' || !claimText.trim()) throw new McError('NO_CLAIM', 'certify needs the claim text the certificate supports');
  const data = readBytes('data', dataFile), checker = readBytes('checker', checkerFile);
  const receipt = {
    status: 'error', dataSha: tag(data), checkerSha: tag(checker), claimSha: tag(claimText),
    authorIdentity: authorIdentity ?? null, checkerIdentity: checkerIdentity ?? null,
    ...checkedIndependence(authorIdentity, checkerIdentity, { trustDeclared: trustDeclaredRuntime }), lint: null, result: null, checkedAt: null,
  };
  const finish = status => Object.assign(receipt, { status, checkedAt: now() });
  if (receipt.independence === 'same-session' || (receipt.independence === 'same-runtime' && !allowSameRuntime)) return finish('not-independent');
  receipt.lint = lintChecker(checker, language);
  if (receipt.lint.length) return finish('lint-fail');
  receipt.result = await runChecker({ checkerFile, language, dataFile, cwd, timeoutMs });
  const mutated = [['data', dataFile, receipt.dataSha], ['checker', checkerFile, receipt.checkerSha]]
    .filter(([, path, sha]) => { try { return tag(readFileSync(path)) !== sha; } catch { return true; } })
    .map(([label]) => label);
  if (mutated.length) {
    receipt.result.mutated = mutated;
    return finish('error');
  }
  return finish(statusOf(receipt.result));
}

export function receiptCurrent(receipt, { dataFile, checkerFile } = {}) {
  if (!receipt || typeof receipt.dataSha !== 'string' || typeof receipt.checkerSha !== 'string') return false;
  try {
    return receipt.dataSha === tag(readFileSync(dataFile)) && receipt.checkerSha === tag(readFileSync(checkerFile));
  } catch { return false; }
}

// Count historical receipt coverage without rewriting old labels or executing code.
// Zero passing certificates never establish that an artifact was checked.
export function evidenceSummary(run) {
  const r = run.receipts || {};
  const certs = run.attack?.certificates || [];
  const received = r.certificates || {};
  const passed = certs.filter(cert => {
    const receipt = received[cert.name];
    return receipt?.status === 'pass' && receipt.result?.ok === true &&
      receipt.authorIdentity === run.attack.identity && independence(receipt.authorIdentity, receipt.checkerIdentity) !== 'same-session' &&
      typeof cert.claim === 'string' && receipt.claimSha === tag(cert.claim) &&
      (!cert.dataSha || receipt.dataSha === cert.dataSha) && [receipt.dataSha, receipt.checkerSha].every(h => /^sha256:[a-f0-9]{64}$/.test(h));
  }).length;
  const expected = certs.length;
  const invalid = !!run.attack?.certificateErrors?.length || Object.keys(received).length !== expected ||
    new Set(certs.map(c => c.name)).size !== expected || passed !== expected;
  const certificates = invalid ? 'incomplete' : expected ? 'checked' : run.attack ? 'none' : 'unknown';
  return { certificates, expected, passed, lean: r.lean?.status === 'pass', answer: r.score?.ok === true };
}
