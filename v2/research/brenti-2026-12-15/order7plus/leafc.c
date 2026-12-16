/* leafc.c -- exact sign census of all leaf minors of one leaf (leaf lemma, MANUSCRIPT Section 4.4).
 *
 * A leaf is given by R (rows), a fixed integer R x k0 matrix F (k0 >= 0 fixed columns), and groups
 * g = 0..G-1 of r_g variable columns that share one list of D1 integer Bernstein vectors in Z^R.
 * The leaf minors are  det[ F | b^{g_1}_{j_1}, ..., b^{g_n}_{j_n} ]  (R = k0 + sum r_g) with the indices
 * strictly increasing inside every group.  For every minor the program decides its sign EXACTLY:
 *
 *  1. Floating-point filter.  Every input vector is scaled by an exact power of two (a positive factor;
 *     signs of minors are unchanged) so that its entries are < 1 in absolute value, and rounded towards
 *     zero to a long double (64-bit significand) with relative error <= 2^-63.  The Pluecker coordinates
 *     of F (all k0 x k0 minors) are computed EXACTLY with GMP and rounded the same way.  The minor is then
 *     computed by progressive Laplace expansion along the columns, in long double, together with the
 *     same expansion with absolute values A (an upper bound for the permanent of |matrix|).  With
 *     u = 2^-64 (unit roundoff, round-to-nearest), u_in = 2^-63 (input truncation) and
 *        gamma_k = k u / (1 - k u),  eps_0 = u_in,  eps_k = eps_{k-1} (1 + gamma_k) + gamma_k,
 *     the computed value D satisfies |D - D_true| <= (eps_n + gamma'_n) * A_true, where gamma'_n accounts
 *     for the input truncation of the n variable vectors (gamma'_n = n u_in / (1 - n u_in)), and
 *     A_true <= A * (1 + 2 sum_k gamma_k).  The program uses the bound  B = 4 * (eps_n + gamma'_n) *
 *     (1 + 2 sum_k gamma_k) * A  (a further factor 4 of safety) and decides sign(D_true) = sign(D) when
 *     |D| > B.
 *     Underflow: every nonzero scaled input (vector entry or Pluecker coordinate) is checked to be
 *     >= 2^-1200, so every product of <= 13 of them is >= 2^-15600 > LDBL_MIN = 2^-16382 (normal); the
 *     absolute underflow errors of the few hundred operations per minor (<= 2^-16430 in total) are far
 *     below the factor-4 margin of B whenever A > 0.
 *  2. If A == 0, every computed product in the expansion of A is 0; since products of nonzero inputs are
 *     normal numbers, every Leibniz term of the scaled matrix vanishes, a rounded entry being nonzero
 *     exactly when the exact entry is nonzero; so D_true = 0.
 *  3. Otherwise the minor is recomputed exactly (GMP, fraction-free Bareiss) from the integer input.
 *
 * Input (stdin, whitespace separated, one or more jobs):
 *   R k0 G
 *   F: R*k0 integers, row-major
 *   for each group: r D1 need0, then D1*R integers (vector j, component i = row i)
 * need0 = 1 means: strictness is required at t_1 = 0 for this group (its left end is not an integer).
 * Output, one line per job:
 *   RES total zero neg pos pos_masked fallback fallback_zero pruned
 * pruned counts minors decided to be 0 because the EXACT (GMP) wedge F ^ b_{j_1} of the fixed columns with
 * the first variable column vanishes (then every minor with that first column is 0, by Laplace expansion);
 * the subtree size is counted combinatorially.
 * where pos_masked counts positive minors whose first index is 0 in EVERY group with need0 = 1.
 *
 * Build: gcc -O2 -o leafc leafc.c -lgmp -lm      (no -ffast-math)
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <float.h>
#include <math.h>
#include <gmp.h>

typedef long double LD;
#define MAXR 12
#define MAXG 12
#define MAXD 64

static int R, K0, G, NC;
static int grp_r[MAXG], grp_D1[MAXG], grp_need0[MAXG];
static mpz_t *Vz[MAXG];          /* Vz[g][j*R + i] */
static LD *Vl[MAXG], *Va[MAXG];  /* scaled long double value and |value| */
static mpz_t Fz[MAXR * MAXR];
static int col_group[MAXR], col_first[MAXR];
static int nmask[MAXR + 1];
static int *masks[MAXR + 1];
static LD *stv[MAXR + 1], *sta[MAXR + 1]; /* state per level, indexed by mask */
static int jstack[MAXR];
static mpz_t PLz[1 << MAXR];      /* exact Pluecker coordinates of F, indexed by mask */
static unsigned long long c_pruned;
static LD BOUNDC;
static unsigned long long c_total, c_zero, c_neg, c_pos, c_posm, c_fb, c_fbz;
static int popc(int x) { return __builtin_popcount(x); }
static unsigned long long binom_ull(int n, int k) {
    if (k < 0 || n < k) return 0;
    unsigned long long r = 1;
    for (int i = 1; i <= k; i++) r = r * (unsigned long long)(n - k + i) / (unsigned long long)i;
    return r;
}

static LD mpz_to_ld_scaled(const mpz_t z, long e) {
    /* return z * 2^-e rounded towards zero to 64 significant bits */
    if (mpz_sgn(z) == 0) return 0.0L;
    long bl = (long)mpz_sizeinbase(z, 2);
    mpz_t t; mpz_init(t);
    mpz_abs(t, z);
    long sh = bl - 64;
    unsigned long long top;
    if (sh > 0) { mpz_tdiv_q_2exp(t, t, (unsigned long)sh); } else sh = 0;
    top = 0;
    /* t < 2^64 now */
    {
        size_t cnt = 0;
        unsigned long long buf[2] = {0, 0};
        mpz_export(buf, &cnt, -1, sizeof(unsigned long long), 0, 0, t);
        top = buf[0];
    }
    mpz_clear(t);
    LD v = ldexpl((LD)top, (int)(sh - e));
    return mpz_sgn(z) < 0 ? -v : v;
}

static void exact_det(mpz_t res, mpz_t *M, int n) {
    /* fraction-free Bareiss, M row-major n x n, destroyed */
    mpz_t prev, a, b; mpz_init_set_ui(prev, 1); mpz_init(a); mpz_init(b);
    int sign = 1;
    for (int p = 0; p < n - 1; p++) {
        if (mpz_sgn(M[p * n + p]) == 0) {
            int sw = -1;
            for (int i = p + 1; i < n; i++) if (mpz_sgn(M[i * n + p])) { sw = i; break; }
            if (sw < 0) { mpz_set_ui(res, 0); mpz_clear(prev); mpz_clear(a); mpz_clear(b); return; }
            for (int c = 0; c < n; c++) mpz_swap(M[p * n + c], M[sw * n + c]);
            sign = -sign;
        }
        for (int i = p + 1; i < n; i++)
            for (int j = p + 1; j < n; j++) {
                mpz_mul(a, M[p * n + p], M[i * n + j]);
                mpz_mul(b, M[i * n + p], M[p * n + j]);
                mpz_sub(a, a, b);
                mpz_divexact(M[i * n + j], a, prev);
            }
        mpz_set(prev, M[p * n + p]);
    }
    mpz_set(res, M[(n - 1) * n + (n - 1)]);
    if (sign < 0) mpz_neg(res, res);
    mpz_clear(prev); mpz_clear(a); mpz_clear(b);
}

static int fallback_sign(void) {
    mpz_t M[MAXR * MAXR], res;
    for (int i = 0; i < R * R; i++) mpz_init(M[i]);
    mpz_init(res);
    for (int i = 0; i < R; i++) {
        for (int c = 0; c < K0; c++) mpz_set(M[i * R + c], Fz[i * K0 + c]);
        for (int c = 0; c < NC; c++) {
            int g = col_group[c];
            mpz_set(M[i * R + K0 + c], Vz[g][jstack[c] * R + i]);
        }
    }
    exact_det(res, M, R);
    int s = mpz_sgn(res);
    for (int i = 0; i < R * R; i++) mpz_clear(M[i]);
    mpz_clear(res);
    return s;
}

static int ok0_at(void) {
    for (int c = 0; c < NC; c++)
        if (col_first[c] && grp_need0[col_group[c]] && jstack[c] != 0) return 0;
    return 1;
}

static void classify(LD d, LD a) {
    int s;
    c_total++;
    LD B = BOUNDC * a;
    if (d > B) s = 1;
    else if (d < -B) s = -1;
    else if (a == 0.0L) s = 0;
    else { s = fallback_sign(); c_fb++; if (s == 0) c_fbz++; }
    if (s == 0) c_zero++;
    else if (s < 0) c_neg++;
    else { c_pos++; if (ok0_at()) c_posm++; }
}

static void dfs(int c) {
    int g = col_group[c];
    int lev = K0 + c;           /* number of columns already placed */
    int jlo = col_first[c] ? 0 : jstack[c - 1] + 1;
    LD *pv = stv[lev], *pa = sta[lev];
    for (int j = jlo; j < grp_D1[g]; j++) {
        jstack[c] = j;
        LD *v = Vl[g] + (size_t)j * R, *va = Va[g] + (size_t)j * R;
        int nl = lev + 1;
        if (nl == R) {
            int full = (1 << R) - 1;
            LD d = 0.0L, a = 0.0L;
            for (int p = 0; p < R; p++) {
                int sub = full ^ (1 << p);
                LD term = v[p] * pv[sub];
                /* position of p in full is p; column index lev */
                if ((p + lev) & 1) d -= term; else d += term;
                a += va[p] * pa[sub];
            }
            classify(d, a);
        } else {
            if (c == 0) {
                /* exact wedge F ^ b_j (level K0+1); if it vanishes, every minor below is exactly 0 */
                int allzero = 1;
                mpz_t acc, tmp; mpz_init(acc); mpz_init(tmp);
                for (int mi = 0; mi < nmask[nl] && allzero; mi++) {
                    int m = masks[nl][mi];
                    mpz_set_ui(acc, 0);
                    int pos = 0;
                    for (int p = 0; p < R; p++) {
                        if (!(m & (1 << p))) continue;
                        mpz_mul(tmp, Vz[g][(size_t)j * R + p], PLz[m ^ (1 << p)]);
                        if ((pos + lev) & 1) mpz_sub(acc, acc, tmp); else mpz_add(acc, acc, tmp);
                        pos++;
                    }
                    if (mpz_sgn(acc)) allzero = 0;
                }
                mpz_clear(acc); mpz_clear(tmp);
                if (allzero) {
                    unsigned long long cnt = binom_ull(grp_D1[g] - 1 - j, grp_r[g] - 1);
                    for (int g2 = 1; g2 < G; g2++) cnt *= binom_ull(grp_D1[g2], grp_r[g2]);
                    c_total += cnt; c_zero += cnt; c_pruned += cnt;
                    continue;
                }
            }
            LD *nv = stv[nl], *na = sta[nl];
            for (int mi = 0; mi < nmask[nl]; mi++) {
                int m = masks[nl][mi];
                LD d = 0.0L, a = 0.0L;
                int pos = 0;
                for (int p = 0; p < R; p++) {
                    if (!(m & (1 << p))) continue;
                    int sub = m ^ (1 << p);
                    LD term = v[p] * pv[sub];
                    if ((pos + lev) & 1) d -= term; else d += term;
                    a += va[p] * pa[sub];
                    pos++;
                }
                nv[m] = d; na[m] = a;
            }
            dfs(c + 1);
        }
    }
}

static int read_mpz(mpz_t z) {
    char buf[8192];
    if (scanf("%8191s", buf) != 1) return 0;
    if (mpz_set_str(z, buf, 10) != 0) { fprintf(stderr, "bad integer\n"); exit(2); }
    return 1;
}

int main(void) {
    if (LDBL_MANT_DIG != 64) { fprintf(stderr, "long double is not x87 extended\n"); return 2; }
    for (int k = 0; k <= MAXR; k++) { masks[k] = malloc(sizeof(int) << MAXR); }
    for (int m = 0; m < (1 << MAXR); m++) mpz_init(PLz[m]);
    for (int k = 0; k <= MAXR; k++) { stv[k] = malloc(sizeof(LD) << MAXR); sta[k] = malloc(sizeof(LD) << MAXR); }
    while (scanf("%d %d %d", &R, &K0, &G) == 3) {
        if (R > MAXR || G > MAXG) { fprintf(stderr, "too large\n"); return 2; }
        for (int i = 0; i < R * K0; i++) { mpz_init(Fz[i]); read_mpz(Fz[i]); }
        NC = 0;
        for (int g = 0; g < G; g++) {
            if (scanf("%d %d %d", &grp_r[g], &grp_D1[g], &grp_need0[g]) != 3) return 2;
            int D1 = grp_D1[g];
            Vz[g] = malloc(sizeof(mpz_t) * (size_t)D1 * R);
            Vl[g] = malloc(sizeof(LD) * (size_t)D1 * R);
            Va[g] = malloc(sizeof(LD) * (size_t)D1 * R);
            for (int j = 0; j < D1; j++) {
                long e = 0;
                for (int i = 0; i < R; i++) {
                    mpz_init(Vz[g][j * R + i]); read_mpz(Vz[g][j * R + i]);
                    long bl = mpz_sgn(Vz[g][j * R + i]) ? (long)mpz_sizeinbase(Vz[g][j * R + i], 2) : 0;
                    if (bl > e) e = bl;
                }
                for (int i = 0; i < R; i++) {
                    LD x = mpz_to_ld_scaled(Vz[g][j * R + i], e);
                    if (x != 0.0L && fabsl(x) < ldexpl(1.0L, -1200)) { fprintf(stderr, "dynamic range\n"); return 3; }
                    if (fabsl(x) >= 1.0L) { fprintf(stderr, "scaling\n"); return 3; }
                    Vl[g][j * R + i] = x; Va[g][j * R + i] = fabsl(x);
                }
            }
            for (int t = 0; t < grp_r[g]; t++) { col_group[NC] = g; col_first[NC] = (t == 0); NC++; }
        }
        if (K0 + NC != R) { fprintf(stderr, "shape mismatch %d+%d != %d\n", K0, NC, R); return 2; }
        for (int k = 0; k <= R; k++) {
            nmask[k] = 0;
            for (int m = 0; m < (1 << R); m++) if (popc(m) == k) masks[k][nmask[k]++] = m;
        }
        /* error bound constant */
        {
            LD u = ldexpl(1.0L, -64), uin = ldexpl(1.0L, -63);
            LD eps = uin, sg = 0.0L;
            for (int k = 1; k <= R; k++) {
                LD gk = k * u / (1.0L - k * u);
                eps = eps * (1.0L + gk) + gk;
                sg += gk;
            }
            LD gin = R * uin / (1.0L - R * uin);
            BOUNDC = 4.0L * (eps + gin) * (1.0L + 2.0L * sg);
        }
        /* level K0 state: exact Pluecker coordinates of F, rounded */
        {
            mpz_t M[MAXR * MAXR], res; mpz_init(res);
            for (int i = 0; i < MAXR * MAXR; i++) mpz_init(M[i]);
            /* exact Pluecker coordinates, then one common power-of-two scaling (a positive factor) */
            long e = 0;
            mpz_t *pl = malloc(sizeof(mpz_t) * (size_t)nmask[K0]);
            for (int mi = 0; mi < nmask[K0]; mi++) {
                int m = masks[K0][mi];
                mpz_init(pl[mi]);
                if (K0 == 0) { mpz_set_ui(pl[mi], 1); continue; }
                int rr = 0;
                for (int p = 0; p < R; p++) if (m & (1 << p)) {
                    for (int c = 0; c < K0; c++) mpz_set(M[rr * K0 + c], Fz[p * K0 + c]);
                    rr++;
                }
                exact_det(pl[mi], M, K0);
                long bl = mpz_sgn(pl[mi]) ? (long)mpz_sizeinbase(pl[mi], 2) : 0;
                if (bl > e) e = bl;
            }
            for (int mi = 0; mi < nmask[K0]; mi++) {
                int m = masks[K0][mi];
                mpz_set(PLz[m], pl[mi]);
                LD x = mpz_to_ld_scaled(pl[mi], e);
                if (x != 0.0L && fabsl(x) < ldexpl(1.0L, -1200)) { fprintf(stderr, "dynamic range\n"); return 3; }
                stv[K0][m] = x; sta[K0][m] = fabsl(x);
                mpz_clear(pl[mi]);
            }
            free(pl);
            for (int i = 0; i < MAXR * MAXR; i++) mpz_clear(M[i]);
            mpz_clear(res);
        }
        c_total = c_zero = c_neg = c_pos = c_posm = c_fb = c_fbz = c_pruned = 0;
        if (NC > 0) dfs(0);
        printf("RES %llu %llu %llu %llu %llu %llu %llu %llu\n", c_total, c_zero, c_neg, c_pos, c_posm, c_fb, c_fbz, c_pruned);
        fflush(stdout);
        for (int g = 0; g < G; g++) {
            for (int j = 0; j < grp_D1[g] * R; j++) mpz_clear(Vz[g][j]);
            free(Vz[g]); free(Vl[g]); free(Va[g]);
        }
        for (int i = 0; i < R * K0; i++) mpz_clear(Fz[i]);
    }
    return 0;
}
