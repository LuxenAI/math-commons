#!/usr/bin/env python3
"""Independent checker for certificate 'contiguous-minors-N600' (brenti-order5).

Recomputes, with exact integer arithmetic only, every contiguous minor
    D_m(n,k) = det(E(n+i, k+j))_{0<=i,j<m},   1<=m<=5, 0<=k<=n, n+m-1<=600,
of the Eulerian triangle E (built from the descent recurrence), and checks
  * every D_m(n,k) > 0,
  * each data line (m n count hash mindigits) matches the recomputed values,
  * the data covers exactly the pairs (m,n) with 1<=m<=5, 0<=n<=601-m.

Scope note: this verifies a FINITE family of CONTIGUOUS minors only. It is
evidence for, not a proof of, the order-five statement (which quantifies over
all, not necessarily contiguous, row/column index sets and all sizes).
"""
import sys
import json

P = 1000000007
B = 1000003
NMAX = 600
MMAX = 5


def fail(msg):
    print(json.dumps({"ok": False, "checked": msg}))
    sys.exit(1)


def eulerian(N):
    """E[n][k] for 0<=n<=N, 0<=k<=N (zero for k>n), by the stated recurrence."""
    E = [[0] * (N + 2) for _ in range(N + 1)]
    E[0][0] = 1
    for n in range(1, N + 1):
        prev = E[n - 1]
        row = E[n]
        for k in range(0, n + 1):
            v = (k + 1) * prev[k]
            if k >= 1:
                v += (n - k + 1) * prev[k - 1]
            row[k] = v
    return E


def sanity_check_E(E):
    # Rows given in the statement.
    expect = {0: [1], 1: [1, 1], 2: [1, 4, 1], 3: [1, 11, 11, 1],
              4: [1, 26, 66, 26, 1]}
    for n, r in expect.items():
        if E[n][:n + 1] != r or any(E[n][k] for k in range(n + 1, len(E[n]))):
            fail("Eulerian row %d mismatch" % n)
    fact = 1
    for n in range(0, len(E)):
        fact *= (n + 1)
        row = E[n]
        if sum(row[:n + 1]) != fact:
            fail("row sum of E(%d,.) != (n+1)!" % n)
        for k in range(n + 1):
            if row[k] != row[n - k] or row[k] <= 0:
                fail("symmetry/positivity of E(%d,%d) failed" % (n, k))
    # Independent closed form: E(n,k) = sum_{j=0}^k (-1)^j C(n+2,j) (k+1-j)^(n+1)
    for n in list(range(0, 40)) + [123, 300, 599, 600]:
        if n >= len(E):
            continue
        for k in range(n + 1):
            if n > 40 and k not in (0, 1, 2, n // 3, n // 2, n - 1, n):
                continue
            s = 0
            c = 1  # C(n+2, j)
            for j in range(k + 1):
                s += (-1) ** j * c * (k + 1 - j) ** (n + 1)
                c = c * (n + 2 - j) // (j + 1)
            if s != E[n][k]:
                fail("closed-form check of E(%d,%d) failed" % (n, k))


def det(M):
    """Exact determinant via fraction-free Bareiss elimination with row pivoting."""
    A = [row[:] for row in M]
    m = len(A)
    sign = 1
    prev = 1
    for c in range(m - 1):
        if A[c][c] == 0:
            piv = None
            for r in range(c + 1, m):
                if A[r][c] != 0:
                    piv = r
                    break
            if piv is None:
                return 0
            A[c], A[piv] = A[piv], A[c]
            sign = -sign
        acc = A[c][c]
        rc = A[c]
        for r in range(c + 1, m):
            rr = A[r]
            arc = rr[c]
            for j in range(c + 1, m):
                num = acc * rr[j] - arc * rc[j]
                q, rem = divmod(num, prev)
                if rem:
                    fail("Bareiss division not exact (internal error)")
                rr[j] = q
            rr[c] = 0
        prev = acc
    return sign * A[m - 1][m - 1]


def leibniz_det(M):
    """Plain Laplace expansion along the first row (used for cross-checks)."""
    m = len(M)
    if m == 1:
        return M[0][0]
    s = 0
    for j in range(m):
        if M[0][j] == 0:
            continue
        minor = [row[:j] + row[j + 1:] for row in M[1:]]
        s += (-1) ** j * M[0][j] * leibniz_det(minor)
    return s


def main():
    if len(sys.argv) != 2:
        fail("usage: checker.py <data>")
    try:
        sys.set_int_max_str_digits(0)
    except AttributeError:
        pass

    # ---- parse data ----
    lines = {}
    with open(sys.argv[1], "r") as f:
        for ln, raw in enumerate(f, 1):
            s = raw.strip()
            if not s or s.startswith("#"):
                continue
            parts = s.split()
            if len(parts) != 5:
                fail("line %d: expected 5 fields" % ln)
            try:
                m, n, cnt, h, md = (int(x) for x in parts)
            except ValueError:
                fail("line %d: non-integer field" % ln)
            if (m, n) in lines:
                fail("duplicate entry for (m,n)=(%d,%d)" % (m, n))
            lines[(m, n)] = (cnt, h, md)

    expected_keys = {(m, n) for m in range(1, MMAX + 1)
                     for n in range(0, NMAX + 1 - m + 1)}
    if set(lines) != expected_keys:
        missing = sorted(expected_keys - set(lines))[:5]
        extra = sorted(set(lines) - expected_keys)[:5]
        fail("data coverage mismatch; missing %s extra %s" % (missing, extra))

    # ---- Eulerian triangle ----
    E = eulerian(NMAX)
    sanity_check_E(E)

    # powers of ten for digit counting (avoid str() on huge ints)
    pow10 = [1]

    def ndigits(x):
        # x > 0
        bl = x.bit_length()
        d = max(1, (bl - 1) * 30103 // 100000)  # lower-ish estimate
        while len(pow10) <= d + 2:
            pow10.append(pow10[-1] * 10)
        while d > 1 and pow10[d - 1] > x:
            d -= 1
        while pow10[d] <= x:
            d += 1
        # now 10^(d-1) <= x < 10^d
        return d

    # spot-check ndigits against str
    for x in (1, 9, 10, 99, 100, 10 ** 50 - 1, 10 ** 50, E[600][300], E[600][1]):
        if ndigits(x) != len(str(x)):
            fail("internal digit-count self-test failed")

    total = 0
    minval_digits = None
    crosscheck = 0
    for m in range(1, MMAX + 1):
        for n in range(0, NMAX + 2 - m):
            rows = [E[n + i] for i in range(m)]
            h = 0
            md = None
            for k in range(0, n + 1):
                M = [[rows[i][k + j] for j in range(m)] for i in range(m)]
                d = det(M)
                # independent cross-check of the determinant routine on a sample
                if (n * 7 + k * 13 + m) % 97 == 0:
                    if leibniz_det(M) != d:
                        fail("det cross-check failed at m=%d n=%d k=%d" % (m, n, k))
                    crosscheck += 1
                if d <= 0:
                    fail("D_%d(%d,%d) = %d is not positive" % (m, n, k, d))
                h = (h * B + (d % P)) % P
                nd = ndigits(d)
                if md is None or nd < md:
                    md = nd
                total += 1
            cnt, hh, mmd = lines[(m, n)]
            if cnt != n + 1:
                fail("(m,n)=(%d,%d): count %d != %d" % (m, n, cnt, n + 1))
            if hh != h:
                fail("(m,n)=(%d,%d): hash %d != recomputed %d" % (m, n, hh, h))
            if mmd != md:
                fail("(m,n)=(%d,%d): mindigits %d != recomputed %d" % (m, n, mmd, md))

    print(json.dumps({
        "ok": True,
        "checked": ("Recomputed E(n,k) for n<=600 from the descent recurrence "
                    "(cross-checked vs statement rows, row sums (n+1)!, symmetry, "
                    "and the alternating-sum closed form); recomputed all %d "
                    "contiguous minors D_m(n,k)=det(E(n+i,k+j))_{i,j<m}, 1<=m<=5, "
                    "0<=k<=n, n+m-1<=600, by exact Bareiss elimination (%d sampled "
                    "against Laplace expansion); all are > 0 and every data line's "
                    "count/hash/mindigits matches. Finite contiguous-minor evidence "
                    "only; NOT a proof of the order-5 claim for arbitrary indices."
                    % (total, crosscheck))
    }))
    sys.exit(0)


if __name__ == "__main__":
    main()
