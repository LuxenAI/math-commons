import assert from 'node:assert/strict';
import { spawnSync } from 'node:child_process';
import { copyFileSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { after, test } from 'node:test';
import { fileURLToPath } from 'node:url';
import { certify, independence, lintChecker, receiptCurrent, runChecker } from '../lib/certs.mjs';
import { fileSha256, sha256 } from '../lib/util.mjs';

const fixture = name => fileURLToPath(new URL(`./cert-fixtures/${name}`, import.meta.url));
const noPython = spawnSync('python3', ['--version']).status !== 0 && 'python3 not found';
const tmp = mkdtempSync(join(tmpdir(), 'mc-certs-'));
after(() => rmSync(tmp, { recursive: true, force: true }));

const AUTHOR = 'claude:claude-opus:session-a';
const CHECKER = 'codex:gpt-5:session-b';
const CLAIM = 'F5 = 2^32 + 1 = 641 * 6700417, and both factors are prime.';
const rules = (source, language) => lintChecker(source, language).map(f => `${f.line}:${f.rule}`);

test('independence compares runtime and session', () => {
  assert.equal(independence(AUTHOR, CHECKER), 'different-runtime');
  assert.equal(independence(AUTHOR, 'claude:claude-sonnet:session-b'), 'same-runtime');
  assert.equal(independence(AUTHOR, AUTHOR), 'same-session');
  assert.equal(independence(AUTHOR, 'claude:claude-sonnet:session-a'), 'same-session');
  assert.equal(independence('Claude:opus:S1', 'claude:opus:s1'), 'same-session');
  assert.equal(independence('claude:opus:4:s1', 'claude:opus:4:s2'), 'same-runtime');
  for (const missing of [undefined, null, '', 'claude:opus', 'claude:opus:', ':opus:s1', 42]) {
    assert.equal(independence(AUTHOR, missing), 'same-session', String(missing));
    assert.equal(independence(missing, CHECKER), 'same-session', String(missing));
  }
});

test('python lint flags floats, network, subprocess and dynamic code', () => {
  const source = [
    'import json',                        // 1 clean
    'x = float(3)',                       // 2
    'y = 1.5 + 1e-3 + 2j',                // 3
    'import numpy as np',                 // 4
    'from scipy import linalg',           // 5
    'import decimal',                     // 6
    'r = math.sqrt(10)',                  // 7
    'from math import sqrt, gcd',         // 8
    'z = n ** 0.5',                       // 9
    'import socket',                      // 10
    'import urllib.request, requests',    // 11
    'import subprocess',                  // 12
    "os.system('ls')",                    // 13
    'from os import system',              // 14
    "m = __import__('socket')",           // 15
    'q = a / b',                          // 16
    't = 2 ** -1',                        // 17
    'import math as m2; v = m2.log(5)',   // 18
    'w = math.pi',                        // 19
    'from math import (gcd,',             // 20
    '    floor)',                         // 21
    "eval('1')",                          // 22
  ].join('\n');
  assert.deepEqual(rules(source, 'python'), [
    '2:float-function', '3:float-literal', '4:float-module', '5:float-module', '6:float-module', '7:float-function',
    '8:float-function', '9:float-literal', '10:network', '11:network', '12:subprocess', '13:subprocess', '14:subprocess',
    '15:dynamic-code', '16:float-operator', '17:float-operator', '18:float-function', '19:float-function',
    '20:float-function', '22:dynamic-code',
  ]);
  const finding = lintChecker(source, 'python')[0];
  assert.deepEqual(finding, { rule: 'float-function', line: 2, text: 'x = float(3)' });
});

test('python lint accepts exact checkers', () => {
  const clean = [
    '"""Uses no numpy, no float(), no 1.5 and no socket."""',
    'import json, sys  # not numpy',
    'from fractions import Fraction',
    'from math import gcd, isqrt, comb, factorial, prod, lcm',
    'import math',
    'total = Fraction(1, 3) / 2 + Fraction("1.5")',
    'k = math.gcd(12, 18) + math.isqrt(99) + math.comb(5, 2) + math.factorial(4) + math.prod([2, 3]) + math.lcm(4, 6)',
    'h = 0x1e5 + 10**6 + 1_000 + n // 2',
    'xs = values[1:3]',
    "label = f'{k:.3f} via http and subprocess'",
    'print(json.dumps({"ok": True, "checked": "2.5e6 cases"}))',
  ].join('\n');
  assert.deepEqual(lintChecker(clean, 'python'), []);
  assert.deepEqual(lintChecker(readFileSync(fixture('factor_check.py')), 'python'), []);
  assert.deepEqual(rules('n = a // b\nm = c / d', 'python'), ['2:float-operator']);
});

test('node lint flags floats, network, subprocess and dynamic code', () => {
  const source = [
    "import { readFileSync } from 'node:fs';",          // 1 clean
    'const r = Math.sqrt(n);',                          // 2
    'const p = Math.pow(2, 10) + Math.log(3);',         // 3
    'const f = parseFloat(s);',                         // 4
    'const x = 1.5 + 1e-3;',                            // 5
    "const cp = require('child_process');",             // 6
    "import { spawn } from 'node:child_process';",      // 7
    "const http = require('http');",                    // 8
    "import https from 'node:https';",                  // 9
    "await fetch('https://example.com');",              // 10
    "eval('1 + 1');",                                   // 11
    "const g = new Function('return 1');",              // 12
    'const mod = await import(name);',                  // 13
    'const h = Math.hypot(a, b) + Math.cbrt(c) + Math.exp(1);', // 14
    "const net = await import('node:net');",            // 15
    "export * from 'node:dgram';",                      // 16
    'const s = (2).toFixed(3);',                        // 17
  ].join('\n');
  assert.deepEqual(rules(source, 'node'), [
    '2:float-function', '3:float-function', '4:float-function', '5:float-literal', '6:subprocess', '7:subprocess',
    '8:network', '9:network', '10:network', '11:dynamic-code', '12:dynamic-code', '13:dynamic-code', '14:float-function',
    '15:network', '16:network', '17:float-function',
  ]);
});

test('node lint accepts exact checkers', () => {
  const clean = [
    "import { readFileSync } from 'node:fs';",
    "import { join } from 'node:path';",
    '// Math.sqrt and require("child_process") are banned; 1.5 is a float.',
    '/* fetch(url) would be network */',
    'const big = 10n ** 30n + 1_000n;',
    'const m = Math.max(1, 2) + Math.min(3, 4) + Math.abs(-5);',
    "const version = 'v1.5 http child_process';",
    'const re = /"[0-9.]+"/g;',
    'const half = total / 2n;',
    'const ok = `${big} checked 2.5e6`.length > 0;',
    'console.log(JSON.stringify({ ok, checked: "1.5 million cases" }));',
  ].join('\n');
  assert.deepEqual(lintChecker(clean, 'node'), []);
  assert.deepEqual(lintChecker(readFileSync(fixture('squares_check.mjs'), 'utf8'), 'node'), []);
  assert.throws(() => lintChecker('x = 1', 'ruby'), { code: 'BAD_LANGUAGE' });
});

test('lint does not lose code behind quotes in regex literals or strings', () => {
  assert.deepEqual(rules("const re = /'/; const r = Math.sqrt(2); // '", 'node'), ['1:float-function']);
  assert.deepEqual(rules("const s = 'it\\'s'; const r = Math.sqrt(2);", 'node'), ['1:float-function']);
  assert.deepEqual(rules('s = "a # b"; r = float(2)  # "', 'python'), ['1:float-function']);
  assert.deepEqual(rules('doc = """\n1.5 and float(\n"""\nx = 2.5', 'python'), ['4:float-literal']);
  assert.deepEqual(rules('const t = `1.5 ${Math.sqrt(2)}`;', 'node'), ['1:float-function']);
  assert.deepEqual(rules('a = f"{math.sqrt(2)} {{1.5}}"\nb = f"{p / q:>10}"\nc = "{p / q}"\nd = rf"{1.5}"', 'python'),
    ['1:float-function', '2:float-operator', '4:float-literal']);
});

test('runChecker passes a real Python factorisation checker', { skip: noPython }, async () => {
  const result = await runChecker({ checkerFile: fixture('factor_check.py'), language: 'python', dataFile: fixture('fermat5.json') });
  assert.equal(result.ok, true, result.stderrTail);
  assert.equal(result.exitCode, 0);
  assert.equal(result.timedOut, false);
  assert.deepEqual(result.verdict, { ok: true, checked: '4294967297 = 641 * 6700417, all prime' });
  assert.match(result.stdoutTail, /"ok": true/);
  assert.equal(typeof result.durationMs, 'number');
});

test('runChecker reports a failing Python checker', { skip: noPython }, async () => {
  const result = await runChecker({ checkerFile: fixture('factor_check.py'), language: 'python', dataFile: fixture('fermat5-prime.json') });
  assert.equal(result.ok, false);
  assert.equal(result.exitCode, 1);
  assert.equal(result.verdict.ok, false);
  assert.match(result.verdict.checked, /not prime: \[4294967297\]/);
});

test('runChecker runs a node BigInt checker beyond 2^53', async () => {
  const a = 123456789012345678901234567890n, b = 987654321098765432109876543210n;
  const data = join(tmp, 'squares.json');
  writeFileSync(data, JSON.stringify({ n: String(a * a + b * b), a: String(a), b: String(b) }));
  const pass = await runChecker({ checkerFile: fixture('squares_check.mjs'), language: 'node', dataFile: data });
  assert.equal(pass.ok, true, pass.stderrTail);
  writeFileSync(data, JSON.stringify({ n: String(a * a + b * b + 1n), a: String(a), b: String(b) }));
  const fail = await runChecker({ checkerFile: fixture('squares_check.mjs'), language: 'node', dataFile: data });
  assert.equal(fail.ok, false);
  assert.equal(fail.exitCode, 1);
  assert.equal(fail.verdict.ok, false);
});

test('runChecker kills a checker at the timeout', { skip: noPython }, async () => {
  const result = await runChecker({ checkerFile: fixture('loop.py'), language: 'python', dataFile: fixture('fermat5.json'), timeoutMs: 300 });
  assert.equal(result.timedOut, true);
  assert.equal(result.ok, false);
  assert.equal(result.verdict, null);
  assert.ok(result.durationMs >= 250 && result.durationMs < 5000, `durationMs ${result.durationMs}`);
  assert.match(result.stderrTail, /killed after 300 ms/);
});

test('runChecker needs a verdict line and exit code 0', { skip: noPython }, async () => {
  const noVerdict = await runChecker({ checkerFile: fixture('no_verdict.py'), language: 'python', dataFile: fixture('fermat5.json') });
  assert.equal(noVerdict.exitCode, 0);
  assert.equal(noVerdict.verdict, null);
  assert.equal(noVerdict.ok, false);
  const liar = join(tmp, 'liar.py');
  writeFileSync(liar, 'import sys\nprint(\'{"ok": true, "checked": "x"}\')\nsys.exit(3)\n');
  const mismatch = await runChecker({ checkerFile: liar, language: 'python', dataFile: fixture('fermat5.json') });
  assert.equal(mismatch.verdict.ok, true);
  assert.equal(mismatch.exitCode, 3);
  assert.equal(mismatch.ok, false);
  await assert.rejects(runChecker({ checkerFile: join(tmp, 'missing.py'), language: 'python', dataFile: fixture('fermat5.json') }), { code: 'NO_FILE' });
  await assert.rejects(runChecker({ checkerFile: liar, language: 'ruby', dataFile: fixture('fermat5.json') }), { code: 'BAD_LANGUAGE' });
});

test('runChecker keeps the verdict after large output and reports a missing interpreter', { skip: noPython }, async () => {
  const noisy = join(tmp, 'noisy.py');
  writeFileSync(noisy, 'import sys\nfor _ in range(3):\n    print("x" * 1_000_000)\nprint(\'{"ok": true, "checked": "after noise"}\')\n');
  const big = await runChecker({ checkerFile: noisy, language: 'python', dataFile: fixture('fermat5.json') });
  assert.equal(big.ok, true, big.stderrTail);
  assert.equal(big.verdict.checked, 'after noise');
  assert.ok(big.stdoutTail.length <= 4000);
  const path = process.env.PATH;
  process.env.PATH = tmp;
  try {
    const missing = await runChecker({ checkerFile: noisy, language: 'python', dataFile: fixture('fermat5.json') });
    assert.equal(missing.ok, false);
    assert.equal(missing.exitCode, null);
    assert.match(missing.stderrTail, /\[runner\] .*ENOENT/);
  } finally { process.env.PATH = path; }
});

const certifyArgs = (overrides = {}) => ({
  dataFile: fixture('fermat5.json'), checkerFile: fixture('factor_check.py'), language: 'python',
  claimText: CLAIM, authorIdentity: AUTHOR, checkerIdentity: CHECKER, ...overrides,
});

test('certify writes a pass receipt bound to the hashes', { skip: noPython }, async () => {
  const receipt = await certify(certifyArgs());
  assert.deepEqual(Object.keys(receipt), ['status', 'dataSha', 'checkerSha', 'claimSha', 'authorIdentity', 'checkerIdentity', 'independence', 'lint', 'result', 'checkedAt']);
  assert.equal(receipt.status, 'pass');
  assert.equal(receipt.dataSha, `sha256:${fileSha256(fixture('fermat5.json'))}`);
  assert.equal(receipt.checkerSha, `sha256:${fileSha256(fixture('factor_check.py'))}`);
  assert.equal(receipt.claimSha, `sha256:${sha256(CLAIM)}`);
  assert.equal(receipt.independence, 'different-runtime');
  assert.deepEqual(receipt.lint, []);
  assert.equal(receipt.result.ok, true);
  assert.ok(!Number.isNaN(Date.parse(receipt.checkedAt)));
});

test('certify fails a rejected certificate and errors on a timeout', { skip: noPython }, async () => {
  const fail = await certify(certifyArgs({ dataFile: fixture('fermat5-prime.json'), claimText: 'F5 is prime.' }));
  assert.equal(fail.status, 'fail');
  assert.equal(fail.result.verdict.ok, false);
  const timeout = await certify(certifyArgs({ checkerFile: fixture('loop.py'), timeoutMs: 300 }));
  assert.equal(timeout.status, 'error');
  assert.equal(timeout.result.timedOut, true);
  const noVerdict = await certify(certifyArgs({ checkerFile: fixture('no_verdict.py') }));
  assert.equal(noVerdict.status, 'error');
});

test('certify checks independence before lint and lint before running', { skip: noPython }, async () => {
  const sameSession = await certify(certifyArgs({ checkerIdentity: AUTHOR }));
  assert.equal(sameSession.status, 'not-independent');
  assert.equal(sameSession.independence, 'same-session');
  assert.equal(sameSession.lint, null);
  assert.equal(sameSession.result, null);
  assert.equal((await certify(certifyArgs({ checkerIdentity: undefined }))).status, 'not-independent');
  assert.equal((await certify(certifyArgs({ checkerIdentity: AUTHOR, allowSameRuntime: true }))).status, 'not-independent');
  const sameRuntime = certifyArgs({ checkerIdentity: 'claude:claude-sonnet:session-b' });
  assert.equal((await certify(sameRuntime)).status, 'not-independent');
  const allowed = await certify({ ...sameRuntime, allowSameRuntime: true });
  assert.equal(allowed.status, 'pass');
  assert.equal(allowed.independence, 'same-runtime');

  const floaty = join(tmp, 'floaty.py');
  writeFileSync(floaty, 'import json, sys\nprint(json.dumps({"ok": 2 ** 0.5 > 1, "checked": "sqrt"}))\n');
  const linted = await certify(certifyArgs({ checkerFile: floaty }));
  assert.equal(linted.status, 'lint-fail');
  assert.deepEqual(linted.lint.map(f => f.rule), ['float-literal']);
  assert.equal(linted.result, null);
  await assert.rejects(certify(certifyArgs({ claimText: '  ' })), { code: 'NO_CLAIM' });
  await assert.rejects(certify(certifyArgs({ dataFile: join(tmp, 'nope.json') })), { code: 'NO_FILE' });
});

test('a receipt goes stale when the data or checker changes', { skip: noPython }, async () => {
  const dataFile = join(tmp, 'f5.json'), checkerFile = join(tmp, 'factor_check.py');
  copyFileSync(fixture('fermat5.json'), dataFile);
  copyFileSync(fixture('factor_check.py'), checkerFile);
  const receipt = await certify(certifyArgs({ dataFile, checkerFile }));
  assert.equal(receipt.status, 'pass');
  assert.equal(receiptCurrent(receipt, { dataFile, checkerFile }), true);
  const original = readFileSync(dataFile, 'utf8');
  writeFileSync(dataFile, original.replace('6700417', '6700417 '));
  assert.equal(receiptCurrent(receipt, { dataFile, checkerFile }), false);
  writeFileSync(dataFile, original);
  assert.equal(receiptCurrent(receipt, { dataFile, checkerFile }), true);
  writeFileSync(checkerFile, `${readFileSync(checkerFile, 'utf8')}\n# edited\n`);
  assert.equal(receiptCurrent(receipt, { dataFile, checkerFile }), false);
  assert.equal(receiptCurrent(receipt, { dataFile: join(tmp, 'gone.json'), checkerFile }), false);
  assert.equal(receiptCurrent(null, { dataFile, checkerFile }), false);
});

test('certify errors when the checker edits its own data', { skip: noPython }, async () => {
  const dataFile = join(tmp, 'mutable.json'), checkerFile = join(tmp, 'mutator.py');
  writeFileSync(dataFile, '{"n": 6}');
  writeFileSync(checkerFile, 'import sys\nwith open(sys.argv[1], "a") as f:\n    f.write(" ")\nprint(\'{"ok": true, "checked": "n"}\')\n');
  const receipt = await certify(certifyArgs({ dataFile, checkerFile }));
  assert.equal(receipt.status, 'error');
  assert.deepEqual(receipt.result.mutated, ['data']);
  assert.equal(receiptCurrent(receipt, { dataFile, checkerFile }), false);
});
