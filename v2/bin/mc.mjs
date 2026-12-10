#!/usr/bin/env node
import { view } from '../lib/atlas.mjs';
import { existsSync } from 'node:fs';
import { join, resolve } from 'node:path';
import { listProblems, loadProblem, validateProblem } from '../lib/bank.mjs';
import { loadConfig } from '../lib/config.mjs';
import { leanAvailable } from '../lib/lean.mjs';
import { computeMetrics, metricsMarkdown, writeMetrics } from '../lib/metrics.mjs';
import { advance, context, latestRun, loadRun, newRun, pendingRuns, recheckLean, recordManual, resumeRun, runIds, runProblem } from '../lib/pipeline.mjs';
import { claim, complete, enqueue, gitSync, listTasks, reclaimExpired, release } from '../lib/queue.mjs';
import { doctor } from '../lib/runtimes.mjs';
import { commitAnswer } from '../lib/score.mjs';
import { appendLesson, lessonLeaks, lessonsFor, postmortem } from '../lib/lessons.mjs';
import { saveRun } from '../lib/pipeline.mjs';
import { McError, REPO_ROOT, parseArgs, randomHex, readJson, short, writeText } from '../lib/util.mjs';

const HELP = `mc: math-commons-v2 harness

  mc atlas list | next | show ID | graph | check  [--domain NAME] [--method NAME] [--json]
  mc doctor                                   runtimes, lake, config, bank
  mc bank list | show ID | check              problems and validation
  mc bank commit --kind K --value V           print a salted answer commitment
  mc run ID [--author R] [--reviewer R] [--until STAGE] [--budget TOKENS] [--reaudit]
  mc resume ID [--run RUN] [--author R] [--reviewer R]   re-open a run parked by a failure
  mc step ID                                  interactive: show the pending packet, or start a manual run
  mc record ID ANSWER.json [--run RUN] [--role R] [--as NAME] [--session S]
                                              ingest a manual step, then continue (review,
                                              cert-check and audit-statement need --session)
  mc status ID [--run RUN]
  mc enqueue ID...                            add problems to queue/
  mc work [--author R] [--reviewer R] [--max N] [--sync] [--worker NAME]
  mc queue list | reclaim
  mc metrics [--json] [--since ISO] [--out F] headline: tokens per verified result (per tag too)
  mc tag ID RUN TAG                           label a run for per-round metrics (also: mc run --tag)
  mc lessons show ID [--role R]               the lessons a role would see for a problem
  mc lessons add ID [--run RUN] [--worked T] [--failed T] [--lesson "role[,role]: text"]...
                                              append a post-mortem to lessons/LESSONS.md
  mc lean recheck                             re-run the Lean gate for every passing receipt

Runtimes: claude, codex, manual. Config: config.json, config.local.json, MC_CONFIG.`;

const log = message => process.stderr.write(`mc: ${message}\n`);

function ctxFrom(args) {
  const root = resolve(args.root || process.env.MC_ROOT || REPO_ROOT);
  const config = loadConfig(root, args.config || process.env.MC_CONFIG || null);
  if (args['allow-same-runtime']) config.verify.requireDifferentRuntime = false;
  return context({ root, config, log, reaudit: !!args.reaudit });
}

function printRun(run) {
  const tokens = run.steps.reduce((s, x) => s + (x.usage?.totalTokens || 0), 0);
  console.log(`${run.problem}/${run.runId}: stage ${run.stage}, status ${run.status}${run.label ? `, label ${run.label}` : ''}, ${tokens.toLocaleString('en-US')} tokens`);
  for (const s of run.steps) console.log(`  ${s.n}. ${s.role.padEnd(16)} ${String(s.runtime).padEnd(7)} ${String(s.status).padEnd(11)} ${(s.usage?.totalTokens ?? 'n/a').toLocaleString('en-US')} tokens`);
  if (run.reasons?.length) console.log(`  why: ${run.reasons.join('; ')}`);
  if (run.pending) console.log(`  pending: ${run.pending.role}; prompt at ${join(run.dir, run.steps.find(s => s.n === run.pending.n).dir, 'prompt.md')}`);
  if (run.status === 'done') console.log(`  result: ${join(run.dir, 'RESULT.md')}`);
}

async function main(argv) {
  const args = parseArgs(argv);
  const [cmd, sub, ...rest] = args._;
  if (!cmd || cmd === 'help' || args.help) { console.log(HELP); return; }
  const ctx = ctxFrom(args);

  if (cmd === 'atlas') {
    const result = view(ctx.root, sub || 'list', rest[0], args);
    if (args.json) console.log(JSON.stringify(result, null, 2));
    else if (typeof result === 'string') console.log(result);
    else if (Array.isArray(result)) {
      for (const r of result) console.log([r.id, r.domain, r.kind, r.activity.state, r.activity.worker || ''].join('  '));
    } else if (result.title) {
      console.log([result.title, result.source, result.impact, 'First test — ' + result.first, 'Stop — ' + result.stop,
        ...result.evidence.map(e => e.file + '  ' + short(e.sha256)),
        'Related — ' + result.related.join(', '), JSON.stringify(result.activity), result.action].join('\n'));
    } else console.log(JSON.stringify(result));
    return;
  }

  if (cmd === 'doctor') {
    const report = await doctor(ctx.config.runtimes || {});
    const problems = listProblems(ctx.root);
    const bad = problems.map(p => [p.id, validateProblem(p, ctx.root)]).filter(([, e]) => e.length);
    console.log(JSON.stringify({ runtimes: report, lake: leanAvailable(ctx.config.lean?.lake || 'lake'), bank: { problems: problems.length, invalid: Object.fromEntries(bad) }, routing: { author: ctx.config.routing.author, reviewer: ctx.config.routing.reviewer } }, null, 2));
    return;
  }

  if (cmd === 'bank') {
    if (sub === 'list' || !sub) {
      for (const p of listProblems(ctx.root)) console.log(`${p.track.padEnd(9)} ${p.id.padEnd(36)} ${p.lean ? 'lean ' : '     '}${p.title}`);
      return;
    }
    if (sub === 'show') { console.log(JSON.stringify(loadProblem(ctx.root, rest[0]), null, 2)); return; }
    if (sub === 'check') {
      let bad = 0;
      for (const p of listProblems(ctx.root)) { const e = validateProblem(p, ctx.root); if (e.length) { bad++; console.log(`${p.id}: ${e.join('; ')}`); } }
      console.log(bad ? `${bad} invalid problem(s)` : 'bank ok');
      if (bad) process.exitCode = 1;
      return;
    }
    if (sub === 'commit') { console.log(JSON.stringify(commitAnswer(args.kind, args.value), null, 2)); return; }
  }

  if (cmd === 'run') {
    const run = await runProblem(ctx, sub, { author: args.author, reviewer: args.reviewer, until: args.until || 'done', budget: args.budget ? Number(args.budget) : null, tag: typeof args.tag === 'string' ? args.tag : null });
    printRun(run);
    return;
  }

  if (cmd === 'resume') {
    const run = args.run ? loadRun(ctx.root, sub, args.run) : latestRun(ctx.root, sub);
    if (!run) throw new McError('NO_RUN', `No run for ${sub}`);
    printRun(await resumeRun(ctx, run, { author: args.author, reviewer: args.reviewer, until: args.until || 'done' }));
    return;
  }

  if (cmd === 'step') {
    // Never advance a running run that is not waiting on a manual step: another process
    // (mc run, mc work) may be driving it. Show the waiting runs, or start a new one.
    const waiting = pendingRuns(ctx.root, sub);
    if (waiting.length) { waiting.forEach(printRun); return; }
    printRun(await advance(ctx, newRun(ctx, sub, { author: 'manual', reviewer: 'manual' })));
    return;
  }

  if (cmd === 'record') {
    let run;
    if (args.run) run = loadRun(ctx.root, sub, args.run);
    else {
      const waiting = pendingRuns(ctx.root, sub);
      if (waiting.length !== 1) throw new McError('AMBIGUOUS_RUN', `${waiting.length} runs of ${sub} wait on a manual step${waiting.length ? ` (${waiting.map(r => `${r.runId}: ${r.pending.role}`).join(', ')})` : ''}; pass --run RUN`);
      run = waiting[0];
    }
    // The harness cannot see who did a check, so the session that did it must be named.
    if (['review', 'cert-check', 'audit-statement'].includes(run.pending?.role) && typeof args.session !== 'string') {
      throw new McError('NO_SESSION', `recording a ${run.pending.role} needs --session S, a tag for the session that did it (not the author's)`);
    }
    const who = typeof args.as === 'string' ? args.as : 'manual';
    recordManual(run, resolve(rest[0]), `${who}:manual:${typeof args.session === 'string' ? args.session : randomHex(4)}`, { root: ctx.root, role: typeof args.role === 'string' ? args.role : null });
    run = await advance(ctx, run);
    printRun(run);
    return;
  }

  if (cmd === 'status') {
    const run = args.run ? loadRun(ctx.root, sub, args.run) : latestRun(ctx.root, sub);
    if (!run) { console.log(`${sub}: no runs`); return; }
    printRun(run);
    return;
  }

  const queueRoot = join(ctx.root, 'queue');
  if (cmd === 'enqueue') {
    for (const id of [sub, ...rest].filter(Boolean)) {
      loadProblem(ctx.root, id);
      const task = enqueue(queueRoot, { problem: id, createdBy: args.worker || process.env.USER || 'unknown', priority: Number(args.priority || 0) });
      console.log(`queued ${task.id}`);
    }
    return;
  }

  if (cmd === 'queue') {
    if (sub === 'reclaim') { console.log(JSON.stringify(reclaimExpired(queueRoot, { nowIso: new Date().toISOString() }))); return; }
    for (const t of listTasks(queueRoot)) console.log(`${t.state.padEnd(8)} ${t.id.padEnd(40)} ${t.claimedBy || ''} ${t.result?.label || ''}`);
    return;
  }

  if (cmd === 'work') {
    const worker = args.worker || `${process.env.USER || 'worker'}-${randomHex(2)}`;
    const max = Number(args.max || 1);
    for (let i = 0; i < max; i++) {
      if (args.sync) await gitSync({ cwd: ctx.root, message: `queue: sync before claim (${worker})` });
      const task = claim(queueRoot, { worker });
      if (!task) { log('queue is empty'); break; }
      if (args.sync) {
        const synced = await gitSync({ cwd: ctx.root, message: `queue: ${worker} claims ${task.id}` });
        if (synced?.conflict) { log(`lost the race for ${task.id}; dropping it`); continue; }
      }
      log(`claimed ${task.id}`);
      try {
        const run = await runProblem(ctx, task.problem, { author: args.author, reviewer: args.reviewer, budget: task.budget || null });
        complete(queueRoot, task.id, { worker, outcome: 'done', result: { runId: run.runId, label: run.label, tokens: run.tokens } });
        printRun(run);
      } catch (error) {
        complete(queueRoot, task.id, { worker, outcome: 'failed', result: { error: error.message } });
        log(`task ${task.id} failed: ${error.message}`);
      }
      if (args.sync) await gitSync({ cwd: ctx.root, message: `queue: ${worker} finished ${task.id}` });
    }
    return;
  }

  if (cmd === 'lean' && sub === 'recheck') {
    const results = await recheckLean(ctx);
    for (const r of results) console.log(`${r.problem}/${r.runId}: ${r.status}${r.failed.length ? ` (${r.failed.join(', ')})` : ''}`);
    const bad = results.filter(r => r.status !== 'pass').length;
    console.log(`${results.length} Lean receipt(s) rechecked, ${bad} failed`);
    if (bad) process.exitCode = 1;
    return;
  }

  if (cmd === 'tag') {
    const run = loadRun(ctx.root, sub, rest[0]);
    if (!rest[1]) throw new McError('BAD_ARGS', 'mc tag ID RUN TAG');
    run.tag = rest[1]; run.taggedAt = new Date().toISOString();
    saveRun(run);
    console.log(`${sub}/${rest[0]}: tag ${rest[1]}`);
    return;
  }

  if (cmd === 'lessons') {
    const id = rest[0];
    const problem = loadProblem(ctx.root, id);
    if (sub === 'show') {
      for (const l of lessonsFor(ctx.root, { role: args.role || 'attack', problem, config: ctx.config })) console.log(`- [${l.from}] ${l.text}`);
      return;
    }
    if (sub === 'add') {
      const run = args.run ? loadRun(ctx.root, id, args.run) : latestRun(ctx.root, id);
      if (!run) throw new McError('NO_RUN', `No run for ${id}`);
      const lessonArgs = [];
      for (let i = 0; i < argv.length; i++) if (argv[i] === '--lesson' && argv[i + 1]) lessonArgs.push(argv[i + 1]);
      const lessons = lessonArgs.map(text => {
        const m = /^([a-z-]+(?:\s*,\s*[a-z-]+)*):\s*(.+)$/s.exec(text);
        if (!m) throw new McError('BAD_ARGS', `--lesson "${text}": write "role[,role]: text"`);
        return { roles: m[1].split(',').map(r => r.trim()), text: m[2].replace(/\s+/g, ' ').trim() };
      });
      // LESSONS.md is readable from a worker's directory, so nothing in it may name a
      // bank problem or this problem's sealed answer.
      const bankIds = listProblems(ctx.root).map(p => p.id);
      const submitted = runIds(ctx.root, id).map(r => { try { return loadRun(ctx.root, id, r).receipts?.score?.canonical; } catch { return null; } });
      for (const [flag, text] of [['--worked', args.worked], ['--failed', args.failed], ...lessonArgs.map(t => ['--lesson', t])]) {
        const why = typeof text === 'string' ? lessonLeaks(text, problem, bankIds, submitted) : [];
        // One message for every reason, so a refusal does not say which check matched.
        if (why.length) throw new McError('LESSON_LEAK', `${flag} may name a bank problem or a sealed answer; keep lessons generic. Nothing was written.`);
      }
      const entry = postmortem(run, problem, { worked: args.worked || '', failed: args.failed || '', lessons });
      console.log(`appended to ${appendLesson(ctx.root, entry)}`);
      return;
    }
  }

  if (cmd === 'metrics') {
    if (args.since || args.out) {
      const m = computeMetrics(ctx.root, { since: typeof args.since === 'string' ? args.since : null });
      const text = args.json ? JSON.stringify(m, null, 2) + '\n' : metricsMarkdown(m);
      if (typeof args.out === 'string') { writeText(resolve(args.out), text); console.log(`wrote ${args.out}`); } else process.stdout.write(text);
      return;
    }
    const m = args.json ? computeMetrics(ctx.root) : writeMetrics(ctx.root);
    if (args.json) console.log(JSON.stringify(m, null, 2));
    else process.stdout.write(metricsMarkdown(m));
    return;
  }

  throw new McError('BAD_COMMAND', `Unknown command "${cmd}". Run mc help.`);
}

main(process.argv.slice(2)).catch(error => {
  process.stderr.write(`mc: ${error.code ? `${error.code}: ` : ''}${error.message}\n`);
  if (!error.code) process.stderr.write(`${error.stack}\n`);
  process.exitCode = 1;
});
