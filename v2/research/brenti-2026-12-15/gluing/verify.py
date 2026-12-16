"""Single entry point for the computational inputs cited in GLUING.md (repair of referee defect D6).

Runs, one process at a time, under nice and a 4 GB address-space limit:
  1. the author's Theorem-1 certificate scripts in ../order5/order-kernel/theory/ (read-only; they only print):
       ect_strict.py 5 7 | 4 8 | 3 9 | 2 10      (A) at every stage, Bernstein
       hermite_cert.py 5 7 | 4 8                  (C) instances, Bernstein / tensor Bernstein
       indep_verify.py                            independent sympy Bernstein re-check of all of the above
       indep_sturm.py 5 7 4 8 3 9 2 10            independent Sturm re-check of the four ECTs
  2. the referee's independent re-certification ./review/checks/check_certs.py (VCA root isolation + own
     tensor Bernstein, own B-splines);
  3. ./checks/check_writeup.py (exact checks of the formulas as written in GLUING.md).
The referee's full suite has its own runner: ./review/checks/verify.py.
usage (from this directory): python3 -I -B verify.py     -> exit 0 iff every item passes."""
import os
import resource
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
THEORY = os.path.normpath(os.path.join(HERE, "..", "order5", "order-kernel", "theory"))
REVIEW = os.path.join(HERE, "review", "checks")
CHECKS = os.path.join(HERE, "checks")

# (label, cwd, argv after the interpreter flags, list of substrings that must all appear in stdout)
ITEMS = [
    ("ECT(5,7) [author, Bernstein]", THEORY, ["-B", "ect_strict.py", "5", "7"], ["ECT on (0,a): CERTIFIED"]),
    ("ECT(4,8) [author, Bernstein]", THEORY, ["-B", "ect_strict.py", "4", "8"], ["ECT on (0,a): CERTIFIED"]),
    ("ECT(3,9) [author, Bernstein]", THEORY, ["-B", "ect_strict.py", "3", "9"], ["ECT on (0,a): CERTIFIED"]),
    ("ECT(2,10) [author, Bernstein]", THEORY, ["-B", "ect_strict.py", "2", "10"], ["ECT on (0,a): CERTIFIED"]),
    ("H_3^(5,7), H_2^(5,7) [author, Bernstein]", THEORY, ["-B", "hermite_cert.py", "5", "7"],
     ["(m,a)=(5,7) H_3(x), x in (7,11): ALL pieces Bernstein>=0",
      "(m,a)=(5,7) H_2(x1,x2): 9 cells certified, 0 not: []"]),
    ("H_2^(4,8) [author, Bernstein]", THEORY, ["-B", "hermite_cert.py", "4", "8"],
     ["(m,a)=(4,8) H_2(x), x in (8,11): ALL pieces Bernstein>=0"]),
    ("all Theorem-1 inputs [author, independent sympy Bernstein]", THEORY, ["-B", "indep_verify.py"],
     ["ECT(2,10) on (0,10): VERIFIED", "ECT(3,9) on (0,9): VERIFIED", "ECT(4,8) on (0,8): VERIFIED",
      "ECT(5,7) on (0,7): VERIFIED", "H_2(x) for (4,8): VERIFIED", "H_3(x) for (5,7): VERIFIED",
      "H_2(x1,x2) for (5,7) on 9 cells: VERIFIED"]),
    ("four ECTs [author, independent Sturm]", THEORY, ["-B", "indep_sturm.py", "5", "7", "4", "8", "3", "9", "2", "10"],
     ["ECT(5,7) on (0,7) [Sturm]: VERIFIED", "ECT(4,8) on (0,8) [Sturm]: VERIFIED",
      "ECT(3,9) on (0,9) [Sturm]: VERIFIED", "ECT(2,10) on (0,10) [Sturm]: VERIFIED"]),
    ("all Theorem-1 inputs [referee, independent code]", REVIEW, ["-I", "-B", "check_certs.py"],
     ["ALL THEOREM-1 CERTIFICATES: OK"]),
    ("GLUING.md formula checks", CHECKS, ["-I", "-B", "check_writeup.py"], ["CHECK_WRITEUP: ALL OK"]),
]


def limits():
    os.nice(10)
    cap = 4_000_000 * 1024
    resource.setrlimit(resource.RLIMIT_AS, (cap, cap))


ok_all = True
for label, cwd, argv, needles in ITEMS:
    t0 = time.time()
    r = subprocess.run([sys.executable] + argv, cwd=cwd, capture_output=True, text=True, preexec_fn=limits)
    good = r.returncode == 0 and all(nd in r.stdout for nd in needles)
    ok_all &= good
    print(f"[{'PASS' if good else 'FAIL'}] {label}  ({time.time() - t0:.0f} s)", flush=True)
    if not good:
        print(r.stdout[-3000:], r.stderr[-3000:], flush=True)
print("GLUING VERIFY:", "ALL PASS" if ok_all else "FAILURES")
sys.exit(0 if ok_all else 1)
