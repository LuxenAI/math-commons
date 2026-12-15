"""Run all referee checks for the review of PROOF-DRAFT.md section 5 / Theorem 1.
usage (from this directory): python3 -I -B verify.py     -> exit 0 iff every check passes."""
import os, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
CHECKS = [("mybs.py", "mybs: pieces agree"),
          ("check_leadterm.py", "Step-3 leading-term identity: 50 exact cases OK"),
          ("check_gluing.py", "Part C: Plucker identity exact"),
          ("check_certs.py", "ALL THEOREM-1 CERTIFICATES: OK"),
          ("check_consistency.py", "ECT(5,6) fails (Lemma E consistent): True"),
          ("check_stress.py", "G*(3,9) stress: 1000 configurations in Omega°, K<=0 in 0")]
ok = True
for script, needle in CHECKS:
    r = subprocess.run([sys.executable, "-I", "-B", os.path.join(HERE, script)], capture_output=True, text=True, cwd=HERE)
    good = r.returncode == 0 and needle in r.stdout
    ok &= good
    print(f"[{'PASS' if good else 'FAIL'}] {script}", flush=True)
    if not good:
        print(r.stdout[-2000:], r.stderr[-2000:])
print("VERIFY:", "ALL PASS" if ok else "FAILURES")
sys.exit(0 if ok else 1)
