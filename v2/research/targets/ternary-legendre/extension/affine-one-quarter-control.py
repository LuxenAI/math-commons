"""Direct period-17 control for the normalized one-edit order-four class."""
import argparse
import gzip
from hashlib import sha256
import json
from math import factorial, prod
from itertools import combinations
from pathlib import Path
import subprocess


P = 17
H = 6
FULL = (1 << P) - 1
SLOPES = (4, 13)


def mask(sites):
    return sum(1 << j for j in sites)


def rotate(bits, lag):
    return ((bits << lag) & FULL) | (bits >> (P - lag))


def directed_counts(classes, lag):
    """Count literal equalities and +1 differences at this directed shift."""
    previous = [rotate(bits, lag) for bits in classes]
    equal = sum((previous[d] & classes[d]).bit_count() for d in range(3))
    ahead = sum((previous[d] & classes[(d + 1) % 3]).bit_count() for d in range(3))
    return equal, ahead


def direct_pair(z, b, c, slope):
    for j in range(1, P):
        same, plus = directed_counts((z, b, c), j)
        other_same, other_plus = directed_counts((z ^ 1, b ^ 1, c), slope * j % P)
        if (same + other_same, plus + other_plus) != (2 * H - 2, 2 * H):
            return False
    return True


def quartets():
    orbits = {frozenset((j, 4*j % P, -j % P, -4*j % P)) for j in range(1, P)}
    return [(j, 4*j % P, -j % P, -4*j % P) for j in sorted(map(min, orbits))]


def classify(c, orbit):
    occupied = [j for j in orbit if c & (1 << j)]
    if len(occupied) == 2:
        return "opposite" if sum(occupied) == P else "adjacent"
    return {0: "empty", 4: "full"}.get(len(occupied), "odd")


def bit(bits, j):
    return (bits >> (j % P)) & 1


def reduced_counts(z, b, c, orbits, types, totals):
    # Exhaust physical Z masks, retaining the production affine space by its defining
    # equations. No linear-system solver, pivot basis or gauge is used here.
    for orbit, kind in zip(orbits, types):
        n = (z & mask(orbit)).bit_count()
        if n % 2 != int(kind == "opposite"):
            return
    skew = [0] * P
    odd = [bit(c, j) - bit(c, -j) for j in range(P)]
    for j in range(1, P):
        skew[j] = (z & rotate(c, j)).bit_count() - (c & rotate(z, j)).bit_count()
    for slope, counts in zip(SLOPES, totals):
        if any((2*skew[j] + odd[j] + odd[slope*j % P]) % 4 for j in range(1, P)):
            continue
        counts[0] += 1
        if z.bit_count() != H:
            continue
        counts[1] += 1
        difference = [bit(b, j) - bit(z, j) for j in range(P)]
        if any(difference[i] + difference[k] != difference[j] + difference[l]
               for i, j, k, l in orbits):
            continue
        counts[2] += 1
        mz = sum(j * bit(z, j) for j in range(P))
        mc = sum(j * bit(c, j) for j in range(P))
        if ((slope - 2)*mc - (slope + 1)*mz) % P:
            continue
        counts[3] += 1
        if any(2*skew[j] + odd[j] + odd[slope*j % P] for j in range(1, P)):
            continue
        counts[4] += 1
        counts[5] += direct_pair(z, b, c, slope)


def check(binary):
    orbits = quartets()
    totals = [[0]*6 for _ in SLOPES]
    direct = [0]*len(SLOPES)
    physical = two_splits = legal = 0
    for sites in combinations(range(1, P), H):
        c = mask(sites)
        types = [classify(c, orbit) for orbit in orbits]
        physical += 1
        two_splits += types.count("adjacent") == 2
        admitted = types.count("adjacent") == 2 and "odd" not in types
        legal += admitted
        free = FULL ^ c ^ 1
        sub = free
        while True:
            z = sub | 1
            b = FULL ^ c ^ z
            if z.bit_count() == H:
                for i, slope in enumerate(SLOPES):
                    direct[i] += direct_pair(z, b, c, slope)
            if admitted:
                reduced_counts(z, b, c, orbits, types, totals)
            if not sub:
                break
            sub = (sub - 1) & free

    output = subprocess.check_output([str(binary.resolve()), "17", "2", "0", "1"], text=True)
    report = output.splitlines()[-1].split()
    if report[:5] != ["cut", "17", "2", "0", "1"] or len(report) != 21:
        raise ValueError("unexpected production output")
    # Every admitted C mask has trivial stabilizer under common site dilations.
    normalized = list(map(int, report[8:]))
    if legal != 16 * normalized[0]:
        raise ValueError("middle mask total differs")
    for i, counts in enumerate(totals):
        expected = [16*n for n in normalized[1+6*i:7+6*i]]
        if counts != expected or counts[-1] != direct[i]:
            raise ValueError(f"slope {SLOPES[i]}: {counts}, expected {expected}, direct {direct[i]}")
    if physical != 8008 or two_splits != 1920 or legal != 384:
        raise ValueError("unexpected C-mask census")
    print(f"{physical} physical C masks, {two_splits} two-split masks, "
          f"{legal} admitted two-split masks, {legal//16} dilation classes")
    for slope, counts, exact in zip(SLOPES, totals, direct):
        print(f"slope {slope}: physical funnel {counts}, original-lag pairs {exact}")


def archived_cuts():
    here = Path(__file__).resolve().parent
    packed = (here / "search-checkpoint.json.gz").read_bytes()
    expected = "240cda39c4b27103263b3d6d2eb98d6865ceee478413640e4b27433aed4d3dec"
    if sha256(packed).hexdigest() != expected:
        raise ValueError("unrecognized search checkpoint")
    files = json.loads(gzip.decompress(packed))["files"]
    if files["quarter-one/source"].strip() != sha256((here / "affine-one-quarter.cpp").read_bytes()).hexdigest():
        raise ValueError("archived source mismatch")
    for splits in (2, 4, 6, 8):
        patterns = masks = 0
        for full in range((9-splits)//2 + 1):
            opposite = 9 - splits - 2*full
            empty = 13 - opposite - splits - full
            arrangements = factorial(13) // prod(factorial(k) for k in (empty, opposite, splits, full))
            patterns += arrangements
            masks += (arrangements//13) * 2**opposite * 4**(splits-1)
        middle = 0
        moments = [0, 0]
        for j in range(32):
            fields = files[f"quarter-one/53-{splits}-{j}.txt"].split()
            if len(fields) != 21 or fields[0] != "cut":
                raise ValueError("invalid archive record or reported pair")
            head = list(map(int, fields[1:8]))
            if head != [53, splits, j, 32, patterns, patterns//13, len(range(j, patterns//13, 32))]:
                raise ValueError(f"cut header mismatch at {splits}, {j}")
            middle += int(fields[8])
            for direction in (0, 1):
                begin = 9 + 6*direction
                stages = list(map(int, fields[begin:begin+6]))
                if sorted(stages, reverse=True) != stages or stages[4:] != [0, 0]:
                    raise ValueError(f"invalid or surviving archive cut at {splits}, {j}")
                moments[direction] += stages[3]
        if middle != masks:
            raise ValueError(f"coverage mismatch at {splits}")
        print(f"53, {splits} splits: {masks} normalized C masks, "
              f"moment passes {moments}, zero winding survivors")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("binary", type=Path)
    check(parser.parse_args().binary)
    archived_cuts()
