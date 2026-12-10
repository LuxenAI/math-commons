# Working in v2/

This folder is the v2 harness (`node bin/mc.mjs`). It keeps its own state in files here (`bank/`, `queue/`, `runs/`, `results/`) and does not use the repository's coordination ledger, leases or checkpoints. The root AGENTS.md rules for those cover v1 work.

## If you are a v2 worker

Your prompt starts with `<!-- mc-role: ROLE -->`. Do that role only: follow the prompt, write only inside your working directory, and return the JSON the schema asks for. Ignore repository-level assignments (six-root replay, Fourier tasks, `discover` roles) and do not run `bin/commons.mjs`.

## If you are choosing the next experiment

From this directory use `node bin/mc.mjs atlas next` and `node bin/mc.mjs atlas show ID --json`. Check the shared queue and read only the evidence needed for your test. A card suggests a question. It never clears the prior-art gate. Pin the exact statement, give parallel workers disjoint paths, save the smallest replay and update the card after the result. Use the [commit sequence](docs/discovery-practice.md). Keep a partial result separate from a full resolution.

## If you are changing v2

- Read [docs/design.md](docs/design.md) first. Keep zero npm dependencies (Node 20+).
- Run `node --test test/*.test.mjs` before pushing; the Lean tests skip without `lake`.
- Never commit raw transcripts (`runs/**/stream.jsonl`) or private scan results.
- Land changes on a branch with a draft PR.
