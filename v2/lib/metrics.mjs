import { existsSync, readdirSync } from 'node:fs';
import { join } from 'node:path';
import { evidenceSummary } from './certs.mjs';
import { readJson, writeJson, writeText } from './util.mjs';

// Headline: tokens per verified result. Every step's runtime-reported tokens
// count, including failed, over-budget and unfinished runs; nothing is estimated.
// Runs with a step whose usage is unknown (manual steps, or a runtime step stopped
// before it reported usage) are counted and flagged, and the headline is then a
// lower bound.
export function collectRuns(root) {
  const runsRoot = join(root, 'runs');
  const out = [];
  if (!existsSync(runsRoot)) return out;
  for (const problem of readdirSync(runsRoot).sort()) {
    const dir = join(runsRoot, problem);
    for (const runId of readdirSync(dir).sort()) {
      const state = readJson(join(dir, runId, 'state.json'));
      if (state) out.push(state);
    }
  }
  return out;
}

// A step whose runtime reported no total. Two kinds spend nothing worth counting:
// the skip once the problem budget is spent, and a step that failed within a
// minute of starting (a start or auth failure).
export function usageMissing(step) {
  if (step.status === 'pending' || typeof step.usage?.totalTokens === 'number') return false;
  if (step.status === 'over-budget' && step.detail === 'problem budget already spent') return false;
  if (step.status === 'failed' && Date.parse(step.finishedAt) - Date.parse(step.startedAt) < 60_000) return false;
  return true;
}

// Strictly verified: labelled under a policy that required a different runtime,
// reviewed from a different runtime, with no same-runtime, declared-runtime or
// every-claim-cited note. A runtime declared with mc record --as is not observed,
// so it never counts here even when verify.trustDeclaredRuntime let it through.
// A run labelled before the policy was recorded does not count.
const CAVEAT = /same runtime|runtime declared|every claim is cited/;
export const strictlyVerified = run => run.status === 'done' && run.label === 'verified' && run.policy?.requireDifferentRuntime === true
  && run.receipts?.review?.independence === 'different-runtime' && !(run.labelNotes || []).some(n => CAVEAT.test(n));

// An unfinished run (running, waiting on a manual step, abandoned or killed) is
// 'incomplete': its tokens count and it stays in the solve-rate denominator.
const labelOf = run => (run.status === 'done' ? run.label : 'incomplete');

function summarize(runs) {
  const s = { runs: runs.length, verified: 0, verifiedStrict: 0, refuted: 0, unverified: 0, incomplete: 0, tokens: 0, cacheReadTokens: 0, outputTokens: 0, costUsd: 0, costReported: 0, usageMissingRuns: 0, tokensComplete: 0, verifiedComplete: 0, verifiedUsageMissing: 0, byRole: {} };
  s.verifiedEvidence = { certificates: 0, lean: 0, either: 0, answerOnly: 0, incompleteCertificates: 0 };
  for (const run of runs) {
    const label = labelOf(run);
    s[label] = (s[label] || 0) + 1;
    if (strictlyVerified(run)) s.verifiedStrict++;
    if (label === 'verified') {
      const e = evidenceSummary(run), counts = s.verifiedEvidence;
      if (e.certificates === 'checked') counts.certificates++;
      if (e.lean) counts.lean++;
      if (e.certificates === 'checked' || e.lean) counts.either++;
      if (e.certificates === 'none' && !e.lean && e.answer) counts.answerOnly++;
      if (e.certificates === 'incomplete') counts.incompleteCertificates++;
    }
    let missing = false, tokens = 0;
    for (const step of run.steps || []) {
      if (step.status === 'pending') continue;
      if (usageMissing(step)) { missing = true; continue; }
      if (!step.usage) continue;
      const u = step.usage;
      tokens += u.totalTokens || 0;
      s.cacheReadTokens += u.cacheReadTokens || 0;
      s.outputTokens += u.outputTokens || 0;
      if (typeof u.costUsd === 'number' && (u.totalTokens || 0) > 0) { s.costUsd += u.costUsd; s.costReported++; }
      const role = (s.byRole[step.role] ||= { steps: 0, tokens: 0 });
      role.steps++; role.tokens += u.totalTokens || 0;
    }
    s.tokens += tokens;
    if (missing) s.usageMissingRuns++;
    else s.tokensComplete += tokens;
    if (label === 'verified') { if (missing) s.verifiedUsageMissing++; else s.verifiedComplete++; }
  }
  // With usage missing, tokens undercount and both per-result figures are lower
  // bounds; tokensPerVerifiedComplete uses fully metered runs only.
  s.tokensPerVerified = s.verified ? Math.round(s.tokens / s.verified) : null;
  s.tokensPerStrictVerified = s.verifiedStrict ? Math.round(s.tokens / s.verifiedStrict) : null;
  s.tokensPerVerifiedComplete = s.verifiedComplete ? Math.round(s.tokensComplete / s.verifiedComplete) : null;
  s.solveRate = s.runs ? s.verified / s.runs : null;
  s.cacheReadShare = s.tokens ? s.cacheReadTokens / s.tokens : null;
  s.costUsd = Math.round(s.costUsd * 10000) / 10000;
  return s;
}

export function computeMetrics(root, { includeFixtures = false, since = null } = {}) {
  const all = collectRuns(root).filter(r => !since || String(r.createdAt || '') >= since);
  const runs = all.filter(r => includeFixtures || !r.fixture);
  const tags = {};
  for (const tag of [...new Set(runs.map(r => r.tag).filter(Boolean))].sort()) tags[tag] = summarize(runs.filter(r => r.tag === tag));
  const tracks = {};
  for (const track of ['benchmark', 'open']) tracks[track] = summarize(runs.filter(r => r.track === track));
  return {
    headline: 'tokens per verified result',
    definition: 'all input (uncached, cache-write, cache-read) plus output tokens reported by the runtimes, over every counted run (failed and unfinished runs included), divided by runs labelled verified',
    overall: summarize(runs),
    tracks,
    tags,
    since,
    excludedFixtureRuns: all.length - runs.length,
    runs: runs.map(r => {
      const done = r.status === 'done';
      return {
        evidence: evidenceSummary(r),
        problem: r.problem, runId: r.runId, track: r.track, tag: r.tag || null, label: labelOf(r), status: r.status || null, stage: r.stage || null, strict: strictlyVerified(r),
        tokens: done ? r.tokens ?? null : (r.steps || []).reduce((n, s) => n + (s.usage?.totalTokens || 0), 0),
        reasons: done ? r.reasons || [] : [`unfinished: ${r.status} at ${r.stage}${r.pending ? `, waiting on a manual ${r.pending.role}` : ''}`],
        labelNotes: r.labelNotes || [],
        sameRuntimeAllowed: r.policy ? !r.policy.requireDifferentRuntime : false,
        minutes: r.finishedAt && r.createdAt ? Math.round((Date.parse(r.finishedAt) - Date.parse(r.createdAt)) / 60000) : null,
        lessonsInjected: (r.steps || []).reduce((n, s) => n + (s.lessons?.length || 0), 0),
        manualSteps: (r.steps || []).filter(s => s.manualAnswer).length,
        usageMissingSteps: (r.steps || []).filter(usageMissing).length,
      };
    }),
  };
}

const fmt = n => (n === null || n === undefined ? 'n/a' : Number(n).toLocaleString('en-US'));
const pct = x => (x === null || x === undefined ? 'n/a' : `${(100 * x).toFixed(0)}%`);
// A per-result figure over tokens that undercount is a lower bound.
const bound = (s, x) => `${s.usageMissingRuns && x !== null && x !== undefined ? '≥ ' : ''}${fmt(x)}`;

export function metricsMarkdown(m) {
  const lines = [`# ${m.since ? `Metrics since ${m.since}` : 'Metrics'}`, '', `Headline: **${m.headline}** (lower is better). ${m.definition}.`, ''];
  lines.push('| Track | Runs | Verified | Strictly verified | Refuted | Unverified | Incomplete | Tokens | Tokens per verified result | Tokens per strictly verified result | Solve rate | Cache-read share | CLI-reported USD |', '|---|---|---|---|---|---|---|---|---|---|---|---|---|');
  for (const [name, s] of [['benchmark', m.tracks.benchmark], ['open', m.tracks.open], ['all', m.overall]]) {
    lines.push(`| ${name} | ${s.runs} | ${s.verified} | ${s.verifiedStrict} | ${s.refuted} | ${s.unverified} | ${s.incomplete} | ${fmt(s.tokens)} | **${bound(s, s.tokensPerVerified)}** | ${bound(s, s.tokensPerStrictVerified)} | ${pct(s.solveRate)} | ${pct(s.cacheReadShare)} | ${s.costReported ? `$${s.costUsd.toFixed(2)} (${s.costReported} step${s.costReported === 1 ? '' : 's'})` : 'n/a'} |`);
  }
  if (Object.keys(m.tags || {}).length) {
    lines.push('', '## By tag', '', '| Tag | Runs | Verified | Strictly verified | Refuted | Unverified | Incomplete | Tokens | Tokens per verified result | Tokens per strictly verified result | Solve rate |', '|---|---|---|---|---|---|---|---|---|---|---|');
    for (const [tag, s] of Object.entries(m.tags)) lines.push(`| ${tag} | ${s.runs} | ${s.verified} | ${s.verifiedStrict} | ${s.refuted} | ${s.unverified} | ${s.incomplete} | ${fmt(s.tokens)} | **${bound(s, s.tokensPerVerified)}** | ${bound(s, s.tokensPerStrictVerified)} | ${pct(s.solveRate)} |`);
  }
  lines.push('', 'Strictly verified: labelled under a policy that required a different runtime, reviewed from a different runtime, and no same-runtime, declared-runtime or every-claim-cited note (a run labelled before the policy was recorded does not count).');
  const relaxed = (m.runs || []).filter(r => r.sameRuntimeAllowed && r.label === 'verified').length;
  if (relaxed) lines.push('', `${relaxed} verified run(s) were labelled with a same-runtime review allowed (\`--allow-same-runtime\`).`);
  const o = m.overall;
  if (o.verifiedEvidence) {
    lines.push('', '## Machine checks on verified runs', '',
      '| Track | Verified | Certificates checked | Lean passed | Either or both | Answer only | Incomplete certificates |',
      '|---|---|---|---|---|---|---|');
    for (const [track, summary] of Object.entries(m.tracks)) {
      const e = summary.verifiedEvidence;
      lines.push(`| ${track} | ${summary.verified} | ${e.certificates} | ${e.lean} | ${e.either} | ${e.answerOnly} | ${e.incompleteCertificates} |`);
    }
    lines.push('', 'These counts describe stored receipts. They preserve historical labels. A certificate checks its stated claim only. Answer only means the commitment matched without a certificate or a passing Lean gate. Reviewer independence is counted separately.');
  }
  if (o.usageMissingRuns) lines.push('', `${o.usageMissingRuns} run(s), ${o.verifiedUsageMissing} of them verified, include a step with no reported usage (a manual step, or a runtime step stopped before it reported usage); their tokens are undercounted, so the per-result figures are lower bounds (≥). Fully metered runs only: ${fmt(o.tokensComplete)} tokens, ${o.verifiedComplete} verified, ${fmt(o.tokensPerVerifiedComplete)} tokens per verified result.`);
  if (o.incomplete) lines.push('', `${o.incomplete} run(s) are unfinished (running, waiting on a manual step, or abandoned): their tokens count and they stay in the solve-rate denominator, but none counts as verified.`);
  if (m.excludedFixtureRuns) lines.push('', `${m.excludedFixtureRuns} fixture run(s) excluded.`);
  lines.push('', '## Runs', '', '| Problem | Run | Track | Tag | Label | Tokens | Minutes | Lessons in packets | Why not verified / notes |', '|---|---|---|---|---|---|---|---|---|');
  for (const r of m.runs) {
    const unmetered = (r.usageMissingSteps || 0) - (r.manualSteps || 0);
    lines.push(`| ${r.problem} | [${r.runId}](../runs/${r.problem}/${r.runId}/${r.label === 'incomplete' ? 'state.json' : 'RESULT.md'}) | ${r.track} | ${r.tag || ''} | ${r.label}${r.label === 'verified' && !r.strict ? ' (not strict)' : ''} | ${fmt(r.tokens)}${r.manualSteps ? ` (+${r.manualSteps} manual)` : ''}${unmetered > 0 ? ` (+${unmetered} unmetered)` : ''} | ${r.minutes ?? 'n/a'} | ${r.lessonsInjected ?? 0} | ${[...(r.reasons || []), ...(r.labelNotes || [])].join('; ').replace(/\|/g, '\\|')} |`);
  }
  return lines.join('\n') + '\n';
}

export function writeMetrics(root) {
  const m = computeMetrics(root);
  writeJson(join(root, 'results', 'metrics.json'), m);
  writeText(join(root, 'results', 'METRICS.md'), metricsMarkdown(m));
  return m;
}
