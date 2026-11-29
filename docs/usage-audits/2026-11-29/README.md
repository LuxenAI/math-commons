# November 29 project usage reconciliation

Through **19:00:00 UTC on November 29, 2026**, the recovered Math Commons records attribute **3,337,788,555 tokens** to work contributed by `@g4nesh`. The public ledger already recorded 666,840,270 of those tokens. The remaining 2,670,948,285 belong to disjoint historical receipts.

| Provider | Previously reported | Recovered in this audit | Total project tokens |
| --- | ---: | ---: | ---: |
| Claude Code | 47,282,666 | 1,692,086,408 | 1,739,369,074 |
| Codex | 619,557,604 | 978,861,877 | 1,598,419,481 |
| Both providers | **666,840,270** | **2,670,948,285** | **3,337,788,555** |

The Claude and Codex checks used ledger revisions 1972 and 1985 respectively. Both contained the same 120 earlier receipts from this owner and these providers. The recovered column measures the difference from that baseline. To see whether a particular receipt has since been published, look up its run ID in the current ledger. The chart attributes a receipt to its completion date. Individual provider responses in an older receipt can span several days. [Token definitions](../../usage.md) · [Ledger revision 1972](https://github.com/g4nesh/math-commons/blob/88fc2a3482a28a82e9456eb60b999eb6c2d0d4b9/coordination/state.json) · [Ledger revision 1985](https://github.com/g4nesh/math-commons/blob/c02ca186d8db608cc1ca965e08be50c377f23108/coordination/state.json)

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

## Codex

The three project coordinator trees cover research, implementation, collaborator setup, coordination and the whitepaper. The attributable records contain 1,593,639,748 input tokens and 4,779,733 output tokens across 11,518 distinct provider responses. Cache reads account for 1,574,429,696 of the input tokens. Internal approvals and intervals whose project attribution could not be established are excluded.

| Coverage | Provider responses | Input including cache | Output | Total |
| --- | ---: | ---: | ---: | ---: |
| 118 previously reported receipts | 4,359 | 617,172,991 | 2,384,613 | 619,557,604 |
| 105 recovered groups | 7,159 | 976,466,757 | 2,395,120 | 978,861,877 |
| All attributable project work | 11,518 | 1,593,639,748 | 4,779,733 | **1,598,419,481** |

**Matching the two token series.** Each group lists the covered cumulative offsets in the native provider series and, where available, the older thread `token_count` series. Of the recovered tokens, 15,939,417 occur in native responses that have no corresponding increment in the older series. The earlier 118 receipts were matched against local input, output and cached-input counters. Each retains its original identity. Each new group belongs to one source thread, response-completion UTC day and model. [Compressed coverage manifest](codex-coverage.json.gz)

**How to replay.** Run `python3 verify_codex.py` with the explicit project rollout files. It reads `token_usage_record` events through the cutoff and checks all native ranges, receipt totals and response-set digests. The lower endpoint of a call is its cumulative `thread_token_usage` input plus output, less that call’s `usage` input plus output. Cached input is a subset of input. Reasoning already included in output is counted once. Hash the UTF-8 source session ID with SHA-256 to find its thread in the manifest. Offsets `[low,high]` denote the interval `(low,high]` on that thread's cumulative input-plus-output counter. Select the calls covered by the listed native ranges. Gaps are excluded even if they lie between the group's start and finish times. Check each call's input, output and cached input, then compare the sums with the group. For each selected, case-sensitive provider response ID, hash its UTF-8 bytes with SHA-256. Sort the resulting lowercase hex digests, join them with a single newline and no trailing newline, then hash that string with SHA-256. The result must equal the group's `responseSetSha256`. To resume a partial thread, subtract all previously covered ranges in the same series before computing a new receipt. Native and legacy offsets use different counters and must be compared within their own series. [Replay program](verify_codex.py)
