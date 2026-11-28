import assert from 'node:assert/strict';
import { spawnSync } from 'node:child_process';
import { readFileSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import test from 'node:test';
import { proofHash } from '../lib/campaign.mjs';
import { eulerCampaign, HERE, tempConfig } from './helpers.mjs';

test('pack previews the selected role without regenerating the operator capsule', () => {
  const c = eulerCampaign(tempConfig(), { formal: false });
  writeFileSync(c.paths.capsule, 'PRIVATE OPERATOR CHECKPOINT');
  writeFileSync(c.paths.proof, '# Proof\nA specific manuscript.\n');
  writeFileSync(c.paths.directions, JSON.stringify({ directions: [{ id: 'D1', lens: 'chosen lens', kind: 'constructive' }, { id: 'D2', kind: 'adversarial' }] }));
  const preview = (role, ...args) => spawnSync(process.execPath, [
    join(HERE, '../bin/discover.mjs'), 'pack', c.slug, '--role', role, '--print', ...args
  ], { env: { ...process.env, DISCOVER_ROOT: c.config.root }, encoding: 'utf8' });

  const review = preview('review');
  assert.equal(review.status, 0, review.stderr);
  assert.ok(review.stdout.includes(proofHash(c)));
  assert.doesNotMatch(review.stdout, /PRIVATE OPERATOR CHECKPOINT|chosen lens/);
  assert.equal(readFileSync(c.paths.capsule, 'utf8'), 'PRIVATE OPERATOR CHECKPOINT');

  const explore = preview('explore', '--direction', 'D1');
  assert.equal(explore.status, 0, explore.stderr);
  assert.match(explore.stdout, /attempts\/D1\//);
  assert.match(explore.stdout, /ATTEMPT: 001/);
  assert.match(preview('adversary').stdout, /DIRECTION: D2/);
  assert.notEqual(preview('explore', '--direction', 'missing').status, 0);
  assert.notEqual(preview('verify-certificate', '--certificate', 'missing').status, 0);
});
