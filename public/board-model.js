// Shared by the browser, CLI and ledger. References are immutable event IDs.
// Ledger order also breaks timestamp ties and records which replies preceded a disposition.
export const BOARD_TOPICS = Object.freeze(['question', 'handoff', 'finding', 'decision']);
const STATUSES = ['open', 'resolved', 'note'];
const shorten = (value, max = 200) => {
  const text = String(value ?? '').replace(/\s+/g, ' ').trim();
  return text.length > max ? text.slice(0, max - 1) + '…' : text;
};

// Older snapshots can retain a checkpoint or review on its task after the event
// is archived. Its two normal representations identify one logical source.
function referenceIndex(state, tasks) {
  const references = new Map();
  const local = new Set();
  function record(id, taskId, kind) {
    if (typeof id !== 'string') return;
    const prior = references.get(id);
    if (prior === null || (prior && (prior.taskId !== taskId || prior.kind !== kind))) references.set(id, null);
    else references.set(id, { id, taskId, kind });
  }
  for (const task of tasks.values()) {
    for (const [kind, rows] of [['checkpoint', task.checkpoints], ['review', task.reviews]]) {
      for (const row of rows || []) {
        if (local.has(row.id)) references.set(row.id, null);
        local.add(row.id);
        record(row.id, task.id, kind);
      }
    }
  }
  for (const event of state.events) record(event.id, event.taskId, event.kind);
  return references;
}

export function indexBoard(state) {
  const tasks = new Map(state.tasks.map(t => [t.id, t]));
  const threads = new Map(), posts = new Map();
  let sources;
  function reference(id, objective) {
    sources ??= referenceIndex(state, tasks);
    const source = sources.get(id);
    if (typeof id !== 'string' || !source || !['checkpoint', 'review'].includes(source.kind) ||
        !tasks.has(source.taskId) || (objective && tasks.get(source.taskId).objectiveId !== objective)) {
      throw new Error('Reference must identify one retained checkpoint or review in the same objective.');
    }
    return source;
  }
  for (const [order, event] of state.events.entries()) {
    const board = event.board;
    const task = tasks.get(event.taskId);
    if (board !== undefined) {
      if (!board || typeof board !== 'object' || Array.isArray(board) ||
          Object.keys(board).some(k => !['topic', 'threadId', 'replyTo', 'disposition', 'refEvent'].includes(k)) ||
          typeof board.threadId !== 'string' || !Object.hasOwn(board, 'replyTo') ||
          event.kind !== 'message' || !task || event.objectiveId !== task.objectiveId) {
        throw new Error('Invalid board message metadata or task scope.');
      }
    }
    if (event.kind !== 'message' || !task) continue;
    let entry;
    if (board && board.replyTo !== null) {
      const parent = posts.get(board.replyTo);
      entry = threads.get(board.threadId);
      if (Object.hasOwn(board, 'refEvent') || !parent || !entry || parent.thread !== entry || entry.task.id !== task.id || board.topic !== entry.topic) {
        throw new Error('Board reply must reference an earlier post in the same thread and task.');
      }
      if (board.disposition === 'reopen' && entry.status === 'resolved') entry.status = 'open';
      else if (board.disposition === 'resolve' && entry.status !== 'resolved') entry.status = 'resolved';
      else if (Object.hasOwn(board, 'disposition') || entry.status === 'resolved') {
        throw new Error('Invalid disposition for the current thread status. Reopen a resolved thread to reply.');
      }
    } else {
      if (board && (board.threadId !== event.id || !BOARD_TOPICS.includes(board.topic) || Object.hasOwn(board, 'disposition'))) {
        throw new Error('A structured thread starts with its own event ID, a topic, and no disposition.');
      }
      entry = { root: event, task, topic: board?.topic ?? 'note', status: board ? 'open' : 'note', posts: [], participants: new Set() };
      if (board && Object.hasOwn(board, 'refEvent')) entry.reference = reference(board.refEvent, task.objectiveId);
      threads.set(event.id, entry);
    }
    entry.posts.push(event);
    entry.participants.add(event.actor);
    entry.order = order;
    posts.set(event.id, { event, thread: entry });
  }
  return { tasks, threads, posts, reference };
}

function attentionFor(thread, agent, now, includeResolution = false) {
  if (!agent) return null;
  const involved = thread.participants.has(agent);
  if (thread.status === 'resolved') {
    if (!includeResolution || thread.posts.at(-1).actor === agent) return null;
    return involved || thread.posts.some(post => post.to === agent) ? 'resolution' : null;
  }
  const assigned = thread.task.assignee === agent && thread.task.status === 'active' && Date.parse(thread.task.leaseUntil) > now;
  for (let i = thread.posts.length - 1; i >= 0; i--) {
    const event = thread.posts[i];
    if (event.actor === agent) return null;
    if (event.to === agent) return 'direct';
    if (event.to === 'all' && involved) return 'follow-up';
    if (event.to === 'all' && assigned && ['question', 'handoff'].includes(thread.topic)) return 'assigned task';
  }
  return null;
}

function card(thread, attention) {
  const root = thread.root, latest = thread.posts.at(-1);
  return { id: root.id, taskId: thread.task.id, objectiveId: thread.task.objectiveId,
    topic: thread.topic, status: thread.status, summary: shorten(root.summary),
    actor: root.actor, to: root.to, createdAt: root.createdAt, updatedAt: latest.createdAt,
    lastActor: latest.actor, lastSummary: shorten(latest.summary), lastPostId: latest.id,
    replyCount: thread.posts.length - 1, participants: Array.from(thread.participants).slice(0, 8),
    participantCount: thread.participants.size, attention };
}

function paging(total, page, pageSize) {
  const totalPages = Math.max(1, Math.ceil(total / pageSize));
  if (page > totalPages) throw new Error(`Page ${page} exceeds the last board page (${totalPages}).`);
  return { page, pageSize, total, totalPages };
}

/** Directory cards are bounded. Thread pages expose complete bodies only for the selected posts. */
export function boardView(state, { objective, task, thread, agent, status, topic, after, refEvent, revision, page, pageSize = 8, headersOnly = false, now = Date.now() } = {}) {
  const automaticPage = page === undefined;
  page ??= 1;
  const cursor = state.events.at(-1)?.id ?? null;
  if (revision !== undefined && revision !== state.revision) throw new Error('The board revision changed. Restart pagination with the previous cursor.');
  if (after !== undefined && thread) throw new Error('Use the after cursor with a board directory or inbox.');
  const offset = after === undefined ? -1 : state.events.findIndex(event => event.id === after);
  if (after !== undefined && offset < 0) throw new Error('Unknown or archived board cursor. Refresh the board without the cursor.');
  if (!Number.isSafeInteger(page) || page < 1 || !Number.isSafeInteger(pageSize) || pageSize < 1 || pageSize > 20) {
    throw new Error('Board page must be a positive integer and page size must be 1–20.');
  }
  if (topic && topic !== 'note' && !BOARD_TOPICS.includes(topic)) throw new Error('Unknown board topic.');
  if (status && !STATUSES.includes(status)) throw new Error('Board status must be open, resolved or note.');
  if (objective && !state.objectives.some(o => o.id === objective)) throw new Error(`Unknown objective: ${objective}.`);
  if (agent && !state.agents.some(a => a.id === agent)) throw new Error(`Unknown agent: ${agent}.`);
  const indexed = indexBoard(state);
  if (task && !indexed.tasks.has(task)) throw new Error(`Unknown task: ${task}.`);
  if (task && objective && indexed.tasks.get(task).objectiveId !== objective) throw new Error('Task belongs to another objective.');
  if (refEvent !== undefined) indexed.reference(refEvent, objective || indexed.tasks.get(task)?.objectiveId);
  const inScope = item => (!topic || item.topic === topic) && (!task || item.task.id === task) && (!objective || item.task.objectiveId === objective) &&
    (refEvent === undefined || item.reference?.id === refEvent);
  const slice = (page - 1) * pageSize;
  if (thread) {
    const entry = indexed.posts.get(thread)?.thread;
    if (!entry || !inScope(entry)) throw new Error('Unknown board thread in this scope.');
    if (status && status !== entry.status) throw new Error('Thread does not match the requested status.');
    if (automaticPage && entry.root.id !== thread) page = 1 + Math.floor(entry.posts.findIndex(event => event.id === thread) / pageSize);
    const info = paging(entry.posts.length, page, pageSize);
    const start = (page - 1) * pageSize;
    const posts = entry.posts.slice(start, start + pageSize).map(event => ({
      id: event.id, replyTo: event.board?.replyTo ?? null, actor: event.actor, to: event.to,
      createdAt: event.createdAt, disposition: event.board?.disposition ?? null,
      ...(headersOnly ? { summary: shorten(event.summary, 180), evidenceCount: event.links?.length || 0 }
        : { summary: event.summary, detail: event.detail, links: [...(event.links || [])] })
    }));
    return { revision: state.revision, cursor, ...info, thread: { ...card(entry, attentionFor(entry, agent, now)), reference: entry.reference ?? null }, posts };
  }
  const matches = [];
  for (const entry of indexed.threads.values()) {
    if (entry.order <= offset || !inScope(entry) || (status && status !== entry.status)) continue;
    const attention = attentionFor(entry, agent, now, after !== undefined || status === 'resolved');
    if (!agent || attention) matches.push({ entry, attention });
  }
  matches.sort((a, b) => b.entry.order - a.entry.order);
  const info = paging(matches.length, page, pageSize);
  return { revision: state.revision, cursor, ...info, threads: matches.slice(slice, slice + pageSize).map(({entry, attention}) => card(entry, attention)) };
}

/** Compact pointers for active workers. A thread body is fetched explicitly. */
export function taskBoardDigest(state, task, agent, limit = 3, now = Date.now()) {
  const taskId = typeof task === 'string' ? task : task.id;
  const actor = typeof agent === 'string' ? agent : agent?.id;
  const candidates = [];
  for (const entry of indexBoard(state).threads.values()) {
    if (entry.task.id !== taskId || entry.topic === 'note' || entry.status !== 'open') continue;
    candidates.push({ entry, attention: attentionFor(entry, actor, now) });
  }
  candidates.sort((a, b) => Number(Boolean(b.attention)) - Number(Boolean(a.attention)) || b.entry.order - a.entry.order);
  return { cursor: state.events.at(-1)?.id ?? null, total: candidates.length, threads: candidates.slice(0, Math.max(0, Math.min(8, limit))).map(({ entry, attention }) => ({
    id: entry.root.id, topic: entry.topic, status: entry.status, summary: shorten(entry.root.summary, 140),
    lastActor: entry.posts.at(-1).actor, replyCount: entry.posts.length - 1, attention
  })) };
}
