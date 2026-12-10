// Select one dated decision for this exact target. An older positive receipt
// must never override a newer contrary finding or a changed source file.
import { lstatSync, realpathSync } from 'node:fs';
import { join, resolve } from 'node:path';
import { fileSha256 } from './util.mjs';

export function coverage(screen) {
  const queries = new Set(), sources = new Set();
  for (const q of screen.queries || []) {
    if (q?.where?.trim() && q.finding?.trim() && q.query?.trim())
      queries.add(q.query.trim().toLowerCase().replace(/\s+/g, ' '));
  }
  for (const s of screen.sources || []) {
    if (!s?.title?.trim() || !s.relevance?.trim()) continue;
    try {
      const url = new URL(s.url);
      if (!['https:', 'http:'].includes(url.protocol)) continue;
      url.hash = '';
      sources.add(url.href);
    } catch { /* An invalid source does not meet the minimum. */ }
  }
  return { queries: queries.size, sources: sources.size };
}

function pinned(root, screen) {
  if (!/^research\/(?:[\w-]+\/)*[\w.-]+\.md$/.test(screen.receipt || '')) return false;
  const path = join(root, screen.receipt);
  try {
    return lstatSync(path).isFile() && realpathSync(path) === resolve(realpathSync(root), screen.receipt)
      && fileSha256(path) === screen.receiptSha;
  } catch { return false; }
}

export function reusableScreen(root, problem, hash, history, config = {}, now = Date.now()) {
  const { minQueries = 3, minSources = 3, reuseDays = 7 } = config;
  const bank = problem.screen;
  const records = history.filter(r => r && r.statementSha === hash && !r.bank);
  if (bank && bank.statementSha === hash) {
    records.push({ ...bank, bank: true, verdict: bank.status, at: bank.screenedAt });
  }
  if (!records.length || records.some(r => !Number.isFinite(Date.parse(r.at)) || Date.parse(r.at) > now)) return null;
  const newest = Math.max(...records.map(r => Date.parse(r.at)));
  const latest = records.filter(r => Date.parse(r.at) === newest);
  if (now - newest > reuseDays * 86400000 || latest.some(r => r.verdict !== 'eligible')) return null;
  const result = latest[0];
  if (result.bank) return pinned(root, result) ? result : null;
  const { queries, sources } = coverage(result);
  return queries >= minQueries && sources >= minSources ? result : null;
}
