---
role: map
schema: directions
budget: 9000
effort: high
maxTurns: 60
writes: ["MAP.md", "experiments/**"]
inputs: [{"use": "file:STATEMENT.md", "priority": 1}, {"use": "digest:SCREEN.md", "priority": 2}, {"use": "section:SCREEN.md#attacks", "priority": 2}, {"use": "ledger:obstructions", "priority": 2}]
---
# Choose independent lines of attack

Write five short sections in `MAP.md`.

- `## Objects and conventions` defines domains, normalizations and permissible transformations.
- `## Smallest cases` works one nontrivial case by hand or exact computation. Link any script in `experiments/`.
- `## Known tools` records the closest results and the hypotheses each would still need here.
- `## Lenses` compares promising approaches such as symmetry, decomposition, extremal arguments or certificates. Specify where each translation loses information or needs an inverse.
- `## Where it should break` identifies a boundary case or structure that stresses the conjecture.

On a re-map, consult the recorded obstructions. Reopen a route only when the proposed change addresses its first failure. Return two to four directions with distinct failure modes, including an adversarial direction and a constructive or abstraction direction. Give each a hypothesis, decisive first test, continuation milestone and token budget. A worker should be able to tell from one test whether to continue, revise or stop.
