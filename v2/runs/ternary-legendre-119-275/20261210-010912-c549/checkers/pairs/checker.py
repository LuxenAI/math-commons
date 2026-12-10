"""Exhaustive verification in Z[omega], with omega^2 = -1 - omega."""

import json
import sys


def unique_object(items):
    result = {}
    for key, value in items:
        if key in result:
            raise ValueError("duplicate key")
        result[key] = value
    return result


def reject_number(token):
    raise ValueError("numbers are not digit strings")


def check(path):
    with open(path, encoding="utf-8") as source:
        data = json.load(source, object_pairs_hook=unique_object,
                         parse_int=reject_number, parse_float=reject_number,
                         parse_constant=reject_number)
    targets = {"119": (78, 80, 80), "275": (182, 184, 184)}
    if not isinstance(data, dict) or data.keys() != targets.keys():
        raise ValueError("expected precisely the two length keys 119 and 275")

    results = []
    for key, target in targets.items():
        n = int(key)
        pair = data[key]
        if not isinstance(pair, list) or len(pair) != 2:
            raise ValueError(f"n={n}: expected two words")
        for word in pair:
            if not isinstance(word, str) or len(word) != n or set(word) - set("012"):
                raise ValueError(f"n={n}: invalid length or nonternary word")
        words = [list(map(int, word)) for word in pair]
        for s in range(1, n):
            counts = [0, 0, 0]
            for word in words:
                for j in range(n):
                    residue = (word[j] - word[(j + s) % n]) % 3
                    counts[residue] += 1
            if tuple(counts) != target:
                raise ValueError(f"n={n}, shift={s}: unexpected counts {counts}")
            c0, c1, c2 = counts
            # Reduce c0 + c1*omega + c2*omega^2 in the basis (1, omega).
            if (c0 - c2, c1 - c2) != (-2, 0):
                raise ValueError(f"n={n}, shift={s}: sum differs from -2")
        results.append(f"n={n}: two ternary words, all {n-1} nonzero shifts "
                       f"have counts {target} and sum -2")
    return " / ".join(results)


if __name__ == "__main__":
    try:
        if len(sys.argv) != 2:
            raise ValueError("expected one data path")
        checked = check(sys.argv[1])
    except (OSError, ValueError, RecursionError) as exc:
        print(json.dumps({"ok": False, "checked": str(exc)}))
        sys.exit(1)
    print(json.dumps({"ok": True, "checked": checked}))
