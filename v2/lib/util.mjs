import { createHash, randomBytes } from 'node:crypto';
import { appendFileSync, existsSync, mkdirSync, readFileSync, readdirSync, statSync, writeFileSync } from 'node:fs';
import { dirname, isAbsolute, join, relative, resolve, sep } from 'node:path';
import { fileURLToPath } from 'node:url';

export const REPO_ROOT = resolve(dirname(fileURLToPath(import.meta.url)), '..');

export class McError extends Error {
  constructor(code, message) { super(message); this.code = code; }
}

export const sha256 = data => createHash('sha256').update(data).digest('hex');
export const fileSha256 = path => sha256(readFileSync(path));
export const short = hash => String(hash || '').replace(/^sha256:/, '').slice(0, 12);
export const now = () => new Date().toISOString();
export const randomHex = (bytes = 8) => randomBytes(bytes).toString('hex');
export const estimateTokens = text => Math.ceil(Buffer.byteLength(text || '', 'utf8') / 4);

export function ensureDir(path) { mkdirSync(path, { recursive: true }); return path; }

export function readText(path, fallback = null) {
  try { return readFileSync(path, 'utf8'); } catch { return fallback; }
}

export function readJson(path, fallback = null) {
  const text = readText(path);
  if (text === null) return fallback;
  try { return JSON.parse(text); } catch (error) { throw new McError('BAD_JSON', `${path}: ${error.message}`); }
}

export function writeText(path, text) {
  ensureDir(dirname(path));
  writeFileSync(path, text);
  return path;
}

export const writeJson = (path, value) => writeText(path, JSON.stringify(value, null, 2) + '\n');

export function appendJsonl(path, value) {
  ensureDir(dirname(path));
  appendFileSync(path, JSON.stringify(value) + '\n');
}

export function readJsonl(path) {
  const text = readText(path, '');
  return text.split('\n').filter(Boolean).map(line => JSON.parse(line));
}

export function listFiles(root, { ignore = ['.git', '.lake', 'node_modules'] } = {}) {
  if (!existsSync(root)) return [];
  const out = [];
  for (const name of readdirSync(root).sort()) {
    if (ignore.includes(name)) continue;
    const path = join(root, name);
    if (statSync(path).isDirectory()) out.push(...listFiles(path, { ignore }));
    else out.push(path);
  }
  return out;
}

export const rel = (from, path) => relative(from, path).split(sep).join('/');
// Relative to from when the path lies inside it, otherwise absolute (an isolated step directory).
export const relInside = (from, path) => { const r = rel(from, path); return r === '..' || r.startsWith('../') || isAbsolute(r) ? resolve(path) : r; };

// Stable JSON: sorted keys, so hashes of records do not depend on key order.
export function canonicalJson(value) {
  if (Array.isArray(value)) return `[${value.map(canonicalJson).join(',')}]`;
  if (value && typeof value === 'object') {
    return `{${Object.keys(value).sort().filter(k => value[k] !== undefined).map(k => `${JSON.stringify(k)}:${canonicalJson(value[k])}`).join(',')}}`;
  }
  return JSON.stringify(value);
}

// The JSON-Schema subset schemas/*.json use: type (one or a list), required, enum,
// properties, additionalProperties: false, items. Returns "path: problem" strings.
const typeOf = value => (value === null ? 'null' : Array.isArray(value) ? 'array' : typeof value);
const TYPE_CHECKS = {
  null: v => v === null, array: Array.isArray, object: v => typeOf(v) === 'object',
  integer: Number.isInteger, number: Number.isFinite, string: v => typeof v === 'string', boolean: v => typeof v === 'boolean',
};
export function schemaErrors(schema, value, path = '$') {
  if (!schema || typeof schema !== 'object') return [];
  const types = schema.type === undefined ? null : [].concat(schema.type);
  if (types && !types.some(t => Object.hasOwn(TYPE_CHECKS, t) && TYPE_CHECKS[t](value))) return [`${path}: expected ${types.join(' or ')}, got ${typeOf(value)}`];
  const errors = [];
  if (Array.isArray(schema.enum) && !schema.enum.includes(value)) errors.push(`${path}: ${JSON.stringify(value)} is not one of ${schema.enum.map(e => JSON.stringify(e)).join(', ')}`);
  if (typeOf(value) === 'object') {
    for (const key of schema.required || []) if (!Object.hasOwn(value, key)) errors.push(`${path}: missing "${key}"`);
    for (const [key, v] of Object.entries(value)) {
      if (schema.properties && Object.hasOwn(schema.properties, key)) errors.push(...schemaErrors(schema.properties[key], v, `${path}.${key}`));
      else if (schema.additionalProperties === false) errors.push(`${path}: unexpected "${key}"`);
    }
  }
  if (Array.isArray(value) && schema.items) value.forEach((v, i) => errors.push(...schemaErrors(schema.items, v, `${path}[${i}]`)));
  return errors;
}

export function assertId(id) {
  if (!/^[a-z0-9][a-z0-9-]{0,79}$/.test(id || '')) throw new McError('BAD_ID', `Bad id "${id}": use lowercase letters, digits and dashes`);
  return id;
}

// --flag value, --flag=value, --bool; everything else is positional.
export function parseArgs(argv) {
  const out = { _: [] };
  for (let i = 0; i < argv.length; i++) {
    const arg = argv[i];
    if (!arg.startsWith('--')) { out._.push(arg); continue; }
    const eq = arg.indexOf('=');
    if (eq > 0) { out[arg.slice(2, eq)] = arg.slice(eq + 1); continue; }
    const key = arg.slice(2);
    const next = argv[i + 1];
    if (next !== undefined && !next.startsWith('--')) { out[key] = next; i++; } else out[key] = true;
  }
  return out;
}
