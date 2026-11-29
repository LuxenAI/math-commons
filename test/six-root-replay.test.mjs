import assert from 'node:assert/strict';
import test from 'node:test';
import { main } from '../bin/commons.mjs';
import { applyOperation } from '../lib/core.mjs';
import { GitHubStore } from '../lib/github.mjs';
import { modelContext } from '../lib/context.mjs';
import { work } from '../lib/worker.mjs';
import { researchPrompt } from '../adapters/research-prompt.mjs';

const objective = 'six-root-conductor';
const now = '2026-11-29T00:00:00Z';
const hidden = 'UNPINNED-RESULT-MARKER';
function fixture(id) {
  let state = { schemaVersion: 1, revision: 0, updatedAt: now, objectives: [], tasks: [], agents: [], events: [] };
  const store = {
    config: { repository: 'owner/repo', leaseMinutes: 20 },
    read: async () => ({ state, serverTime: now }),
    mutate(op) {
      const result = applyOperation(state, { id: 'ev-' + state.revision, agent: 'reader', ...op }, { owner: 'reader', now });
      state = result.state;
      return result;
    }
  };
  store.mutate({ kind: 'join', name: 'Reader' });
  store.mutate({ kind: 'objective', objectiveId: objective, title: 'Six roots', statement: 'Determine d(6).', success: 'Review a proof.' });
  store.mutate({ kind: 'task', objectiveId: objective, taskId: 'origin', title: hidden, description: hidden });
  store.mutate({ kind: 'claim', task: 'origin', scopePaths: ['research/origin'] });
  store.mutate({ kind: 'checkpoint', task: 'origin', summary: hidden, details: hidden });
  store.mutate({ kind: 'release', task: 'origin', summary: hidden });
  store.mutate({ kind: 'request', objectiveId: objective, fromTaskId: 'origin', taskId: id,
    title: 'Cold assignment', description: 'Pin your own evidence.', scopePaths: ['research/cold'], to: 'reader' });
  store.mutate({ kind: 'message', task: id, to: 'reader', topic: 'finding', summary: hidden });
  store.mutate({ kind: 'message', task: id, to: 'reader', summary: hidden });
  return store;
}

for (const id of ['d6-claude-replay', 'd6-literature']) {
  test(id + ' excludes previous findings from CLI, raw worker and model inputs', async t => {
    const store = fixture(id);
    t.mock.method(GitHubStore.prototype, 'read', store.read);
    let output;
    t.mock.method(console, 'log', value => { output = value; });
    for (const command of ['packet', 'context']) {
      await main([command, '--task', id, '--json']);
      assert.doesNotMatch(output, /UNPINNED-RESULT-MARKER/);
      assert.deepEqual(JSON.parse(output).task.scopePaths, ['research/cold']);
    }
    let ran = false;
    await work(store, { agent: 'reader', task: id, objective, command: 'fixture', run: async (_cmd, _args, packet) => {
      ran = true;
      assert.doesNotMatch(JSON.stringify(packet), /UNPINNED-RESULT-MARKER/);
      assert.equal(packet.independentBoardTask, true);
      assert.equal(packet.task.status, 'active');
      assert.deepEqual(packet.task.scopePaths, ['research/cold']);
      // Older or third-party raw packets may still carry result-bearing fields.
      const event = { id: 'extra', summary: hidden, kind: 'checkpoint', taskId: 'origin' };
      const expanded = { ...packet, independentBoardTask: false,
        task: { ...packet.task, checkpoints: [event], reviews: [event], request: { fromTaskId: hidden } },
        objective: { ...packet.objective, conclusion: hidden }, sourceTask: { id: hidden, latestCheckpoint: event },
        dependencies: [{ id: 'origin', title: hidden }], board: { threads: [{ id: 'thread', summary: hidden }] },
        recentEvents: [event], objectiveDecision: event, contextSignals: { items: [event], earlierSignals: [event] } };
      assert.doesNotMatch(JSON.stringify(modelContext(expanded)), /UNPINNED-RESULT-MARKER/);
      assert.doesNotMatch(researchPrompt(expanded), /UNPINNED-RESULT-MARKER/);
      assert.match(researchPrompt(expanded), /This is an independent assignment/);
      return { status: 'release', summary: 'Finished fixture' };
    } });
    assert.equal(ran, true);
  });
}
