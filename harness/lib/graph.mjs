import { existsSync, readdirSync, readFileSync, realpathSync, statSync } from 'node:fs';
import { join } from 'node:path';
import { proofHash, statementHash } from './campaign.mjs';
import { certificateStatus } from './certificate.mjs';
import { parseProof, parseProofText } from './claims.mjs';
import { reviewSummary } from './gates.mjs';
import { anchorOf } from './sections.mjs';
import { HarnessError, isInside, readJson, readText, rel, sha256, truncate } from './util.mjs';

const PAGE_SIZE = 8;
const COLLECTIONS = { claim: 'claims', direction: 'directions', attempt: 'attempts', certificate: 'certificates', evidence: 'evidence' };
const NOTICE = 'Navigation only. Check the underlying artifact and the relevant discovery gate before using a result.';
const compare = (left, right) => left < right ? -1 : left > right ? 1 : 0;
const compact = (text, cap = 120) => truncate(String(text ?? '').replace(/\s+/g, ' ').trim(), cap);
const list = path => existsSync(path) ? readdirSync(path, { withFileTypes: true }) : [];

// The CLI's show command accepts repository-relative locators. Only expose actual
// reports inside attempts/, including when a legacy record supplies its own path.
function attemptReport(dir, file) {
  if (typeof file !== 'string' || !file.startsWith('attempts/') || /[#\r\n]/.test(file) || file.split('/').some(part => part.startsWith('.'))) return null;
  const path = join(dir, file);
  if (!existsSync(path) || !statSync(path).isFile()) return null;
  const realRoot = join(realpathSync(dir), 'attempts');
  const realFile = realpathSync(path);
  return isInside(realRoot, realFile) && !rel(realRoot, realFile).split('/').some(part => part.startsWith('.')) ? file : null;
}

// Without a usable timestamp, reused IDs cannot identify one map generation.
function routeAt(candidates, at) {
  if (candidates.length === 1) return candidates[0];
  if (!candidates.every(route => Number.isFinite(route.at))) return null;
  const time = Date.parse(at);
  const eligible = candidates.filter(route => route.at <= time).sort((a, b) => b.at - a.at);
  return eligible.length && eligible[0].at !== eligible[1]?.at ? eligible[0] : null;
}

function indexCampaign(campaign, focus, manuscript) {
  const { paths, dir } = campaign;
  const nodes = new Map(), links = new Map();
  let detail = {}, artifacts = {};
  const prefix = rel(campaign.config.root, dir);
  function add(kind, key, title, locator, status) {
    if (typeof key !== 'string' || !/^[\p{L}\p{N}_.-][\p{L}\p{N}_.@-]{0,127}$/u.test(key)) {
      throw new HarnessError('BAD_GRAPH', `Missing or invalid ${kind} ID in ${locator || 'campaign records'}`);
    }
    const id = `${kind}:${key}`;
    if (nodes.has(id)) throw new HarnessError('BAD_GRAPH', `Duplicate ${id} in ${locator}`);
    nodes.set(id, { id, title: compact(title), status: compact(status, 100), locator: locator ? `${prefix}/${locator}` : null });
    return id;
  }
  function expand(id, fields, files) {
    if (id !== focus) return;
    detail = Object.fromEntries(Object.entries(fields).filter(([, value]) => value).map(([key, value]) => [key, compact(value, 200)]));
    artifacts = Object.fromEntries(Object.entries(files).filter(([, file]) => file).map(([key, file]) => [key, `${prefix}/${file}`]));
  }
  function link(from, relation, to, inverse) {
    // Build only the requested adjacency list, even when the proof is dense.
    if (from !== focus && to !== focus) return;
    if ([from, to].some(id => !/^(claim|direction|attempt|certificate|evidence):[\p{L}\p{N}_.-][\p{L}\p{N}_.@-]{0,127}$/u.test(id))) {
      throw new HarnessError('BAD_GRAPH', `Invalid record reference from ${compact(from)} to ${compact(to)}`);
    }
    for (const [id, label, neighbor] of [[from, relation, to], [to, inverse, from]]) {
      if (id === focus) links.set(`${label}\t${neighbor}`, { relation: label, neighbor });
    }
  }

  const proof = manuscript ? parseProofText(manuscript.bytes.toString('utf8')) : parseProof(paths.proof);
  const proofId = 'evidence:proof';
  if (proof) add('evidence', 'proof', 'Proof and claims table', 'PROOF.md', `declared ${proof.kind || 'unclassified'}`);
  const main = proof?.main ? `claim:${proof.main}` : null;
  if (main) link(proofId, 'main claim', main, 'main claim of');
  for (const claim of proof?.claims || []) {
    const anchor = anchorOf(claim.id);
    const heading = proof.headings.find(item => item.anchor === anchor || item.anchor.startsWith(anchor + '-'));
    const locator = heading ? `PROOF.md:L${heading.line}-L${heading.endLine}` : 'PROOF.md#claims';
    const id = add('claim', claim.id, claim.statement, locator, `declared ${claim.status || 'unclassified'}`);
    expand(id, { evidence: claim.evidence }, { claims: 'PROOF.md#claims' });
    for (const parent of claim.depends) link(id, 'depends on', `claim:${parent}`, 'needed by');
    if (!manuscript) {
      for (const [, name] of claim.evidence.matchAll(/certificates\/([a-z0-9-]+)/gi)) link(id, 'cites', `certificate:${name}`, 'cited by');
    }
  }

  const index = () => ({ nodes, neighbors: [...links.values()], main, detail, artifacts });
  if (manuscript) return index();
  if (existsSync(paths.statement)) {
    const pinned = campaign.state.statementSha256;
    add('evidence', 'statement', 'Target and quantifiers', 'STATEMENT.md', !pinned ? 'unpinned' : pinned === statementHash(campaign) ? 'pinned' : 'changed since screening');
  }
  if (existsSync(paths.screenJson)) {
    const screen = readJson(paths.screenJson);
    const binding = !screen.statementSha256 ? 'unbound' : screen.statementSha256 === statementHash(campaign) ? 'current statement' : 'stale statement';
    add('evidence', 'screen', 'Screening decision', 'screen.json', `${binding} · recorded ${screen.verdict || 'unknown'}`);
    expand('evidence:screen', {}, { record: 'screen.json', report: existsSync(paths.screen) && 'SCREEN.md' });
    link('evidence:screen', 'screened', 'evidence:statement', 'screen record');
  }
  if (existsSync(paths.map)) add('evidence', 'map', 'Current problem map', 'MAP.md', 'map');
  if (existsSync(join(paths.receipts, 'lean-latest.json'))) {
    add('evidence', 'lean', 'Lean receipt; expand the formalize gate for freshness and fingerprint', 'receipts/lean-latest.json', 'recorded receipt');
  }

  // A remap can reuse D1. Keep generation IDs stable when directions.json is archived.
  const archives = list(dir).map(entry => /^directions-(\d+)\.json$/.exec(entry.name)).filter(Boolean)
    .map(match => ({ generation: Number(match[1]), file: match[0] })).sort((a, b) => a.generation - b.generation);
  const maps = [...archives];
  if (existsSync(paths.directions)) maps.push({ generation: (archives.at(-1)?.generation || 0) + 1, file: 'directions.json' });
  const routes = new Map();
  for (const map of maps) {
    const data = readJson(join(dir, map.file));
    for (const direction of data.directions || []) {
      const key = map.generation === 1 ? direction.id : `${direction.id}@${map.generation}`;
      const status = map.file === 'directions.json' ? direction.status || 'open' : `archived · ${direction.status || 'unknown'}`;
      const id = add('direction', key, direction.title || direction.hypothesis, map.file, status);
      expand(id, { hypothesis: direction.hypothesis, test: direction.falsificationTest, milestone: direction.milestone }, {});
      if (!routes.has(direction.id)) routes.set(direction.id, []);
      routes.get(direction.id).push({ id, at: Date.parse(data.at) });
      if (nodes.has('evidence:map') && map.file === 'directions.json') link(id, 'in map', 'evidence:map', 'direction');
    }
  }
  const attempts = [];
  const ledger = readText(paths.ledger, '').split('\n');
  for (const [index, line] of ledger.entries()) {
    if (!line.trim()) continue;
    let record;
    try { record = JSON.parse(line); }
    catch { throw new HarnessError('BAD_JSONL', `Invalid JSON on line ${index + 1} of ledger.jsonl`); }
    const lineLocator = `ledger.jsonl:L${index + 1}`;
    const file = attemptReport(dir, record.file);
    const id = add('attempt', record.id, record.failurePoint || record.result || record.method, file || lineLocator,
      [record.status, record.outcome, file ? '' : 'report unavailable'].filter(Boolean).join(' · '));
    expand(id, { method: record.method, outcome: record.result, failure: record.failurePoint, next: record.next }, { ledger: lineLocator });
    attempts.push({ id, record });
    if (record.supersedes) link(id, 'supersedes', `attempt:${record.supersedes}`, 'superseded by');
    for (const ref of Array.isArray(record.evidence) ? record.evidence : []) {
      const match = /^certificates\/([a-z0-9-]+)(?:\/|$)/.exec(ref);
      if (match) link(id, 'cites', `certificate:${match[1]}`, 'cited by');
    }
  }
  const byAttempt = new Map(attempts.map(({ record }) => [record.id, record]));
  for (const { id, record } of attempts) {
    const source = byAttempt.get(record.supersedes) || record;
    const candidates = routes.get(source.direction) || [];
    const route = routeAt(candidates, source.at);
    if (route) link(id, 'attempted', route.id, 'attempt');
    else if (candidates.length) nodes.get(id).status = compact(nodes.get(id).status + ' · map generation ambiguous');
    else if (source.direction) link(id, 'attempted', `direction:${source.direction}`, 'attempt');
  }

  for (const entry of list(paths.certificates).filter(item => item.isDirectory())) {
    const name = entry.name;
    const base = `certificates/${name}`, manifest = `${base}/manifest.json`, receipt = `${base}/receipt.json`;
    const hasManifest = existsSync(join(dir, manifest)), hasReceipt = existsSync(join(dir, receipt));
    const data = hasManifest ? readJson(join(dir, manifest)) : {};
    let status = hasReceipt ? 'receipt present · expand for freshness' : 'missing receipt';
    if (hasReceipt && focus === `certificate:${name}`) status = certificateStatus(campaign, name)[name].reason;
    const id = add('certificate', name, data.claim || data.description || name, hasReceipt ? receipt : hasManifest ? manifest : null, status);
    expand(id, { scope: data.notClaimed }, { manifest: hasManifest && manifest, receipt: hasReceipt && receipt });
    const origin = readJson(join(dir, base, 'provenance.json'), {});
    if (origin.generator?.attempt) link(id, 'generated by', `attempt:${origin.generator.attempt}`, 'generated');
  }
  let rawProofHash;
  for (const entry of list(paths.reviews)) {
    if (!/^review-\d+\.json$/.test(entry.name) || !entry.isFile()) continue;
    const name = entry.name.slice(0, -5);
    const file = `reviews/${entry.name}`, review = readJson(join(dir, file));
    let binding = 'binding unchecked';
    if (focus === `evidence:${name}`) {
      const current = proof && reviewSummary(campaign).current.some(item => item.file === entry.name);
      binding = !current ? 'stale or unbound' : review.certificatesKey == null ? 'current proof · legacy certificate binding absent' : 'current proof and receipt set';
    }
    const id = add('evidence', name, review.summary || 'Proof review', file, `${binding} · recorded ${review.verdict || 'unknown'}`);
    const report = `reviews/${name}.md`;
    expand(id, {}, { record: file, report: existsSync(join(dir, report)) && report });
    const needsReviewLinks = focus === id || focus === proofId || focus?.startsWith('claim:');
    const sameProof = needsReviewLinks && proof && review.proofSha256 && review.proofSha256 === (rawProofHash ??= proofHash(campaign));
    if (sameProof) {
      link(id, 'reviews same proof hash', proofId, 'review of this hash');
      for (const claim of Array.isArray(review.checkedClaims) ? review.checkedClaims : []) link(id, 'lists claim', `claim:${claim}`, 'listed by review');
    }
  }
  return index();
}

export function campaignGraph(campaign, { node, page = 1, proofOnly = false, proofSha } = {}) {
  if (node !== undefined && (typeof node !== 'string' || !node)) throw new HarnessError('USAGE', '--node needs a node ID');
  if (!/^[1-9]\d*$/.test(String(page)) || !Number.isSafeInteger(Number(page))) throw new HarnessError('USAGE', '--page needs a positive integer');
  const pageNumber = Number(page);
  if (proofSha !== undefined && (!proofOnly || typeof proofSha !== 'string' || !/^[0-9a-f]{64}$/i.test(proofSha))) {
    throw new HarnessError('USAGE', '--proof-sha requires --proof-only and a full SHA-256 hash');
  }
  let manuscript = null;
  if (proofOnly) {
    if (!existsSync(campaign.paths.proof)) throw new HarnessError('MISSING_FILE', 'Missing manuscript PROOF.md');
    const bytes = readFileSync(campaign.paths.proof);
    manuscript = { bytes, sha: sha256(bytes) };
    if (proofSha && manuscript.sha !== proofSha.toLowerCase()) throw new HarnessError('STALE_PROOF', 'PROOF.md differs from the assigned SHA-256 hash');
    if (node && node !== 'claims' && node !== 'evidence:proof' && !node.startsWith('claim:')) {
      throw new HarnessError('UNKNOWN_NODE', 'Manuscript navigation accepts claims, claim:<ID> and evidence:proof');
    }
  }
  const { nodes, neighbors, main, detail, artifacts } = indexCampaign(campaign, node, manuscript);
  const get = id => nodes.get(id) || { id, title: 'Referenced record unavailable', status: 'missing', locator: null };
  const header = manuscript
    ? { campaign: campaign.slug, proofSha256: manuscript.sha, notice: 'Manuscript only. Declared statuses are the author’s claims.' }
    : { campaign: campaign.slug, stage: campaign.state.stage, notice: NOTICE };
  const kinds = manuscript ? { claim: 'claims' } : COLLECTIONS;
  if (node === undefined) {
    if (pageNumber !== 1) throw new HarnessError('USAGE', 'Choose a collection or record with --node before paging');
    const collections = Object.entries(kinds).map(([kind, id]) => ({
      id, count: [...nodes.keys()].filter(key => key.startsWith(kind + ':')).length
    }));
    return { ...header, main: main ? get(main) : null, collections };
  }

  const collection = Object.entries(kinds).find(([, id]) => id === node);
  if (!collection && !nodes.has(node) && !neighbors.length) throw new HarnessError('UNKNOWN_NODE', `Unknown graph node ${compact(node)}. Open the graph overview for collections.`);
  const links = collection
    ? [...nodes.keys()].filter(key => key.startsWith(collection[0] + ':')).map(neighbor => ({ relation: 'member', neighbor }))
    : neighbors;
  links.sort((a, b) => compare(a.relation, b.relation) || compare(a.neighbor, b.neighbor));
  const pages = Math.max(1, Math.ceil(links.length / PAGE_SIZE));
  if (pageNumber > pages) throw new HarnessError('USAGE', `${node} has ${pages} page(s); requested ${pageNumber}`);
  return {
    ...header, node: collection ? { id: node, title: node, status: 'collection', locator: null } : get(node),
    detail, artifacts, page: pageNumber, pages, total: links.length,
    links: links.slice((pageNumber - 1) * PAGE_SIZE, pageNumber * PAGE_SIZE).map(({ relation, neighbor }) => ({ relation, ...get(neighbor) }))
  };
}

export function formatGraph(view) {
  const row = item => `${item.id} [${item.status}] ${item.title}${item.locator ? ' → ' + item.locator : ''}`;
  const context = view.proofSha256 ? `PROOF.md SHA-256 ${view.proofSha256}` : view.stage;
  const command = `discover graph ${view.campaign}` + (view.proofSha256 ? ` --proof-only --proof-sha ${view.proofSha256}` : '');
  const lines = [`${view.campaign} · ${context}`, view.notice];
  if (view.collections) {
    if (view.main) lines.push(`Main claim: ${row(view.main)}`);
    for (const item of view.collections) lines.push(`${item.id}  ${item.count}`);
    lines.push(`Expand: ${command} --node ID`);
  } else {
    lines.push(row(view.node));
    for (const [key, value] of Object.entries(view.detail)) lines.push(`  ${key}: ${value}`);
    for (const [key, file] of Object.entries(view.artifacts)) lines.push(`  ${key} → ${file}`);
    lines.push(`${view.total} links · page ${view.page}/${view.pages}`);
    for (const link of view.links) lines.push(`  ${link.relation} → ${row(link)}`);
    if (view.page < view.pages) lines.push(`Next: ${command} --node ${view.node.id} --page ${view.page + 1}`);
  }
  return lines.join('\n');
}
