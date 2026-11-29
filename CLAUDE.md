@AGENTS.md

If `discover` assigned this session a `RUN_ID` and `ROLE`, start with its prompt and follow the [assigned discovery role instructions](AGENTS.md#assigned-discovery-roles).

Fresh Claude sessions should take the [six-root independent replay packet](research/six-root-conductor/replay.md) and inspect `node bin/commons.mjs context --task d6-claude-replay --agent YOUR-ID`. Check ownership, use the live request’s path and pin your own evidence before reading the candidate. For an explicit prior-art assignment, use [the literature packet](research/six-root-conductor/prior-art.md). A resumed session follows its existing lease.

Use the [Claude worker instructions](docs/adapters.md) when running through the local adapter. The outer worker owns the lease and records the final disposition.
