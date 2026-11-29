# November 29 project usage reconciliation

This audit measures historical Math Commons work contributed by `@g4nesh` through **19:00:00 UTC on November 29, 2026**. The baseline is the public coordination ledger at [revision 1972](https://github.com/g4nesh/math-commons/blob/88fc2a3482a28a82e9456eb60b999eb6c2d0d4b9/coordination/state.json). The amounts below use the project's [token definitions](../../usage.md). Counts in the recovered column describe the difference from that baseline. A receipt's presence in the current ledger can be checked by its run ID.

## Claude Code

| Coverage | Completed provider responses | Input including cache | Output | Total |
| --- | ---: | ---: | ---: | ---: |
| Two previously reported receipts | 210 | 46,924,778 | 357,888 | 47,282,666 |
| Recovered from the project transcripts | 4,534 | 1,680,268,543 | 11,817,865 | 1,692,086,408 |
| All recorded project work | 4,744 | 1,727,193,321 | 12,175,753 | **1,739,369,074** |

The source consists of six parent transcripts and 47 separately metered child transcripts with usable records in the project checkout and its worktrees. Three lines representing two requests lacked a terminal stop reason and were excluded. Across the 4,744 completed responses, ordinary input was 9,756 tokens, cache creation was 34,795,289, and cache reads were 1,692,388,276. The three input components and output are each counted once. The scope is the recovered project transcripts.

**How overlap was removed.** Each completed response is identified by its provider request ID and message ID. A single response can appear in multiple streamed entries, and 217 response identities occurred in more than one transcript. All repeated identities agreed on the model and counters. An earlier import included 98 responses from a parent session and 112 from a research subagent. The parent's transcript subsequently grew. We matched the exact earlier membership, model, timing, cached reads, input and output to the two public receipts before selecting the additional responses.

**How the coverage file works.** Each group contains the four counters, start and finish timestamps, model, response count and sorted SHA-256 fingerprints of its provider identities. The two baseline groups retain their public run IDs. The 68 other groups partition the additional responses by source transcript, UTC day of the last observed terminal entry, and model. Every response belongs to exactly one group. The timestamps bound its members and can overlap those of another group. Use fingerprint membership to prevent a duplicate import. [Compressed coverage manifest](claude-coverage.json.gz)

**How to replay.** Supply the project-specific parent and child JSONL files explicitly to `python3 verify_claude.py`. The verifier reads completed, nonsynthetic assistant responses through the inclusive cutoff, checks the one-to-one request/message mapping, and rejects inconsistent duplicates. It verifies every published response fingerprint, counter, model and time bound. The 64-character member fingerprint is SHA-256 of the UTF-8 encoding of compact JSON `["math-commons-claude-record-v1",requestId,messageId]`. For a recovered group, `runId` is `claude-history:` followed by SHA-256 of compact JSON `["math-commons-claude-completed-responses-v1",sortedMembers]`. No spaces or trailing newline enter either digest. Later reconciliations must exclude these individual members, even if a session resumes or a transcript is copied. [Replay program](verify_claude.py)
