"""Verify the frozen, project-only Claude membership and counters against explicit private files."""
import gzip
import hashlib
import json
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

FIELDS = ("input_tokens", "cache_creation_input_tokens", "cache_read_input_tokens", "output_tokens")
PUBLIC_FIELDS = ("uncachedInput", "cacheCreation", "cacheRead", "output")
TERMINAL = {"end_turn", "tool_use", "max_tokens", "stop_sequence", "pause_turn", "refusal",
            "model_context_window_exceeded"}


def stable_hash(values):
    encoded = json.dumps(values, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()


def utc(value):
    stamp = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if stamp.tzinfo is None:
        raise ValueError("Expected a timestamp with a timezone")
    return stamp.astimezone(timezone.utc)


def main(files):
    if not files:
        sys.exit("Pass the JSONL transcripts for this project, including its separately metered subagents.")
    with gzip.open(Path(__file__).with_name("claude-coverage.json.gz"), "rt") as src:
        manifest = json.load(src)
    cutoff = utc(manifest["cutoffInclusive"])
    records = {}
    messages = {}
    requests = {}
    for path in files:
        with Path(path).open(encoding="utf-8") as src:
            for line in src:
                row = json.loads(line)
                if row.get("type") != "assistant":
                    continue
                msg = row["message"]
                if msg.get("model") == "<synthetic>" or msg.get("stop_reason") not in TERMINAL:
                    continue
                at = utc(row["timestamp"])
                if at > cutoff:
                    continue
                req, mid = row["requestId"], msg["id"]
                if not req or not mid or messages.setdefault(mid, req) != req or requests.setdefault(req, mid) != mid:
                    sys.exit("Inconsistent provider identity")
                key = stable_hash(["math-commons-claude-record-v1", req, mid])
                values = tuple(msg["usage"][field] for field in FIELDS)
                if any(type(val) is not int or val < 0 for val in values):
                    sys.exit("Invalid provider counter")
                model = msg["model"]
                if key in records:
                    oldmodel, oldvalues, first, last = records[key]
                    if oldmodel != model or oldvalues != values:
                        sys.exit("Conflicting provider counters")
                    records[key] = model, values, min(first, at), max(last, at)
                else:
                    records[key] = model, values, at, at

    checked = set()
    totals = Counter()
    for group in manifest["groups"]:
        members = group["members"]
        if len(set(members)) != len(members) or checked.intersection(members):
            sys.exit("Repeated provider fingerprint in the manifest")
        checked.update(members)
        if any(key not in records for key in members):
            sys.exit("Missing provider record in the supplied files")
        rows = [records[key] for key in members]
        if {r[0] for r in rows} != {group["model"]}:
            sys.exit("Group model mismatch")
        values = tuple(map(sum, zip(*(r[1] for r in rows))))
        if tuple(group[f] for f in PUBLIC_FIELDS) != values or sum(values) != group["total"]:
            sys.exit("Group counter mismatch")
        if len(rows) != group["responses"]:
            sys.exit("Group size mismatch")
        if min(r[2] for r in rows) != utc(group["startedAt"]) or max(r[3] for r in rows) != utc(group["finishedAt"]):
            sys.exit("Group time bounds differ")
        if group["statusAtBaseline"] == "unreported":
            expected = "claude-history:" + stable_hash(["math-commons-claude-completed-responses-v1", sorted(members)])
            if expected != group["runId"]:
                sys.exit("Historical batch identity differs")
        totals[group["statusAtBaseline"]] += sum(values)
    if checked != set(records):
        sys.exit("Supplied project files contain additional completed responses before the cutoff")
    print(f"{len(checked):,} responses matched. Previously reported {totals['reported']:,}; "
          f"recovered {totals['unreported']:,}; total {sum(totals.values()):,}.")


if __name__ == "__main__":
    main(sys.argv[1:])
