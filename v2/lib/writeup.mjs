import { existsSync } from 'node:fs';
import { join } from 'node:path';
import { evidenceSummary } from './certs.mjs';
import { writeMetrics } from './metrics.mjs';
import { readJson, readText, short, writeText } from './util.mjs';

const fmt = n => (n === null || n === undefined ? 'n/a' : Number(n).toLocaleString('en-US'));

// The write-up is generated from the record, never written by a model, so it
// cannot claim more than the receipts show.
export function resultMarkdown(run, problem) {
  const work = join(run.dir, 'work');
  const answer = readJson(join(work, 'ANSWER.json'), null);
  const r = run.receipts || {};
  const lines = [
    `# ${problem.title}`, '',
    `**Label: ${run.label}**${run.fixture ? ' (fixture run, not counted)' : ''} · problem \`${problem.id}\` (${problem.track}) · run \`${run.runId}\``, '',
  ];
  if (problem.track === 'open') lines.push('**Reviewer scope** ' + (r.review?.scope || 'undetermined') + '. A local run does not establish priority or independent-owner acceptance.', '');
  if (run.reasons?.length) lines.push('Why not verified:', ...run.reasons.map(x => `- ${x}`), '');
  if (run.labelNotes?.length) lines.push('Label notes:', ...run.labelNotes.map(x => `- ${x}`), '');
  if (run.policy && !run.policy.requireDifferentRuntime) lines.push('Policy: a review from the same runtime was allowed for this label (`--allow-same-runtime`).', '');
  lines.push('## Statement', '', problem.statement.trim(), '', `Source: ${problem.source?.url || problem.source?.citation}${problem.source?.license ? ` (${problem.source.license})` : ''}. Statement sha256 ${short(run.statementSha)}.`, '');
  if (answer) {
    lines.push('## Answer', '');
    if (problem.track === 'benchmark') lines.push(`Submitted: \`${answer.canonical ?? JSON.stringify(answer.answer)}\` (${answer.kind}). ${r.score ? (r.score.ok ? 'Matches the sealed answer.' : 'Does not match the sealed answer.') : 'Not scored.'}`, '');
    if (answer.summary) lines.push(answer.summary, '');
  }
  lines.push('## Checks', '', '| Check | Result | Detail |', '|---|---|---|');
  const e = evidenceSummary(run);
  const coverage = run.attack?.certificateErrors?.length ? 'Invalid certificate declaration or missing claim link. See the reasons above.' :
    e.certificates === 'none' ? 'No certificate submitted.' :
    e.certificates === 'unknown' ? 'No attack record.' : `${e.passed} of ${e.expected} declared certificates have passing receipts. Each check covers only the stated claim.`;
  lines.push(`| Certificate coverage | ${e.certificates} | ${coverage} |`);
  if (r.score) lines.push(`| Answer commitment | ${r.score.ok ? 'pass' : 'fail'} | ${r.score.detail || ''} |`);
  if (r.audit) lines.push(`| Lean statement audit | ${r.audit.verdict} | by \`${r.audit.identity}\`, fingerprint ${short(r.audit.fingerprint)} |`);
  if (r.lean) lines.push(`| Lean gate | ${r.lean.status} | ${(r.lean.checks || []).filter(c => !c.ok).map(c => `${c.name}: ${c.detail}`).join('; ').replace(/\|/g, '\\|').slice(0, 300) || (r.lean.axioms ? `axioms: ${r.lean.axioms.join(', ') || 'none'}` : r.lean.detail || '')} |`);
  for (const [name, c] of Object.entries(r.certificates || {})) lines.push(`| Certificate ${name} | ${c.status} | checker by \`${c.checkerIdentity || 'n/a'}\`, ${c.independence || ''} |`);
  if (r.review) lines.push(r.review.reviewer
    ? `| Independent review | ${r.review.verdict} | by \`${r.review.reviewer}\` (${r.review.independence}), bound to ${short(r.review.boundTo)} |`
    : `| Independent review | ${r.review.verdict} | review step ${r.review.detail || 'did not run'} |`);
  lines.push('', '## Steps and tokens', '', '| # | Role | Runtime | Status | Tokens | Budget |', '|---|---|---|---|---|---|');
  for (const s of run.steps || []) lines.push(`| ${s.n} | ${s.role} | ${s.runtime}${s.model ? ` (${s.model})` : ''} | ${s.status} | ${fmt(s.usage?.totalTokens)} | ${fmt(s.budgetTokens)} |`);
  const manual = (run.steps || []).filter(s => s.manualAnswer).length;
  lines.push('', `Total: ${fmt(run.tokens)} tokens (runtime-reported; zero-token stages are deterministic${manual ? `; ${manual} manual step(s) report no usage, so this undercounts` : ''}).`, '');
  if (r.review?.defects?.length) lines.push('## Review defects', '', ...r.review.defects.map(d => `- **${d.severity}** ${d.location ? `(${d.location}) ` : ''}${d.text}`), '');
  const proof = readText(join(work, 'PROOF.md'));
  if (proof) lines.push('## Proof (as submitted)', '', proof.trim().replace(/^#\s+/m, '### '), '');
  return lines.join('\n') + '\n';
}

export function writeResult(ctx, run, problem) {
  writeText(join(run.dir, 'RESULT.md'), resultMarkdown(run, problem));
  return writeMetrics(ctx.root);
}
