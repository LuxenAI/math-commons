import assert from 'node:assert/strict';
import { mkdirSync } from 'node:fs';
import { dirname, join } from 'node:path';
import test from 'node:test';
import { buildCapsule } from '../lib/capsule.mjs';
import { proofHash } from '../lib/campaign.mjs';
import { assemblePrompt } from '../lib/prompt.mjs';
import { appendJsonl, estimateTokens, readText, writeJson, writeText } from '../lib/util.mjs';
import { STATEMENT } from './fixtures/euler.mjs';
import { eulerCampaign, tempConfig } from './helpers.mjs';

function save(campaign, path, text) {
  const file = join(campaign.dir, path);
  mkdirSync(dirname(file), { recursive: true });
  writeText(file, text);
}

function render(campaign, role, task = {}, runId = 'RUN-1') {
  return assemblePrompt({ campaign, role, task, runId, capsule: 'PRIVATE-OPERATOR-CAPSULE' });
}

test('cold roles cannot inherit campaign history or an unrelated certificate through their initial context', () => {
  const campaign = eulerCampaign(tempConfig(), { formal: false });
  campaign.state.history.push({ from: 'draft', to: 'review', reason: 'PRIVATE-TRANSITION' });
  appendJsonl(campaign.paths.ledger, { id: 'A1', direction: 'D1', outcome: 'failed', failurePoint: 'PRIVATE-ATTEMPT' });
  save(campaign, 'PROOF.md', '# Candidate\n\nCheck the object in certificates/selected/ and its finite scope.');
  save(campaign, 'reviews/review-001.json', JSON.stringify({ proofSha256: proofHash(campaign), verdict: 'changes', summary: 'PRIVATE-VERDICT' }));
  save(campaign, 'certificates/unrelated/manifest.json', JSON.stringify({ claim: 'PRIVATE-OTHER-CERTIFICATE' }));
  save(campaign, 'certificates/selected/manifest.json', JSON.stringify({ claim: 'selected witness', notClaimed: 'the family', format: 'two integers', generator: { command: ['PRIVATE-GENERATOR'] }, description: 'PRIVATE-AUTHOR-REASONING' }));
  save(campaign, 'STATEMENT_REVIEW.md', '## Formalization notes\nPRIVATE-AUTHOR-MAPPING');
  save(campaign, 'formal/Math/Statement.lean', 'def Claim : Prop := True');

  for (const role of ['review', 'verify-certificate', 'audit-statement']) {
    const prompt = render(campaign, role, { certificate: 'selected' });
    assert.doesNotMatch(prompt.text, /PRIVATE-|certificates\/unrelated/);
    for (const command of prompt.text.matchAll(/`(discover graph [^`]+)`/g)) {
      assert.equal(role, 'review');
      assert.match(command[1], /--proof-only --proof-sha \$PROOF_SHA\b/);
    }
    assert.equal(prompt.text.split(STATEMENT).length - 1, 1);
    assert.ok(prompt.tokens <= prompt.meta.budget);
  }
  const review = render(campaign, 'review');
  assert.match(review.text, /discover graph \$SLUG --proof-only --proof-sha \$PROOF_SHA/);
  assert.match(review.text, /certificates\/selected\/manifest.json/);
  assert.ok(review.text.includes(proofHash(campaign)), 'the reviewer is bound to the actual manuscript');
  const verification = render(campaign, 'verify-certificate', { certificate: 'selected' });
  assert.match(verification.text, /selected witness/);
  assert.match(verification.text, /two integers/);
  assert.match(verification.text, /certificates\/selected\/certificate.json/);
  assert.match(render(campaign, 'audit-statement').text, /def Claim : Prop/);
  assert.match(render(campaign, 'map').text, /PRIVATE-ATTEMPT/);
});

test('a changing task leaves the preamble, role and campaign constants byte-identical', () => {
  const campaign = eulerCampaign(tempConfig(), { formal: false });
  for (const [role, first, next] of [
    ['explore', { direction: { id: 'D1' }, attempt: '001' }, { direction: { id: 'D2' }, attempt: '002' }],
    ['review', { proofSha256: 'first-hash' }, { proofSha256: 'second-hash' }],
    ['formalize', { main: 'First.main', goal: 'First.Claim' }, { main: 'Second.main', goal: 'Second.Claim' }]
  ]) {
    const before = render(campaign, role, first, 'RUN-1').text;
    const after = render(campaign, role, next, 'RUN-2').text;
    assert.equal(before.split('# Capsule')[0], after.split('# Capsule')[0]);
    assert.doesNotMatch(before.split('# Capsule')[0], /RUN-1|First\.main|first-hash/);
    assert.match(after, /RUN_ID: RUN-2/);
  }
});

test('oversize targets are mandatory retrievable artifacts; no truncated prefix can stand in for a target', () => {
  const campaign = eulerCampaign(tempConfig(), { formal: false });
  const long = '界'.repeat(12000) + 'END-OF-QUANTIFIER';
  for (const [source, locator] of [
    ['# Target\n## Exact statement\n' + long + '\n## Source\nExample', 'STATEMENT.md#exact-statement'],
    ['# Legacy target\n' + long, 'STATEMENT.md']
  ]) {
    writeText(campaign.paths.statement, source);
    const prompt = render(campaign, 'screen');
    assert.ok(prompt.text.includes('read ' + locator + ' in full'));
    assert.doesNotMatch(prompt.text, /界|END-OF-QUANTIFIER/);
    assert.equal(readText(campaign.paths.statement), source);
    assert.ok(prompt.tokens <= prompt.meta.budget);
  }
  writeText(campaign.paths.statement, '## Exact statement\nFULL SHORT TARGET\n\n## Source\n' + long);
  const prompt = render(campaign, 'review');
  assert.equal(prompt.text.split('FULL SHORT TARGET').length - 1, 1);
  assert.doesNotMatch(prompt.text, /END-OF-QUANTIFIER/);
});

test('large reports stay available on demand; an oversized digest falls back to the outline', () => {
  const campaign = eulerCampaign(tempConfig(), { formal: false });
  const proof = '# Proof\n<!-- digest -->\n' + 'long '.repeat(2000) + '\n<!-- /digest -->\n## Hard lemma\n' + 'body '.repeat(4000);
  save(campaign, 'PROOF.md', proof);
  const prompt = render(campaign, 'review');
  assert.match(prompt.text, /PROOF.md#hard-lemma/);
  assert.doesNotMatch(prompt.text, /body body|long long/);
  assert.equal(readText(campaign.paths.proof), proof);
  assert.equal(prompt.pack.used, estimateTokens(prompt.pack.text));
  assert.ok(prompt.tokens <= prompt.meta.budget);

  campaign.config.context.capsuleTokens = 60;
  campaign.state.title = 'title '.repeat(5000);
  assert.ok(estimateTokens(buildCapsule(campaign)) <= 60);
});

test('explorers get their own direction history; drafters get live attempt locators', () => {
  const campaign = eulerCampaign(tempConfig(), { formal: false });
  writeJson(campaign.paths.directions, { directions: [{ id: 'D1' }, { id: 'D2' }] });
  appendJsonl(campaign.paths.ledger, { id: 'a', direction: 'D1', status: 'promising', outcome: 'partial', claim: 'first direction', result: 'special case proved', file: 'attempts/D1/001.md' });
  appendJsonl(campaign.paths.ledger, { id: 'b', direction: 'D2', status: 'killed', outcome: 'failed', claim: 'unrelated direction' });
  save(campaign, 'attempts/D1/001.md', 'LONG-ATTEMPT-BODY '.repeat(2000));
  const explore = render(campaign, 'explore', { direction: { id: 'D1' } });
  assert.match(explore.text, /special case proved/);
  assert.doesNotMatch(explore.text, /unrelated direction/);
  const draft = render(campaign, 'draft');
  assert.match(draft.text, /attempts\/D1\/001.md/);
  assert.doesNotMatch(draft.text, /LONG-ATTEMPT-BODY/);
});

test('remapping exposes six recent unsuperseded obstructions and points to older reports', () => {
  const campaign = eulerCampaign(tempConfig(), { formal: false });
  assert.doesNotMatch(render(campaign, 'map').text, /## Recorded route obstructions/);
  for (let number = 1; number <= 8; number++) {
    appendJsonl(campaign.paths.ledger, { id: 'a' + number, direction: 'D1', status: 'killed', outcome: 'failed', failurePoint: 'failure-number-' + number, file: 'attempts/D1/' + number + '.md' });
  }
  appendJsonl(campaign.paths.ledger, { id: 'a9', direction: 'D1', supersedes: 'a8', status: 'open', outcome: 'partial' });
  const map = render(campaign, 'map').text;
  assert.doesNotMatch(map, /failure-number-(1|8)/);
  assert.match(map, /failure-number-7 → attempts\/D1\/7.md/);
  assert.match(map, /1 earlier obstructions: discover graph euler-poly --node attempts/);
});
