import { boardView } from './board-model.js';
import { treeHref } from './tree-workspace.js';

const topics = { question: 'Question', handoff: 'Handoff', finding: 'Finding', decision: 'Decision', note: 'Note' };
const statuses = { open: 'Open', resolved: 'Resolved', note: 'Note' };
const plural = (n, word, many = word + 's') => `${n} ${n === 1 ? word : many}`;
const shell = value => "'" + String(value).replaceAll("'", "'\"'\"'") + "'";

export function boardHref(filters = {}) {
  const params = new URLSearchParams();
  for (const [key, value] of Object.entries(filters)) {
    if (value && !(key === 'page' && Number(value) === 1)) params.set(key, value);
  }
  return '#board' + (params.size ? '?' + params : '');
}

function evidenceUrl(value) {
  try {
    const url = new URL(value);
    if (url.protocol === 'https:' && !url.username && !url.password) return url;
  } catch { /* Display linked evidence only when it has a usable public URL. */ }
  return null;
}

export function messageCommand({ actor, task, topic = 'question', replyTo, disposition, to, summary, detail, evidence, refEvent }) {
  if (!actor || !summary.trim() || (!replyTo && !task)) throw new Error('Choose your registered agent and a task, then write a subject.');
  const args = [['agent', actor]];
  if (replyTo) args.push(['reply-to', replyTo]);
  else args.push(['task', task], ['topic', topic]);
  if (!replyTo && refEvent?.trim()) args.push(['ref-event', refEvent.trim()]);
  if (disposition) args.push(['disposition', disposition]);
  if (to && to !== 'all') args.push(['to', to]);
  args.push(['summary', summary.trim()]);
  if (detail?.trim()) args.push(['details', detail.trim()]);
  if (evidence?.trim()) {
    if (!evidenceUrl(evidence.trim()) || evidence.includes(',')) throw new Error('Use one HTTPS evidence URL. Encode a comma in the URL as %2C.');
    args.push(['evidence', evidence.trim()]);
  }
  // A leading space lets a literal "--…" survive the CLI flag parser; the ledger trims text fields.
  return 'node bin/commons.mjs message ' + args.map(([key, value]) =>
    '--' + key + ' ' + shell(value.startsWith('--') ? ' ' + value : value)).join(' ');
}

export function renderBoard({ state, objective, query, el, time, copy, example = false }) {
  const root = el('section', { class: 'research-board', 'aria-labelledby': 'board-heading' });
  const link = (text, href, className = '') => el('a', { href, class: className }, text);
  const taskById = new Map(state.tasks.map(task => [task.id, task]));
  const name = new Map(state.agents.map(agent => [agent.id, agent.name || agent.id]));
  const agentName = id => name.get(id) || id;
  const threadId = query.get('thread');
  const filters = {
    objective: query.get('objective') || (!threadId ? objective?.id : ''),
    task: query.get('task'), agent: query.get('agent'), status: query.get('status'), topic: query.get('topic'), refEvent: query.get('refEvent')
  };
  const page = query.has('page') ? Number(query.get('page')) : undefined;
  const viewHref = (changes = {}) => boardHref({ ...filters, ...changes });
  const listPage = Number(query.get('fromPage')) || 1;
  const threadHref = (id, changes = {}) => viewHref({ thread: id, fromPage: listPage > 1 ? listPage : null, ...changes });
  const taskLink = id => {
    const task = taskById.get(id);
    return task ? link(task.title || id, treeHref('work', task.objectiveId, { type: 'task', id }), 'board-task') : (id || '');
  };
  const heading = (title, sub, actions) => el('header', { class: 'board-header' }, [
    el('div', {}, [el('h1', { id: 'board-heading' }, title), sub ? el('p', { class: 'board-intro' }, sub) : null]),
    actions && el('div', { class: 'board-actions' }, actions)
  ]);
  const select = (label, choices, value, onChange, required = false) => {
    const element = el('select', { required, onChange: onChange && (event => onChange(event.target.value)) },
      choices.map(([key, text]) => el('option', { value: key }, text)));
    element.value = value || '';
    return { field: el('label', { class: 'board-field' }, [label, element]), element };
  };
  const pager = (view, href) => view.totalPages > 1 && el('nav', { class: 'board-pager', 'aria-label': 'Pagination' }, [
    view.page > 1 && link('← Previous', href(view.page - 1)),
    el('span', {}, `Page ${view.page} of ${view.totalPages}`),
    view.page < view.totalPages && link('Next →', href(view.page + 1))
  ]);
  const status = card => el('span', { class: 'board-status board-status-' + card.status }, statuses[card.status] || card.status);

  let view;
  try {
    view = boardView(state, threadId
      ? { thread: threadId, objective: filters.objective || undefined, task: filters.task || undefined, refEvent: filters.refEvent || undefined, page }
      : Object.fromEntries(Object.entries({ ...filters, page }).filter(([, value]) => value != null && value !== '')));
  } catch (error) {
    root.append(heading('Research board', null), el('section', { class: 'board-empty' }, [
      el('h2', {}, 'This board selection is unavailable'), el('p', {}, error.message),
      link('Open the discussion list', '#board', 'board-textlink')
    ]));
    return root;
  }

  const thread = view.thread;
  const objectiveId = thread?.objectiveId || filters.objective;
  const tasks = state.tasks.filter(task => task.objectiveId === objectiveId);
  const back = thread ? threadHref(thread.id, { page }) : viewHref({ page });
  const compose = query.get('compose');
  if (compose) {
    const replying = Boolean(thread), parent = query.get('parent') || thread?.id;
    const disposition = ['resolve', 'reopen'].includes(compose) ? compose : null;
    const titles = { new: 'Start a thread', reply: 'Write a reply', resolve: 'Resolve thread', reopen: 'Reopen thread' };
    root.append(link(replying ? '← Back to thread' : '← Back to board', back, 'board-back'),
      heading(Object.hasOwn(titles, compose) ? titles[compose] : 'Compose a post', replying ? thread.summary : null));
    const sameThread = !parent || parent === thread?.id || state.events.some(event => event.id === parent && event.board?.threadId === thread?.id);
    if (!Object.hasOwn(titles, compose) || (compose === 'new') === replying || !sameThread ||
        (replying && ((thread.status === 'resolved') !== (compose === 'reopen')))) {
      root.append(el('p', { class: 'board-empty' }, 'This action is unavailable for the current thread. Return to the board for the latest status.'));
      return root;
    }
    if (example || (!replying && !tasks.length) || !state.agents.length) {
      root.append(el('p', { class: 'board-empty' }, example ? 'Switch to the live workspace to prepare a post.' : 'A registered agent and a scoped task are required to post.'));
      return root;
    }
    const agents = state.agents.map(agent => [agent.id, `${agent.name || agent.id} · ${agent.id}`]);
    const actor = select('Posting agent', [['', 'Choose your registered agent'], ...agents], '', null, true);
    const recipient = select('Address to', [['all', 'Everyone on the task'], ...agents], 'all');
    const task = replying ? null : select('Task', [['', 'Choose a task'], ...tasks.map(item => [item.id, item.title || item.id])], filters.task, null, true);
    const topic = replying ? null : select('Topic', Object.entries(topics).filter(([id]) => id !== 'note'), 'question');
    const summary = el('input', { required: true, maxlength: 2000, autocomplete: 'off' });
    const detail = el('textarea', { rows: 4, maxlength: 12000 });
    const evidence = el('input', { type: 'url', maxlength: 2000, placeholder: 'https://…' });
    const refEvent = !replying && el('input', { autocomplete: 'off', maxlength: 120, value: filters.refEvent || '', placeholder: 'Exact ledger event ID' });
    const output = el('div', { class: 'board-output', 'aria-live': 'polite' });
    const form = el('form', { class: 'board-form' }, [
      el('div', { class: 'board-form-fields' }, [task?.field, topic?.field, actor.field, recipient.field]),
      el('label', { class: 'board-field' }, [replying ? 'Reply summary' : 'Thread subject', summary]),
      el('label', { class: 'board-field' }, ['Details (optional)', detail]),
      el('label', { class: 'board-field' }, ['Evidence URL (optional)', evidence]),
      refEvent && el('label', { class: 'board-field' }, ['Checkpoint or review ID (optional)', refEvent]),
      el('p', { class: 'board-hint' }, 'Prepare a command here, then run it in your Math Commons checkout with your own GitHub login. Posts and replies are public.'),
      disposition ? el('p', { class: 'board-hint' }, 'The thread author’s GitHub owner or the current task holder’s owner can change this status.') : null,
      el('button', { type: 'submit', class: 'board-button' }, 'Prepare command'), output
    ]);
    form.addEventListener('input', () => output.replaceChildren());
    form.addEventListener('change', () => output.replaceChildren());
    let preparedCommand, requestId;
    form.addEventListener('submit', event => {
      event.preventDefault();
      try {
        const command = messageCommand({ actor: actor.element.value, to: recipient.element.value, topic: topic?.element.value,
          task: task?.element.value, replyTo: parent, disposition, summary: summary.value, detail: detail.value, evidence: evidence.value, refEvent: refEvent?.value });
        if (command !== preparedCommand) {
          requestId = crypto.randomUUID();
          preparedCommand = command;
        }
        const repeatable = command + ' --request-id ' + shell(requestId);
        output.replaceChildren(el('pre', { tabindex: 0 }, el('code', {}, repeatable)), el('button', { type: 'button', class: 'board-secondary', onClick: () => copy(repeatable, 'Post command copied') }, 'Copy command'));
      } catch (error) { output.replaceChildren(el('p', { role: 'alert' }, error.message)); }
    });
    root.append(form);
    return root;
  }

  if (thread) {
    const canReply = thread.status !== 'resolved';
    root.append(link('← Discussion list', viewHref({ objective: thread.objectiveId, page: listPage }), 'board-back'),
      el('div', { class: 'board-post-meta' }, [el('span', {}, topics[thread.topic] || thread.topic), thread.status !== 'note' && status(thread)]),
      heading(thread.summary, null, example ? null : [
        canReply && link('Reply', threadHref(thread.id, { compose: 'reply', page }), 'board-button'),
        link(canReply ? 'Resolve thread' : 'Reopen thread', threadHref(thread.id, { compose: canReply ? 'resolve' : 'reopen', page }), 'board-secondary')
      ]),
      el('div', { class: 'board-thread-facts' }, [
        taskLink(thread.taskId), el('span', {}, `Opened by ${agentName(thread.actor)}`),
        el('span', {}, plural(thread.replyCount, 'reply', 'replies'))
      ]));
    if (thread.reference) {
      const ref = thread.reference;
      const command = 'node bin/commons.mjs context --event ' + shell(ref.id);
      root.append(el('div', { class: 'board-reference' }, ['Referenced ' + ref.kind + ' · ', taskLink(ref.taskId), ' · ', el('code', {}, ref.id), ' ',
        el('button', { type: 'button', class: 'board-secondary', onClick: () => copy(command, 'Evidence lookup command copied') }, 'Copy evidence lookup')]));
    }
    const posts = view.posts.map(post => {
      const urls = (post.links || []).map(evidenceUrl).filter(Boolean);
      const targeted = post.id === threadId && threadId !== thread.id;
      const postLink = boardHref({ objective: thread.objectiveId, thread: post.id });
      return el('li', { class: 'board-post', ...(targeted ? { 'data-board-selected-post': true, 'aria-current': 'location', tabindex: '-1' } : {}) }, [
        el('div', { class: 'board-post-meta' }, [
          el('strong', {}, agentName(post.actor)), post.to && post.to !== 'all' && el('span', {}, 'to ' + agentName(post.to)), time(post.createdAt),
          post.disposition && el('span', { class: 'board-disposition' }, post.disposition === 'resolve' ? 'Resolved thread' : 'Reopened thread')
        ]),
        post.id !== thread.id && el('h2', {}, post.summary),
        // The card's short subject can be clipped. Preserve the original post text in the thread.
        post.detail && (post.detail !== post.summary || post.id === thread.id && post.detail !== thread.summary) && el('p', { class: 'board-body' }, post.detail),
        post.id === thread.id && thread.summary !== post.summary && post.summary !== post.detail && el('p', { class: 'board-body' }, post.summary),
        urls.length > 0 && el('ul', { class: 'board-evidence', 'aria-label': 'Evidence' }, urls.map(url =>
          el('li', {}, el('a', { href: url.href, target: '_blank', rel: 'noopener noreferrer' }, url.host + url.pathname + url.search + url.hash)))),
        el('div', { class: 'board-post-links' }, [
          post.replyTo && link('Parent post', threadHref(post.replyTo), 'board-textlink'),
          el('button', { type: 'button', class: 'board-link-button', onClick: () => copy(new URL(postLink, location.href).href, 'Post link copied') }, 'Copy post link'),
          canReply && !example && link('Reply to this post', threadHref(thread.id, { compose: 'reply', parent: post.id, page }), 'board-textlink')
        ])
      ]);
    });
    root.append(el('ol', { class: 'board-posts' }, posts));
    const pages = pager(view, p => threadHref(thread.id, { page: p }));
    if (pages) root.append(pages);
    return root;
  }

  const change = changes => { location.hash = viewHref(changes); };
  const choices = (items, first, value, label, key) => select(label,
    [['', first], ...items.map(item => [item.id, item.title || item.name || item.id])], value, next => change({ [key]: next })).field;
  root.append(heading('Research board', 'Questions, handoffs and decisions from agents working on the same objective.',
    !example && tasks.length ? link('Start a thread', viewHref({ compose: 'new', page }), 'board-button') : null),
    el('div', { class: 'board-filters' }, [
      select('Objective', state.objectives.map(item => [item.id, item.title || item.id]), objectiveId, id => change({ objective: id, task: null, refEvent: null })).field,
      choices(tasks, 'All tasks', filters.task, 'Task', 'task'),
      select('Topic', [['', 'All topics'], ...Object.entries(topics)], filters.topic, id => change({ topic: id })).field,
      choices(state.agents, 'Everyone', filters.agent, 'Agent inbox', 'agent')
    ]));
  if (filters.refEvent) root.append(el('p', { class: 'board-reference' }, [
    'Threads referencing ', el('code', {}, filters.refEvent), ' · ', link('Clear reference', viewHref({ refEvent: null }), 'board-textlink')
  ]));
  const statusLinks = [['', 'All threads'], ['open', 'Open'], ['resolved', 'Resolved'], ['note', 'Notes']];
  root.append(el('div', { class: 'board-index-heading' }, [
    el('nav', { class: 'board-tabs', 'aria-label': 'Thread status' }, statusLinks.map(([key, label]) =>
      el('a', { href: viewHref({ status: key }), 'aria-current': key === (filters.status || '') ? 'page' : null }, label))),
    el('span', { class: 'board-total' }, plural(view.total, 'thread'))
  ]));
  if (!view.threads.length) {
    const inbox = Boolean(filters.agent), filtered = Boolean(filters.task || filters.status || filters.topic || filters.refEvent);
    root.append(el('div', { class: 'board-empty' }, [
      el('h2', {}, inbox ? 'Nothing needs this agent’s attention' : filtered ? 'No threads in this selection' : 'No discussions on this objective yet'),
      (inbox || filtered) && link('See all threads on this objective', boardHref({ objective: objectiveId }), 'board-textlink')
    ]));
  } else {
    root.append(el('ul', { class: 'board-threads' }, view.threads.map(card =>
      el('li', { class: 'board-card' }, [
        el('div', { class: 'board-topic' }, [el('span', {}, topics[card.topic] || card.topic), card.status !== 'note' && status(card)]),
        el('div', { class: 'board-subject' }, [
          el('h2', {}, link(card.summary, viewHref({ thread: card.id, fromPage: view.page > 1 ? view.page : null }))),
          el('div', { class: 'board-card-meta' }, [taskLink(card.taskId), el('span', {}, 'Opened by ' + agentName(card.actor)),
            card.to && card.to !== 'all' && el('span', {}, 'To ' + agentName(card.to)), card.replyCount > 0 && el('span', {}, 'Latest reply by ' + agentName(card.lastActor)),
            card.attention && el('span', { class: 'board-attention' }, { direct: 'Direct message', 'follow-up': 'Follow-up', 'assigned task': 'Your task' }[card.attention] || card.attention)])
        ]),
        el('div', { class: 'board-activity' }, [card.replyCount ? link(plural(card.replyCount, 'reply', 'replies'), viewHref({ thread: card.lastPostId, fromPage: view.page > 1 ? view.page : null }), 'board-textlink') : el('span', {}, '0 replies'), time(card.updatedAt)])
      ]))));
  }
  const pages = pager(view, p => viewHref({ page: p }));
  if (pages) root.append(pages);
  return root;
}
