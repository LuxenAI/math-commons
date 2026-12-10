"""Replay local C37 arithmetic with isolated, non-optimized Python processes."""
from pathlib import Path
import subprocess
import sys


def main():
    base = Path(__file__).resolve().parent
    for name in (
        "c37-orbits/check.py",
        "c37-orbits/dual.py",
        "c37-orbits/n19/odd.py",
        "c37-weighted/check.py",
        "c37-block/aggregate.py",
        "c37-block/check.py",
        "c37-block/degree6.py",
        "c37-block/n20/check.py",
    ):
        path = base / name
        print(f"\n--- {name} ---", flush=True)
        subprocess.run([sys.executable, "-IB", path.name], cwd=path.parent, check=True)
    print("\nArithmetic passed. Read the proofs for the reductions and external theorems.")


if __name__ == "__main__":
    main()
