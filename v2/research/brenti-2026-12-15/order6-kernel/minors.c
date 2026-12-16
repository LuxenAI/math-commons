/* Exact sign scan of all admissible Bernstein minors of one pattern (generator kernel).

   Pattern: positions l = 0..m-1, each with D+1 integer column vectors w^{(l)}_j in Z^m
   (Bernstein coefficient vectors of f = (M_a..M_{a+m-1}) on the l-th interval, primitive
   integer multiples).  same[l] = 1 iff interval l equals interval l-1 (same group); then the
   index tuple must satisfy j_l > j_{l-1}.  For every admissible tuple J we determine the exact
   sign of d_J = det[w^{(0)}_{j_0}, ..., w^{(m-1)}_{j_{m-1}}].

   Arithmetic.
   (1) Float filter.  Inputs x = w 2^-e (1+delta), |delta| <= u = 2^-53, |x| <= 1.  The m x m
       determinant is computed by the prefix (Laplace / exterior-power) recursion
          A_{k+1}[T] = sum_{pos} (-1)^{pos+k} A_k[T \ t_pos] x_k[t_pos],
       each sum evaluated left to right (with or without fma).  In parallel the same recursion
       on |x| with all signs + gives P = per(|X|) (computed, P^).  Standard inner-product error
       bounds give, for the exact scaled determinant d* = det(w 2^-e):
          |d^ - d*| <= 27 u P^   (plus an absolute underflow term < 2^-1000).
       We use thr = 2^-47 P^ + 2^-1000 (2^-47 = 64u).  d^ > thr  =>  d > 0;  d^ < -thr => d < 0.
       If P^ == 0 then every Leibniz term contains an exact zero entry (no underflow is possible
       since nonzero |x| >= 2^-150, checked by the caller), so d = 0 exactly ("structural").
   (2) Exact fallback for |d^| <= thr, P^ > 0: residues of d mod R primes p_i in (2^61, 2^62),
       R = ceil((HBsum + 1)/61) where HBsum = sum_l HB_l >= log2 prod ||w_l||_2 (Hadamard), so
       Q = prod p_i > 2^{61R} >= 2 |d|.  Garner's algorithm with symmetric digits gives the
       mixed-radix representation d = sum v_i P_i, |v_i| <= (p_i-1)/2, which is the symmetric
       residue of d mod Q, hence d itself.  sign(d) = sign of the last nonzero digit.

   Build: gcc -O3 -march=native -fno-fast-math -shared -fPIC -o libminors.so minors.c
*/
#include <stdint.h>
#include <string.h>
#include <math.h>

#define MAXM 6
#define NJ 16
#define RMAX 16
#define NSUB 20 /* max C(6,k) */

typedef uint64_t u64;
typedef unsigned __int128 u128;

typedef struct {
    int64_t nminors;       /* admissible minors classified */
    int64_t npos_float;    /* > 0 certified by the float filter */
    int64_t nneg_float;    /* < 0 certified by the float filter */
    int64_t nzero_struct;  /* = 0, structural (P^ == 0), including pruned subtrees */
    int64_t nzero_mod;     /* = 0 by multimodular evaluation */
    int64_t npos_mod;      /* > 0 by multimodular evaluation */
    int64_t nneg_mod;      /* < 0 by multimodular evaluation */
    int64_t nmodprimes;    /* total prime evaluations */
    int64_t maxR;          /* max primes needed */
    int32_t has_neg;
    int32_t negJ[MAXM];
    int32_t err;           /* 1: R > RMAX */
} Stats;

/* ---------- combinatorial tables (built per m) ---------- */
static int g_m = -1;
static int nsub[MAXM + 1];
static int submask[MAXM + 1][NSUB];
/* step k -> k+1: for T (index ti among size k+1), ent count k+1: (si, t, sign) */
static int tab_si[MAXM][NSUB][MAXM];
static int tab_t[MAXM][NSUB][MAXM];
static int tab_sg[MAXM][NSUB][MAXM];

static int popc(int x) { return __builtin_popcount(x); }

static void build_tables(int m) {
    if (g_m == m) return;
    g_m = m;
    /* subsets of size k in lexicographic order of sorted tuples (itertools.combinations) */
    for (int k = 0; k <= m; k++) {
        int cnt = 0;
        /* enumerate combinations lexicographically */
        int idx[MAXM + 1];
        for (int i = 0; i < k; i++) idx[i] = i;
        while (1) {
            int mask = 0;
            for (int i = 0; i < k; i++) mask |= 1 << idx[i];
            submask[k][cnt++] = mask;
            int i = k - 1;
            while (i >= 0 && idx[i] == m - k + i) i--;
            if (i < 0) break;
            idx[i]++;
            for (int r = i + 1; r < k; r++) idx[r] = idx[r - 1] + 1;
        }
        nsub[k] = cnt;
    }
    for (int k = 0; k < m; k++) {
        for (int ti = 0; ti < nsub[k + 1]; ti++) {
            int T = submask[k + 1][ti];
            int pos = 0;
            for (int t = 0; t < m; t++) {
                if (!(T >> t & 1)) continue;
                int S = T & ~(1 << t);
                int si = -1;
                for (int q = 0; q < nsub[k]; q++) if (submask[k][q] == S) si = q;
                tab_si[k][ti][pos] = si;
                tab_t[k][ti][pos] = t;
                tab_sg[k][ti][pos] = ((pos + k) & 1) ? -1 : 1;
                pos++;
            }
        }
    }
    (void)popc;
}

/* ---------- per-call context ---------- */
static int m_, D_;
static const double *X_;   /* [m][m][NJ] : position l, row t, index j */
static const double *XA_;
static const u64 *W_;      /* [m][RMAX][m][NJ] */
static const int32_t *HB_; /* [m][NJ] */
static const u64 *P_;      /* primes [RMAX] */
static const u64 *INV_;    /* [RMAX][RMAX] inv[i][k] = p_k^{-1} mod p_i */
static const int32_t *same_;
static int early_;
static int stop_;
static Stats *st_;

static double A[MAXM + 1][NSUB], PA[MAXM + 1][NSUB];
static double B[MAXM][NSUB][NJ] __attribute__((aligned(64)));
static double BP[MAXM][NSUB][NJ] __attribute__((aligned(64)));
static int jsel[MAXM];
static int64_t cnt[MAXM + 1][NJ + 1]; /* completions for positions k.. given j_{k-1} */
static u64 MA[MAXM + 1][RMAX][NSUB];
static int mvalid[MAXM + 1];

#define XL(l, t, j) X_[((l) * m_ + (t)) * NJ + (j)]
#define XAL(l, t, j) XA_[((l) * m_ + (t)) * NJ + (j)]
#define WL(l, r, t, j) W_[(((l) * RMAX + (r)) * m_ + (t)) * NJ + (j)]

static inline u64 mulmod(u64 a, u64 b, u64 p) { return (u64)(((u128)a * b) % p); }
static inline u64 addmod(u64 a, u64 b, u64 p) { u64 s = a + b; return s >= p ? s - p : s; }
static inline u64 submod(u64 a, u64 b, u64 p) { return a >= b ? a - b : a + p - b; }

/* make modular prefix states of level k valid for primes 0..R-1 */
static void ensure_mod(int k, int R) {
    if (mvalid[k] >= R) return;
    if (k == 0) {
        for (int r = 0; r < RMAX; r++) MA[0][r][0] = 1;
        mvalid[0] = RMAX;
        return;
    }
    ensure_mod(k - 1, R);
    int j = jsel[k - 1];
    for (int r = mvalid[k]; r < R; r++) {
        u64 p = P_[r];
        for (int ti = 0; ti < nsub[k]; ti++) {
            u64 s = 0;
            for (int pos = 0; pos < k; pos++) {
                u64 term = mulmod(MA[k - 1][r][tab_si[k - 1][ti][pos]], WL(k - 1, r, tab_t[k - 1][ti][pos], j), p);
                s = tab_sg[k - 1][ti][pos] > 0 ? addmod(s, term, p) : submod(s, term, p);
            }
            MA[k][r][ti] = s;
        }
    }
    mvalid[k] = R;
}

/* exact sign of the minor (jsel[0..m-2], j) ; returns -1, 0, +1 ; -2 on error */
static int exact_sign(int j) {
    int k = m_ - 1;
    int hbs = HB_[k * NJ + j];
    for (int l = 0; l < k; l++) hbs += HB_[l * NJ + jsel[l]];
    int R = (hbs + 1 + 60) / 61;
    if (R < 1) R = 1;
    if (R > RMAX) { st_->err = 1; return -2; }
    if (R > st_->maxR) st_->maxR = R;
    ensure_mod(k, R);
    u64 res[RMAX];
    for (int r = 0; r < R; r++) {
        u64 p = P_[r];
        u64 s = 0;
        for (int pos = 0; pos < m_; pos++) {
            u64 term = mulmod(MA[k][r][tab_si[k][0][pos]], WL(k, r, tab_t[k][0][pos], j), p);
            s = tab_sg[k][0][pos] > 0 ? addmod(s, term, p) : submod(s, term, p);
        }
        res[r] = s;
    }
    st_->nmodprimes += R;
    /* Garner with symmetric digits */
    int64_t v[RMAX];
    int sign = 0;
    for (int i = 0; i < R; i++) {
        u64 p = P_[i];
        u64 x = res[i];
        for (int q = 0; q < i; q++) {
            u64 vq = v[q] >= 0 ? (u64)v[q] : (u64)(v[q] + (int64_t)p);
            x = mulmod(submod(x, vq, p), INV_[i * RMAX + q], p);
        }
        int64_t vi = x > p / 2 ? (int64_t)x - (int64_t)p : (int64_t)x;
        v[i] = vi;
        if (vi > 0) sign = 1;
        else if (vi < 0) sign = -1;
    }
    return sign;
}

static void record_neg(int j) {
    if (!st_->has_neg) {
        st_->has_neg = 1;
        for (int l = 0; l < m_ - 1; l++) st_->negJ[l] = jsel[l];
        st_->negJ[m_ - 1] = j;
    }
    if (early_) stop_ = 1;
}

static void level(int k, int jprev) {
    if (k < 0 || k >= MAXM) { st_->err = 2; stop_ = 1; return; }
    const int m = m_;
    const int nT = nsub[k + 1];
    /* children states for all j at once */
    for (int ti = 0; ti < nT; ti++) {
        double *b = B[k][ti], *bp = BP[k][ti];
        for (int j = 0; j < NJ; j++) { b[j] = 0.0; bp[j] = 0.0; }
        for (int pos = 0; pos <= k; pos++) {
            int si = tab_si[k][ti][pos], t = tab_t[k][ti][pos];
            double a = tab_sg[k][ti][pos] > 0 ? A[k][si] : -A[k][si];
            double pa = PA[k][si];
            const double *x = &XL(k, t, 0), *xa = &XAL(k, t, 0);
            for (int j = 0; j < NJ; j++) { b[j] += a * x[j]; bp[j] += pa * xa[j]; }
        }
    }
    int lo = (k > 0 && same_[k]) ? jprev + 1 : 0;
    if (k == m - 1) {
        const double *d = B[k][0], *pp = BP[k][0];
        for (int j = lo; j <= D_; j++) {
            st_->nminors++;
            double P = pp[j];
            if (P == 0.0) { st_->nzero_struct++; continue; }
            double thr = P * 0x1p-47 + 0x1p-1000;
            if (d[j] > thr) { st_->npos_float++; continue; }
            if (d[j] < -thr) { st_->nneg_float++; record_neg(j); if (stop_) return; continue; }
            int s = exact_sign(j);
            if (s == -2) { stop_ = 1; return; }
            if (s > 0) st_->npos_mod++;
            else if (s == 0) st_->nzero_mod++;
            else { st_->nneg_mod++; record_neg(j); if (stop_) return; }
        }
        return;
    }
    for (int j = lo; j <= D_; j++) {
        int nz = 0;
        for (int ti = 0; ti < nT; ti++) if (BP[k][ti][j] != 0.0) { nz = 1; break; }
        if (!nz) { /* every completion is structurally zero */
            st_->nminors += cnt[k + 1][j];
            st_->nzero_struct += cnt[k + 1][j];
            continue;
        }
        for (int ti = 0; ti < nT; ti++) { A[k + 1][ti] = B[k][ti][j]; PA[k + 1][ti] = BP[k][ti][j]; }
        jsel[k] = j;
        mvalid[k + 1] = 0;
        level(k + 1, j);
        if (stop_) return;
    }
}

/* returns 0: all minors >= 0 ; 1: a negative minor found ; 2: error */
int scan_pattern(int m, int D, const double *X, const double *XA, const u64 *W, const int32_t *HB,
                 const u64 *primes, const u64 *inv, const int32_t *same, int early_exit, Stats *st,
                 int64_t *expected) {
    if (m < 1 || m > MAXM || D + 1 > NJ) return 2;
    build_tables(m);
    m_ = m; D_ = D; X_ = X; XA_ = XA; W_ = W; HB_ = HB; P_ = primes; INV_ = inv; same_ = same;
    early_ = early_exit; stop_ = 0; st_ = st;
    memset(st, 0, sizeof(Stats));
    /* completion counts */
    for (int j = 0; j <= NJ; j++) cnt[m][j] = 1;
    for (int k = m - 1; k >= 0; k--) {
        for (int jp = 0; jp <= NJ; jp++) {
            int lo = (k > 0 && same[k]) ? jp + 1 : 0;
            int64_t s = 0;
            for (int j = lo; j <= D; j++) s += cnt[k + 1][j];
            cnt[k][jp] = s;
        }
    }
    *expected = cnt[0][0];
    A[0][0] = 1.0; PA[0][0] = 1.0;
    mvalid[0] = 0;
    for (int k = 1; k <= MAXM; k++) mvalid[k] = 0;
    level(0, -1);
    if (st->err) return 2;
    return st->has_neg ? 1 : 0;
}
