import { claim } from '../../lib/queue.mjs';
const [root, worker, startAt] = process.argv.slice(2);
while (Date.now() < Number(startAt)) { /* spin until the common start time */ }
const got = [];
for (;;) { const t = claim(root, { worker }); if (!t) break; got.push(t.id); }
console.log(JSON.stringify(got));
