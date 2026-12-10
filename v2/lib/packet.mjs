import { existsSync } from 'node:fs';
import { join } from 'node:path';
import { McError, REPO_ROOT, estimateTokens, sha256, readText, relInside, short } from './util.mjs';

// A packet is everything a role sees. The static role prompt comes first so the
// prefix is identical across runs (provider caches hit); the problem and the
// role's own inputs follow, each capped. Files over the cap travel as path, hash
// and head; the worker opens the rest only if its question needs it. No
// transcript of another step is ever included.
export function rolePrompt(role, root = REPO_ROOT) {
  const text = readText(join(root, 'prompts', `${role}.md`));
  if (text === null) throw new McError('NO_PROMPT', `prompts/${role}.md is missing`);
  return text.trim();
}

// Keep each locator even when the combined file previews would exceed the cap.
// The estimate elsewhere is in UTF-8 bytes / 4. Never cut through a code point.
function preview({ label, path, display, maxTokens }, cap) {
  if (!existsSync(path)) return () => '### ' + label + '\n(missing: ' + display + ')';
  const text = readText(path);
  if (text === null) throw new McError('UNREADABLE_INPUT', display);
  const bytes = Buffer.from(text);
  const head = `### ${label} (\`${display}\`, sha256 ${sha256(bytes)}, ~${estimateTokens(text)} tokens)`;
  return limit => {
    let n = 4 * Math.min(limit, cap, maxTokens ?? cap);
    if (n >= bytes.length) return head + '\n\n' + fence(text);
    while (n > 0 && (bytes[n] & 0xc0) === 0x80) n--;
    return head + (n ? '\n\n' + fence(bytes.toString('utf8', 0, n)) : '') +
      `\n[truncated. Open \`${display}\` for the full input.]`;
  };
}

function fence(text) {
  const width = (text.match(/`{3,}/g) || []).reduce((n, run) => Math.max(n, run.length + 1), 3);
  const ticks = '`'.repeat(width);
  return ticks + '\n' + text.trimEnd() + '\n' + ticks;
}

export function buildPacket({ role, problem, statementSha, files = [], notes = [], lessons = [], budgetTokens, cwd, config, root = REPO_ROOT }) {
  const cap = config?.packet?.fileTokens ?? 3000;
  const sections = [
    `<!-- mc-role: ${role} -->`,
    rolePrompt(role, root),
    '## Problem',
    // A benchmark source often states the answer (e.g. a formal-conjectures docstring), so the attack never sees it.
    `- id: \`${problem.id}\` (${problem.track} track)\n- title: ${problem.title}\n${role === 'attack' && problem.track === 'benchmark' ? '' : `- source: ${problem.source?.url || problem.source?.citation}\n`}- statement sha256: ${short(statementSha)}`,
    fence(problem.statement.trim()),
  ];
  if (notes.length) sections.push('## Notes from the harness', notes.map(n => `- ${n}`).join('\n'));
  // Post-mortems of earlier runs on other problems (lessons/LESSONS.md): advice, not facts about this problem.
  if (lessons.length) sections.push('## Lessons from earlier runs', 'Generic advice distilled from post-mortems of other problems. Use what applies; none of it is evidence about this problem.', lessons.map(l => `- ${l.text}`).join('\n'));
  const previews = files.map(f => preview(f, cap));
  const limits = `## Run limits\n- Working directory: \`${relInside(root, cwd)}\` (your current directory). Write only inside it.\n- Token budget for this step: ${Number.isFinite(budgetTokens) ? budgetTokens.toLocaleString('en-US') : 'unlimited'} (the harness stops the step when it is spent).\n- Return only the JSON object the schema asks for.`;
  const maxTokens = config?.packet?.maxTokens ?? 9000;
  if (![cap, maxTokens].every(n => Number.isSafeInteger(n) && n >= 0)) throw new McError('BAD_CAP', 'Invalid packet limits');
  const render = n => [...sections, ...(files.length ? ['## Inputs', ...previews.map(show => show(n))] : []), limits].join('\n\n') + '\n';
  let limit = Math.min(cap, maxTokens);
  let prompt = render(limit);
  while (estimateTokens(prompt) > maxTokens && limit > 0 && previews.length) {
    limit = Math.floor(limit / 2);
    prompt = render(limit);
  }
  const tokens = estimateTokens(prompt);
  return { prompt, tokens, overCap: tokens > maxTokens };
}
