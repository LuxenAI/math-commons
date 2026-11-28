import { existsSync, readdirSync } from 'node:fs';
import { join } from 'node:path';
import { proofHash } from './campaign.mjs';
import { buildRoleCapsule } from './capsule.mjs';
import { certificateDir, certificateStatus } from './certificate.mjs';
import { liveLedger, reviewSummary } from './gates.mjs';
import { digestOf, extract, outlineText, parseLocator } from './sections.mjs';
import { HARNESS_ROOT, HarnessError, estimateTokens, fileSize, listFiles, readJson, readJsonl, readText, rel, truncate } from './util.mjs';

export const ROLES = ['scout', 'screen', 'map', 'explore', 'adversary', 'verify-certificate', 'draft', 'review', 'repair', 'formalize-statement', 'audit-statement', 'formalize'];
const INLINE_TOKENS = 1200;

export function loadRole(role) {
  if (!ROLES.includes(role)) throw new HarnessError('BAD_ROLE', `Unknown role ${role}; one of ${ROLES.join(', ')}`);
  const text = readText(join(HARNESS_ROOT, 'prompts', `${role}.md`));
  const match = /^---\n([\s\S]*?)\n---\n/.exec(text);
  if (!match) throw new HarnessError('BAD_PROMPT', `prompts/${role}.md has no frontmatter`);
  const meta = {};
  for (const line of match[1].split('\n')) {
    const at = line.indexOf(':');
    if (at === -1) continue;
    const key = line.slice(0, at).trim(), raw = line.slice(at + 1).trim();
    meta[key] = /^[[{]/.test(raw) ? JSON.parse(raw) : /^\d+$/.test(raw) ? Number(raw) : raw;
  }
  return { meta, body: text.slice(match[0].length).trim(), schemaPath: join(HARNESS_ROOT, 'schemas', `${meta.schema}.schema.json`) };
}

export const fill = (text, vars) => text.replace(/\{\{([A-Z_]+)\}\}/g, (all, key) => (vars[key] ?? all));

// --- Context pack --------------------------------------------------------------

function fileItem(campaign, use, mode) {
  const locator = use.slice(use.indexOf(':') + 1);
  const parsed = parseLocator(locator);
  const path = join(campaign.dir, parsed.path);
  if (!existsSync(path)) return null;
  const text = readText(path);
  if (mode === 'digest') {
    const digest = digestOf(text);
    return { title: `${parsed.path} (digest)`, locator, text: digest || outlineText(text, parsed.path) };
  }
  if (mode === 'outline') return { title: `${parsed.path} (outline)`, locator, text: outlineText(text, parsed.path) };
  try {
    const selected = extract(text, parsed);
    return { title: locator, locator, text: selected, full: selected };
  }
  catch { return null; }
}

function special(campaign, use, task) {
  const { paths } = campaign;
  switch (use) {
    case 'direction': {
      const direction = task.direction;
      return direction && { title: `Your direction ${direction.id}`, locator: 'directions.json', text: '```json\n' + JSON.stringify(direction, null, 2) + '\n```' };
    }
    case 'ledger:direction': {
      if (!task.direction) return null;
      const entries = readJsonl(paths.ledger).filter(entry => entry.direction === task.direction?.id);
      if (!entries.length) return null;
      return { title: 'Earlier attempts on this direction', locator: 'ledger.jsonl', text: entries.slice(-10).map(entry => `- ${entry.id} [${entry.outcome}/${entry.status}] ${truncate(entry.claim, 120)} — ${truncate(entry.result || entry.failurePoint || '', 200)} → next: ${truncate(entry.next, 120)} (${entry.file || ''})`).join('\n') };
    }
    case 'ledger:obstructions': {
      const entries = readJsonl(paths.ledger);
      const superseded = new Set(entries.map(entry => entry.supersedes).filter(Boolean));
      const failed = entries.filter(entry => !superseded.has(entry.id) && (entry.status === 'killed' || entry.outcome === 'failed'));
      if (!failed.length) return null;
      const lines = failed.slice(-6).map(entry => `- ${entry.id} (${entry.direction}): ${truncate(entry.method || entry.claim, 100)} — ${truncate(entry.failurePoint || entry.result || 'obstruction unspecified', 200)} → ${entry.file || 'ledger.jsonl'}`);
      if (failed.length > 6) lines.push(`${failed.length - 6} earlier obstructions: discover graph ${campaign.slug} --node attempts.`);
      return { title: 'Recorded route obstructions', locator: 'ledger.jsonl', text: lines.join('\n') };
    }
    case 'promising-attempts': {
      const entries = liveLedger(campaign).filter(entry => entry.status === 'promising' || entry.status === 'resolved');
      if (!entries.length) return null;
      const selected = entries.slice(-4);
      const lines = selected.map(entry => `- ${entry.id} [${entry.outcome}] ${truncate(entry.result || entry.claim, 300)} → ${entry.file || 'ledger.jsonl'}`);
      if (entries.length > selected.length) lines.push(`${entries.length - selected.length} earlier entries in ledger.jsonl.`);
      return { title: 'Promising attempts (open a cited report to draft its argument)', locator: 'ledger.jsonl', text: lines.join('\n') };
    }
    case 'certificates:index': {
      const status = certificateStatus(campaign);
      const lines = Object.entries(status).map(([name, value]) => {
        const manifestPath = join(paths.certificates, name, 'manifest.json');
        const manifest = existsSync(manifestPath) ? readJson(manifestPath) : {};
        return `- certificates/${name}: receipt ${value.reason}; claim: ${truncate(manifest.claim || '?', 200)}; not claimed: ${truncate(manifest.notClaimed || '?', 160)}; verify: \`${(manifest.verifier?.command || []).join(' ')}\``;
      });
      return lines.length ? { title: 'Certificates', locator: 'certificates/', text: lines.join('\n') } : null;
    }
    case 'certificate': {
      if (!task.certificate) return null;
      const dir = certificateDir(campaign, task.certificate);
      if (!existsSync(dir)) return null;
      const manifest = readJson(join(dir, 'manifest.json'), {});
      const locator = `certificates/${task.certificate}`;
      // Generator commands, past verifiers, free-form description and receipts
      // are not part of the independent verifier's initial evidence.
      const contract = { claim: manifest.claim, notClaimed: manifest.notClaimed, format: manifest.format || manifest.dataFormat || 'Unspecified. Inspect the exact data and report any ambiguous convention.' };
      return { title: `Certificate ${task.certificate}`, locator: `${locator}/manifest.json`, text: `${JSON.stringify(contract, null, 2)}\nExact input: ${locator}/certificate.json` };
    }
    case 'proof-certificates': {
      const proof = readText(paths.proof, '');
      const names = new Set(Array.from(proof.matchAll(/\bcertificates\/([a-z0-9][a-z0-9-]*)/g), match => match[1]));
      return names.size ? { title: 'Certificates cited by this proof', locator: 'PROOF.md', text: [...names].map(name => `- certificates/${name}/manifest.json`).join('\n') } : null;
    }
    case 'reviews:defects': {
      const summary = reviewSummary(campaign);
      const defects = summary.current.flatMap(review => (review.defects || []).filter(defect => defect.severity !== 'minor').map(defect => `- ${review.file}#${defect.id} [${defect.severity}] at ${defect.location}: ${defect.description}${defect.suggestedRepair ? `\n  Suggested repair: ${defect.suggestedRepair}` : ''}`));
      const minors = summary.current.flatMap(review => (review.defects || []).filter(defect => defect.severity === 'minor').map(defect => `- ${review.file}#${defect.id} [minor] ${truncate(defect.description, 160)}`));
      return { title: 'Defects to repair (current PROOF.md)', locator: 'reviews/', text: [...defects, ...minors].join('\n') || 'No defects recorded.' };
    }
    case 'proof-appendices': {
      const dir = join(campaign.dir, 'proof');
      if (!existsSync(dir)) return null;
      return { title: 'Proof appendices (expand as needed)', locator: 'proof/', text: listFiles(dir).map(path => `- ${rel(campaign.dir, path)} (~${Math.ceil(fileSize(path) / 4)} tok)`).join('\n') };
    }
    case 'lean:project': {
      const dir = join(campaign.dir, 'formal');
      if (!existsSync(dir)) return { title: 'Lean project', locator: 'formal/', text: 'No formal/ project yet. Create formal/lakefile.toml and formal/lean-toolchain (copy harness/templates/lean/).' };
      const files = listFiles(dir).filter(path => /\.(lean|toml|json)$|lean-toolchain$/.test(path)).map(path => `- ${rel(campaign.dir, path)}`);
      const toolchain = existsSync(join(dir, 'lean-toolchain')) ? readText(join(dir, 'lean-toolchain')).trim() : 'unpinned';
      return { title: 'Lean project', locator: 'formal/', text: `Toolchain: ${toolchain}\n${files.join('\n')}` };
    }
    case 'lean:statement': {
      const lean = campaign.state.lean;
      const dir = join(campaign.dir, 'formal');
      const statements = existsSync(dir) ? listFiles(dir).filter(path => /Statement\.lean$/.test(path)) : [];
      if (!statements.length) return null;
      const receiptPath = join(paths.receipts, 'lean-latest.json');
      const closure = existsSync(receiptPath) ? readJson(receiptPath).statement?.closure : null;
      return { title: 'Lean statement (pinned once audited)', locator: rel(campaign.dir, statements[0]), text: statements.map(path => `\`${rel(campaign.dir, path)}\`\n\`\`\`lean\n${readText(path)}\n\`\`\``).join('\n') + (lean ? `\nClaim ${lean.claim}; main ${lean.main}; polarity ${campaign.state.polarity}${lean.claimFingerprint ? `; pinned fingerprint ${lean.claimFingerprint.slice(0, 12)}` : ''}` : '') + (closure ? `\nProject definitions the statement depends on: ${closure.join(', ')}` : '') };
    }
    case 'lean:receipt': {
      const path = join(paths.receipts, 'lean-latest.json');
      if (!existsSync(path)) return null;
      const receipt = readJson(path);
      return { title: `Last Lean gate: ${receipt.status}`, locator: 'receipts/lean-latest.json', text: [...(receipt.failures || []).map(failure => `- ${failure}`), receipt.build?.exitCode ? '\nBuild tail:\n```\n' + receipt.build.tail + '\n```' : ''].join('\n') };
    }
    default: return undefined;
  }
}

function renderPack(included, omitted) {
  const blocks = included.map(item => `## ${item.title}\n<!-- locator: ${item.locator} · ~${item.tokens} tok -->\n${item.text}`);
  if (omitted.length) blocks.push('## Available on demand\n' + omitted.map(item => `- ${item.locator} (~${item.tokens} tok)`).join('\n'));
  return blocks.join('\n\n');
}

export function buildPack(campaign, inputs, task, budget) {
  const items = [];
  for (const [order, input] of inputs.entries()) {
    const use = input.use;
    let item = special(campaign, use, task);
    if (item === undefined) {
      const mode = use.startsWith('digest:') ? 'digest' : use.startsWith('outline:') ? 'outline' : 'full';
      item = fileItem(campaign, use, mode);
    }
    if (item) items.push({ ...item, priority: input.priority ?? 5, order, tokens: estimateTokens(item.text) });
  }
  // Highest priority first; within a priority, the prompt's own order.
  items.sort((a, b) => a.priority - b.priority || a.order - b.order);
  const included = [], omitted = [];
  for (const [index, item] of items.entries()) {
    // Reserve the locator for each remaining input, including its markup. The
    // role has a handful of inputs, even on campaigns with thousands of files.
    const remaining = [...omitted, ...items.slice(index + 1)];
    const fits = candidate => estimateTokens(renderPack([...included, candidate], remaining)) <= budget;
    // A long report stays on disk even if this role has spare capacity.
    // Reveal the digest or outline first; the locator still reaches every line.
    const longFile = item.full && item.tokens > INLINE_TOKENS;
    if (!longFile && fits(item)) { included.push(item); continue; }
    const alternatives = item.full ? [digestOf(item.full), outlineText(item.full, item.locator.split('#')[0])] : [];
    const shortened = alternatives.filter(text => text && estimateTokens(text) <= INLINE_TOKENS).map(text => ({ ...item, title: `${item.title} (shortened; open ${item.locator} for full text)`, text, tokens: estimateTokens(text) })).find(fits);
    if (shortened) included.push(shortened);
    else omitted.push(item);
  }
  const text = renderPack(included, omitted);
  const required = estimateTokens(text);
  return { included, omitted, used: required <= budget ? required : 0, budget, text: required <= budget ? text : '', required };
}

// --- Prompt assembly -------------------------------------------------------------

// Order is deliberate. Static text first (preamble, role) so repeated runs share
// a cacheable prefix; then slow-changing campaign constants; then the capsule;
// then the volatile pack and step. Providers cache by prefix.
function campaignConstants(campaign, budget) {
  const { state, paths, slug } = campaign;
  const title = truncate(state.title, 160);
  const header = `# Campaign constants\n\nCampaign \`${slug}\`: ${title}. Polarity: ${state.polarity}.${state.fixture ? ' Harness fixture.' : ''}`;
  if (!existsSync(paths.statement)) return `${header}\n\nMissing STATEMENT.md. Report the missing target before drawing a conclusion.`;
  const statement = readText(paths.statement);
  // Every role gets one copy of the frozen target. Ordinary short statements
  // can carry their source and conventions in the same block.
  const limit = Math.min(INLINE_TOKENS, Math.floor(budget / 4));
  let exact, locator;
  try { exact = extract(statement, { anchor: 'exact-statement' }); locator = 'STATEMENT.md#exact-statement'; }
  catch { exact = statement; locator = 'STATEMENT.md'; }
  if (estimateTokens(statement) <= limit) return `${header}\n\n${statement.trimEnd()}`;
  if (estimateTokens(exact) <= limit) return `${header}\n\n${exact}\n\nSource, definitions and scope: STATEMENT.md.`;
  return `${header}\n\nRequired before working: read ${locator} in full (~${estimateTokens(exact)} tokens), using line ranges if needed. Source and conventions: STATEMENT.md.`;
}

export function assemblePrompt({ campaign, role, task = {}, runId }) {
  const { meta, body } = loadRole(role);
  const vars = {
    RUN: runId, SLUG: campaign?.slug || '', DIRECTION: task.direction?.id || '', ATTEMPT: task.attempt || '',
    CERTIFICATE: task.certificate || '', PROOF_SHA: task.proofSha256 || (role === 'review' && campaign && proofHash(campaign)) || '(missing proof)', MAIN: task.main || '', GOAL: task.goal || ''
  };
  const preamble = readText(join(HARNESS_ROOT, 'prompts', '_preamble.md')).trim();
  const keys = new Set([...body.matchAll(/\{\{([A-Z_]+)\}\}/g)].map(match => match[1]));
  if (role === 'review') keys.add('PROOF_SHA');
  const staticBody = body.replace(/\{\{([A-Z_]+)\}\}/g, (_, key) => key === 'RUN' ? '$RUN_ID' : '$' + key);
  const parts = [preamble, `# Role: ${role}\n\n${staticBody}`];
  if (campaign) parts.push(campaignConstants(campaign, meta.budget), buildRoleCapsule(campaign, role));
  const writes = (meta.writes || []).map(pattern => fill(pattern, vars));
  const step = [
    '# This step',
    '',
    `RUN_ID: ${runId}`,
    `ROLE: ${role}`,
    `CAMPAIGN_DIR: ${campaign ? rel(campaign.config.root, campaign.dir) : task.root || ''}`,
    ...[...keys].filter(key => key !== 'RUN').map(key => `${key}: ${vars[key]}`),
    `WRITES: ${writes.join(', ') || '(none)'}`,
    task.note ? `TASK: ${task.note}` : null,
    '',
    `Use the step values above for $VARIABLE references. Work from the repository root. Write only WRITES (relative to CAMPAIGN_DIR). Return the JSON object for schema \`${meta.schema}\`.`
  ].filter(line => line !== null).join('\n');
  const render = packText => [...parts, ...(campaign ? [`# Context pack\n\n${packText}`] : []), step].join('\n\n---\n\n') + '\n';
  const remaining = meta.budget - estimateTokens(render(''));
  if (remaining < 0) throw new HarnessError('PROMPT_BUDGET', `${role}: fixed instructions and task exceed the ${meta.budget}-token prompt budget. Shorten the task note or use a file locator.`);
  const inputs = (meta.inputs || []).filter(input => input.use !== 'file:STATEMENT.md');
  const pack = campaign ? buildPack(campaign, inputs, task, remaining) : { included: [], omitted: [], used: 0, budget: remaining, text: '' };
  if (pack.required > remaining) throw new HarnessError('PROMPT_BUDGET', `${role}: artifact locators need ~${pack.required} tokens; only ${remaining} remain. Shorten the task note or raise the role budget.`);
  const text = render(pack.text);
  return { text, meta, writes, pack, tokens: estimateTokens(text) };
}

export function listRolePrompts() {
  return readdirSync(join(HARNESS_ROOT, 'prompts')).filter(name => name.endsWith('.md') && !name.startsWith('_')).map(name => name.replace(/\.md$/, ''));
}
