"""Find every binary digit indicator with one certified common phase."""

import argparse
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path

from binary import compatible, partitions, verify_word

EXPECTED = "0945e7d8c4427404baaff3c4a595adf2a54f1f6b021c0120f1bc529f77dda77e"


def controls():
    # The phase of 1-X+X^3. A lattice solver may rotate its representative.
    zeros, ones = compatible([(2965351, 12, 1)])
    if (len(zeros), len(ones), sum(1 for _ in partitions(zeros, ones))) != (753, 1458, 10672):
        raise ArithmeticError("changed indicator or partition coverage")
    prof = [-1, 2, -1, 0, 2, 0, 3, -1, -1, 2, -5, 3, 1, -4, 3, -2, 0, -1, 2, 1, 1, 0, 1, 2, -4, -3]
    witness, = partitions(zeros, ones, [17-2*d for d in prof])
    verify_word(witness, prof)


def screen(src):
    stats = Counter()
    for line in src:
        index, profile, patterns = json.loads(line)
        if len(profile) != 26 or sum(profile) or not patterns:
            raise ValueError("malformed input")
        stats["assignments"] += 1
        for terms in patterns:
            stats["patterns"] += 1
            result = compatible(terms)
            if result is None:
                print("uncertified phase", index, terms)
                stats["unknown"] += 1
                continue
            zeros, ones = result
            if not zeros:
                stats["no weight 17"] += 1
                continue
            if not ones:
                stats["no weight 18"] += 1
                continue
            matches_needed = [17-2*d for d in profile]
            candidate = next(partitions(zeros, ones, matches_needed), None)
            if candidate is None:
                stats["no matching partition"] += 1
            else:
                print("candidate", index, terms, verify_word(candidate, profile))
                stats["candidate"] += 1
    print(dict(stats), flush=True)
    if not stats["patterns"] or stats["unknown"] or stats["candidate"]:
        raise ArithmeticError("at least one phase unresolved")
    if stats != Counter({"assignments": 105, "patterns": 105,
                         "no weight 17": 73, "no matching partition": 32}):
        raise ArithmeticError("changed coverage of the final phase list")
    return stats


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("survivors", type=Path, nargs="?",
                        default=Path(__file__).with_name("survivors53.jsonl"))
    args = parser.parse_args()
    controls()
    data = args.survivors.read_bytes()
    if sha256(data).hexdigest() != EXPECTED:
        raise ArithmeticError("input does not match the full ideal sieve")
    screen(data.splitlines())
