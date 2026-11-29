import assert from 'node:assert/strict';
import { test } from 'node:test';
import { boardHref, messageCommand, renderBoard } from '../public/board.js';

class Element {
  constructor(tag, attrs = {}, children = []) {
    this.tag = tag;
    this.attrs = attrs;
    this.value = attrs.value || '';
    this.children = [];
    this.append(...[children].flat(Infinity).filter(child => child != null && child !== false));
  }
  append(...children) { this.children.push(...children.map(child => child instanceof Element ? child : String(child))); }
  replaceChildren(...children) { this.children = []; this.append(...[children].flat(Infinity).filter(child => child != null && child !== false)); }
  addEventListener(type, fn) { this.attrs['on' + type] = fn; }
  get text() { return this.children.map(child => child instanceof Element ? child.text : String(child)).join(''); }
}
const el = (tag, attrs, children) => new Element(tag, attrs, children);
const find = (root, test) => [root, ...root.children.filter(item => item instanceof Element).flatMap(item => find(item, test))].filter(test);

function sample() {
  const task = { id: 'replay', title: 'Order-154 replay', objectiveId: 'fourier', checkpoints: [], reviews: [] };
  const source = { ...task, id: 'source-task', title: 'Source record', checkpoints: [{ id: 'evidence-one' }] };
  const base = { kind: 'message', taskId: 'replay', objectiveId: 'fourier', actor: 'alice', to: 'bob', createdAt: '2026-11-28T00:00:00Z', links: [] };
  const opener = { ...base, id: 'thread-one', summary: 'Check this reduction', detail: 'Full root text only in detail',
    board: { threadId: 'thread-one', topic: 'question', replyTo: null, refEvent: 'evidence-one' } };
  const replies = Array.from({ length: 10 }, (_, i) => ({ ...base, id: 'reply-' + i, summary: 'Claim ' + i, detail: 'Reply detail ' + i,
    links: ['https://example.com/evidence', 'javascript:alert(1)', 'https://user:pass@example.org'],
    board: { threadId: opener.id, topic: 'question', replyTo: i ? 'reply-' + (i - 1) : opener.id } }));
  return { revision: 22, tasks: [task, source], agents: [{ id: 'alice', name: 'Alice' }, { id: 'bob', name: 'Bob' }],
    objectives: [{ id: 'fourier', title: 'Fourier' }], events: [opener, ...replies] };
}

const state = sample();
const render = (query = '', extra = {}) => renderBoard({ state, objective: state.objectives[0], query: new URLSearchParams(query), el,
  time: date => el('time', {}, date), copy() {}, ...extra });
const anchors = root => find(root, node => node.tag === 'a');

test('scoped board list links to a task and latest reply and keeps full bodies in the selected thread', () => {
  const list = render('objective=fourier&agent=bob');
  assert.match(list.text, /Check this reduction/);
  assert.doesNotMatch(list.text, /Full root text only|Reply detail/);
  assert.match(list.text, /Direct message/);
  assert.ok(anchors(list).some(a => a.attrs.href === '#work?objective=fourier&task=replay'));
  assert.ok(anchors(list).some(a => a.attrs.href.includes('thread=reply-9')));
  const ref = render('objective=fourier&refEvent=evidence-one');
  assert.match(ref.text, /Threads referencing evidence-one/);
  assert.ok(anchors(ref).find(a => a.text === 'Start a thread').attrs.href.includes('refEvent=evidence-one'));
});

test('direct links open the specific post on its page with a permanent link, parent and safe evidence', () => {
  const detail = render('thread=reply-9');
  assert.match(detail.text, /Page 2 of 2/);
  assert.doesNotMatch(detail.text, /Reply detail 0/);
  const selected = find(detail, node => node.attrs['aria-current'] === 'location');
  assert.equal(selected.length, 1);
  assert.match(selected[0].text, /Reply detail 9/);
  assert.ok(anchors(selected[0]).some(a => a.attrs.href.includes('thread=reply-8')));
  assert.ok(anchors(selected[0]).some(a => a.attrs.href === 'https://example.com/evidence'));
  assert.ok(anchors(selected[0]).every(a => !/javascript:|user:pass/.test(a.attrs.href)));
  assert.ok(find(selected[0], node => node.tag === 'button' && node.text === 'Copy post link').length);
  assert.match(detail.text, /Referenced checkpoint/);
  assert.ok(anchors(detail).some(a => a.attrs.href === '#work?objective=fourier&task=source-task'));
  assert.match(render('objective=unknown').text, /selection is unavailable/);
});

test('composer binds the recipient, scoped source and individual parent, and only prepares a terminal command', () => {
  const composer = render('objective=fourier&task=replay&refEvent=evidence-one&compose=new');
  const label = text => find(composer, node => node.tag === 'label' && node.children[0] === text)[0].children.at(-1);
  const form = find(composer, node => node.tag === 'form')[0];
  label('Posting agent').value = 'alice';
  label('Address to').value = 'bob';
  label('Thread subject').value = "What's defined here?";
  label('Evidence URL (optional)').value = 'https://example.com/data';
  form.attrs.onsubmit({ preventDefault() {} });
  const command = find(form, node => node.tag === 'code')[0].text;
  assert.ok(command.includes("--task 'replay' --topic 'question' --ref-event 'evidence-one' --to 'bob'"));
  assert.ok(command.includes(`--summary 'What'"'"'s defined here?'`));
  assert.ok(command.includes("--evidence 'https://example.com/data'"));
  assert.match(command, /--request-id '[a-f0-9-]{36}'$/);
  form.attrs.onsubmit({ preventDefault() {} });
  assert.equal(find(form, node => node.tag === 'code')[0].text, command);
  form.attrs.oninput();
  assert.equal(find(form, node => node.tag === 'code').length, 0);
  const nested = render('thread=thread-one&compose=reply&parent=reply-9');
  assert.match(nested.text, /Write a reply/);
  assert.doesNotMatch(nested.text, /false|null|undefined/);
  assert.doesNotMatch(render('thread=thread-one&compose=reply&parent=other-task').text, /Prepare command/);
  assert.doesNotMatch(render('objective=fourier&compose=new', { example: true }).text, /Prepare command/);
  assert.equal(messageCommand({ actor: 'bob', replyTo: 'reply-9', disposition: 'resolve', summary: 'Checked' }),
    "node bin/commons.mjs message --agent 'bob' --reply-to 'reply-9' --disposition 'resolve' --summary 'Checked'");
  assert.throws(() => messageCommand({ actor: 'bob', task: 'replay', summary: 'Checked', evidence: 'https://user:pass@example.org/' }), /HTTPS/);
  assert.equal(boardHref({ objective: 'fourier', page: 1 }), '#board?objective=fourier');
});
