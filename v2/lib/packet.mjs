import { existsSync } from 'node:fs';
import { join } from 'node:path';
import { McError, REPO_ROOT, estimateTokens, fileSha256, readText, relInside, short } from './util.mjs';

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

function fileBlock({ label, path, display, maxTokens }) {
  if (!existsSync(path)) return `### ${label}\n(missing: ${display})`;
  const text = readText(path, '');
  const tokens = estimateTokens(text);
  const head = `### ${label} (\`${display}\`, sha256 ${short(fileSha256(path))}, ~${tokens} tokens)`;
  if (tokens <= maxTokens) return `${head}\n\n${fence(text)}`;
  const cut = text.slice(0, maxTokens * 4);
  return `${head}\n\n${fence(cut)}\n\n[truncated at ~${maxTokens} tokens; open \`${display}\` for the rest]`;
}

const fence = text => {
  const ticks = text.includes('```') ? '````' : '```';
  return `${ticks}\n${text.replace(/\s+$/, '')}\n${ticks}`;
};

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
  if (files.length) sections.push('## Inputs', ...files.map(f => fileBlock({ maxTokens: cap, ...f })));
  sections.push('## Run limits', `- Working directory: \`${relInside(root, cwd)}\` (your current directory). Write only inside it.\n- Token budget for this step: ${Number.isFinite(budgetTokens) ? budgetTokens.toLocaleString('en-US') : 'unlimited'} (the harness stops the step when it is spent).\n- Return only the JSON object the schema asks for.`);
  let prompt = sections.join('\n\n') + '\n';
  const maxTokens = config?.packet?.maxTokens ?? 9000;
  const tokens = estimateTokens(prompt);
  return { prompt, tokens, overCap: tokens > maxTokens };
}
