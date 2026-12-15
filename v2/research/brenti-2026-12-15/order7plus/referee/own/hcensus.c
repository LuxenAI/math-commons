/* Referee's own exact census for a (C) item (GMP integers only).
 * Input (stdin): n k0 N d P C
 *   n = mu-1 (vector length), k0 = n0-1 fixed columns, N variable columns, d = Bernstein degree,
 *   P = number of pieces, C = number of cells.
 *   then k0 columns of F, each n integers;
 *   then for p = 0..P-1, for j = 0..d: n integers (vector gamma^p_j);
 *   then C cells: N piece indices each (nondecreasing).
 * For each cell: enumerate J with j_r in 0..d, strictly increasing inside runs of equal piece index,
 * and compute det[F | gamma_{j_1} ... gamma_{j_N}] via progressive wedge products.  A zero wedge
 * prefix is exact, and all its completions are counted as zero.
 * Output: CELL idx total zero pos neg
 */
#include <stdio.h>
#include <stdlib.h>
#include <gmp.h>

static int n, k0, N, d, P, C;
static mpz_t F[16][16];
static mpz_t *G;            /* G[(p*(d+1)+j)*n + i] */
static int cell[64];
static mpz_t W[17][256];    /* W[level][mask] */
static int popc[256];
static unsigned long long tot, zer, pos, neg;
static long long binom[64][64];

static long long completions(int r, int jprev) {
    /* number of ways to fill positions r..N-1 given position r-1 used index jprev */
    long long cnt = 1;
    int i = r;
    while (i < N) {
        int g = i;
        while (g + 1 < N && cell[g + 1] == cell[i]) g++;
        int size = g - i + 1;
        if (i > 0 && cell[i] == cell[i - 1]) cnt *= binom[d - jprev][size];
        else cnt *= binom[d + 1][size];
        i = g + 1;
    }
    return cnt;
}

static int mlist[9][256], mcount[9];
static void wedge(int lev, mpz_t *v) {
    /* W[lev+1] = W[lev] ^ v ; W[lev] has popcount p = k0+lev */
    int p = k0 + lev;
    for (int u = 0; u < mcount[p + 1]; u++) {
        int S = mlist[p + 1][u];
        mpz_set_ui(W[lev + 1][S], 0);
        int t = 0;
        for (int s = 0; s < n; s++) {
            if (!(S >> s & 1)) continue;
            if (mpz_sgn(v[s]) && mpz_sgn(W[lev][S & ~(1 << s)])) {
                if (((p - t) & 1) == 0) mpz_addmul(W[lev + 1][S], W[lev][S & ~(1 << s)], v[s]);
                else mpz_submul(W[lev + 1][S], W[lev][S & ~(1 << s)], v[s]);
            }
            t++;
        }
    }
}

static int allzero(int lev) {
    int p = k0 + lev;
    for (int u = 0; u < mcount[p]; u++)
        if (mpz_sgn(W[lev][mlist[p][u]])) return 0;
    return 1;
}

static void dfs(int r, int jprev) {
    if (r == N) {
        int s = mpz_sgn(W[N][(1 << n) - 1]);
        tot++;
        if (s == 0) zer++; else if (s > 0) pos++; else neg++;
        return;
    }
    int jlo = (r > 0 && cell[r] == cell[r - 1]) ? jprev + 1 : 0;
    for (int j = jlo; j <= d; j++) {
        wedge(r, &G[((long)cell[r] * (d + 1) + j) * n]);
        if (r + 1 < N && allzero(r + 1)) {
            long long c = completions(r + 1, j);
            tot += c; zer += c;
            continue;
        }
        dfs(r + 1, j);
    }
}

int main(void) {
    for (int i = 0; i < 64; i++) { binom[i][0] = 1; for (int j = 1; j < 64; j++) binom[i][j] = i ? binom[i-1][j-1] + binom[i-1][j] : 0; }
    for (int S = 0; S < 256; S++) popc[S] = __builtin_popcount(S);
    if (scanf("%d %d %d %d %d %d", &n, &k0, &N, &d, &P, &C) != 6) return 2;
    if (n > 8 || k0 + N != n) return 3;
    for (int S = 0; S < (1 << n); S++) { int pc = popc[S]; mlist[pc][mcount[pc]++] = S; }
    for (int c = 0; c < k0; c++) for (int i = 0; i < n; i++) { mpz_init(F[c][i]); gmp_scanf("%Zd", F[c][i]); }
    G = malloc(sizeof(mpz_t) * (size_t)P * (d + 1) * n);
    for (long t = 0; t < (long)P * (d + 1) * n; t++) { mpz_init(G[t]); gmp_scanf("%Zd", G[t]); }
    for (int l = 0; l <= 16; l++) for (int S = 0; S < 256; S++) mpz_init(W[l][S]);
    /* level 0: F_1 ^ ... ^ F_k0 */
    mpz_set_ui(W[0][0], 1);
    {
        static mpz_t T[17][256];
        for (int l = 0; l <= 16; l++) for (int S = 0; S < 256; S++) mpz_init(T[l][S]);
        mpz_set_ui(T[0][0], 1);
        for (int c = 0; c < k0; c++) {
            for (int S = 0; S < (1 << n); S++) {
                if (popc[S] != c + 1) continue;
                mpz_set_ui(T[c + 1][S], 0);
                int t = 0;
                for (int s = 0; s < n; s++) {
                    if (!(S >> s & 1)) continue;
                    if (((c - t) & 1) == 0) mpz_addmul(T[c + 1][S], T[c][S & ~(1 << s)], F[c][s]);
                    else mpz_submul(T[c + 1][S], T[c][S & ~(1 << s)], F[c][s]);
                    t++;
                }
            }
        }
        for (int S = 0; S < 256; S++) mpz_set(W[0][S], T[k0][S]);
    }
    for (int ci = 0; ci < C; ci++) {
        for (int r = 0; r < N; r++) if (scanf("%d", &cell[r]) != 1) return 4;
        tot = zer = pos = neg = 0;
        dfs(0, -1);
        printf("CELL %d %llu %llu %llu %llu\n", ci, tot, zer, pos, neg);
        fflush(stdout);
    }
    return 0;
}
