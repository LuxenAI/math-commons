import { test } from 'node:test';
import assert from 'node:assert/strict';
import { mkdtempSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { buildPacket } from '../lib/packet.mjs';
import { REPO_ROOT, sha256, writeText } from '../lib/util.mjs';

const problem = { id: 'test', title: 'Test', track: 'open', source: { url: 'https://example.org' }, statement: 'Keep this exact target.' };
test('simultaneous previews stay bounded, UTF-8 clean and fully locatable', t => {
  const root = mkdtempSync(join(tmpdir(), 'mc-packet-'));
  t.after(() => rmSync(root, { recursive: true, force: true }));
  const body = '漢字 🧠 '.repeat(3000);
  const files = ['A', 'B', 'C'].map(display => ({ label: display, display, path: writeText(join(root, display), body + display) }));
  const p = buildPacket({ role: 'review', problem, statementSha: 'hash', files, cwd: REPO_ROOT, config: { packet: { maxTokens: 1250 } } });
  assert.equal(p.overCap, false);
  assert.ok(Buffer.byteLength(p.prompt) <= 5000);
  for (const { display } of files) assert.ok(p.prompt.includes(sha256(body + display)));
  assert.ok(!p.prompt.includes('�') && p.prompt.includes(problem.statement) && p.prompt.includes('Run limits'));
});
test('oversized required material is flagged, never silently clipped', () => {
  const p = buildPacket({ role: 'attack', problem, cwd: REPO_ROOT, config: { packet: { maxTokens: 1 } } });
  assert.ok(p.overCap && p.prompt.includes(problem.statement));
});
