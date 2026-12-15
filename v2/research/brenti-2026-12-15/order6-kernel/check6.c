/* Checker kernel: verify that every admissible Bernstein minor of one leaf pattern is >= 0.
   Written separately from the generator kernel minors.c.

   Enumeration: suffix recursion = Laplace expansion along the FIRST column.  Positions are
   added from l = m-1 down to 0; the state after positions l..m-1 is the vector of all k x k
   minors S[T] = det(rows T, columns l..m-1), k = m-l, T a k-subset of rows (bitmask).  Adding
   column x for position l-1 in front:
       S'[T'] = sum_{pos} (-1)^pos x[t_pos] S[T' \ t_pos]     (t_0 < t_1 < ... the rows of T').
   Constraint inside a group: if same[l] (interval l == interval l-1) then j_{l-1} < j_l.

   Arithmetic: x = w 2^-e (1+delta), |delta| <= 2^-53, |x| <= 1 (prepared by check6.py).
   Float value d^ and computed permanent P^ = per(|X|) by the same recursion on |x|.
   By the standard inner-product bound (sums of at most 6 products, 5 levels) plus input
   rounding, |d^ - det(w 2^-e)| <= 27u P^ (u = 2^-53) up to an absolute term < 2^-1000.
   thr = 2^-47 P^ + 2^-1000.  d^ > thr: positive.  d^ < -thr: NEGATIVE (failure).
   P^ == 0: structural zero (every Leibniz term has an exact zero factor; no underflow since
   nonzero |x| >= 2^-160).  Otherwise exact: residues mod R primes in (2^61, 2^62) with
   61 R >= 1 + sum_l HB_l (Hadamard), symmetric Garner digits, sign of the top nonzero digit.
*/
#include <stdint.h>
#include <string.h>

#define MM 6
#define NJ 16
#define RM 16

typedef uint64_t u64;
typedef unsigned __int128 u128;

typedef struct {
    int64_t total, pos_f, zero_s, zero_m, pos_m, neg, primes_used, maxR;
    int32_t fail, badJ[MM], err;
} CStats;

static int M_, D_;
static const double *X_, *XA_;
static const u64 *W_, *PR_, *INV_;
static const int32_t *HB_, *SAME_;
static CStats *S_;

/* subsets of {0..m-1} by size, as bitmask lists, and index lookup by mask */
static int nset[MM + 1], sets[MM + 1][32], idx_of[1 << MM];
static double ST[MM + 1][32][NJ], SP[MM + 1][32][NJ]; /* states indexed by #cols, subset, j of new col */
static double CUR[MM + 1][32], CURP[MM + 1][32];
static int jchoice[MM];
static u64 MS[MM + 1][RM][32];
static int mok[MM + 1];
static int64_t ways[MM + 1][NJ + 1];

#define Xv(l, t, j) X_[((l) * M_ + (t)) * NJ + (j)]
#define XAv(l, t, j) XA_[((l) * M_ + (t)) * NJ + (j)]
#define Wv(l, r, t, j) W_[(((l) * RM + (r)) * M_ + (t)) * NJ + (j)]

static u64 mm(u64 a, u64 b, u64 p) { return (u64)((u128)a * b % p); }

static void prep(int m) {
    for (int k = 0; k <= m; k++) nset[k] = 0;
    for (int mask = 0; mask < (1 << m); mask++) {
        int k = __builtin_popcount(mask);
        idx_of[mask] = nset[k];
        sets[k][nset[k]++] = mask;
    }
}

/* modular states for the suffix that has k columns (positions m-k..m-1) */
static void mod_ok(int k, int R) {
    if (mok[k] >= R) return;
    if (k == 0) { for (int r = 0; r < RM; r++) MS[0][r][0] = 1; mok[0] = RM; return; }
    mod_ok(k - 1, R);
    int l = M_ - k, j = jchoice[l];
    for (int r = mok[k]; r < R; r++) {
        u64 p = PR_[r];
        for (int q = 0; q < nset[k]; q++) {
            int T = sets[k][q], pos = 0;
            u64 acc = 0;
            for (int t = 0; t < M_; t++) {
                if (!(T >> t & 1)) continue;
                u64 v = mm(Wv(l, r, t, j), MS[k - 1][r][idx_of[T & ~(1 << t)]], p);
                if (pos & 1) acc = acc >= v ? acc - v : acc + p - v;
                else { acc += v; if (acc >= p) acc -= p; }
                pos++;
            }
            MS[k][r][q] = acc;
        }
    }
    mok[k] = R;
}

static int exact(int j0) { /* sign of the full minor with column j0 at position 0 */
    int hb = HB_[j0];
    for (int l = 1; l < M_; l++) hb += HB_[l * NJ + jchoice[l]];
    int R = (hb + 61) / 61; /* 61 R >= hb + 1 */
    if (R > RM) { S_->err = 1; return -2; }
    if (R > S_->maxR) S_->maxR = R;
    mod_ok(M_ - 1, R);
    int full = (1 << M_) - 1;
    int64_t dig[RM];
    int sg = 0;
    for (int i = 0; i < R; i++) {
        u64 p = PR_[i], acc = 0;
        int pos = 0;
        for (int t = 0; t < M_; t++) {
            u64 v = mm(Wv(0, i, t, j0), MS[M_ - 1][i][idx_of[full & ~(1 << t)]], p);
            if (pos & 1) acc = acc >= v ? acc - v : acc + p - v;
            else { acc += v; if (acc >= p) acc -= p; }
            pos++;
        }
        /* Garner step with symmetric digits */
        u64 x = acc;
        for (int q = 0; q < i; q++) {
            u64 dq = dig[q] < 0 ? (u64)(dig[q] + (int64_t)p) : (u64)dig[q];
            x = x >= dq ? x - dq : x + p - dq;
            x = mm(x, INV_[i * RM + q], p);
        }
        dig[i] = x > p / 2 ? (int64_t)x - (int64_t)p : (int64_t)x;
        if (dig[i]) sg = dig[i] > 0 ? 1 : -1;
    }
    S_->primes_used += R;
    return sg;
}

static void fail_at(int j0) {
    if (!S_->fail) {
        S_->fail = 1;
        S_->badJ[0] = j0;
        for (int l = 1; l < M_; l++) S_->badJ[l] = jchoice[l];
    }
}

/* add position l (0-based) in front of the suffix l+1..m-1 */
static void step(int l, int jnext) {
    if (l < 0 || l >= MM || S_->fail || S_->err) return;
    int k = M_ - l; /* columns after adding */
    for (int q = 0; q < nset[k]; q++) {
        int T = sets[k][q], pos = 0;
        double *o = ST[k][q], *op = SP[k][q];
        for (int j = 0; j < NJ; j++) { o[j] = 0.0; op[j] = 0.0; }
        for (int t = 0; t < M_; t++) {
            if (!(T >> t & 1)) continue;
            int si = idx_of[T & ~(1 << t)];
            double c = (pos & 1) ? -CUR[k - 1][si] : CUR[k - 1][si];
            double cp = CURP[k - 1][si];
            for (int j = 0; j < NJ; j++) { o[j] += c * Xv(l, t, j); op[j] += cp * XAv(l, t, j); }
            pos++;
        }
    }
    /* admissible j at position l: if same[l+1], need j < jnext */
    int hi = (l + 1 < M_ && SAME_[l + 1]) ? jnext - 1 : D_;
    if (l == 0) {
        for (int j = 0; j <= hi; j++) {
            S_->total++;
            double d = ST[k][0][j], P = SP[k][0][j];
            if (P == 0.0) { S_->zero_s++; continue; }
            double thr = P * 0x1p-47 + 0x1p-1000;
            if (d > thr) { S_->pos_f++; continue; }
            if (d < -thr) { S_->neg++; fail_at(j); return; }
            int s = exact(j);
            if (s == -2) return;
            if (s > 0) S_->pos_m++;
            else if (s == 0) S_->zero_m++;
            else { S_->neg++; fail_at(j); return; }
        }
        return;
    }
    for (int j = 0; j <= hi; j++) {
        int any = 0;
        for (int q = 0; q < nset[k]; q++) if (SP[k][q][j] != 0.0) { any = 1; break; }
        if (!any) { S_->total += ways[l][j]; S_->zero_s += ways[l][j]; continue; }
        for (int q = 0; q < nset[k]; q++) { CUR[k][q] = ST[k][q][j]; CURP[k][q] = SP[k][q][j]; }
        jchoice[l] = j;
        mok[k] = 0;
        step(l - 1, j);
        if (S_->fail || S_->err) return;
    }
}

/* 0: all minors >= 0; 1: a negative minor; 2: error */
int check_leaf(int m, int D, const double *X, const double *XA, const u64 *W, const int32_t *HB,
               const u64 *pr, const u64 *inv, const int32_t *same, CStats *st) {
    if (m < 1 || m > MM || D + 1 > NJ) return 2;
    M_ = m; D_ = D; X_ = X; XA_ = XA; W_ = W; HB_ = HB; PR_ = pr; INV_ = inv; SAME_ = same; S_ = st;
    memset(st, 0, sizeof(CStats));
    prep(m);
    /* ways[l][j] = number of admissible choices for positions 0..l-1 given j_l = j */
    for (int j = 0; j <= NJ; j++) ways[0][j] = 1;
    for (int l = 1; l <= m - 1; l++)
        for (int j = 0; j <= NJ; j++) {
            int hi = SAME_[l] ? j - 1 : D;
            int64_t s = 0;
            for (int i = 0; i <= hi && i <= D; i++) s += ways[l - 1][i];
            ways[l][j] = s;
        }
    CUR[0][0] = 1.0; CURP[0][0] = 1.0;
    for (int k = 0; k <= MM; k++) mok[k] = 0;
    step(m - 1, NJ + 1);
    if (st->err) return 2;
    return st->fail ? 1 : 0;
}
