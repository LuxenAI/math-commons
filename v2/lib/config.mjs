import { existsSync } from 'node:fs';
import { join } from 'node:path';
import { readJson } from './util.mjs';

function merge(base, extra) {
  if (!extra || typeof extra !== 'object' || Array.isArray(extra)) return extra === undefined ? base : extra;
  const out = { ...(base || {}) };
  for (const [key, value] of Object.entries(extra)) out[key] = merge(out[key], value);
  return out;
}

// config.json is shared; config.local.json (gitignored) and MC_CONFIG override it.
export function loadConfig(root, extraPath = process.env.MC_CONFIG || null) {
  let config = readJson(join(root, 'config.json'), {});
  const local = join(root, 'config.local.json');
  if (existsSync(local)) config = merge(config, readJson(local));
  if (extraPath && existsSync(extraPath)) config = merge(config, readJson(extraPath));
  return config;
}

export { merge as mergeConfig };
