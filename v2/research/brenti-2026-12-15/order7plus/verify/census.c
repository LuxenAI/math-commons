/* census.c -- exact sign census of the leaf minors det[g_{J}] of one projected (C) item.
 *
 * Written for verify.py (independent verifier); shares no code with the certifier.
 *
 * Input (stdin, produced by verify.py):
 *   N D1 NI NC
 *   then NI blocks:  "I c"  followed by D1 lines of N integers (projected column g_j, j = 0..D1-1)
 *   then NC lines:   "C id c_1 ... c_N"   (a cell; c_r are interval values, nondecreasing)
 * For each cell, positions r = 0..N-1 take column indices j_r in 0..D1-1 of interval c_r, strictly
 * increasing inside each maximal run of equal c_r (a "group").  For every such J the program
 * decides the sign of det[g_{c_1,j_1}, ..., g_{c_N,j_N}] (an N x N integer determinant) exactly:
 *
 *   1. Double filter.  Columns are scaled by exact powers of two so that every entry has |x| < 1,
 *      converted with relative error < 2^-52, and the determinant is computed by progressive
 *      Laplace expansion (column by column) together with the same expansion on absolute values,
 *      A.  With u = 2^-52 and k <= 8 the forward error is |D~ - D| <= eps*P + 2^-1000 where P is the
 *      permanent of |entries| (P <= A*(1+2^-40)) and eps < 2^-45.  The sign of D~ is accepted when
 *      |D~| > 2^-40 * A + 2^-1000.  All nonzero scaled inputs are >= 2^-120 (checked), so A has no
 *      underflow: A == 0 iff every Leibniz term vanishes, which means D == 0 exactly.
 *   2. Exact pruning.  If a prefix column equals an earlier one (exact comparison), or the exact
 *      prefix wedge is zero, every completion is exactly zero; the completions are counted.
 *   3. Exact fallback.  Every undecided minor is recomputed with GMP from exact prefix wedges.
 *
 * Output: one line per cell
 *   CELL id total zero pos neg fallback pruned_zero
 * and the first negative minor, if any:  NEG id j_1 ... j_N
 * With the argument --exact the double filter is not used at all: every prefix wedge is computed
 * exactly with GMP (zero prefixes are pruned only by the exact test) and every leaf minor is computed
 * exactly.  This mode is slower; it is used to re-check the items that verify.py cannot run in Python.
 *
 * Exit status 0 on normal completion (whatever the signs), 2 on input or range errors.
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <gmp.h>

#define MAXN 8
#define MAXD1 40
#define MAXI 16
#define MAXMASK (1 << MAXN)

static int N, D1, NI, NC;
static int ivc[MAXI];
static mpz_t Z[MAXI][MAXD1][MAXN];
static double V[MAXI][MAXD1][MAXN];
static double VA[MAXI][MAXD1][MAXN];
static int CID[MAXI][MAXD1];          /* canonical id: equal exact vectors share an id */

/* per-cell position data */
static int pos_iv[MAXN];             /* interval index of position r */
static int pos_same[MAXN];           /* 1 if position r is in the same group as r-1 */
static int rem_in_group[MAXN];       /* positions after r in the same group */

/* wedges: level k uses masks with popcount k */
static double WD[MAXN + 1][MAXMASK];
static double WA[MAXN + 1][MAXMASK];
static mpz_t WZ[MAXN + 1][MAXMASK];
static int exact_valid;              /* exact wedges valid for levels 0..exact_valid */
static int cur_j[MAXN];
static int popc[MAXMASK];
static int sgn_above[MAXMASK][MAXN]; /* (-1)^{#bits of mask above i} */
static int masks_k[MAXN + 1][MAXMASK];
static int nmasks_k[MAXN + 1];

static unsigned long long binom_tab[64][64];

static unsigned long long c_total, c_zero, c_pos, c_neg, c_fb, c_pruned;
static int have_neg;
static int exact_mode;
static int neg_J[MAXN];

static const double TAU = 9.094947017729282e-13;   /* 2^-40 */
static const double TINY = 9.332636185032189e-302; /* 2^-1000 */

static unsigned long long completions(int r, int jprev)
{
    /* ways to fill positions r..N-1 given position r-1 has index jprev */
    unsigned long long tot = 1;
    int rr = r;
    if (rr < N && pos_same[rr]) {
        int k = rem_in_group[rr - 1];
        int avail = D1 - 1 - jprev;
        tot *= (k <= avail && avail >= 0) ? binom_tab[avail][k] : 0;
        rr += k;
    }
    while (rr < N) {
        int k = 1 + rem_in_group[rr];
        tot *= binom_tab[D1][k];
        rr += k;
    }
    return tot;
}

/* exact wedge for level k from level k-1 and the column at position k-1 */
static void exact_level(int k)
{
    int iv = pos_iv[k - 1], j = cur_j[k - 1];
    for (int a = 0; a < nmasks_k[k]; a++) {
        int m = masks_k[k][a];
        mpz_set_ui(WZ[k][m], 0);
        for (int i = 0; i < N; i++) {
            if (!((m >> i) & 1)) continue;
            if (mpz_sgn(Z[iv][j][i]) == 0) continue;
            int pm = m ^ (1 << i);
            if (mpz_sgn(WZ[k - 1][pm]) == 0) continue;
            if (sgn_above[m][i] > 0) mpz_addmul(WZ[k][m], WZ[k - 1][pm], Z[iv][j][i]);
            else mpz_submul(WZ[k][m], WZ[k - 1][pm], Z[iv][j][i]);
        }
    }
}

static void ensure_exact(int k)
{
    while (exact_valid < k) {
        exact_level(exact_valid + 1);
        exact_valid++;
    }
}

static int exact_level_is_zero(int k)
{
    for (int a = 0; a < nmasks_k[k]; a++)
        if (mpz_sgn(WZ[k][masks_k[k][a]]) != 0) return 0;
    return 1;
}

static void rec(int r, int jprev)
{
    int iv = pos_iv[r];
    int jlo = pos_same[r] ? jprev + 1 : 0;
    int jhi = D1 - 1 - rem_in_group[r];
    if (r == N - 1) {
        /* leaf level: level r = N-1 wedge, masks with one bit missing */
        int full = (1 << N) - 1;
        double cd[MAXN], ca[MAXN];
        for (int i = 0; i < N; i++) {
            int m = full ^ (1 << i);
            cd[i] = sgn_above[full][i] * WD[N - 1][m];
            ca[i] = WA[N - 1][m];
        }
        if (exact_mode) {
            ensure_exact(N - 1);
            mpz_t acc;
            mpz_init(acc);
            for (int j = jlo; j <= jhi; j++) {
                c_total++;
                c_fb++;
                mpz_set_ui(acc, 0);
                for (int i = 0; i < N; i++) {
                    int m = full ^ (1 << i);
                    if (mpz_sgn(WZ[N - 1][m]) == 0 || mpz_sgn(Z[iv][j][i]) == 0) continue;
                    if (sgn_above[full][i] > 0) mpz_addmul(acc, WZ[N - 1][m], Z[iv][j][i]);
                    else mpz_submul(acc, WZ[N - 1][m], Z[iv][j][i]);
                }
                int s = mpz_sgn(acc);
                if (s > 0) c_pos++;
                else if (s == 0) c_zero++;
                else {
                    c_neg++;
                    if (!have_neg) {
                        have_neg = 1;
                        for (int q = 0; q < N - 1; q++) neg_J[q] = cur_j[q];
                        neg_J[N - 1] = j;
                    }
                }
            }
            mpz_clear(acc);
            return;
        }
        for (int j = jlo; j <= jhi; j++) {
            double D = 0.0, A = 0.0;
            for (int i = 0; i < N; i++) {
                D += cd[i] * V[iv][j][i];
                A += ca[i] * VA[iv][j][i];
            }
            c_total++;
            if (A == 0.0) { c_zero++; continue; }
            double thr = TAU * A + TINY;
            if (D > thr) { c_pos++; continue; }
            int s;
            if (D < -thr) {
                s = -1;
            } else {
                /* exact fallback */
                c_fb++;
                ensure_exact(N - 1);
                mpz_t acc, t;
                mpz_init(acc);
                mpz_init(t);
                for (int i = 0; i < N; i++) {
                    int m = full ^ (1 << i);
                    if (mpz_sgn(WZ[N - 1][m]) == 0 || mpz_sgn(Z[iv][j][i]) == 0) continue;
                    mpz_mul(t, WZ[N - 1][m], Z[iv][j][i]);
                    if (sgn_above[full][i] > 0) mpz_add(acc, acc, t);
                    else mpz_sub(acc, acc, t);
                }
                s = mpz_sgn(acc);
                mpz_clear(acc);
                mpz_clear(t);
            }
            if (s > 0) c_pos++;
            else if (s == 0) c_zero++;
            else {
                c_neg++;
                if (!have_neg) {
                    have_neg = 1;
                    for (int q = 0; q < N - 1; q++) neg_J[q] = cur_j[q];
                    neg_J[N - 1] = j;
                }
            }
        }
        return;
    }
    int k = r + 1;
    for (int j = jlo; j <= jhi; j++) {
        cur_j[r] = j;
        if (exact_valid > r) exact_valid = r;
        /* exact duplicate column in the prefix -> wedge exactly zero */
        int dup = 0;
        for (int q = 0; q < r; q++)
            if (CID[pos_iv[q]][cur_j[q]] == CID[iv][j]) { dup = 1; break; }
        if (dup) {
            unsigned long long cnt = completions(r + 1, j);
            c_total += cnt; c_zero += cnt; c_pruned += cnt;
            continue;
        }
        if (exact_mode) {
            ensure_exact(k);
            if (exact_level_is_zero(k)) {
                unsigned long long cnt = completions(r + 1, j);
                c_total += cnt; c_zero += cnt; c_pruned += cnt;
                continue;
            }
            rec(r + 1, j);
            continue;
        }
        int allzeroA = 1, alluncertain = 1;
        for (int a = 0; a < nmasks_k[k]; a++) {
            int m = masks_k[k][a];
            double d = 0.0, s = 0.0;
            for (int i = 0; i < N; i++) {
                if (!((m >> i) & 1)) continue;
                int pm = m ^ (1 << i);
                d += sgn_above[m][i] * WD[k - 1][pm] * V[iv][j][i];
                s += WA[k - 1][pm] * VA[iv][j][i];
            }
            WD[k][m] = d;
            WA[k][m] = s;
            if (s != 0.0) allzeroA = 0;
            if (!(d <= TAU * s + TINY && d >= -(TAU * s + TINY))) alluncertain = 0;
        }
        if (allzeroA) {
            unsigned long long cnt = completions(r + 1, j);
            c_total += cnt; c_zero += cnt; c_pruned += cnt;
            continue;
        }
        if (alluncertain) {
            ensure_exact(k);
            if (exact_level_is_zero(k)) {
                unsigned long long cnt = completions(r + 1, j);
                c_total += cnt; c_zero += cnt; c_pruned += cnt;
                continue;
            }
        }
        rec(r + 1, j);
    }
}

int main(int argc, char **argv)
{
    exact_mode = (argc > 1 && strcmp(argv[1], "--exact") == 0);
    if (scanf("%d %d %d %d", &N, &D1, &NI, &NC) != 4) return 2;
    if (N < 1 || N > MAXN || D1 < 1 || D1 > MAXD1 || NI < 1 || NI > MAXI) return 2;
    for (int n = 0; n < 64; n++) {
        binom_tab[n][0] = 1;
        for (int k = 1; k < 64; k++)
            binom_tab[n][k] = (n == 0) ? 0 : binom_tab[n - 1][k - 1] + binom_tab[n - 1][k];
    }
    char buf[8192];
    for (int a = 0; a < NI; a++) {
        char tag[4];
        if (scanf("%3s %d", tag, &ivc[a]) != 2 || strcmp(tag, "I") != 0) return 2;
        for (int j = 0; j < D1; j++)
            for (int i = 0; i < N; i++) {
                if (scanf("%8191s", buf) != 1) return 2;
                mpz_init(Z[a][j][i]);
                if (mpz_set_str(Z[a][j][i], buf, 10) != 0) return 2;
            }
    }
    /* double conversion: per column scale 2^-e with e = max exponent in the column */
    for (int a = 0; a < NI; a++)
        for (int j = 0; j < D1; j++) {
            long emax = -100000;
            for (int i = 0; i < N; i++) {
                if (mpz_sgn(Z[a][j][i]) == 0) continue;
                long e = (long)mpz_sizeinbase(Z[a][j][i], 2);
                if (e > emax) emax = e;
            }
            for (int i = 0; i < N; i++) {
                if (mpz_sgn(Z[a][j][i]) == 0) { V[a][j][i] = 0.0; VA[a][j][i] = 0.0; continue; }
                long e;
                double m = mpz_get_d_2exp(&e, Z[a][j][i]);  /* |m| in [0.5,1), truncated */
                long sh = e - emax;                           /* <= 0 */
                if (sh < -119) { fprintf(stderr, "range error: entry below 2^-120\n"); return 2; }
                double x = m;
                for (long t = 0; t < -sh; t++) x *= 0.5;     /* exact: stays normal */
                V[a][j][i] = x;
                VA[a][j][i] = x < 0 ? -x : x;
            }
        }
    /* canonical ids for exact duplicate detection */
    {
        int next = 0;
        for (int a = 0; a < NI; a++)
            for (int j = 0; j < D1; j++) {
                CID[a][j] = -1;
                for (int a2 = 0; a2 <= a && CID[a][j] < 0; a2++)
                    for (int j2 = 0; j2 < D1; j2++) {
                        if (a2 == a && j2 >= j) break;
                        int eq = 1;
                        for (int i = 0; i < N; i++)
                            if (mpz_cmp(Z[a][j][i], Z[a2][j2][i]) != 0) { eq = 0; break; }
                        if (eq) { CID[a][j] = CID[a2][j2]; break; }
                    }
                if (CID[a][j] < 0) CID[a][j] = next++;
            }
    }
    for (int m = 0; m < (1 << N); m++) {
        popc[m] = __builtin_popcount(m);
        for (int i = 0; i < N; i++) {
            int above = __builtin_popcount((unsigned)m >> (i + 1));
            sgn_above[m][i] = (above & 1) ? -1 : 1;
        }
    }
    for (int k = 0; k <= N; k++) nmasks_k[k] = 0;
    for (int m = 0; m < (1 << N); m++) masks_k[popc[m]][nmasks_k[popc[m]]++] = m;
    for (int k = 0; k <= N; k++)
        for (int m = 0; m < (1 << N); m++) mpz_init(WZ[k][m]);
    WD[0][0] = 1.0;
    WA[0][0] = 1.0;
    mpz_set_ui(WZ[0][0], 1);

    for (int c = 0; c < NC; c++) {
        char tag[4];
        int id, cell[MAXN];
        if (scanf("%3s %d", tag, &id) != 2 || strcmp(tag, "C") != 0) return 2;
        for (int r = 0; r < N; r++) {
            if (scanf("%d", &cell[r]) != 1) return 2;
            int found = -1;
            for (int a = 0; a < NI; a++) if (ivc[a] == cell[r]) found = a;
            if (found < 0) return 2;
            pos_iv[r] = found;
            pos_same[r] = (r > 0 && cell[r] == cell[r - 1]);
            if (r > 0 && cell[r] < cell[r - 1]) return 2;
        }
        for (int r = N - 1; r >= 0; r--)
            rem_in_group[r] = (r + 1 < N && pos_same[r + 1]) ? rem_in_group[r + 1] + 1 : 0;
        c_total = c_zero = c_pos = c_neg = c_fb = c_pruned = 0;
        have_neg = 0;
        exact_valid = 0;
        rec(0, -1);
        printf("CELL %d %llu %llu %llu %llu %llu %llu\n", id, c_total, c_zero, c_pos, c_neg, c_fb,
               c_pruned);
        if (have_neg) {
            printf("NEG %d", id);
            for (int r = 0; r < N; r++) printf(" %d", neg_J[r]);
            printf("\n");
        }
        fflush(stdout);
    }
    return 0;
}
