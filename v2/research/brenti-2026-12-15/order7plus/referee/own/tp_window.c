/* Referee check 2: every minor of order r of (E(a,b))_{0<=a,b<n} (n = r+7, indices <= r+6) is
 * > 0 if admissible (b_s <= a_s for all s) and == 0 otherwise.
 * Exact: GMP integers.  Method: depth-first over increasing row prefixes; at depth k we hold all
 * k x k minors [a_1..a_k | S] for every k-subset S of columns, computed by Laplace expansion along
 * the last row from depth k-1.  E is built from the recurrence L0 (fits in 64 bits for n <= 17).
 * Usage: tp_window r [n]   (default n = r+7)
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <gmp.h>

static int r, n;
static unsigned long long Emat[32][32];
static int *masks[33];      /* masks with popcount k */
static int nmask[33];
static mpz_t *lev[33];      /* lev[k][mask] */
static int rows[33];
static unsigned long long cnt_adm = 0, cnt_inadm = 0, bad = 0, cnt_total = 0;
static mpz_t tmp, checksum;

static void build_E(void) {
    memset(Emat, 0, sizeof Emat);
    Emat[0][0] = 1;
    for (int a = 1; a < 32; a++)
        for (int b = 0; b <= a; b++) {
            unsigned long long v = 0;
            v += (unsigned long long)(b + 1) * Emat[a - 1][b];
            if (b >= 1) v += (unsigned long long)(a - b + 1) * Emat[a - 1][b - 1];
            Emat[a][b] = v;
        }
}

static void dfs(int k, int lastrow) {
    /* lev[k] holds minors for rows[0..k-1] */
    if (k == r) {
        for (int t = 0; t < nmask[r]; t++) {
            int S = masks[r][t];
            int cols[33], c = 0;
            for (int j = 0; j < n; j++) if (S >> j & 1) cols[c++] = j;
            int adm = 1;
            for (int s = 0; s < r; s++) if (cols[s] > rows[s]) { adm = 0; break; }
            int sg = mpz_sgn(lev[r][S]);
            mpz_add(checksum, checksum, lev[r][S]);
            cnt_total++;
            if (adm) { cnt_adm++; if (sg <= 0) { bad++; if (bad < 10) { fprintf(stderr, "BAD admissible minor sign %d rows", sg); for (int s=0;s<r;s++) fprintf(stderr," %d",rows[s]); fprintf(stderr," cols"); for(int s=0;s<r;s++) fprintf(stderr," %d",cols[s]); fprintf(stderr,"\n"); } } }
            else { cnt_inadm++; if (sg != 0) { bad++; if (bad < 10) fprintf(stderr, "BAD inadmissible nonzero\n"); } }
        }
        return;
    }
    for (int a = lastrow + 1; a <= n - (r - k); a++) {
        rows[k] = a;
        /* level k+1 from level k, expanding along last row (index k) */
        for (int t = 0; t < nmask[k + 1]; t++) {
            int S = masks[k + 1][t];
            mpz_set_ui(lev[k + 1][S], 0);
            int pos = 0;
            for (int j = 0; j < n; j++) {
                if (!(S >> j & 1)) continue;
                unsigned long long e = Emat[a][j];
                if (e) {
                    mpz_t *src = &lev[k][S & ~(1 << j)];
                    if (((k + pos) & 1) == 0) mpz_addmul_ui(lev[k + 1][S], *src, e);
                    else mpz_submul_ui(lev[k + 1][S], *src, e);
                }
                pos++;
            }
        }
        dfs(k + 1, a);
    }
}

int main(int argc, char **argv) {
    r = atoi(argv[1]);
    n = argc > 2 ? atoi(argv[2]) : r + 7;
    if (n > 20 || r > n) return 2;
    build_E();
    if (argc > 3) { int pa = atoi(argv[3]), pb = atoi(argv[4]); long long dv = atoll(argv[5]); Emat[pa][pb] = (unsigned long long)((long long)Emat[pa][pb] + dv); fprintf(stderr, "CONTROL: E[%d][%d] perturbed by %lld\n", pa, pb, dv); }
    /* sanity: E row 4 = 1 26 66 26 1 */
    if (!(Emat[4][0]==1 && Emat[4][1]==26 && Emat[4][2]==66 && Emat[4][3]==26 && Emat[4][4]==1)) return 3;
    int N = 1 << n;
    for (int k = 0; k <= r; k++) {
        masks[k] = malloc(sizeof(int) * N); nmask[k] = 0;
        lev[k] = malloc(sizeof(mpz_t) * N);
    }
    for (int S = 0; S < N; S++) {
        int pc = __builtin_popcount(S);
        if (pc <= r) masks[pc][nmask[pc]++] = S;
    }
    for (int k = 0; k <= r; k++)
        for (int t = 0; t < nmask[k]; t++) mpz_init(lev[k][masks[k][t]]);
    mpz_init(tmp); mpz_init(checksum);
    mpz_set_ui(lev[0][0], 1);
    dfs(0, -1);
    printf("order %d, indices 0..%d: %llu minors (%llu admissible, %llu inadmissible); violations %llu\n",
           r, n - 1, cnt_total, cnt_adm, cnt_inadm, bad);
    gmp_printf("checksum (sum of all order-%d minors) %Zd\n", r, checksum);
    return bad ? 1 : 0;
}
