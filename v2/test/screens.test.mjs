import { test } from 'node:test';
import assert from 'node:assert/strict';
import { mkdtempSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { reusableScreen } from '../lib/screens.mjs';
import { sha256, writeText } from '../lib/util.mjs';

test('the bank pin expires, cannot be future-dated, escape research or outlive its evidence', t => {
  const root = mkdtempSync(join(tmpdir(), 'mc-screen-'));
  t.after(() => rmSync(root, { recursive: true, force: true }));
  const receipt = 'research/test.md';
  const path = writeText(join(root, receipt), 'checked');
  const screen = { receipt, receiptSha: sha256('checked'), status: 'eligible', statementSha: 'A', screenedAt: '2026-12-07' };
  const check = (date, patch = {}, history = []) => reusableScreen(root, { screen: { ...screen, ...patch } }, 'A', history, {}, Date.parse(date));
  assert.equal(check('2026-12-09').bank, true);
  assert.equal(check('2026-12-06'), null);
  assert.equal(check('2026-12-15'), null);
  assert.equal(check('2026-12-09', { statementSha: 'B' }), null);
  assert.equal(check('2026-12-09', { receipt: 'research/../research/test.md' }), null);
  assert.equal(check('2026-12-09', {}, [{ statementSha: 'A', at: '2026-12-08', verdict: 'known' }]), null);
  writeText(path, 'changed');
  assert.equal(check('2026-12-09'), null);
});
