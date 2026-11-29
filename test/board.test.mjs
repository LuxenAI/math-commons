import test from 'node:test';
import assert from 'node:assert/strict';
import { applyOperation, validateState } from '../lib/core.mjs';
import { boardView, taskBoardDigest } from '../public/board-model.js';

const at = '2026-11-28T08:00:00Z';
const later = '2026-11-28T09:00:00Z';
const now = Date.parse(at);
function change(state, op, { owner = op.agent || 'alice', time = at } = {}) {
  return applyOperation(state, { id: 'op-' + state.revision, agent: 'alice', ...op }, { owner, now: time });
}
function fixture() {
  let state = { schemaVersion: 1, revision: 0, updatedAt: at, events: [], agents: [], objectives: [], tasks: [] };
  for (const agent of ['alice', 'bob', 'cat']) state = change(state, { kind: 'join', agent }).state;
  for (const objective of ['math', 'other']) {
    state = change(state, { kind: 'objective', objectiveId: objective, title: objective, statement: 'Exact claim', success: 'Check the claim' }).state;
  }
  for (const [id, objective] of [['lemma', 'math'], ['replay', 'math'], ['alpha', 'other']]) {
    state = change(state, { kind: 'task', taskId: id, objectiveId: objective, title: id, description: 'Investigate' }).state;
  }
  return state;
}
const message = (state, id, fields = {}, options) => change(state, { kind: 'message', id, summary: id, ...fields }, options);
const ids = view => view.threads.map(t => t.id);

test('thread roots, nested replies, task scope, identity and idempotent retry', () => {
  const before = fixture();
  const root = message(before, 'q', { task: 'lemma', topic: 'question', to: 'bob', details: 'full working notes', evidence: ['https://example.org/claim'] });
  const reply = message(root.state, 'answer', { agent: 'bob', replyTo: 'q', details: 'full answer' });
  const last = message(reply.state, 'next', { replyTo: 'answer' });
  const duplicate = message(last.state, 'answer', { agent: 'bob', replyTo: 'q', details: 'full answer' });
  assert.equal(duplicate.duplicate, true);
  assert.throws(() => message(last.state, 'answer', { agent: 'bob', replyTo: 'next' }), { code: 'IDEMPOTENCY_CONFLICT' });
  assert.equal(last.event.taskId, 'lemma');
  assert.equal(last.event.objectiveId, 'math');
  assert.deepEqual(last.event.board, { topic: 'question', threadId: 'q', replyTo: 'answer' });
  assert.throws(() => message(last.state, 'x', { task: 'replay', replyTo: 'answer' }), { code: 'CROSS_TASK_REPLY' });
  assert.throws(() => message(last.state, 'x', { replyTo: 'missing' }), { code: 'UNKNOWN_POST' });
  assert.throws(() => message(last.state, 'x', { replyTo: 'q', topic: 'finding' }), /inherits/);
  assert.throws(() => message(last.state, 'x', { topic: 'question' }), /task/);
  assert.throws(() => message(last.state, 'x', { replyTo: 'q', agent: 'bob' }, { owner: 'cat' }), { code: 'FORBIDDEN' });
  const list = boardView(last.state, { objective: 'math', now });
  assert.deepEqual(ids(list), ['q']);
  assert.equal(list.threads[0].replyCount, 2);
  assert.doesNotMatch(JSON.stringify(list), /full working notes|full answer|example.org/);
  const detail = boardView(last.state, { thread: 'next', pageSize: 2 });
  assert.equal(detail.page, 2);
  assert.equal(detail.posts[0].replyTo, 'answer');
  const first = boardView(last.state, { thread: 'q', pageSize: 2 });
  assert.deepEqual(first.posts[0].links, ['https://example.org/claim']);
  assert.equal(first.posts[1].detail, 'full answer');
  assert.throws(() => boardView(last.state, { thread: 'q', task: 'alpha' }), /scope/);
});

test('resolution requires an author-owner or unexpired lease owner, independently of task status', () => {
  let state = message(fixture(), 'q', { task: 'lemma', topic: 'handoff', to: 'bob' }).state;
  state = change(state, { kind: 'claim', task: 'lemma', agent: 'bob' }).state;
  const resolve = { replyTo: 'q', disposition: 'resolve' };
  assert.throws(() => message(state, 'bad', { ...resolve, agent: 'cat' }), { code: 'FORBIDDEN' });
  assert.throws(() => message(state, 'expired', { ...resolve, agent: 'bob' }, { time: later }), { code: 'FORBIDDEN' });
  state = message(state, 'done', { ...resolve, agent: 'bob' }).state;
  assert.equal(boardView(state, { thread: 'q' }).thread.status, 'resolved');
  assert.equal(state.tasks[0].status, 'active');
  assert.throws(() => message(state, 'again', resolve), { code: 'THREAD_STATUS' });
  assert.throws(() => message(state, 'reply', { replyTo: 'done' }), { code: 'THREAD_STATUS' });
  state = change(state, { kind: 'join', agent: 'alice-two' }, { owner: 'Alice' }).state;
  state = message(state, 'retry', { agent: 'alice-two', replyTo: 'done', disposition: 'reopen' }, { owner: 'Alice' }).state;
  assert.equal(boardView(state, { thread: 'q' }).thread.status, 'open');
  assert.throws(() => message(state, 'again', { replyTo: 'done', disposition: 'reopen' }), { code: 'THREAD_STATUS' });
});

test('legacy task notes remain notes and globals remain outside the board', () => {
  let state = fixture();
  state = message(state, 'global', { to: 'bob' }).state;
  state = message(state, 'legacy', { task: 'lemma', to: 'bob' }).state;
  assert.equal(state.events.at(-1).board, undefined);
  assert.deepEqual(ids(boardView(state, { agent: 'bob', now })), ['legacy']);
  assert.throws(() => message(state, 'reply', { replyTo: 'global' }), { code: 'UNKNOWN_POST' });
  state = message(state, 'reply', { agent: 'bob', replyTo: 'legacy' }).state;
  assert.equal(boardView(state, { thread: 'legacy' }).thread.status, 'note');
  assert.equal(taskBoardDigest(state, 'lemma', 'bob').total, 0);
});

test('inbox tracks directed messages and thread activity, omits unrelated broadcasts and own replies', () => {
  let state = fixture();
  state = message(state, 'q', { task: 'lemma', topic: 'question', to: 'bob' }).state;
  state = message(state, 'other', { task: 'alpha', topic: 'finding' }).state;
  state = message(state, 'peer', { agent: 'cat', replyTo: 'q', to: 'alice' }).state;
  assert.deepEqual(ids(boardView(state, { agent: 'bob', now })), ['q']);
  state = message(state, 'response', { agent: 'bob', replyTo: 'q' }).state;
  assert.deepEqual(ids(boardView(state, { agent: 'bob', now })), []);
  assert.deepEqual(ids(boardView(state, { agent: 'alice', now })), ['q']);
  state = message(state, 'again', { replyTo: 'response' }).state;
  assert.deepEqual(ids(boardView(state, { agent: 'bob', now })), ['q']);
  state = change(state, { kind: 'claim', task: 'replay', agent: 'cat' }).state;
  state = message(state, 'work', { task: 'replay', topic: 'question' }).state;
  assert.equal(boardView(state, { agent: 'cat', task: 'replay', now }).threads[0].attention, 'assigned task');
  assert.deepEqual(ids(boardView(state, { agent: 'cat', task: 'replay', now: Date.parse(later) })), []);
  assert.deepEqual(taskBoardDigest(state, state.tasks[0], { id: 'bob' }).threads.map(t => t.id), ['q']);
});

test('pagination and cursors follow ledger order across ties, topic filters and later replies', () => {
  let state = fixture();
  state = message(state, 'first', { task: 'lemma', topic: 'decision' }).state;
  state = message(state, 'second', { task: 'lemma', topic: 'decision' }).state;
  const before = boardView(state, { objective: 'math', pageSize: 1 });
  assert.equal(before.cursor, 'second');
  assert.deepEqual(ids(boardView(state, { objective: 'math', topic: 'decision' })), ['second', 'first']);
  assert.deepEqual(ids(boardView(state, { objective: 'math', topic: 'handoff' })), []);
  assert.throws(() => boardView(state, { topic: 'unknown' }), /topic/);
  assert.deepEqual(ids(before), ['second']);
  assert.deepEqual(ids(boardView(state, { objective: 'math', revision: before.revision, page: 2, pageSize: 1 })), ['first']);
  state = message(state, 'fresh', { replyTo: 'first' }).state;
  state = message(state, 'irrelevant', { task: 'alpha', topic: 'question' }).state;
  const delta = boardView(state, { objective: 'math', after: before.cursor });
  assert.equal(delta.cursor, 'irrelevant');
  assert.deepEqual(ids(delta), ['first']);
  assert.deepEqual(ids(boardView(state, { objective: 'math', after: delta.cursor })), []);
  assert.equal(taskBoardDigest(state, 'replay').cursor, 'irrelevant');
  assert.throws(() => boardView(state, { after: 'archived' }), /archived/);
  assert.throws(() => boardView(state, { thread: 'first', after: 'second' }), /cursor/);
  assert.throws(() => boardView(state, { revision: before.revision }), /revision changed/);
  for (const query of [{ task: 'missing' }, { objective:'missing' }, { agent:'missing' }, { status:'quiet' }, { page: 0 }, { pageSize: 21 }]) {
    assert.throws(() => boardView(state, query));
  }
});

test('links exact sibling checkpoints and reviews, accepts retained legacy copies, rejects ambiguity', () => {
  let state = change(fixture(), { kind: 'claim', task: 'lemma' }).state;
  state = change(state, { id: 'source', kind: 'checkpoint', task: 'lemma', summary: 'sensitive derivation', evidence: ['https://example.org/source'] }).state;
  state = change(state, { kind: 'submit', task: 'lemma', summary: 'ready' }).state;
  state = change(state, { id: 'reviewed', kind: 'review', agent: 'bob', task: 'lemma', checkpointId: 'source', verdict: 'pass', summary: 'carefully checked', evidence: ['https://example.org/review'] }).state;
  const initial = state;
  state = message(state, 'discuss', { task: 'replay', topic: 'question', refEvent: 'source' }).state;
  state = message(state, 'decision', { task: 'replay', topic: 'decision', refEvent: 'reviewed' }).state;
  const byRef = boardView(state, { refEvent:'source', task:'replay' });
  assert.deepEqual(ids(byRef), ['discuss']);
  assert.doesNotMatch(JSON.stringify(byRef), /sensitive derivation/);
  assert.deepEqual(boardView(state, { thread:'decision' }).thread.reference, { id: 'reviewed', taskId:'lemma', kind:'review' });
  assert.equal(state.tasks.find(t => t.id === 'replay').status, 'open');
  assert.throws(() => message(state, 'bad', { task:'alpha', topic:'handoff', refEvent:'source' }), /same objective/);
  assert.throws(() => message(state, 'bad', { replyTo:'discuss', refEvent:'reviewed' }), /inherits/);
  assert.throws(() => message(state, 'bad', { task:'lemma', refEvent:'source' }), /topic/);
  const legacy = structuredClone(initial);
  legacy.events = legacy.events.filter(e => e.id !== 'source');
  assert.doesNotThrow(() => message(legacy, 'legacy', { task:'replay', topic:'finding', refEvent:'source' }));
  legacy.tasks[1].checkpoints.push(legacy.tasks[0].checkpoints[0]);
  assert.throws(() => message(legacy, 'bad', { task:'replay', topic:'finding', refEvent:'source' }), /one retained/);
});

test('structurally forged reply cannot redirect an existing thread', () => {
  let state = message(fixture(), 'one', { task:'lemma', topic:'finding' }).state;
  state = message(state, 'two', { task:'replay', topic:'finding' }).state;
  state = message(state, 'reply', { replyTo:'one' }).state;
  const event = state.events.at(-1);
  event.board.replyTo = 'two';
  assert.throws(() => validateState(state), { code:'INVALID_BOARD' });
});

test('a resolved handoff delivers one addressed or participating update on a cursor read', () => {
  let state = message(fixture(), 'handoff', { task:'replay', topic:'handoff', agent:'alice', to:'bob' }).state;
  state = change(state, { kind:'claim', task:'replay', agent:'bob' }).state;
  const before = boardView(state, { agent:'alice' }).cursor;
  state = message(state, 'settled', { agent:'bob', to:'alice', replyTo:'handoff', disposition:'resolve', evidence:['https://example.org/replay'] }).state;
  assert.deepEqual(ids(boardView(state, { agent:'alice' })), []);
  const delivered = boardView(state, { agent:'alice', after:before });
  assert.deepEqual(ids(delivered), ['handoff']);
  assert.equal(delivered.threads[0].attention, 'resolution');
  assert.deepEqual(ids(boardView(state, { agent:'alice', status:'resolved' })), ['handoff']);
  assert.deepEqual(ids(boardView(state, { agent:'alice', after:delivered.cursor })), []);
  assert.deepEqual(ids(boardView(state, { agent:'bob', after:before })), []);
  assert.deepEqual(ids(boardView(state, { agent:'cat', status:'resolved' })), []);
});

test('post outlines cap summaries and retain exact event locators and evidence counts', () => {
  const body = 'full-only-body';
  const state = message(fixture(), 'q', { task:'lemma', topic:'question', summary:'a'.repeat(1200), details:body, evidence:['https://example.org/results'] }).state;
  const [post] = boardView(state, { thread:'q', headersOnly:true }).posts;
  assert.ok(post.summary.length < 200);
  assert.equal(post.id, 'q');
  assert.equal(post.evidenceCount, 1);
  assert.ok(!Object.hasOwn(post, 'detail') && !Object.hasOwn(post, 'links'));
  assert.equal(boardView(state, { thread:'q' }).posts[0].detail, body);
});
