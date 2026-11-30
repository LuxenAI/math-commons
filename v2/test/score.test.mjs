import assert from 'node:assert/strict';
import { createHash } from 'node:crypto';
import { test } from 'node:test';
import { KINDS, answerToLean, canonicalAnswer, commitAnswer, scoreAnswer } from '../lib/score.mjs';

const rejects = (kind, value) => assert.throws(() => canonicalAnswer(kind, value), { code: 'BAD_ANSWER' }, `${kind} ${String(value)}`);
const hex = text => createHash('sha256').update(text).digest('hex');

test('KINDS lists the six answer kinds', () => {
  assert.deepEqual(KINDS, ['integer', 'rational', 'integer-set', 'integer-tuple', 'boolean', 'text']);
});

test('integer canonical forms and rejections', () => {
  const cases = [[120, '120'], [0, '0'], [-0, '0'], [-7, '-7'], [' -003 ', '-3'], ['+7', '7'], ['-0', '0'], [12n, '12'],
    ['123456789012345678901234567890', '123456789012345678901234567890'], [Number.MAX_SAFE_INTEGER, '9007199254740991']];
  for (const [value, canonical] of cases) assert.equal(canonicalAnswer('integer', value), canonical);
  for (const value of [1.5, '1.5', '1.0', '1,000', '1e3', '1 000', '1_000', '0x10', '--1', '', '  ', NaN, Infinity, 2 ** 60, null, undefined, true, [1], {}]) rejects('integer', value);
});

test('rational canonical forms and rejections', () => {
  const cases = [['3/4', '3/4'], ['6/8', '3/4'], ['-6/8', '-3/4'], ['6/-8', '-3/4'], ['-6/-8', '3/4'], [' 3 / 4 ', '3/4'], ['4/2', '2'],
    ['0/5', '0'], ['0.75', '3/4'], ['-0.5', '-1/2'], ['.5', '1/2'], ['2.50', '5/2'], ['3.', '3'], ['10', '10'], [7, '7'], [-2n, '-2'],
    ['1/123456789012345678901234567890', '1/123456789012345678901234567890']];
  for (const [value, canonical] of cases) assert.equal(canonicalAnswer('rational', value), canonical);
  for (const value of ['1/0', '0/0', '1e-3', '1/2/3', '1.5/2', 'abc', '/2', '2/', '.', '', 0.75, '1,5', null, [3, 4]]) rejects('rational', value);
});

test('integer-set canonical forms and rejections', () => {
  const cases = [[[3, 1, 2, 3], '{1,2,3}'], ['{3, 1, 2}', '{1,2,3}'], [' {-1, 10, 2} ', '{-1,2,10}'], ['{}', '{}'], [[], '{}'],
    [['5', 3, 5n], '{3,5}'], ['{ 007 }', '{7}']];
  for (const [value, canonical] of cases) assert.equal(canonicalAnswer('integer-set', value), canonical);
  for (const value of ['{1, 2,}', '{1,,2}', '{1.5}', '1, 2', '(1, 2)', '[1, 2]', '{a}', '{', [1.5], [[1]], [true], 12, null]) rejects('integer-set', value);
});

test('integer-tuple canonical forms and rejections', () => {
  const cases = [[[1, 2], '(1,2)'], ['(1, 2)', '(1,2)'], ['( -1 , 02 )', '(-1,2)'], [[2, 1, 2], '(2,1,2)'], ['()', '()'], [[], '()'], ['(5)', '(5)']];
  for (const [value, canonical] of cases) assert.equal(canonicalAnswer('integer-tuple', value), canonical);
  for (const value of ['{1,2}', '(1,,2)', '(1,)', '1,2', '(1.5, 2)', [0.5], 'x']) rejects('integer-tuple', value);
});

test('boolean canonical forms and rejections', () => {
  const cases = [[true, 'true'], [false, 'false'], ['YES', 'true'], [' no ', 'false'], ['False', 'false'], ['true', 'true']];
  for (const [value, canonical] of cases) assert.equal(canonicalAnswer('boolean', value), canonical);
  for (const value of [1, 0, 'y', 'n', '', 'maybe', null]) rejects('boolean', value);
});

test('text canonical forms and rejections', () => {
  const cases = [['  Hello\t  WORLD \n', 'hello world'], ['ﬁne', 'fine'], ['ＡＢＣ', 'abc'], ['a b', 'a b'], ['Café', 'café']];
  for (const [value, canonical] of cases) assert.equal(canonicalAnswer('text', value), canonical);
  for (const value of ['', '   \n', 5, null, ['a']]) rejects('text', value);
});

test('canonical forms are fixed points', () => {
  const samples = { integer: ['-003'], rational: ['-6/8', '0.125'], 'integer-set': ['{3,1,2,1}'], 'integer-tuple': ['( 3, 1 )'], boolean: ['Yes'], text: ['  İstanbul  ẞ ΣΟΣ '] };
  for (const [kind, values] of Object.entries(samples)) {
    for (const value of values) {
      const once = canonicalAnswer(kind, value);
      assert.equal(canonicalAnswer(kind, once), once, `${kind} ${value}`);
    }
  }
});

test('unknown kinds throw BAD_KIND', () => {
  assert.throws(() => canonicalAnswer('real', '1'), { code: 'BAD_KIND' });
  assert.throws(() => commitAnswer('real', '1'), { code: 'BAD_KIND' });
});

test('commitAnswer hashes salt:canonical and draws a fresh salt by default', () => {
  const spec = commitAnswer('integer', ' 120 ', 'abc');
  assert.deepEqual(spec, { kind: 'integer', salt: 'abc', commitment: `sha256:${hex('abc:120')}` });
  const a = commitAnswer('integer', 120), b = commitAnswer('integer', 120);
  assert.match(a.salt, /^[0-9a-f]{32}$/);
  assert.notEqual(a.salt, b.salt);
  assert.notEqual(a.commitment, b.commitment);
  assert.throws(() => commitAnswer('integer', 1, ''), { code: 'BAD_SALT' });
});

test('scoreAnswer round trip, mismatch and parse failures', () => {
  const spec = commitAnswer('integer', 120);
  assert.deepEqual(scoreAnswer(spec, '120'), { ok: true, canonical: '120', detail: 'matches the commitment' });
  assert.equal(scoreAnswer(spec, ' +0120 ').ok, true);
  assert.equal(scoreAnswer(spec, 120n).ok, true);
  const wrong = scoreAnswer(spec, 121);
  assert.equal(wrong.ok, false);
  assert.equal(wrong.canonical, '121');
  assert.match(wrong.detail, /does not match/);
  const unparseable = scoreAnswer(spec, '120.0');
  assert.equal(unparseable.ok, false);
  assert.equal(unparseable.canonical, null);
  assert.match(unparseable.detail, /unparseable: .*120\.0/);
  assert.doesNotThrow(() => scoreAnswer(spec, { weird: true }));
  assert.equal(scoreAnswer(spec, undefined).ok, false);

  const rational = commitAnswer('rational', '3/4');
  for (const value of ['0.75', '6/8', ' 3 / 4 ', '-3/-4']) assert.equal(scoreAnswer(rational, value).ok, true, value);
  assert.equal(scoreAnswer(rational, '0.7500001').ok, false);
  const set = commitAnswer('integer-set', [1, 2, 3]);
  assert.equal(scoreAnswer(set, '{3, 2, 1, 1}').ok, true);
  assert.equal(scoreAnswer(set, '(1,2,3)').ok, false);
  const tuple = commitAnswer('integer-tuple', '(1, 2)');
  assert.equal(scoreAnswer(tuple, [1, 2]).ok, true);
  assert.equal(scoreAnswer(tuple, [2, 1]).ok, false);
  assert.equal(scoreAnswer(commitAnswer('boolean', 'yes'), true).ok, true);
  assert.equal(scoreAnswer(commitAnswer('text', 'Euler'), '  EULER ').ok, true);
  assert.equal(scoreAnswer({ ...spec, commitment: spec.commitment.toUpperCase() }, '120').ok, true);
});

test('scoreAnswer throws on a malformed spec instead of scoring it wrong', () => {
  const spec = commitAnswer('integer', 120);
  for (const broken of [null, {}, { ...spec, kind: 'real' }, { ...spec, salt: '' }, { ...spec, commitment: 'abc' }]) {
    assert.throws(() => scoreAnswer(broken, '120'), { code: 'BAD_SPEC' });
  }
});

test('answerToLean renders Lean terms', () => {
  assert.equal(answerToLean('integer', '120'), '120');
  assert.equal(answerToLean('integer', '-3'), '-3');
  assert.equal(answerToLean('integer-set', '{1,2,3}'), '[1, 2, 3]');
  assert.equal(answerToLean('integer-set', '{}'), '[]');
  assert.equal(answerToLean('integer-tuple', '(1,2)'), '[1, 2]');
  assert.equal(answerToLean('integer-tuple', '(-1,5,-1)'), '[-1, 5, -1]');
  assert.equal(answerToLean('boolean', 'true'), 'true');
  assert.equal(answerToLean('boolean', 'false'), 'false');
  assert.equal(answerToLean('rational', '3/4'), null);
  assert.equal(answerToLean('text', 'abc'), null);
  assert.throws(() => answerToLean('integer', 'x'), { code: 'BAD_ANSWER' });
});
