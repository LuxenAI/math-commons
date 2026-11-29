"""Replay both adjacent endpoints of the three integer threshold certificates."""
import argparse
from pathlib import Path
from runpy import run_path


THRESHOLDS = {256: 213, 512: 426, 1024: 853}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pivot_checker", type=Path, help="path to centered-bound/pivots.py")
    parser.add_argument("degrees", type=int, nargs="*", default=list(THRESHOLDS))
    args = parser.parse_args()
    checker = run_path(str(args.pivot_checker))
    for degree in args.degrees:
        if degree not in THRESHOLDS:
            parser.error(f"no stored certificate for degree {degree}")
        m = THRESHOLDS[degree]
        for endpoint, expected_sign in ((m, 1), (m-1, -1)):
            moments = checker["exact_moments"](degree, endpoint, "bernoulli")
            sign, index = checker["pivot_sign"](moments, degree)
            if (sign, index) != (expected_sign, degree):
                raise ArithmeticError(f"unexpected pivot at d={degree}, m={endpoint}: {(sign, index)}")
            print(degree, endpoint, sign, index, flush=True)
        print(f"m*({degree})={m}; all {degree+1} pivots positive at {m}, "
              f"first negative pivot index {degree} at {m-1}.", flush=True)


if __name__ == "__main__":
    main()
