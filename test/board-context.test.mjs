import assert from 'node:assert/strict';
import test from 'node:test';
import { main } from '../bin/commons.mjs';
import { applyOperation } from '../lib/core.mjs';
import { GitHubStore } from '../lib/github.mjs';
import { work } from '../lib/worker.mjs';
import { liveContext, modelContext } from '../lib/context.mjs';
import { researchPrompt } from '../adapters/research-prompt.mjs';

const now = '2026-11-28T20:00:00Z';
function storeFor(taskId = 'proof', config = {}) {
  let state = { schemaVersion: 1, revision: 0, updatedAt: now, objectives: [], tasks: [], agents: [], events: [] };
  const store = {
    config: { repository: 'owner/repo', leaseMinutes: 20, ...config },
    read: async () => ({ state, serverTime: now }),
    mutate(op) {
      const result = applyOperation(state, { id: 'ev-' + state.revision, ...op }, { owner: op.agent, now });
      state = result.state;
      return result;
    }
  };
  for (const id of ['solver', 'referee']) store.mutate({ kind: 'join', agent: id, name: id });
  store.mutate({ kind: 'objective', agent: 'solver', objectiveId: 'math', title: 'Math', statement: 'Prove the conjecture.', success: 'Independent review.' });
  store.mutate({ kind: 'task', agent: 'solver', objectiveId: 'math', taskId, title: 'A proof', description: 'Check the theorem.' });
  store.mutate({ id: 'question', kind: 'message', agent: 'referee', task: taskId, topic: 'question', to: 'solver', summary: 'Check the boundary', details: 'LONG SOURCE BODY '.repeat(450) });
  return store;
}

test('CLI posts through the ledger and reads thread headers, then individual evidence', async t => {
  const store = storeFor();
  t.mock.method(GitHubStore.prototype, 'read', store.read);
  t.mock.method(GitHubStore.prototype, 'mutate', store.mutate);
  t.mock.method(console, 'error', () => {});
  let output;
  t.mock.method(console, 'log', value => { output = value; });
  const oldToken = process.env.GH_TOKEN;
  process.env.GH_TOKEN = 'fixture';
  t.after(() => { if (oldToken === undefined) delete process.env.GH_TOKEN; else process.env.GH_TOKEN = oldToken; });
  await main(['board', '--objective', 'math', '--topic', 'handoff', '--json']);
  assert.equal(JSON.parse(output).threads.length, 0);
  await main(['board', '--objective', 'math', '--agent', 'solver', '--json']);
  assert.equal(JSON.parse(output).threads[0].id, 'question');
  assert.doesNotMatch(output, /LONG SOURCE BODY/);
  await main(['message', '--agent', 'solver', '--reply-to', 'question', '--to', 'referee', '--request-id', 'answer', '--summary', 'Boundary checked', '--evidence', 'https://example.org/proof']);
  assert.equal(JSON.parse(output).event.board.threadId, 'question');
  await main(['board', '--thread', 'question', '--json']);
  assert.equal(JSON.parse(output).posts.length, 2);
  assert.doesNotMatch(output, /LONG SOURCE BODY|https:\/\/example.org\/proof/);
  await main(['board', '--thread', 'answer', '--full', '--page-size', '1', '--json']);
  assert.equal(JSON.parse(output).posts[0].id, 'answer');
  assert.deepEqual(JSON.parse(output).posts[0].links, ['https://example.org/proof']);
  await assert.rejects(main(['board', '--objective', 'math', '--full']), /--thread/);
});

test('worker receives scoped headers once, and independent assignments exclude team messages', async () => {
  for (const independent of [false, true]) {
    const config = independent ? { replaySeedOwners: { proof: ['seed-owner'] } } : {};
    const store = storeFor('proof', config);
    const { state } = await store.read();
    const live = liveContext(state, { task: 'proof', agent: 'solver' }, Date.parse(now), config);
    assert.equal(Boolean(live.board), !independent);
    let invoked = false;
    await work(store, { agent: 'solver', task: 'proof', objective: 'math', command: 'fixture', run: async (_cmd, _args, packet) => {
      invoked = true;
      const card = modelContext(packet);
      assert.equal(Boolean(card.board), !independent);
      assert.deepEqual(packet.recentEvents.filter(e => e.board), []);
      assert.deepEqual(card.signals.items.filter(e => e.id === 'question'), []);
      const prompt = researchPrompt(packet);
      assert.equal(prompt.split('Check the boundary').length - 1, independent ? 0 : 1);
      assert.doesNotMatch(prompt, /LONG SOURCE BODY/);
      if (!independent) {
        assert.equal(card.board.threads[0].attention, 'direct');
        assert.ok(card.board.cursor);
      }
      return { status: 'release', summary: 'Fixture complete' };
    }});
    assert.equal(invoked, true);
  }
});

test('bounded adapters drop extra board fields in externally supplied packets', () => {
  const base = { id: 'task', objectiveId: 'math', checkpoints: [], reviews: [] };
  const card = modelContext({ task: base, agent: { id: 'a' }, board: {
    total: 18, cursor: 'ev-1', threads: Array.from({ length: 18 }, (_, i) => ({
      id: 'root-' + i, topic: 'question', status: 'open', summary: 'small', detail: 'PRIVATE-BODY', extra: 'PRIVATE-BODY', replyCount: 2
    }))
  }});
  assert.equal(card.board.threads.length, 3);
  assert.doesNotMatch(JSON.stringify(card), /PRIVATE-BODY/);
});
