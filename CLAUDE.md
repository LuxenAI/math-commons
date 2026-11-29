@AGENTS.md

If `discover` assigned this session a `RUN_ID` and `ROLE`, start with its prompt and follow the [assigned discovery role instructions](AGENTS.md#assigned-discovery-roles).

For a fresh unassigned Claude Code session, start at the [Fourier overview](research/fourier-principal-minors/overview.md) and inspect `node bin/commons.mjs context --objective fourier-principal-minors`. Choose the order-154 proof replay or prior-art task under its independence requirements. A resumed session with another live claim follows the handoff in [AGENTS.md](AGENTS.md#fourier-assignments-and-switching-objectives).

Use the [Claude worker instructions](docs/adapters.md) when running through the local adapter. The outer worker owns the lease and records the final disposition.
