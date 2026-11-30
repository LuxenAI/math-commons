// Check a sum-of-two-squares certificate. Data: {"n": "N", "a": "A", "b": "B"} as decimal strings.
import { readFileSync } from 'node:fs';

const data = JSON.parse(readFileSync(process.argv[2], 'utf8'));
const [n, a, b] = [data.n, data.a, data.b].map(BigInt);
const ok = a * a + b * b === n;
console.log(JSON.stringify({ ok, checked: ok ? `${a}^2 + ${b}^2 = ${n}` : 'a^2 + b^2 != n' }));
process.exitCode = ok ? 0 : 1;
