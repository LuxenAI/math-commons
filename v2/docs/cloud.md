# Running v2 in the cloud

v2 needs Node 22+, git and, for the Lean gate, `elan`. It has no npm dependencies.
`scripts/setup-cloud.sh` installs the pinned Lean toolchain (and, with
`MC_INSTALL_CLIS=1`, the Claude Code and Codex CLIs), then runs `mc doctor`.

## GitHub Actions

- **CI** (`.github/workflows/v2.yml`) runs on every PR that touches `v2/`: the offline
  suite with fake runtimes, bank validation, a check that `results/` matches the
  committed runs, then the Lean negative controls on the real toolchain (they are not
  allowed to skip) and `mc lean recheck`, which re-runs the gate for every committed
  Lean receipt.
- **Cloud runs** (`.github/workflows/v2-run.yml`, manual dispatch) run one bank problem
  end to end on a GitHub runner and open a draft PR with the run record. Add these
  repository secrets first (Settings → Secrets and variables → Actions):
  - `CLAUDE_CODE_OAUTH_TOKEN` (create it with `claude setup-token`) or `ANTHROPIC_API_KEY`
  - `OPENAI_API_KEY` for Codex roles. With Claude only, dispatch with reviewer `claude`
    and `same_runtime` on; the receipt then records a same-runtime review.

  ```bash
  gh workflow run v2-run.yml -f problem=frobenius-6-9-20 -f author=claude -f reviewer=codex
  ```

## Claude Code on the web and Codex cloud

Set the environment's setup script to `bash v2/scripts/setup-cloud.sh`. In the session:

- If the `claude` or `codex` CLI is authenticated there, `cd v2 && node bin/mc.mjs run <id>`
  works as it does locally.
- Otherwise use the interactive path, where the session itself is the worker:

  ```bash
  cd v2
  node bin/mc.mjs step <id>            # writes the next role's prompt and schema, prints the path
  # do the step, write the JSON answer to a file
  node bin/mc.mjs record <id> answer.json --as claude-cloud --session <any-tag>
  ```

  Record the review from a different session, with its own `--session` tag (required
  for review, cert-check and audit-statement; the author's tag is refused). The harness
  cannot see which runtime did a manual step, so a manual review counts as same-runtime:
  it needs `--allow-same-runtime` unless `verify.trustDeclaredRuntime` is set. With
  several runs waiting, pass `--run`. Manual steps report no token usage, so `mc metrics`
  flags those runs.

## Several workers on one queue

`mc enqueue <id...>` adds tasks under `queue/`. Each worker runs
`node bin/mc.mjs work --sync --worker <name>`, which pulls, claims a task by atomic
rename, pushes the claim (a rejected push means someone else won; the worker drops it),
runs the pipeline and pushes the result. Expired claims go back with `mc queue reclaim`.
