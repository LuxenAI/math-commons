// Answer canonicalisation, salted commitments and scoring for the benchmark track.
// Exact arithmetic only: integers are BigInt and rationals are reduced BigInt pairs.
import { McError, randomHex, sha256 } from './util.mjs';

export const KINDS = ['integer', 'rational', 'integer-set', 'integer-tuple', 'boolean', 'text'];

const INTEGER = /^[+-]?\d+$/;
const FRACTION = /^([+-]?\d+)\s*\/\s*([+-]?\d+)$/;
const DECIMAL = /^([+-]?)(\d*)\.(\d*)$/;

function shown(value) {
  let text;
  try {
    if (typeof value === 'string') text = JSON.stringify(value);
    else if (typeof value === 'bigint') text = `${value}n`;
    else if (Array.isArray(value)) text = JSON.stringify(value, (_, v) => (typeof v === 'bigint' ? `${v}n` : v));
    else text = String(value);
  } catch { text = typeof value; }
  return text.length > 80 ? `${text.slice(0, 77)}...` : text;
}

const bad = (kind, value, why) => new McError('BAD_ANSWER', `${kind} answer ${shown(value)}: ${why}`);

function parseInteger(value, kind = 'integer') {
  if (typeof value === 'bigint') return value;
  if (typeof value === 'number') {
    if (Number.isSafeInteger(value)) return BigInt(value);
    throw bad(kind, value, Number.isInteger(value) ? 'beyond the safe integer range; pass it as a string' : 'not an integer');
  }
  if (typeof value === 'string') {
    const text = value.trim();
    if (INTEGER.test(text)) return BigInt(text);
    throw bad(kind, value, 'expected an optional sign and decimal digits');
  }
  throw bad(kind, value, `expected an integer, got ${value === null ? 'null' : typeof value}`);
}

const abs = n => (n < 0n ? -n : n);
function gcd(a, b) {
  a = abs(a); b = abs(b);
  while (b) [a, b] = [b, a % b];
  return a;
}

function canonicalRational(value) {
  let p, q = 1n, m;
  if (typeof value === 'number' && !Number.isInteger(value)) {
    throw bad('rational', value, 'non-integer numbers are inexact; pass a string such as "3/4" or "0.75"');
  }
  if (typeof value !== 'string') p = parseInteger(value, 'rational');
  else {
    const text = value.trim();
    if (INTEGER.test(text)) p = BigInt(text);
    else if ((m = FRACTION.exec(text))) { p = BigInt(m[1]); q = BigInt(m[2]); }
    else if ((m = DECIMAL.exec(text)) && (m[2] || m[3])) { p = BigInt(`${m[1]}${m[2]}${m[3]}`); q = 10n ** BigInt(m[3].length); }
    else throw bad('rational', value, 'expected p/q, an integer or an exact decimal such as 0.75');
  }
  if (q === 0n) throw bad('rational', value, 'zero denominator');
  if (q < 0n) { p = -p; q = -q; }
  const g = gcd(p, q);
  p /= g; q /= g;
  return q === 1n ? `${p}` : `${p}/${q}`;
}

function integerList(kind, value, open, close) {
  let items;
  if (Array.isArray(value)) items = value;
  else if (typeof value === 'string') {
    const text = value.trim();
    if (text.length < 2 || text[0] !== open || text.at(-1) !== close) throw bad(kind, value, `expected an array or ${open}1, 2, 3${close}`);
    const inner = text.slice(1, -1).trim();
    items = inner === '' ? [] : inner.split(',');
  } else throw bad(kind, value, `expected an array or a string, got ${value === null ? 'null' : typeof value}`);
  return items.map(item => {
    try { return parseInteger(item, kind); } catch { throw bad(kind, value, `element ${shown(item)} is not an integer`); }
  });
}

function canonicalBoolean(value) {
  if (value === true || value === false) return String(value);
  if (typeof value === 'string') {
    const text = value.trim().toLowerCase();
    if (text === 'true' || text === 'yes') return 'true';
    if (text === 'false' || text === 'no') return 'false';
  }
  throw bad('boolean', value, 'expected true, false, yes or no');
}

function canonicalText(value) {
  if (typeof value !== 'string') throw bad('text', value, `expected a string, got ${value === null ? 'null' : typeof value}`);
  const text = value.normalize('NFKC').toLowerCase().replace(/\s+/gu, ' ').trim();
  if (!text) throw bad('text', value, 'empty after normalisation');
  return text;
}

export function canonicalAnswer(kind, value) {
  switch (kind) {
    case 'integer': return parseInteger(value).toString();
    case 'rational': return canonicalRational(value);
    case 'integer-set': {
      const sorted = integerList(kind, value, '{', '}').sort((a, b) => (a < b ? -1 : a > b ? 1 : 0));
      return `{${sorted.filter((v, i) => i === 0 || v !== sorted[i - 1]).join(',')}}`;
    }
    case 'integer-tuple': return `(${integerList(kind, value, '(', ')').join(',')})`;
    case 'boolean': return canonicalBoolean(value);
    case 'text': return canonicalText(value);
    default: throw new McError('BAD_KIND', `Unknown answer kind ${shown(kind)}; expected one of ${KINDS.join(', ')}`);
  }
}

const commitmentOf = (salt, canonical) => `sha256:${sha256(`${salt}:${canonical}`)}`;

export function commitAnswer(kind, value, salt = randomHex(16)) {
  if (typeof salt !== 'string' || !salt) throw new McError('BAD_SALT', 'Salt must be a non-empty string');
  return { kind, salt, commitment: commitmentOf(salt, canonicalAnswer(kind, value)) };
}

// A bad answer value scores ok: false; a malformed spec is a bank error and throws,
// so a broken record cannot turn into a "refuted" label.
export function scoreAnswer(answerSpec, value) {
  const { kind, salt, commitment } = answerSpec || {};
  if (!KINDS.includes(kind) || typeof salt !== 'string' || !salt || !/^sha256:[0-9a-f]{64}$/i.test(commitment || '')) {
    throw new McError('BAD_SPEC', `Answer spec needs a kind (${KINDS.join(', ')}), a salt and a commitment "sha256:<64 hex>"`);
  }
  let canonical;
  try { canonical = canonicalAnswer(kind, value); } catch (error) {
    return { ok: false, canonical: null, detail: `unparseable: ${error.message}` };
  }
  const ok = commitmentOf(salt, canonical) === commitment.toLowerCase();
  return { ok, canonical, detail: ok ? 'matches the commitment' : 'does not match the commitment' };
}

// Lean term for a canonical answer, or null where there is no direct Lean literal.
// A negative integer comes back bare ('-3'); wrap it in parentheses when applying it.
export function answerToLean(kind, canonical) {
  if (kind === 'rational' || kind === 'text') return null;
  const value = canonicalAnswer(kind, canonical);
  if (kind === 'integer-set' || kind === 'integer-tuple') return `[${value.slice(1, -1).split(',').filter(Boolean).join(', ')}]`;
  return value;
}
