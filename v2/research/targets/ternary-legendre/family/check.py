"""Verify the length-275 construction using integer counts. Python 3.8+."""
from collections import Counter

N = 275
MULTIPLIER = 28
SEEDS = {
    0: 0, 1: 1, 2: 0, 3: 0, 4: 2, 5: 2, 6: 2, 7: 0,
    11: 1, 12: 1, 14: 2, 15: 2, 21: 0, 25: 0, 41: 1, 55: 2,
}


def expand(seeds):
    word = [None] * N
    for start, initial in seeds.items():
        index, color = start, initial
        while word[index] is None:
            word[index] = color
            index = MULTIPLIER * index % N
            color = -color % 3
        if index != start or color != initial:
            raise ValueError(f"inconsistent orbit at {start}")
    if None in word:
        raise ValueError("incomplete orbit list")
    return word


def check(word):
    if Counter(word) != {0: 91, 1: 92, 2: 92}:
        raise ValueError("wrong symbol frequencies")
    partner = [word[MULTIPLIER * j % N] for j in range(N)]
    if partner != [-a % 3 for a in word]:
        raise ValueError("partner is not the conjugate")
    for shift in range(1, N):
        matches = sum(word[j] == word[(j + shift) % N] for j in range(N))
        totals = Counter((x[j] - x[(j + shift) % N]) % 3
                         for x in (word, partner) for j in range(N))
        if matches != 91 or totals != {0: 182, 1: 184, 2: 184}:
            raise ValueError(f"failed shift {shift}")


if __name__ == "__main__":
    a = expand(SEEDS)
    check(a)
    print("".join(map(str, a)))
    print("All 274 shifts give 91 matches and combined counts (182, 184, 184).")
