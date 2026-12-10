// The atlas is an operator index. Only the matching open attack receives its
// two short prompts, never another run's transcript, a benchmark or a verdict.
import { existsSync, lstatSync, realpathSync, readdirSync } from 'node:fs';
import { join, resolve } from 'node:path';
import { loadProblem, statementSha } from './bank.mjs';
import { listTasks } from './queue.mjs';
import { assertId, fileSha256, McError, readJson } from './util.mjs';

const invalid = message => { throw new McError('BAD_ATLAS', message); };
const textKeys = ['title', 'impact', 'first', 'stop'];
const kinds = ['local', 'screen', 'watch', 'hold'];

export function atlas(root) {
  const rows = readJson(join(root, 'research/atlas.json'), []);
  if (!Array.isArray(rows)) invalid('Expected an atlas array');
  const seen = new Set();
  for (const row of rows) {
    const id = assertId(row.id);
    assertId(row.domain);
    if (seen.has(id)) invalid('Duplicate target ' + id);
    seen.add(id);
    if (!kinds.includes(row.kind) || !URL.canParse(row.source) || new URL(row.source).protocol !== 'https:') invalid('Bad kind or source for ' + id);
    if (!Array.isArray(row.methods) || !row.methods.length || new Set(row.methods).size !== row.methods.length) invalid('Bad methods for ' + id);
    row.methods.forEach(assertId);
    for (const key of textKeys) {
      const text = row[key];
      if (typeof text !== 'string' || !text.trim() || /[\r\n]/.test(text) || Buffer.byteLength(text) > 400) invalid('Bad ' + key + ' for ' + id);
    }
    if (!Array.isArray(row.evidence) || (row.kind === 'local' && !row.evidence.length)) invalid('Missing evidence for ' + id);
    for (const file of row.evidence) {
      if (!/^(research|runs)\/(?:[\w-]+\/)+[\w.-]+\.(md|csv|json)$/.test(file)) invalid('Invalid evidence ' + file);
      const path = join(root, file);
      if (!existsSync(path) || !lstatSync(path).isFile() || realpathSync(path) !== resolve(realpathSync(root), file)) invalid('Missing or unsafe evidence ' + file);
    }
    if (row.statementSha) {
      const p = loadProblem(root, id);
      if (p.track !== 'open' || statementSha(p) !== row.statementSha) invalid('Bank target changed for ' + id);
    }
  }
  return rows;
}

export function attackLead(root, problem) {
  if (problem.track !== 'open') return [];
  // Unrelated incomplete handoffs must not prevent a different run.
  const rows = readJson(join(root, 'research/atlas.json'), []);
  const row = Array.isArray(rows) && rows.find(r => r?.id === problem.id);
  if (!row || row.statementSha !== statementSha(problem) || !['screen', 'local'].includes(row.kind)) return [];
  if (![row.first, row.stop].every(s => typeof s === 'string' && Buffer.byteLength(s) <= 400 && !/[\r\n]/.test(s))) return [];
  return ['Suggested test (unverified lead, rederive any premise): ' + row.first, 'Scope check: ' + row.stop];
}

function activity(root, row, tasks) {
  if (!row.statementSha) return { state: 'scout' };
  const task = tasks.find(t => t.problem === row.id && ['open', 'claimed'].includes(t.state));
  if (task) return { state: task.state, task: task.id, worker: task.claimedBy, expires: task.expiresAt };
  const dir = join(root, 'runs', row.id);
  let last;
  if (existsSync(dir)) for (const id of readdirSync(dir).sort().reverse()) {
    const path = join(dir, id, 'state.json');
    if (!existsSync(path)) continue;
    let run;
    try { run = readJson(path); } catch { return { state: 'inspect', run: id }; }
    if (!run || run.problem !== row.id || run.statementSha !== row.statementSha) return { state: 'inspect', run: id };
    if (run.status !== 'done' || run.pending) return { state: 'running', run: id, stage: run.stage };
    // A newer failed run cannot erase an older closure or prior-art warning.
    const block = run.label === 'verified' || ['known', 'ineligible'].includes(run.receipts?.screen?.verdict);
    if (block) return { state: 'inspect', run: id, label: run.label, verdict: run.receipts?.screen?.verdict };
    last ??= { state: 'retry', run: id, label: run.label, stopped: run.parkedAt };
  }
  return last || { state: 'unstarted' };
}

export function view(root, mode, id, { domain, method } = {}) {
  const rows = atlas(root);
  if (!rows.length) invalid('No atlas entries');
  const items = rows.filter(r => (!domain || domain === r.domain) && (!method || r.methods.includes(method)));
  if (mode === 'check') return { problems: rows.length, domains: new Set(rows.map(r => r.domain)).size, methods: new Set(rows.flatMap(r => r.methods)).size };
  if (mode === 'graph') {
    const lines = ['flowchart LR'];
    for (const r of items) {
      const title = r.title.replace(/[^a-zA-Z0-9 ?.,-]/g, ' ');
      lines.push(`  d_${r.domain}["${r.domain}"] --> p_${r.id}["${title}"]`);
      for (const m of r.methods) lines.push(`  p_${r.id} --> m_${m}(["${m}"])`);
    }
    return lines.join('\n');
  }
  const tasks = listTasks(join(root, 'queue'));
  const list = items.map(r => ({ id: r.id, domain: r.domain, kind: r.kind, activity: activity(root, r, tasks) }));
  if (mode === 'list') return list;
  if (mode === 'next') {
    const idle = list.filter(r => ['retry', 'unstarted', 'scout'].includes(r.activity.state) && ['local', 'screen'].includes(r.kind));
    id = (idle.find(r => r.kind === 'local') || idle[0])?.id;
    if (!id) return { action: 'No available target in this selection. Inspect active work before retrying.' };
  } else if (mode !== 'show') invalid('Expected check, graph, list, next or show ID');
  const row = items.find(r => r.id === id);
  if (!row) invalid('Unknown or filtered target ' + id);
  const live = list.find(r => r.id === id).activity;
  const available = ['unstarted', 'retry'].includes(live.state) && ['local', 'screen'].includes(row.kind);
  return { ...row, activity: live, related: rows.filter(r => r !== row && r.methods.some(m => row.methods.includes(m))).map(r => r.id),
    evidence: row.evidence.map(file => ({ file, sha256: fileSha256(join(root, file)) })),
    action: row.kind === 'hold' || row.kind === 'watch' ? 'Paused. Resolve the stop condition before changing status.' :
      available ? 'Inspect prior evidence, then mc enqueue ' + id : live.state === 'scout' ? 'Screen and pin a bank record before running.' : 'Inspect existing work before dispatch.' };
}
