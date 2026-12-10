"""Close the q > p+2 mixed-shift reduction by exact frequency counts."""
from pathlib import Path
from runpy import run_path

sweep = run_path(str(Path(__file__).with_name("sieve.py")))["sweep"]


def norm(counts):
    return (3*sum(x*x for x in counts) - sum(counts)**2)//2


def patterns(r, b1, b2):
    """Counts in weight order (-3,0,3), (-2,1,1)."""
    for n in range(r+1):
        # n positions of weight -2 on the second word force +3 on the first.
        # The other nonzero weights on the first word come in opposite pairs.
        for u in range((r-n)//2+1):
            first = (u, r-n-2*u, u+n)
            if norm(first) != b1:
                continue
            for v in range((r-n)//2+1):  # swap the two +1 labels if necessary
                second = (n, v, r-n-v)
                if norm(second) == b2 and sum(x % 2 for x in second) == r % 2:
                    yield first, second


def main():
    possible = set()
    tested = []
    for (p, q), profiles in sweep(37):
        if q > 41 or q >= 2*p-12:
            continue  # covered by the analytic bound or the endpoint theorem
        for profile in sorted(profiles):
            b, c = profile[-2:]
            r = q-1
            if r*r > 16*(b+c):
                continue
            if r*r <= 8*(b+c):
                raise ValueError("additional weight patterns required")
            tested.append((p, q, b, c))
            for b1, b2 in {(b, c), (c, b)}:
                for first, second in patterns(r, b1, b2):
                    possible.add((p, q, profile, first, second))
    if tested != [(19, 23, 19, 25), (19, 23, 16, 25), (22, 29, 25, 28),
                  (22, 29, 25, 37), (25, 29, 52, 4)]:
        raise ValueError(f"unexpected list before parity {tested}")
    if possible != {(25, 29, (0, 13, -2, 1, 13, 13, 52, 4), (6, 8, 14), (8, 10, 10))}:
        raise ValueError(f"unexpected remaining profiles {possible}")
    print("Five scalar profiles. Only 25 by 29 passes the frequency and parity tests.")
    print("The trace obstruction in wide.md excludes that final case.")


if __name__ == "__main__":
    main()
