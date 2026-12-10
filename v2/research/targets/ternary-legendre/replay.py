"""Reconstruct the exact data before checking it. Run with --full for the searches."""
import argparse
import hashlib
import json
from pathlib import Path
from runpy import run_path
import subprocess
import sys
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parent
RUN = ROOT.parents[2] / "runs/ternary-legendre-119-275/20261210-010912-c549"


def run(script, *args):
    print(f"Checking {script.name} in {script.parent.name}", flush=True)
    subprocess.run([sys.executable, "-IB", str(script), *map(str, args)], check=True)


def certificates():
    checker = RUN / "checkers/pairs/checker.py"
    data = RUN / "work/cert/pairs.json"
    receipt = json.loads((RUN / "receipts/cert-pairs.json").read_text())
    for file, key in [(checker, "checkerSha"), (data, "dataSha")]:
        if "sha256:" + hashlib.sha256(file.read_bytes()).hexdigest() != receipt[key]:
            raise ValueError(f"receipt hash mismatch for {file}")
    a = run_path(str(ROOT / "beyond/check.py"))["word119"]()
    family = run_path(str(ROOT / "family/check.py"))
    b = family["expand"](family["SEEDS"])
    expected = {
        "119": [a, "".join(a[3*j % 119] for j in range(119))],
        "275": ["".join(map(str, b)), "".join(str(-x % 3) for x in b)],
    }
    if json.loads(data.read_text()) != expected:
        raise ValueError("stored data differs from the constructions")
    run(checker, data)
    # Reject a corrupted copy of each component with the same parser and checker.
    with TemporaryDirectory() as scratch:
        bad = Path(scratch) / "changed.json"
        for n, words in expected.items():
            for i, word in enumerate(words):
                changed = str((int(word[0])+1) % 3) + word[1:]
                bad.write_text(json.dumps({**expected, n: [changed if k == i else w
                                                          for k, w in enumerate(words)]}))
                result = subprocess.run([sys.executable, "-IB", str(checker), str(bad)],
                                        capture_output=True, text=True)
                response = json.loads(result.stdout)
                if result.returncode != 1 or response["ok"] or "shift=" not in response["checked"]:
                    raise ValueError(f"failed negative control at {n}, component {i}")
    print("Both constructions match the receipt. Four altered words rejected.", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--full", action="store_true", help="also replay the finite classifications")
    args = parser.parse_args()
    certificates()
    for script in ("length35/verify.py", "beyond/check.py", "family/check.py",
                   "negative/check.py", "negative/symmetry27.py", "matrices.py"):
        run(ROOT / script)
    if args.full:
        for script in ("length35/search.py", "length38/check.py", "beyond/classify.py",
                       "family/sieve.py", "family/wide.py", "family/column_counts.py",
                       "family/noncyclic.py", "family/search.py"):
            run(ROOT / script)
        # The segmented checker covers the full projection claim. Retain a
        # fast overlap with the trial-division derivation on every full replay.
        run(ROOT / "family/projection.py")
        run(ROOT / "family/projection_check.py", "--limit", 100_000_000)
        run(ROOT / "family/cofactor.py")


if __name__ == "__main__":
    main()
