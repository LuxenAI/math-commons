"""Replay frozen Codex provider ranges against explicitly supplied private rollout files."""
import gzip
import hashlib
import json
import sys
from bisect import bisect_right
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path


def digest(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def timepoint(stamp):
    value = datetime.fromisoformat(stamp.replace("Z", "+00:00"))
    if value.tzinfo is None:
        raise ValueError("Expected a timestamp with a timezone")
    return value


def main(files):
    if not files:
        sys.exit("Pass the source JSONL rollouts for this project's covered threads.")
    with gzip.open(Path(__file__).with_name("codex-coverage.json.gz"), "rt") as src:
        data = json.load(src)
    cutoff = timepoint(data["cutoffInclusive"])
    by_thread = defaultdict(list)
    for group in data["groups"]:
        for lo, hi in group["providerRanges"]:
            by_thread[group["threadHash"]].append((lo, hi, group["runId"]))
    starts = {}
    for thread, intervals in by_thread.items():
        intervals.sort()
        if any(lo >= hi for lo, hi, _ in intervals) or any(left[1] > right[0] for left, right in zip(intervals, intervals[1:])):
            sys.exit("Invalid or overlapping coverage intervals")
        starts[thread] = [lo for lo, _, _ in intervals]

    seen = {}
    counts = defaultdict(Counter)
    hashes = defaultdict(list)
    for path in files:
        with Path(path).open("rb") as src:
            for raw in src:
                if b'"token_usage_record"' not in raw:
                    continue
                event = json.loads(raw)
                if event.get("type") != "token_usage_record" or timepoint(event["timestamp"]) > cutoff:
                    continue
                row = event["payload"]
                thread = digest(row["thread_id"])
                if thread not in by_thread:
                    continue
                u = row["usage"]
                inp, out, cached = u["input_tokens"], u["output_tokens"], u["cached_input_tokens"]
                if any(type(x) is not int or x < 0 for x in (inp, out, cached)) or cached > inp or inp + out != u["total_tokens"]:
                    sys.exit("Invalid provider counters")
                cum = row["thread_token_usage"]
                hi = cum["input_tokens"] + cum["output_tokens"]
                lo = hi - (inp + out)
                index = bisect_right(starts[thread], lo) - 1
                if index < 0:
                    continue
                first, last, rid = by_thread[thread][index]
                if hi > last:
                    if lo < last:
                        sys.exit("Coverage boundary bisects a provider response")
                    continue
                fingerprint = digest(row["response_id"])
                identity = (rid, lo, hi, inp, out, cached)
                if fingerprint in seen:
                    if seen[fingerprint] != identity:
                        sys.exit("Conflicting repeated provider identity")
                    continue
                seen[fingerprint] = identity
                hashes[rid].append(fingerprint)
                counts[rid].update(inputTokens=inp, outputTokens=out, cachedInputTokens=cached, totalTokens=inp + out)
    for group in data["groups"]:
        rid = group["runId"]
        if any(counts[rid][k] != group[k] for k in ("inputTokens", "outputTokens", "cachedInputTokens", "totalTokens")):
            sys.exit("Receipt counters differ or records are missing")
        members = sorted(hashes[rid])
        if len(members) != group["responseCount"] or digest("\n".join(members)) != group["responseSetSha256"]:
            sys.exit("Response membership differs")
    print(f"{len(seen):,} responses matched in {len(data['groups'])} receipts. "
          f"Total {sum(v['totalTokens'] for v in counts.values()):,}.")


if __name__ == "__main__":
    main(sys.argv[1:])
