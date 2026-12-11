"""Test each length-59 phase left by all three class coordinates.

Explicit --partial inputs are for exploring subintervals only. A missing
phase is always an unresolved row. See the separate coverage calculation.
"""
import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path

from binary import compatible, partitions, shifts, verify_word
from sharp59 import EXAMPLE, FIELD, P, WORD


def controls():
    for q, expected in ((FIELD, (1368, 1001, 0)), (WORD, (1996, 3684, 40306))):
        zeros, ones = compatible([(q, 1, 1)], P)
        observed = len(zeros), len(ones), sum(1 for _ in partitions(zeros, ones, P=P))
        if observed != expected:
            raise ArithmeticError(f"indicator control failed at {q}: {observed}")
    target = [sum(EXAMPLE[j] == EXAMPLE[(j+s) % P] for j in range(P)) for s in shifts(P)]
    if any(t % 2 != 1 for t in target):
        raise ArithmeticError("bad positive-control profile")
    profile = [(19-t)//2 for t in target]
    hit = next(partitions(zeros, ones, target, P))
    verify_word(hit, profile, P)
    print("Both sharp-height controls and the positive word profile passed.", flush=True)


def screen(raw):
    stats = Counter()
    last = 0
    for line in raw.splitlines():
        index, profile, patterns = json.loads(line)
        if (not last < index <= 7420209 or len(profile) != 29
                or sum(profile) or not patterns):
            raise ValueError("invalid pattern list")
        stats["assignments"] += 1
        last = index
        for terms in patterns:
            stats["patterns"] += 1
            result = compatible(terms, P)
            if result is None:
                print("uncertified phase", index, terms, flush=True)
                stats["unknown"] += 1
                continue
            zeros, ones = result
            if not zeros:
                stats["no weight 19"] += 1
                continue
            if not ones:
                stats["no weight 20"] += 1
                continue
            target = [19-2*d for d in profile]
            hit = next(partitions(zeros, ones, target, P), None)
            if hit is None:
                stats["no matching partition"] += 1
            else:
                print("candidate", index, terms, verify_word(hit, profile, P), flush=True)
                stats["candidate"] += 1
    print(dict(stats), flush=True)
    if stats["unknown"] or stats["candidate"]:
        raise ArithmeticError("unresolved cases require follow-up")
    return stats


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    source_options = parser.add_mutually_exclusive_group()
    source_options.add_argument("--partial", type=Path, help="check another partial pattern file")
    source_options.add_argument("--prefix", action="store_true", help="replay the pinned 56-block prefix")
    args = parser.parse_args()
    source = args.partial or Path(__file__).with_name("prefix59.jsonl" if args.prefix else "survivors59.jsonl")
    data = source.read_bytes()
    digest = sha256(data).hexdigest()
    expected = ("822d0ccf2537d12004d852f7f94c9ed93e588ab0f01970127a5e6d4dfe164a12" if args.prefix
                else "4c8bef13253f928f06605ad086e4de2eb978dcaa866f9b483a6f33ac7a997c9d")
    print("Partial" if args.partial or args.prefix else "Full", "input SHA256", digest, flush=True)
    if not args.partial and digest != expected:
        raise ArithmeticError("changed final input")
    controls()
    stats = screen(data)
    totals = ({"assignments": 26, "patterns": 26, "no weight 19": 18, "no matching partition": 8}
              if args.prefix else {"assignments": 127, "patterns": 127, "no weight 19": 78,
                                   "no weight 20": 1, "no matching partition": 48})
    if not args.partial and stats != Counter(totals):
        raise ArithmeticError("changed binary results")
