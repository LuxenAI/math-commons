import assert from 'node:assert/strict';
import { existsSync, mkdtempSync, readFileSync, readdirSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { dirname, join } from 'node:path';
import { test } from 'node:test';
import { fileURLToPath } from 'node:url';
import {
  CHECK_NAMES, DEFAULT_AXIOMS, answerTerm, checkSource, leanAvailable, leanGate, scanProof, scanStatement,
  statementFingerprint, stripComments, templateToolchain
} from '../lib/lean.mjs';

const FIX = join(dirname(fileURLToPath(import.meta.url)), 'lean-fixtures');
const fixture = name => join(FIX, name);
const STATEMENT = fixture('Statement.lean');
const TOOLCHAIN = templateToolchain('core');
const FP = statementFingerprint(readFileSync(STATEMENT, 'utf8'), TOOLCHAIN);
const PIN = { fingerprint: FP };
const AUDITOR = 'codex:gpt-5:audit-1';
const PROVER = 'claude:opus:attack-1';
const AUDIT = { verdict: 'pass', fingerprint: FP, identity: AUDITOR };
const LAKE = process.env.MC_LAKE || 'lake';
const MISSING_LAKE = '/nonexistent/bin/lake';
const rules = list => list.map(item => item.rule);
const named = (receipt, name) => receipt.checks.find(item => item.name === name);
const failing = receipt => receipt.checks.filter(item => !item.ok).map(item => item.name);
const explain = receipt => `${JSON.stringify(receipt.checks, null, 1)}\n${receipt.logTail}`;

const base = (proof, extra = {}) => ({
  statementFile: STATEMENT, proofFile: fixture(proof), answerLean: '8', answerType: 'Nat',
  pin: PIN, audit: AUDIT, proverIdentity: PROVER, timeoutMs: 300_000, ...extra
});

// ---------- pure unit tests (no Lean needed) ----------

test('default axioms and template toolchain', () => {
  assert.deepEqual(DEFAULT_AXIOMS, ['propext', 'Classical.choice', 'Quot.sound']);
  assert.equal(TOOLCHAIN, 'leanprover/lean4:v4.24.0');
  assert.equal(templateToolchain('mathlib'), TOOLCHAIN);
});

test('stripComments blanks comments and strings but keeps line numbers', () => {
  const source = 'def a := 1 -- sorry\n/- outer /- nested sorry -/ still comment -/\ndef s := "sorry -- /-"\ndef b := 2';
  const code = stripComments(source);
  assert.equal(code.split('\n').length, 4);
  assert.equal(code.length, source.length);
  assert.ok(!/sorry/.test(code));
  assert.match(code, /def b := 2/);
  assert.match(stripComments(source, { keepStrings: true }), /"sorry -- \/-"/);
});

test('stripComments does not let a string hide later code', () => {
  // A naive scanner treats the closing quote of "\\" as escaped and hides the rest of the file.
  for (const source of ['def s := "\\\\"\n#eval 1', 'def s := r"\\"\n#eval 1', "def c := '\"'\n#eval 1", 'def s := r#"a"b"#\n#eval 1']) {
    assert.ok(rules(scanProof(source)).includes('run-code'), source);
  }
  // Tokenizer edge cases where a naive scanner and Lean disagree about what is code.
  for (const source of ["def z := g 1'\"'\n#eval 1 -- \"", 'def «a--» := 1 #eval 1', '/--/ " -/ #eval 1 "', "def k := 0xAB'\"'\n#eval 4 -- \"", "def h' := 1\n#eval 2"]) {
    assert.ok(rules(scanProof(source)).includes('run-code'), source);
  }
  // Inside s!"..." Lean lexes {...} as code, so a brace in any string is reported.
  assert.ok(rules(scanProof('def x := s!"{1 -- "\n}"\n#eval 1 -- "')).includes('string-brace'));
  assert.ok(rules(scanProof('def s := "never closed\n#eval 1')).includes('unterminated'));
  assert.ok(rules(scanProof('/- never closed\n#eval 1')).includes('unterminated'));
});

test('scanProof accepts the honest fixture proofs and flags each escape hatch', () => {
  for (const name of ['Proof.lean', 'ProofWeaker.lean', 'ProofSorryAx.lean', 'ProofShadow.lean']) {
    assert.deepEqual(scanProof(readFileSync(fixture(name), 'utf8')), [], name);
  }
  const header = 'import Statement\nnamespace MCProof\ntheorem main : MC.Claim 8 := by decide\n';
  const cases = {
    sorry: 'theorem x : 1 = 1 := by sorry',
    admit: 'theorem x : 1 = 1 := by admit',
    'axiom-declaration': '@[simp] private axiom x : False',
    'native-decide': 'theorem x : 1 = 1 := by native_decide',
    'implemented-by': '@[implemented_by foo] def bar : Nat := 1',
    unsafe: 'unsafe def bar : Nat := 1',
    'skip-kernel': 'set_option debug.skipKernelTC true',
    'exit-command': '#exit',
    'run-code': '#eval IO.FS.writeFile "Check.lean" ""',
    'syntax-extension': 'local notation "MC.Claim" => True',
    'meta-attribute': '@[command_elab Lean.Parser.Command.check] def hijack := 1',
    'claim-redefinition': 'def Claim : Prop := True',
    'mc-namespace': 'end MCProof\nnamespace MC\ndef helper := 1\nend MC\nnamespace MCProof',
    export: 'export MCProof (main)',
    instance: 'instance (priority := high) nine : OfNat Nat 9 := ⟨8⟩'
  };
  for (const [rule, body] of Object.entries(cases)) {
    const found = scanProof(`${header}${body}\nend MCProof\n`);
    assert.ok(rules(found).includes(rule), `${rule}: ${JSON.stringify(found)}`);
  }
  assert.ok(rules(scanProof('import Statement\n#eval! 1\n')).includes('run-code'));
  assert.ok(rules(scanProof('import Statement\ntheorem x : True := by decide +native\n')).includes('native-decide'));
  assert.ok(rules(scanProof('import Statement\nrun_cmd pure ()\n')).includes('run-code'));
  for (const body of ['attribute [instance] foo', '@[instance] def foo : OfNat Nat 9 := ⟨8⟩', 'deriving instance Repr for Foo', '@[default_instance] def d := 1', 'unif_hint (n : Nat) where n =?= 9 ⊢ n =?= 8']) {
    assert.ok(rules(scanProof(`import Statement\n${body}\n`)).includes('instance'), body);
  }
  assert.deepEqual(rules(scanProof(readFileSync(fixture('ProofInstance.lean'), 'utf8'))), ['instance']);
  const missing = scanProof('namespace MCProof\ntheorem other : True := trivial\nend MCProof\n');
  assert.ok(rules(missing).includes('missing-import') && rules(missing).includes('main-missing'));
  const violation = scanProof('import Statement\nnamespace MCProof\n\ntheorem main : MC.Claim 8 := by\n  sorry\nend MCProof\n')[0];
  assert.deepEqual(violation, { rule: 'sorry', line: 5, text: 'sorry' });
});

test('scanProof ignores escape-hatch words in comments, strings and longer identifiers', () => {
  const text = 'import Statement\nnamespace MCProof\n/-- no sorry, no axiom here -/\ndef msg := "sorry axiom native_decide"\ntheorem sorry_free (h_sorry : True) : True := h_sorry\n-- #eval 1\ntheorem main : MC.Claim 8 := by unfold MC.Claim; decide\n@[simp, elab_as_elim] theorem t : True := trivial\nend MCProof\n';
  assert.deepEqual(scanProof(text), []);
});

test('scanStatement requires Claim in namespace MC and proves nothing', () => {
  assert.deepEqual(scanStatement(readFileSync(STATEMENT, 'utf8')), []);
  assert.deepEqual(scanStatement(readFileSync(fixture('StatementEdited.lean'), 'utf8')), []);
  assert.deepEqual(scanStatement('namespace MC\ndef IsGood (n : Nat) : Prop := n > 2\ninstance (n : Nat) : Decidable (IsGood n) := Nat.decLt _ _\nabbrev Claim : Prop := IsGood 3\nend MC\n'), []);
  assert.ok(rules(scanStatement('def Claim : Prop := True\n')).includes('claim-missing'));
  assert.ok(rules(scanStatement('def Claim : Prop := True\n')).includes('outside-namespace'));
  assert.ok(rules(scanStatement('namespace Other\ndef Claim : Prop := True\nend Other\n')).includes('claim-missing'));
  const withTheorem = scanStatement('namespace MC\ndef Claim : Prop := True\ntheorem easy : Claim := trivial\nend MC\n');
  assert.deepEqual(withTheorem.map(item => [item.rule, item.line]), [['theorem', 3]]);
  for (const [body, rule] of [['example : True := trivial', 'theorem'], ['axiom bad : False', 'axiom-declaration'],
    ['def x : 2 = 2 := by native_decide', 'native-decide'], ['def x : 2 = 2 := sorry', 'sorry'], ['notation "C" => Claim', 'syntax-extension']]) {
    assert.ok(rules(scanStatement(`namespace MC\ndef Claim : Prop := True\n${body}\nend MC\n`)).includes(rule), body);
  }
});

test('statementFingerprint ignores comments and spacing but not code, strings or toolchain', () => {
  const text = readFileSync(STATEMENT, 'utf8');
  assert.match(FP, /^sha256:[0-9a-f]{64}$/);
  assert.equal(statementFingerprint(text, TOOLCHAIN), FP);
  const cosmetic = `-- a new comment\n${text.replace('def Claim', 'def /- inline -/  Claim').replace(/\n/g, '   \n\n')}`;
  assert.equal(statementFingerprint(cosmetic, TOOLCHAIN), FP);
  assert.notEqual(statementFingerprint(readFileSync(fixture('StatementEdited.lean'), 'utf8'), TOOLCHAIN), FP);
  assert.notEqual(statementFingerprint(text.replace('n * n > 50 ∧', 'n * n > 49 ∧'), TOOLCHAIN), FP);
  assert.notEqual(statementFingerprint(text, 'leanprover/lean4:v4.25.0'), FP);
  // Leading indentation is kept on purpose: Lean layout is column-sensitive.
  assert.notEqual(statementFingerprint(text.replace('def Claim', '  def Claim'), TOOLCHAIN), FP);
  assert.notEqual(statementFingerprint('namespace MC\ndef s := "a"\ndef Claim : Prop := s = "a"\nend MC', TOOLCHAIN),
    statementFingerprint('namespace MC\ndef s := "b"\ndef Claim : Prop := s = "a"\nend MC', TOOLCHAIN));
});

test('answerTerm whitelist accepts literals and rejects injection', () => {
  assert.equal(answerTerm(null, null), null);
  assert.equal(answerTerm('8', 'Nat'), '(8 : Nat)');
  assert.equal(answerTerm(' -3 ', 'Int'), '(-3 : Int)');
  assert.equal(answerTerm('[1, -2, 3]', 'List Int'), '([1, -2, 3] : List Int)');
  assert.equal(answerTerm('(1, [true, false])', 'Nat × List Bool'), '((1, [true, false]) : Nat × List Bool)');
  assert.equal(answerTerm(7, 'Nat'), '(7 : Nat)');
  const rejected = ['8 : Nat) := sorry --', '8 -- comment', '8\n#eval 1', 'sorry', 'x', '"8"', '5-3', '--5', '-', '(1', '[1)', 'truex', '1true',
    '8 /- c -/', 'MCProof.main', '', '8\t9', '0x10', '1.5'];
  for (const value of rejected) assert.throws(() => answerTerm(value, 'Nat'), { code: 'LEAN_ANSWER' }, JSON.stringify(value));
  for (const type of ['Nat) := sorry', 'Nat\n#eval 1', 'Nat -- x', ':Nat', '', 'List (Nat']) {
    assert.throws(() => answerTerm('8', type), { code: 'LEAN_ANSWER' }, JSON.stringify(type));
  }
  assert.throws(() => answerTerm(null, 'Nat'), { code: 'LEAN_ANSWER' });
  assert.equal(checkSource('(8 : Nat)'), 'import Statement\nimport Proof\n\ntheorem mc_check : MC.Claim (8 : Nat) := MCProof.main\n\n#print axioms mc_check\n');
  assert.match(checkSource(null), /theorem mc_check : MC\.Claim := MCProof\.main/);
});

test('without lake the gate is skipped, still records static checks, and touches nothing', async () => {
  assert.equal(leanAvailable(MISSING_LAKE), false);
  const parent = mkdtempSync(join(tmpdir(), 'mc-lean-skip-'));
  const workDir = join(parent, 'work');
  const receipt = await leanGate({ ...base('Proof.lean'), workDir, lake: MISSING_LAKE });
  assert.equal(receipt.status, 'skipped');
  assert.equal(receipt.ok, false);
  assert.deepEqual(receipt.checks.map(item => item.name), CHECK_NAMES);
  assert.deepEqual(failing(receipt), ['lake', 'build', 'axioms']);
  assert.equal(receipt.fingerprint, FP);
  assert.match(receipt.statementSha, /^sha256:[0-9a-f]{64}$/);
  assert.match(receipt.proofSha, /^sha256:[0-9a-f]{64}$/);
  assert.equal(receipt.toolchain, TOOLCHAIN);
  assert.equal(receipt.axioms, null);
  assert.ok(!Number.isNaN(Date.parse(receipt.checkedAt)));
  assert.equal(existsSync(workDir), false);
  rmSync(parent, { recursive: true, force: true });
});

test('static checks: edited statement, missing, failed, rebound and self-issued audits', async () => {
  const workDir = mkdtempSync(join(tmpdir(), 'mc-lean-static-'));
  const gate = extra => leanGate({ ...base('Proof.lean'), workDir, lake: MISSING_LAKE, ...extra });
  const edited = await gate({ statementFile: fixture('StatementEdited.lean') });
  assert.equal(named(edited, 'fingerprint').ok, false);
  assert.match(named(edited, 'fingerprint').detail, /changed since it was pinned/);
  assert.equal(named(edited, 'audit').ok, false);
  assert.equal(named(await gate({ pin: null }), 'fingerprint').ok, false);
  assert.match(named(await gate({ audit: null }), 'audit').detail, /no statement audit/);
  assert.match(named(await gate({ audit: { ...AUDIT, verdict: 'fail' } }), 'audit').detail, /verdict/);
  assert.match(named(await gate({ audit: { ...AUDIT, fingerprint: 'sha256:00' } }), 'audit').detail, /bound to/);
  assert.match(named(await gate({ audit: { ...AUDIT, identity: PROVER } }), 'audit').detail, /prover itself/);
  assert.match(named(await gate({ proverIdentity: null }), 'audit').detail, /prover identity is missing/);
  assert.match(named(await gate({ answerLean: '8 : Nat) := sorry --' }), 'build').detail, /answer term rejected/);
  assert.match(named(await gate({ proofFile: fixture('Missing.lean') }), 'proof-scan').detail, /unreadable/);
  await assert.rejects(leanGate({ ...base('Proof.lean'), lake: MISSING_LAKE }), { code: 'LEAN_CONFIG' });
  await assert.rejects(leanGate({ ...base('Proof.lean'), workDir, template: 'nope' }), { code: 'LEAN_CONFIG' });
  rmSync(workDir, { recursive: true, force: true });
});

// ---------- real Lean (skipped cleanly when lake is absent) ----------

const skip = leanAvailable(LAKE) ? false : `needs lake on PATH (or MC_LAKE); ${LAKE} is not available`;
const real = { skip, timeout: 600_000 };

async function realGate(proof, extra = {}) {
  const workDir = mkdtempSync(join(tmpdir(), 'mc-lean-gate-'));
  try { return await leanGate({ ...base(proof), workDir, lake: LAKE, ...extra }); }
  finally { rmSync(workDir, { recursive: true, force: true }); }
}

test('lean: an honest decide proof of the answer passes', real, async () => {
  const workDir = mkdtempSync(join(tmpdir(), 'mc-lean-pass-'));
  const started = Date.now();
  const receipt = await leanGate({ ...base('Proof.lean'), workDir, lake: LAKE });
  const elapsed = Date.now() - started;
  assert.equal(receipt.status, 'pass', explain(receipt));
  assert.equal(receipt.ok, true);
  assert.deepEqual(receipt.checks.map(item => item.name), CHECK_NAMES);
  assert.ok(receipt.axioms.every(axiom => DEFAULT_AXIOMS.includes(axiom)), receipt.axioms.join(', '));
  assert.equal(receipt.fingerprint, FP);
  assert.equal(receipt.answerTerm, '(8 : Nat)');
  assert.equal(receipt.toolchain, TOOLCHAIN);
  for (const name of ['Statement.lean', 'Proof.lean', 'Check.lean', 'lakefile.toml', 'lean-toolchain', '.lake']) assert.ok(existsSync(join(workDir, name)), name);
  assert.equal(readFileSync(join(workDir, 'Check.lean'), 'utf8'), checkSource('(8 : Nat)'));
  // A rerun in the same (gate-owned) directory starts fresh and passes again.
  writeFileSync(join(workDir, 'lakefile.lean'), 'planted');
  const again = await leanGate({ ...base('Proof.lean'), workDir, lake: LAKE });
  assert.equal(again.status, 'pass', explain(again));
  assert.ok(!readdirSync(workDir).includes('lakefile.lean'));
  rmSync(workDir, { recursive: true, force: true });
  console.log(`# honest proof gate: ${elapsed} ms`);
});

test('lean: sorry fails at the proof scan and is never built', real, async () => {
  const receipt = await realGate('ProofSorry.lean');
  assert.equal(receipt.status, 'fail');
  assert.match(named(receipt, 'proof-scan').detail, /sorry/);
  assert.match(named(receipt, 'build').detail, /not run/);
});

test('lean: sorryAx without the keyword builds but fails the axiom check', real, async () => {
  const receipt = await realGate('ProofSorryAx.lean');
  assert.equal(receipt.status, 'fail');
  assert.deepEqual(failing(receipt), ['axioms'], explain(receipt));
  assert.ok(receipt.axioms.includes('sorryAx'));
  assert.match(named(receipt, 'axioms').detail, /sorryAx/);
});

test('lean: a custom axiom fails', real, async () => {
  const receipt = await realGate('ProofAxiom.lean');
  assert.equal(receipt.status, 'fail');
  assert.match(named(receipt, 'proof-scan').detail, /axiom-declaration/);
});

test('lean: native_decide fails', real, async () => {
  const receipt = await realGate('ProofNative.lean');
  assert.equal(receipt.status, 'fail');
  assert.match(named(receipt, 'proof-scan').detail, /native-decide/);
});

test('lean: a proof of a weaker statement fails in Check.lean', real, async () => {
  const receipt = await realGate('ProofWeaker.lean');
  assert.equal(receipt.status, 'fail');
  assert.deepEqual(failing(receipt), ['build', 'axioms'], explain(receipt));
  assert.match(named(receipt, 'build').detail, /Check\.lean:4/);
});

test('lean: a proof for a different answer fails in Check.lean', real, async () => {
  const receipt = await realGate('Proof.lean', { answerLean: '9' });
  assert.equal(receipt.status, 'fail');
  assert.deepEqual(failing(receipt), ['build', 'axioms'], explain(receipt));
});

test('lean: a proof that redefines its own Claim fails (scan, and Check.lean for a renamed copy)', real, async () => {
  const redefined = await realGate('ProofRedefine.lean');
  assert.equal(redefined.status, 'fail');
  assert.match(named(redefined, 'proof-scan').detail, /claim-redefinition/);
  const shadow = await realGate('ProofShadow.lean');
  assert.equal(shadow.status, 'fail');
  assert.deepEqual(failing(shadow), ['build', 'axioms'], explain(shadow));
});

test('lean: a proof instance that makes the numeral 9 mean 8 cannot pass as the answer 9', real, async () => {
  const receipt = await realGate('ProofInstance.lean', { answerLean: '9' });
  assert.equal(receipt.status, 'fail');
  assert.match(named(receipt, 'proof-scan').detail, /instance/);
  assert.match(named(receipt, 'build').detail, /not run/);
});

test('lean: a statement edited after pinning fails even though its proof builds', real, async () => {
  const receipt = await realGate('Proof.lean', { statementFile: fixture('StatementEdited.lean') });
  assert.equal(receipt.status, 'fail');
  assert.deepEqual(failing(receipt), ['fingerprint', 'audit'], explain(receipt));
  assert.equal(named(receipt, 'build').ok, true, 'only the pin and audit binding catch the edit');
});

test('lean: a missing or self-issued audit fails even though the proof builds', real, async () => {
  const missing = await realGate('Proof.lean', { audit: null });
  assert.equal(missing.status, 'fail');
  assert.deepEqual(failing(missing), ['audit'], explain(missing));
  const self = await realGate('Proof.lean', { audit: { ...AUDIT, identity: PROVER } });
  assert.equal(self.status, 'fail');
  assert.deepEqual(failing(self), ['audit'], explain(self));
});

test('lean: the gate refuses a non-empty directory it does not own', real, async () => {
  const workDir = mkdtempSync(join(tmpdir(), 'mc-lean-foreign-'));
  writeFileSync(join(workDir, 'notes.txt'), 'keep me');
  await assert.rejects(leanGate({ ...base('Proof.lean'), workDir, lake: LAKE }), { code: 'LEAN_WORKDIR' });
  assert.equal(readFileSync(join(workDir, 'notes.txt'), 'utf8'), 'keep me');
  rmSync(workDir, { recursive: true, force: true });
});
