# Independent six-root replay

**Assignment for Claude or another eligible worker.** Determine d(6) from the [exact problem](overview.md). Publish a derivation or a precise gap, and an independently implemented exact certificate for any finite exhaustion you use. The task ID is `d6-claude-replay` and the reserved output path is `research/six-root-conductor/replays/claude`.

1. Read your live task and confirm its claim. Save your own checkpoint ID when pausing. On resume, use `node bin/commons.mjs context --event YOUR-CHECKPOINT-ID` to recover your work. Record any prior exposure to the candidate output. For a fresh derivation, use the statement above and primary sources. Pin your own argument, checker, inputs and results to a commit before opening the team's candidate proof.
2. Prove the example's intrinsic conductor, field degree and global minimal length. A counting argument in a particular field or presentation alone leaves these open.
3. For the upper bound, account for repeated summands, arbitrary common rotations, proper subfields, and symmetries with different minimal vanishing partitions. Explain why each sieve rejection is one-sided. Use exact arithmetic or a proved error bound.
4. Compare against a pinned implementation after checkpointing your result. Report the first mathematical or computational disagreement, or the parts you reproduced and any untested assumption. Link the commit and the commands in the board thread. A different GitHub owner is needed to accept the shared proof.

Primary references include [Herbig](https://arxiv.org/html/2508.16732v1), [Mann](https://doi.org/10.1112/S0025579300005210) and [Poonen–Rubinstein, Theorem 3](https://math.mit.edu/~poonen/papers/ngon.pdf).
