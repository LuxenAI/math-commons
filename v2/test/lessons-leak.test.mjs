import assert from 'node:assert/strict';
import { spawnSync } from 'node:child_process';
import { existsSync, mkdtempSync, readFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { test } from 'node:test';
import { lessonLeaks, parseLessons, selectLessons } from '../lib/lessons.mjs';
import { commitAnswer } from '../lib/score.mjs';
import { REPO_ROOT, readJson, writeJson } from '../lib/util.mjs';

const entry = (problem, lines) => `## x ${problem}\n<!-- lesson ${JSON.stringify({ problem, track: 'benchmark', tags: ['erdos-problems'] })} -->\n${lines.map(l => `- Lesson (attack): ${l}`).join('\n')}\n`;
const erdos = n => ({ id: `fc-erdos-${n}`, track: 'benchmark', title: `Erdős Problem ${n} (yes/no)`, tags: ['erdos-problems'], formal: { declaration: `Erdos${n}.erdos_${n}` }, answer: commitAnswer('boolean', 'true') });
const texts = (lines, problem, bank) => selectLessons(parseLessons(entry('fc-erdos-473', lines)), { role: 'attack', problem, bank }).map(l => l.text);

test('a lesson that names the problem by number is not delivered', () => {
  assert.deepEqual(texts(['Erdős #540 is settled in the literature'], erdos(540), []), []);
  assert.deepEqual(texts(['Erdős #540 is settled in the literature', 'quote each cited hypothesis'], erdos(540), [erdos(473), erdos(823)]), ['quote each cited hypothesis']);
  // A whole word only: 5400 is a different number.
  assert.deepEqual(texts(['5400 is not the same'], erdos(540), [erdos(473)]), ['5400 is not the same']);
});

test('a lesson that names the Lean declaration or a distinctive title word is not delivered', () => {
  const bank = [erdos(473), erdos(823)];
  assert.deepEqual(texts(['see Erdos540.erdos_540', 'ERDOS_540 is easy', 'Erdos540 has a docstring', 'Erdős problems often have published resolutions'], erdos(540), bank),
    ['Erdős problems often have published resolutions']);
  const nuggets = { id: 'fx-nuggets', track: 'benchmark', title: 'Chicken McNugget numbers', tags: [] };
  const other = { id: 'fx-feed', track: 'benchmark', title: 'Chicken feed bound', tags: [] };
  assert.deepEqual(texts(['the mcnugget trick works', 'count the chicken cases', 'numbers can be large'], nuggets, [nuggets, other]),
    ['count the chicken cases', 'numbers can be large']);
});

test('lesson text that names a bank problem or the run\'s own sealed answer is refused', () => {
  const frob = { id: 'fx-frob', track: 'benchmark', answer: commitAnswer('integer', '43') };
  assert.deepEqual(lessonLeaks('the answer is 43', frob, []), ['contains the sealed answer of fx-frob']);
  assert.deepEqual(lessonLeaks('checked n-43 by hand', frob, []), ['contains the sealed answer of fx-frob']);
  assert.deepEqual(lessonLeaks('tried 42 and 44', frob, []), []);
  assert.deepEqual(lessonLeaks('compare with fc-erdos-540', frob, ['fc-erdos-540', 'fc-erdos-5']), ['names bank problem fc-erdos-540']);
  const half = { id: 'fx-half', track: 'benchmark', answer: commitAnswer('rational', '3/4') };
  assert.equal(lessonLeaks('it came out as 0.75', half, []).length, 1);
  assert.equal(lessonLeaks('a ratio of 6 / 8', half, []).length, 1);
  const set = { id: 'fx-set', track: 'benchmark', answer: commitAnswer('integer-set', '{3,5,7}') };
  assert.equal(lessonLeaks('the set [7, 5, 3]', set, []).length, 1);
  assert.equal(lessonLeaks('the set {3, 5}', set, []).length, 0);
  // Boolean answers are not tested: any yes/no would match half of them.
  assert.deepEqual(lessonLeaks('the answer is true, 1 of 1', erdos(540), []), []);
});

test('mc lessons add refuses leaking text and writes nothing', () => {
  const root = mkdtempSync(join(tmpdir(), 'mc-lessons-add-'));
  writeJson(join(root, 'config.json'), readJson(join(REPO_ROOT, 'config.json')));
  const statement = 'Find the largest natural number that cannot be written as 6a + 9b + 20c with a, b, c non-negative integers.';
  for (const id of ['fx', 'fx-other']) writeJson(join(root, 'bank', 'benchmark', `${id}.json`), { id, track: 'benchmark', title: `Fixture ${id}`, statement, source: { url: 'https://example.org' }, tags: [], answer: commitAnswer('integer', '43') });
  writeJson(join(root, 'runs', 'fx', '20261207-000000-abcd', 'state.json'), { problem: 'fx', runId: '20261207-000000-abcd', track: 'benchmark', createdAt: '2026-12-07T00:00:00Z', finishedAt: '2026-12-07T00:10:00Z', status: 'done', stage: 'done', label: 'verified', reasons: [], steps: [], receipts: {} });
  const mc = (...args) => spawnSync(process.execPath, [join(REPO_ROOT, 'bin', 'mc.mjs'), 'lessons', 'add', 'fx', ...args, '--root', root], { encoding: 'utf8' });
  const lessonsFile = join(root, 'lessons', 'LESSONS.md');
  for (const args of [['--worked', 'the answer is 43'], ['--lesson', 'attack: compare with fx-other first']]) {
    const out = mc(...args);
    assert.notEqual(out.status, 0, out.stdout);
    assert.match(out.stderr, /LESSON_LEAK/);
    assert.ok(!existsSync(lessonsFile), `${args.join(' ')} must not be written`);
  }
  // While a run of the problem is live, nothing is tested against the answer.
  writeJson(join(root, 'runs', 'fx', '20261207-000100-ef01', 'state.json'), { problem: 'fx', runId: '20261207-000100-ef01', track: 'benchmark', createdAt: '2026-12-07T00:01:00Z', status: 'running', stage: 'attack', reasons: [], steps: [], receipts: {} });
  for (const args of [['--worked', 'the answer is 43'], ['--worked', 'tried 42 first'], ['--run', '20261207-000000-abcd', '--worked', 'the answer is 43']]) {
    const out = mc(...args);
    assert.notEqual(out.status, 0, out.stdout);
    assert.match(out.stderr, /RUN_ACTIVE/);
    assert.doesNotMatch(out.stderr, /LESSON_LEAK/);
  }
  writeJson(join(root, 'runs', 'fx', '20261207-000100-ef01', 'state.json'), { problem: 'fx', runId: '20261207-000100-ef01', track: 'benchmark', createdAt: '2026-12-07T00:01:00Z', finishedAt: '2026-12-07T00:05:00Z', status: 'done', stage: 'done', label: 'unverified', reasons: [], steps: [], receipts: {} });
  const ok = mc('--run', '20261207-000000-abcd', '--worked', 'tried 42 first', '--lesson', 'attack: check small cases');
  assert.equal(ok.status, 0, ok.stderr);
  assert.ok(readFileSync(lessonsFile, 'utf8').includes('- Lesson (attack): check small cases'));
});
