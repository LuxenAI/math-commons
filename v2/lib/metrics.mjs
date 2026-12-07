import { existsSync, readdirSync } from 'node:fs';
import { join } from 'node:path';
import { readJson, writeJson, writeText } from './util.mjs';

// Headline: tokens per verified result. Every step's runtime-reported tokens
// count, including failed and over-budget runs; nothing is estimated. Runs with
// a step whose usage is unknown (manual steps) are counted and flagged.
export function collectRuns(root) {
  const runsRoot = join(root, 'runs');
  const out = [];
  if (!existsSync(runsRoot)) return out;
  for (const problem of readdirSync(runsRoot).sort()) {
    const dir = join(runsRoot, problem);
    for (const runId of readdirSync(dir).sort()) {
      const state = readJson(join(dir, runId, 'state.json'));
      if (state?.status === 'done') out.push(state);
    }
  }
  return out;
}

function summarize(runs) {
  const s = { runs: runs.length, verified: 0, refuted: 0, unverified: 0, tokens: 0, cacheReadTokens: 0, outputTokens: 0, costUsd: 0, costReported: 0, usageMissingRuns: 0, byRole: {} };
  for (const run of runs) {
    s[run.label] = (s[run.label] || 0) + 1;
    let missing = false;
    for (const step of run.steps || []) {
      if (step.status === 'pending') continue;
      if (!step.usage) { if (step.status !== 'over-budget' || step.detail !== 'problem budget already spent') missing = true; continue; }
      const u = step.usage;
      s.tokens += u.totalTokens || 0;
      s.cacheReadTokens += u.cacheReadTokens || 0;
      s.outputTokens += u.outputTokens || 0;
      if (typeof u.costUsd === 'number' && (u.totalTokens || 0) > 0) { s.costUsd += u.costUsd; s.costReported++; }
      const role = (s.byRole[step.role] ||= { steps: 0, tokens: 0 });
      role.steps++; role.tokens += u.totalTokens || 0;
    }
    if (missing) s.usageMissingRuns++;
  }
  s.tokensPerVerified = s.verified ? Math.round(s.tokens / s.verified) : null;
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
    definition: 'all input (uncached, cache-write, cache-read) plus output tokens reported by the runtimes, over every counted run, divided by runs labelled verified',
    overall: summarize(runs),
    tracks,
    tags,
    since,
    excludedFixtureRuns: all.length - runs.length,
    runs: runs.map(r => ({
      problem: r.problem, runId: r.runId, track: r.track, tag: r.tag || null, label: r.label, tokens: r.tokens ?? null, reasons: r.reasons || [], labelNotes: r.labelNotes || [],
      sameRuntimeAllowed: r.policy ? !r.policy.requireDifferentRuntime : false,
      minutes: r.finishedAt && r.createdAt ? Math.round((Date.parse(r.finishedAt) - Date.parse(r.createdAt)) / 60000) : null,
      lessonsInjected: (r.steps || []).reduce((n, s) => n + (s.lessons?.length || 0), 0),
      manualSteps: (r.steps || []).filter(s => s.manualAnswer).length,
    })),
  };
}

const fmt = n => (n === null || n === undefined ? 'n/a' : Number(n).toLocaleString('en-US'));
const pct = x => (x === null || x === undefined ? 'n/a' : `${(100 * x).toFixed(0)}%`);

export function metricsMarkdown(m) {
  const lines = [`# ${m.since ? `Metrics since ${m.since}` : 'Metrics'}`, '', `Headline: **${m.headline}** (lower is better). ${m.definition}.`, ''];
  lines.push('| Track | Runs | Verified | Refuted | Unverified | Tokens | Tokens per verified result | Solve rate | Cache-read share | CLI-reported USD |', '|---|---|---|---|---|---|---|---|---|---|');
  for (const [name, s] of [['benchmark', m.tracks.benchmark], ['open', m.tracks.open], ['all', m.overall]]) {
    lines.push(`| ${name} | ${s.runs} | ${s.verified} | ${s.refuted} | ${s.unverified} | ${fmt(s.tokens)} | **${fmt(s.tokensPerVerified)}** | ${pct(s.solveRate)} | ${pct(s.cacheReadShare)} | ${s.costReported ? `$${s.costUsd.toFixed(2)} (${s.costReported} step${s.costReported === 1 ? '' : 's'})` : 'n/a'} |`);
  }
  if (Object.keys(m.tags || {}).length) {
    lines.push('', '## By tag', '', '| Tag | Runs | Verified | Refuted | Unverified | Tokens | Tokens per verified result | Solve rate |', '|---|---|---|---|---|---|---|---|');
    for (const [tag, s] of Object.entries(m.tags)) lines.push(`| ${tag} | ${s.runs} | ${s.verified} | ${s.refuted} | ${s.unverified} | ${fmt(s.tokens)} | **${fmt(s.tokensPerVerified)}** | ${pct(s.solveRate)} |`);
  }
  const relaxed = (m.runs || []).filter(r => r.sameRuntimeAllowed && r.label === 'verified').length;
  if (relaxed) lines.push('', `${relaxed} verified run(s) were labelled with a same-runtime review allowed (\`--allow-same-runtime\`).`);
  if (m.overall.usageMissingRuns) lines.push('', `${m.overall.usageMissingRuns} run(s) include a step with no reported usage (manual steps); their tokens are undercounted.`);
  if (m.excludedFixtureRuns) lines.push('', `${m.excludedFixtureRuns} fixture run(s) excluded.`);
  lines.push('', '## Runs', '', '| Problem | Run | Track | Tag | Label | Tokens | Minutes | Lessons in packets | Why not verified / notes |', '|---|---|---|---|---|---|---|---|---|');
  for (const r of m.runs) lines.push(`| ${r.problem} | [${r.runId}](../runs/${r.problem}/${r.runId}/RESULT.md) | ${r.track} | ${r.tag || ''} | ${r.label} | ${fmt(r.tokens)}${r.manualSteps ? ` (+${r.manualSteps} manual)` : ''} | ${r.minutes ?? 'n/a'} | ${r.lessonsInjected ?? 0} | ${[...(r.reasons || []), ...(r.labelNotes || [])].join('; ').replace(/\|/g, '\\|')} |`);
  return lines.join('\n') + '\n';
}

export function writeMetrics(root) {
  const m = computeMetrics(root);
  writeJson(join(root, 'results', 'metrics.json'), m);
  writeText(join(root, 'results', 'METRICS.md'), metricsMarkdown(m));
  return m;
}
