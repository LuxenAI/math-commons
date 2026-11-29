"""Certify selected integer thresholds using the repository's outward-rounded pivot replay."""
import argparse
from pathlib import Path
from runpy import run_path

parser = argparse.ArgumentParser()
parser.add_argument("pivot_checker", type=Path, help="path to centered-bound/pivots.py")
parser.add_argument("degrees", type=int, nargs="*", default=[256, 512, 1024])
args = parser.parse_args()
if not __debug__:
    raise RuntimeError("Run with assertions enabled.")
src = run_path(str(args.pivot_checker))
guesses = {256:213, 512:426, 1024:853}
for degree in args.degrees:
    m = guesses[degree]
    tested = {}
    def at(endpoint):
        if endpoint not in tested:
            moments = src["exact_moments"](degree, endpoint, "bernoulli")
            tested[endpoint] = src["pivot_sign"](moments, degree)
            print(degree, endpoint, *tested[endpoint], flush=True)
        return tested[endpoint]
    while at(m)[0] < 0:
        m += 1
    while at(m-1)[0] > 0:
        m -= 1
    assert at(m) == (1, degree) and at(m-1)[0] == -1
    print(f"m*({degree})={m}; all {degree+1} pivots positive at {m}, first negative pivot index {at(m-1)[1]} at {m-1}.", flush=True)
