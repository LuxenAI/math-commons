"""Replay the period-125 witness and finite controls for the order-five bounds."""

from collections import Counter
from math import gcd

PERIOD = 125
WORD = (
    "220002120120101112020121022200021202200201202012111111121001011"
    "21100100211122222000101220120210021021220122002011210011220102"
)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def energy(counts):
    return sum(count * (count - 1) for count in counts)


def check_peak():
    require(len(WORD) == PERIOD and Counter(WORD) == {"0": 42, "1": 41, "2": 42},
            "word length or composition")
    require(pow(3, 50, PERIOD) == PERIOD - 1 and (PERIOD + 1) % 9 == 0,
            "characteristic-three lower-bound hypotheses")
    agreements = [
        sum(first == WORD[(i + shift) % PERIOD] for i, first in enumerate(WORD))
        for shift in range(1, PERIOD)
    ]
    hist = Counter(agreements)
    require(hist == {34: 4, 37: 4, 38: 2, 39: 10, 40: 18, 41: 30, 42: 24, 43: 32},
            "shift histogram")
    require(sum(agreements) == energy(Counter(WORD).values()), "ordered-pair count")
    fiber_sum = sum(energy(Counter(WORD[y::25]).values()) for y in range(25))
    require(fiber_sum == sum(agreements[s - 1] for s in (25, 50, 75, 100)),
            "fiber agreement identity")
    return dict(sorted(hist.items()))


def check_affine_fibers():
    shapes = Counter()
    for slope in range(1, PERIOD):
        if gcd(slope, PERIOD) != 1 or pow(slope, 5, PERIOD) != 1:
            continue
        for offset in range(PERIOD):
            if (slope, offset) == (1, 0):
                continue
            if offset * sum(slope**i for i in range(5)) % PERIOD:
                continue
            regular = 0
            for y in range(25):
                orbit = {y}
                point = (slope * y + offset) % PERIOD
                while point != y:
                    orbit.add(point)
                    point = (slope * point + offset) % PERIOD
                if len(orbit) == 5:
                    require(orbit == set(range(y, PERIOD, 25)), "wrong regular fiber")
                    regular += 1
                else:
                    require(all((slope * j + offset) % PERIOD == j
                                for j in range(y, PERIOD, 25)), "wrong fixed fiber")
            shapes[regular] += 1
    require(shapes == {20: 20, 25: 4}, "order-five affine map classification")


def check_inequalities():
    profiles = [(i, j, 5 - i - j) for i in range(6) for j in range(6 - i)]
    cost_by_distance = [min(energy(p) for p in profiles if 5 - max(p) == d)
                        for d in range(4)]
    require(cost_by_distance == [20, 12, 6, 4], "monochromatic distance costs")
    require(all(f >= 18 - 6 * d for d, f in enumerate(cost_by_distance)),
            "monochromatic distance bound")
    cost_by_color = [min(energy(p) for p in profiles if p[0] == k) for k in range(6)]
    require(cost_by_color == [8, 4, 4, 6, 12, 20], "single-class costs")
    for k, cost in enumerate(cost_by_color):
        require(32 * min(k, 5 - k) >= 12 * k - 5 * cost + 40, "regular fiber bound")
        require(0 >= 12 * k - 5 * cost - 6, "exceptional fiber bound")
    sizes = sorted({a for a in range(PERIOD + 1) for b in range(PERIOD - a + 1)
                    if energy((a, b, PERIOD - a - b)) <= 42 * (PERIOD - 1)})
    require(sizes == list(range(33, 51)), "peak-42 composition range")


if __name__ == "__main__":
    histogram = check_peak()
    check_affine_fibers()
    check_inequalities()
    print("125: minimum in [42,43]; witness counts (42,41,42); histogram", histogram)
    print("Order-five controls passed: 20 maps with 20 regular fibers, 4 with 25.")
