/*
 * kcheck.c -- independent exact checker for order-kernel certificates
 *   K_{m,a}(s) = det[ M_{a+i}(s_l) ]_{0<=i,l<m} >= 0  for real s_0 < ... < s_{m-1}.
 *
 * Written from the statement and the certificate format only (see VERIFIER.md).
 * All arithmetic is exact: GMP (mpz/mpq) for derivations and tests, and
 * fixed-width two's-complement integers (arithmetic in Z / 2^{64W} Z) for the bulk
 * minor sweep, used only under the proven bound |k-minor| <= k! 2^{bk} < 2^{64W-1}
 * (b = max bit length of the integer entries at the leaf).  When the bound cannot be
 * met with W <= 8 the leaf is swept with GMP instead.
 *
 * Usage:
 *   kcheck CERT.json|- --m M --a A [--part P/NP] [--tops t1,t2,...] [--maxfail N]
 *          [--selftest SEED] [--nosweep]
 * Exit status: 0 all checks passed, 1 some check failed, 2 usage / IO error.
 */
#include <gmp.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>

typedef uint64_t u64;
typedef int64_t i64;
typedef unsigned __int128 u128;

#define MAXM 7
#define MAXDEG 24
#define MAXQ (MAXDEG + 1)
#define MAXW 8
#define MAXDEPTH 40

static int M, A, DD, QMAX; /* m, a, D = a+m-2, QMAX = a+m-1 */
static int QB;            /* pieces are built for orders 1..QB = max(QMAX, 14) */
static int n_fail = 0;

static void check_line(const char *id, int ok, const char *fmt, ...)
    __attribute__((format(printf, 3, 4)));
#include <stdarg.h>
static void check_line(const char *id, int ok, const char *fmt, ...) {
  va_list ap;
  va_start(ap, fmt);
  printf("CHECK %-4s %s : ", id, ok ? "PASS" : "FAIL");
  vprintf(fmt, ap);
  printf("\n");
  fflush(stdout);
  va_end(ap);
  if (!ok) n_fail++;
}
static void die(const char *msg) {
  printf("CHECK C0   FAIL : %s\n", msg);
  printf("REJECTED\n");
  exit(1);
}

/* ============================ minimal strict JSON ============================ */
enum { JNULL, JTRUE, JFALSE, JINT, JNUM, JSTR, JARR, JOBJ };
typedef struct JV {
  int t;
  long long iv;
  size_t n, cap;
  struct JV **a; /* array items or object values */
  char **k;      /* object keys */
} JV;
static const char *JP, *JE, *JB;
static char jerr[256];
static int jfail(const char *m) {
  snprintf(jerr, sizeof jerr, "JSON error at offset %ld: %s", (long)(JP - JB), m);
  return 0;
}
static void jws(void) {
  while (JP < JE && (*JP == ' ' || *JP == '\n' || *JP == '\r' || *JP == '\t')) JP++;
}
static JV *jnew(int t) {
  JV *v = calloc(1, sizeof(JV));
  if (!v) { fprintf(stderr, "oom\n"); exit(2); }
  v->t = t;
  return v;
}
static void jpush(JV *v, JV *it, char *key) {
  if (v->n == v->cap) {
    v->cap = v->cap ? 2 * v->cap : 8;
    v->a = realloc(v->a, v->cap * sizeof(JV *));
    if (v->t == JOBJ) v->k = realloc(v->k, v->cap * sizeof(char *));
  }
  if (v->t == JOBJ) v->k[v->n] = key;
  v->a[v->n++] = it;
}
static char *jstring(void) { /* JP at opening quote */
  if (JP >= JE || *JP != '"') return NULL;
  JP++;
  size_t cap = 16, n = 0;
  char *s = malloc(cap);
  while (JP < JE && *JP != '"') {
    char ch = *JP++;
    if ((unsigned char)ch < 0x20) { free(s); return NULL; }
    if (ch == '\\') {
      if (JP >= JE) { free(s); return NULL; }
      char e = *JP++;
      switch (e) {
        case '"': case '\\': case '/': ch = e; break;
        case 'b': ch = '\b'; break; case 'f': ch = '\f'; break;
        case 'n': ch = '\n'; break; case 'r': ch = '\r'; break;
        case 't': ch = '\t'; break;
        case 'u':
          for (int q = 0; q < 4; q++) {
            if (JP >= JE || !strchr("0123456789abcdefABCDEF", *JP)) { free(s); return NULL; }
            JP++;
          }
          ch = '?';
          break;
        default: free(s); return NULL;
      }
    }
    if (n + 2 > cap) { cap *= 2; s = realloc(s, cap); }
    s[n++] = ch;
  }
  if (JP >= JE) { free(s); return NULL; }
  JP++;
  s[n] = 0;
  return s;
}
static JV *jvalue(int depth);
static JV *jvalue(int depth) {
  if (depth > 64) { jfail("nesting too deep"); return NULL; }
  jws();
  if (JP >= JE) { jfail("unexpected end"); return NULL; }
  char ch = *JP;
  if (ch == '{') {
    JP++;
    JV *v = jnew(JOBJ);
    jws();
    if (JP < JE && *JP == '}') { JP++; return v; }
    for (;;) {
      jws();
      char *key = jstring();
      if (!key) { jfail("bad key"); return NULL; }
      for (size_t q = 0; q < v->n; q++)
        if (!strcmp(v->k[q], key)) { jfail("duplicate key"); return NULL; }
      jws();
      if (JP >= JE || *JP != ':') { jfail("expected ':'"); return NULL; }
      JP++;
      JV *it = jvalue(depth + 1);
      if (!it) return NULL;
      jpush(v, it, key);
      jws();
      if (JP < JE && *JP == ',') { JP++; continue; }
      if (JP < JE && *JP == '}') { JP++; return v; }
      jfail("expected ',' or '}'");
      return NULL;
    }
  }
  if (ch == '[') {
    JP++;
    JV *v = jnew(JARR);
    jws();
    if (JP < JE && *JP == ']') { JP++; return v; }
    for (;;) {
      JV *it = jvalue(depth + 1);
      if (!it) return NULL;
      jpush(v, it, NULL);
      jws();
      if (JP < JE && *JP == ',') { JP++; continue; }
      if (JP < JE && *JP == ']') { JP++; return v; }
      jfail("expected ',' or ']'");
      return NULL;
    }
  }
  if (ch == '"') {
    char *s = jstring();
    if (!s) { jfail("bad string"); return NULL; }
    free(s);
    return jnew(JSTR);
  }
  if (JE - JP >= 4 && !strncmp(JP, "true", 4)) { JP += 4; return jnew(JTRUE); }
  if (JE - JP >= 5 && !strncmp(JP, "false", 5)) { JP += 5; return jnew(JFALSE); }
  if (JE - JP >= 4 && !strncmp(JP, "null", 4)) { JP += 4; return jnew(JNULL); }
  if (ch == '-' || (ch >= '0' && ch <= '9')) {
    const char *st = JP;
    int neg = 0;
    if (*JP == '-') { neg = 1; JP++; }
    if (JP >= JE || *JP < '0' || *JP > '9') { jfail("bad number"); return NULL; }
    if (*JP == '0' && JP + 1 < JE && JP[1] >= '0' && JP[1] <= '9') { jfail("leading zero"); return NULL; }
    long long x = 0;
    int nd = 0;
    while (JP < JE && *JP >= '0' && *JP <= '9') {
      if (nd < 18) x = 10 * x + (*JP - '0');
      nd++;
      JP++;
    }
    int isint = 1;
    if (JP < JE && *JP == '.') {
      isint = 0; JP++;
      if (JP >= JE || *JP < '0' || *JP > '9') { jfail("bad fraction"); return NULL; }
      while (JP < JE && *JP >= '0' && *JP <= '9') JP++;
    }
    if (JP < JE && (*JP == 'e' || *JP == 'E')) {
      isint = 0; JP++;
      if (JP < JE && (*JP == '+' || *JP == '-')) JP++;
      if (JP >= JE || *JP < '0' || *JP > '9') { jfail("bad exponent"); return NULL; }
      while (JP < JE && *JP >= '0' && *JP <= '9') JP++;
    }
    (void)st;
    if (isint && nd <= 18) {
      JV *v = jnew(JINT);
      v->iv = neg ? -x : x;
      return v;
    }
    return jnew(JNUM); /* non-integer or huge: never accepted where an int is required */
  }
  jfail("unexpected character");
  return NULL;
}
static JV *jget(JV *o, const char *key) {
  for (size_t q = 0; q < o->n; q++)
    if (!strcmp(o->k[q], key)) return o->a[q];
  return NULL;
}

/* ============================ B-spline pieces ============================ */
/* PC[q][c][k]: M_q(c+u) = sum_k PC[q][c][k] u^k for u in [0,1), 0 <= c < q; zero otherwise. */
static mpq_t PC[MAXQ + 1][MAXQ + 1][MAXQ + 1];
static mpz_t BIN[64][64];

static void build_binom(void) {
  for (int n = 0; n < 64; n++)
    for (int k = 0; k < 64; k++) {
      mpz_init(BIN[n][k]);
      if (k == 0 || k == n) mpz_set_ui(BIN[n][k], 1);
      else if (k < n) mpz_add(BIN[n][k], BIN[n - 1][k - 1], BIN[n - 1][k]);
    }
}

/* Recursion from the convolution definition M_{q+1}(x) = int_{x-1}^{x} M_q(y) dy:
 * for x = c+u,  M_{q+1}(x) = int_u^1 P_{q,c-1}(v) dv + int_0^u P_{q,c}(v) dv. */
static void build_pieces(void) {
  for (int q = 0; q <= MAXQ; q++)
    for (int c = 0; c <= MAXQ; c++)
      for (int k = 0; k <= MAXQ; k++) mpq_init(PC[q][c][k]);
  mpq_set_ui(PC[1][0][0], 1, 1);
  mpq_t t, d;
  mpq_inits(t, d, NULL);
  for (int q = 1; q < QB; q++) {
    for (int c = 0; c <= q; c++) {
      /* constant term: A_{q,c-1}(1) = sum_k PC[q][c-1][k]/(k+1) */
      mpq_set_ui(PC[q + 1][c][0], 0, 1);
      if (c - 1 >= 0 && c - 1 < q)
        for (int k = 0; k < q; k++) {
          mpq_set_ui(d, 1, k + 1);
          mpq_mul(t, PC[q][c - 1][k], d);
          mpq_add(PC[q + 1][c][0], PC[q + 1][c][0], t);
        }
      /* u^k, k>=1: (PC[q][c][k-1] - PC[q][c-1][k-1]) / k */
      for (int k = 1; k <= q; k++) {
        mpq_set_ui(t, 0, 1);
        if (c < q) mpq_add(t, t, PC[q][c][k - 1]);
        if (c - 1 >= 0 && c - 1 < q) mpq_sub(t, t, PC[q][c - 1][k - 1]);
        mpq_set_ui(d, 1, k);
        mpq_mul(PC[q + 1][c][k], t, d);
      }
    }
  }
  mpq_clears(t, d, NULL);
#ifdef MUT_PIECE
  { mpq_t e; mpq_init(e); mpq_set_ui(e, 1, 1000000); mpq_add(PC[A + 3][4][2], PC[A + 3][4][2], e); mpq_clear(e); }
#endif
}

/* M_q(x) from the pieces */
static void eval_pieces(mpq_t r, int q, const mpq_t x) {
  mpz_t fl;
  mpz_init(fl);
  mpz_fdiv_q(fl, mpq_numref(x), mpq_denref(x));
  mpq_set_ui(r, 0, 1);
  if (mpz_sgn(fl) >= 0 && mpz_cmp_si(fl, q) < 0) {
    int c = (int)mpz_get_si(fl);
    mpq_t u;
    mpq_init(u);
    mpq_set_z(u, fl);
    mpq_sub(u, x, u);
    for (int k = q - 1; k >= 0; k--) {
      mpq_mul(r, r, u);
      mpq_add(r, r, PC[q][c][k]);
    }
    mpq_clear(u);
  }
  mpz_clear(fl);
}
/* M_q(x) from the truncated-power formula (independent): q >= 2 */
static void eval_tp(mpq_t r, int q, const mpq_t x) {
  mpq_t s, y, p, b;
  mpq_inits(s, y, p, b, NULL);
  for (int k = 0; k <= q; k++) {
    mpq_set_si(y, k, 1);
    mpq_sub(y, x, y);
    if (mpq_sgn(y) <= 0) continue;
    mpq_set_ui(p, 1, 1);
    for (int e = 0; e < q - 1; e++) mpq_mul(p, p, y);
    mpq_set_z(b, BIN[q][k]);
    mpq_mul(p, p, b);
    if (k & 1) mpq_sub(s, s, p);
    else mpq_add(s, s, p);
  }
  mpz_t f;
  mpz_init(f);
  mpz_fac_ui(f, q - 1);
  mpq_set_z(b, f);
  mpq_div(r, s, b);
  mpz_clear(f);
  mpq_clears(s, y, p, b, NULL);
}

/* ============================ intervals and columns ============================ */
typedef struct {
  int c, e;
  long u;
} Iv;
static int iv_eq(Iv x, Iv y) { return x.c == y.c && x.e == y.e && x.u == y.u; }

typedef struct {
  Iv iv;
  mpz_t Ez[MAXM][MAXDEG + 1]; /* integer entries E[i][j] = gam_j * beta[i][j] */
  mpq_t gam[MAXDEG + 1];       /* positive column scale */
  u64 absv[MAXDEG + 1][MAXM];
  signed char sg[MAXDEG + 1][MAXM];
  int colnz[MAXDEG + 1];
  int bits;   /* max bit length of |E| */
  int nneg;   /* number of negative entries (informational) */
} Ival;
static Ival *IVS = NULL;
static int NIV = 0, CAPIV = 0;

/* beta[i][j]: M_{a+i}(lam + h t) = sum_j beta[i][j] t^j (1-t)^{D-j},
 * lam = c + u/2^e, h = 2^-e. */
static void ival_beta(Iv iv, mpq_t beta[MAXM][MAXDEG + 1]) {
  mpq_t v0, h, alpha[MAXDEG + 1], t, pw0[MAXQ + 1], pwh[MAXQ + 1], bq;
  mpq_inits(v0, h, t, bq, NULL);
  for (int r = 0; r <= MAXDEG; r++) mpq_init(alpha[r]);
  for (int r = 0; r <= MAXQ; r++) { mpq_init(pw0[r]); mpq_init(pwh[r]); }
  mpz_t den;
  mpz_init(den);
  mpz_ui_pow_ui(den, 2, iv.e);
  mpq_set_ui(v0, 0, 1);
  mpz_set_si(mpq_numref(v0), iv.u);
  mpz_set(mpq_denref(v0), den);
  mpq_canonicalize(v0);
  mpq_set_ui(h, 1, 1);
  mpz_set(mpq_denref(h), den);
  mpq_canonicalize(h);
  mpq_set_ui(pw0[0], 1, 1);
  mpq_set_ui(pwh[0], 1, 1);
  for (int r = 1; r <= MAXQ; r++) { mpq_mul(pw0[r], pw0[r - 1], v0); mpq_mul(pwh[r], pwh[r - 1], h); }
  for (int i = 0; i < M; i++) {
    int q = A + i;
    for (int r = 0; r <= DD; r++) mpq_set_ui(alpha[r], 0, 1);
    if (iv.c >= 0 && iv.c < q) {
      /* P(v0 + h t) = sum_k P_k sum_r C(k,r) v0^{k-r} h^r t^r */
      for (int k = 0; k < q; k++)
        for (int r = 0; r <= k; r++) {
          mpq_mul(t, PC[q][iv.c][k], pw0[k - r]);
          mpq_mul(t, t, pwh[r]);
          mpq_set_z(bq, BIN[k][r]);
          mpq_mul(t, t, bq);
          mpq_add(alpha[r], alpha[r], t);
        }
    }
    /* t^r = sum_{j>=r} C(D-r, j-r) t^j (1-t)^{D-j} */
    for (int j = 0; j <= DD; j++) {
      mpq_set_ui(beta[i][j], 0, 1);
      for (int r = 0; r <= j; r++) {
        mpq_set_z(bq, BIN[DD - r][j - r]);
        mpq_mul(t, alpha[r], bq);
        mpq_add(beta[i][j], beta[i][j], t);
      }
    }
  }
  mpz_clear(den);
  mpq_clears(v0, h, t, bq, NULL);
  for (int r = 0; r <= MAXDEG; r++) mpq_clear(alpha[r]);
  for (int r = 0; r <= MAXQ; r++) { mpq_clear(pw0[r]); mpq_clear(pwh[r]); }
}

static int get_ival(Iv iv) {
  for (int q = 0; q < NIV; q++)
    if (iv_eq(IVS[q].iv, iv)) return q;
  if (NIV == CAPIV) {
    CAPIV = CAPIV ? 2 * CAPIV : 64;
    IVS = realloc(IVS, (size_t)CAPIV * sizeof(Ival));
  }
  Ival *I = &IVS[NIV];
  memset(I, 0, sizeof(Ival));
  I->iv = iv;
  mpq_t beta[MAXM][MAXDEG + 1];
  for (int i = 0; i < MAXM; i++)
    for (int j = 0; j <= MAXDEG; j++) { mpq_init(beta[i][j]); mpz_init(I->Ez[i][j]); }
  ival_beta(iv, beta);
  mpz_t L, g, tz;
  mpz_inits(L, g, tz, NULL);
  I->bits = 0;
  I->nneg = 0;
  for (int j = 0; j <= DD; j++) {
    mpq_init(I->gam[j]);
    mpz_set_ui(L, 1);
    for (int i = 0; i < M; i++) mpz_lcm(L, L, mpq_denref(beta[i][j]));
    mpz_set_ui(g, 0);
    for (int i = 0; i < M; i++) {
      mpz_divexact(tz, L, mpq_denref(beta[i][j]));
      mpz_mul(I->Ez[i][j], tz, mpq_numref(beta[i][j]));
      mpz_gcd(g, g, I->Ez[i][j]);
    }
    if (mpz_sgn(g) == 0) {
      mpq_set_ui(I->gam[j], 1, 1);
      I->colnz[j] = 0;
    } else {
      for (int i = 0; i < M; i++) mpz_divexact(I->Ez[i][j], I->Ez[i][j], g);
      mpq_set_num(I->gam[j], L);
      mpq_set_den(I->gam[j], g);
      mpq_canonicalize(I->gam[j]);
      I->colnz[j] = 1;
    }
    for (int i = 0; i < M; i++) {
      int s = mpz_sgn(I->Ez[i][j]);
      I->sg[j][i] = (signed char)s;
      if (s < 0) I->nneg++;
      int b = s ? (int)mpz_sizeinbase(I->Ez[i][j], 2) : 0;
      if (b > I->bits) I->bits = b;
      if (b <= 64) {
        mpz_abs(tz, I->Ez[i][j]);
        I->absv[j][i] = (u64)mpz_getlimbn(tz, 0);
      } else
        I->absv[j][i] = 0; /* never used: such a leaf goes to the GMP path */
    }
  }
  for (int i = 0; i < MAXM; i++)
    for (int j = 0; j <= MAXDEG; j++) mpq_clear(beta[i][j]);
  mpz_clears(L, g, tz, NULL);
  return NIV++;
}

/* ============================ row-subset tables ============================ */
static int NK[MAXM + 1];
static int MIDX[1 << MAXM];
static int TROW[MAXM + 1][40][MAXM], TSUB[MAXM + 1][40][MAXM], TSGN[MAXM + 1][40][MAXM];
static void build_tables(void) {
  for (int k = 0; k <= M; k++) NK[k] = 0;
  for (int mask = 0; mask < (1 << M); mask++) {
    int k = __builtin_popcount(mask);
    MIDX[mask] = NK[k]++;
  }
  for (int mask = 0; mask < (1 << M); mask++) {
    int k = __builtin_popcount(mask);
    if (!k) continue;
    int idx = MIDX[mask], t = 0, pos = 0;
    for (int i = 0; i < M; i++)
      if (mask >> i & 1) {
        TROW[k][idx][t] = i;
        TSUB[k][idx][t] = MIDX[mask ^ (1 << i)];
        TSGN[k][idx][t] = ((pos + k - 1) & 1) ? -1 : 1; /* cofactor along the last column */
#ifdef MUT_SIGN
        if (k == M && t == 2) TSGN[k][idx][t] = -TSGN[k][idx][t];
#endif
        t++;
        pos++;
      }
  }
}

/* ============================ leaves ============================ */
typedef struct {
  int ivi[MAXM];   /* interval index per position */
  int first[MAXM]; /* position starts its group */
  int rem[MAXM];   /* positions after this one in the same group */
  int grp[MAXM];
  int ng, gsize[MAXM];
  u64 suffix[MAXM + 1]; /* prod_{g' >= g} C(D+1, r_g') */
  u64 nminors;
} Leaf;

static u64 binu(int n, int k) {
  if (k < 0 || k > n) return 0;
  return mpz_get_ui(BIN[n][k]);
}
static void leaf_setup(Leaf *L, const Iv *pat) {
  memset(L, 0, sizeof(Leaf));
  int g = -1;
  for (int l = 0; l < M; l++) {
    L->ivi[l] = get_ival(pat[l]);
    if (l == 0 || !iv_eq(pat[l], pat[l - 1])) { g++; L->first[l] = 1; }
    L->grp[l] = g;
    L->gsize[g]++;
  }
  L->ng = g + 1;
  for (int l = 0; l < M; l++) {
    int r = 0;
    for (int p = l + 1; p < M && L->grp[p] == L->grp[l]; p++) r++;
    L->rem[l] = r;
  }
  L->suffix[L->ng] = 1;
  for (int q = L->ng - 1; q >= 0; q--) L->suffix[q] = L->suffix[q + 1] * binu(DD + 1, L->gsize[q]);
  L->nminors = L->suffix[0];
}
static u64 completions(const Leaf *L, int l, int j) {
  return binu(DD - j, L->rem[l]) * L->suffix[L->grp[l] + 1];
}

typedef struct {
  u64 visited, pos, zero, neg, pruned;
} Cnt;

/* hook: called for each fully evaluated minor with its column tuple and value */
typedef void (*hook_t)(void *ctx, const int *J, const mpz_t val);

/* failure context */
static int cur_top = -1;
static char cur_path[512];
static long maxfail = 1;
static long nneg_reported = 0;

static void report_neg(const Leaf *L, const int *J, const mpz_t v) {
  nneg_reported++;
  if (nneg_reported <= 20) {
    printf("NEGATIVE MINOR: top %d path [%s] intervals", cur_top, cur_path);
    for (int l = 0; l < M; l++) {
      Iv iv = IVS[L->ivi[l]].iv;
      printf(" (%d,%ld/2^%d)", iv.c, iv.u, iv.e);
    }
    printf(" J=(");
    for (int l = 0; l < M; l++) printf("%d%s", J[l], l + 1 < M ? "," : "");
    gmp_printf(") minor=%Zd\n", v);
    fflush(stdout);
  }
}

/* ---- fixed-width arithmetic in Z / 2^{64W} Z ---- */
static inline __attribute__((always_inline)) void addmul(u64 *acc, const u64 *x, u64 b, const int W) {
  u64 c = 0;
  for (int w = 0; w < W; w++) {
    u128 t = (u128)x[w] * b + acc[w] + c;
    acc[w] = (u64)t;
    c = (u64)(t >> 64);
  }
}
static inline __attribute__((always_inline)) void submul(u64 *acc, const u64 *x, u64 b, const int W) {
  u64 c = 0;
  for (int w = 0; w < W; w++) {
    u128 t = (u128)x[w] * b + c;
    u64 lo = (u64)t, hi = (u64)(t >> 64), a = acc[w];
    acc[w] = a - lo;
#ifdef MUT_ARITH
    c = hi;
#else
    c = hi + (a < lo);
#endif
  }
}
static void limbs_to_mpz(mpz_t r, const u64 *x, int W) {
  /* two's complement W limbs -> signed integer */
  u64 tmp[MAXW];
  int neg = (int)(x[W - 1] >> 63);
  if (neg) { /* negate: ~x + 1 */
    u64 c = 1;
    for (int w = 0; w < W; w++) {
      tmp[w] = ~x[w] + c;
      c = (c && tmp[w] == 0) ? 1 : 0;
    }
  } else
    memcpy(tmp, x, W * sizeof(u64));
  mpz_import(r, W, -1, sizeof(u64), 0, 0, tmp);
  if (neg) mpz_neg(r, r);
}

static inline __attribute__((always_inline)) int enum_fast_impl(const Leaf *L, Cnt *cnt, int nopr,
                                                                hook_t hook, void *hctx, const int W) {
  u64 buf[MAXM + 1][40 * MAXW];
  unsigned char zf[MAXM + 1][40];
  int jc[MAXM];
  for (int w = 0; w < W; w++) buf[0][w] = 0;
  buf[0][0] = 1;
  zf[0][0] = 0;
  int l = 0;
  jc[0] = -1;
  mpz_t z;
  mpz_init(z);
  int stop = 0;
  while (l >= 0) {
    int j = ++jc[l];
    if (j > DD - L->rem[l]) { l--; continue; }
    const Ival *I = &IVS[L->ivi[l]];
    const int k = l + 1;
    int nz_any = 0;
    if (I->colnz[j]) {
      const u64 *av = I->absv[j];
      const signed char *sv = I->sg[j];
      for (int idx = 0; idx < NK[k]; idx++) {
        u64 *dst = &buf[k][idx * W];
        for (int w = 0; w < W; w++) dst[w] = 0;
        for (int t = 0; t < k; t++) {
          int i = TROW[k][idx][t];
          u64 e = av[i];
          if (!e) continue;
          int sub = TSUB[k][idx][t];
          if (zf[k - 1][sub]) continue;
          if (TSGN[k][idx][t] * sv[i] > 0) addmul(dst, &buf[k - 1][sub * W], e, W);
          else submul(dst, &buf[k - 1][sub * W], e, W);
        }
        u64 o = 0;
        for (int w = 0; w < W; w++) o |= dst[w];
        zf[k][idx] = (o == 0);
#ifdef MUT_PRUNE
        if (idx == NK[k] - 1) nz_any |= (o != 0); /* wrong: prune on the last row subset only */
#else
        nz_any |= (o != 0);
#endif
      }
    } else {
      for (int idx = 0; idx < NK[k]; idx++) {
        for (int w = 0; w < W; w++) buf[k][idx * W + w] = 0;
        zf[k][idx] = 1;
      }
    }
    if (k == M) {
      cnt->visited++;
      if (!nz_any) cnt->zero++;
      else if (buf[k][W - 1] >> 63) {
        cnt->neg++;
        limbs_to_mpz(z, buf[k], W);
        report_neg(L, jc, z);
        if (cnt->neg >= (u64)maxfail) stop = 1;
      } else cnt->pos++;
      if (hook) {
        limbs_to_mpz(z, buf[k], W);
        hook(hctx, jc, z);
      }
      if (stop) break;
      continue;
    }
    if (!nz_any && !nopr) {
      cnt->pruned += completions(L, l, j);
      continue;
    }
    l++;
    jc[l] = L->first[l] ? -1 : jc[l - 1];
  }
  mpz_clear(z);
  return stop;
}
#define FASTW(WW) \
  static int enum_fast_##WW(const Leaf *L, Cnt *c, int nopr, hook_t h, void *x) { return enum_fast_impl(L, c, nopr, h, x, WW); }
FASTW(1) FASTW(2) FASTW(3) FASTW(4) FASTW(5) FASTW(6) FASTW(7) FASTW(8)
static int (*const ENUM_FAST[MAXW + 1])(const Leaf *, Cnt *, int, hook_t, void *) = {
    NULL, enum_fast_1, enum_fast_2, enum_fast_3, enum_fast_4, enum_fast_5, enum_fast_6, enum_fast_7, enum_fast_8};

/* GMP reference / fallback enumerator (same traversal, mpz arithmetic) */
static int enum_mpz(const Leaf *L, Cnt *cnt, int nopr, hook_t hook, void *hctx) {
  static mpz_t buf[MAXM + 1][40];
  static int inited = 0;
  if (!inited) {
    for (int k = 0; k <= MAXM; k++)
      for (int q = 0; q < 40; q++) mpz_init(buf[k][q]);
    inited = 1;
  }
  mpz_t t;
  mpz_init(t);
  int jc[MAXM], l = 0, stop = 0;
  mpz_set_ui(buf[0][0], 1);
  jc[0] = -1;
  while (l >= 0) {
    int j = ++jc[l];
    if (j > DD - L->rem[l]) { l--; continue; }
    const Ival *I = &IVS[L->ivi[l]];
    const int k = l + 1;
    int nz_any = 0;
    for (int idx = 0; idx < NK[k]; idx++) {
      mpz_set_ui(buf[k][idx], 0);
      for (int tt = 0; tt < k; tt++) {
        int i = TROW[k][idx][tt];
        mpz_mul(t, I->Ez[i][j], buf[k - 1][TSUB[k][idx][tt]]);
        if (TSGN[k][idx][tt] > 0) mpz_add(buf[k][idx], buf[k][idx], t);
        else mpz_sub(buf[k][idx], buf[k][idx], t);
      }
      if (mpz_sgn(buf[k][idx])) nz_any = 1;
    }
    if (k == M) {
      cnt->visited++;
      int s = mpz_sgn(buf[k][0]);
      if (s == 0) cnt->zero++;
      else if (s < 0) {
        cnt->neg++;
        report_neg(L, jc, buf[k][0]);
        if (cnt->neg >= (u64)maxfail) stop = 1;
      } else cnt->pos++;
      if (hook) hook(hctx, jc, buf[k][0]);
      if (stop) break;
      continue;
    }
    if (!nz_any && !nopr) {
      cnt->pruned += completions(L, l, j);
      continue;
    }
    l++;
    jc[l] = L->first[l] ? -1 : jc[l - 1];
  }
  mpz_clear(t);
  return stop;
}

/* choose W from the proven bound: ceil(log2(m!)) + m*b <= 64W - 1 */
static int choose_W(const Leaf *L, int *bits_out) {
  int b = 0;
  for (int l = 0; l < M; l++)
    if (IVS[L->ivi[l]].bits > b) b = IVS[L->ivi[l]].bits;
  *bits_out = b;
  if (b > 64) return 0;
  u64 f = 1;
  for (int q = 2; q <= M; q++) f *= (u64)q;
  int lg = 0;
  while (((u64)1 << lg) < f) lg++;
  int need = lg + M * b + 1;
  int W = (need + 63) / 64;
  if (W < 1) W = 1;
  if (W > MAXW) return 0;
  return W;
}

/* ============================ tree traversal ============================ */
typedef struct {
  u64 leaves, internal, minors_expected;
  u64 sw_leaves, sw_minors_expected, zero_leaves, mpz_leaves;
  u64 Whist[MAXW + 1];
  int maxbits, maxdepth, maxgroup;
  Cnt cnt;
} Tot;
static Tot TOT;
static int sweep_this_top = 0;
static int stopped = 0;

/* leaf registry for self-tests */
typedef struct {
  int top;
  Iv pat[MAXM];
} LeafRec;
static LeafRec *LREC = NULL;
static size_t NLREC = 0, CAPLREC = 0;
static int record_leaves = 0;

static int leaf_sweep(const Iv *pat) {
  Leaf L;
  leaf_setup(&L, pat);
  int b;
  int W = choose_W(&L, &b);
  if (b > TOT.maxbits) TOT.maxbits = b;
  Cnt c = {0, 0, 0, 0, 0};
  int stop;
  if (W) { TOT.Whist[W]++; stop = ENUM_FAST[W](&L, &c, 0, NULL, NULL); }
  else { TOT.mpz_leaves++; stop = enum_mpz(&L, &c, 0, NULL, NULL); }
  TOT.sw_leaves++;
  TOT.sw_minors_expected += L.nminors;
  if (c.pos == 0 && c.neg == 0) TOT.zero_leaves++;
  if (!stop && c.visited + c.pruned != L.nminors) { /* every minor accounted for */
    printf("COUNT MISMATCH at top %d path [%s]: visited %llu + pruned %llu != %llu\n", cur_top, cur_path,
           (unsigned long long)c.visited, (unsigned long long)c.pruned, (unsigned long long)L.nminors);
    n_fail++;
  }
  TOT.cnt.visited += c.visited;
  TOT.cnt.pos += c.pos;
  TOT.cnt.zero += c.zero;
  TOT.cnt.neg += c.neg;
  TOT.cnt.pruned += c.pruned;
  return stop;
}

static const char *tree_err = NULL;
static int walk(Iv *pat, JV *codes, size_t *pos, int depth) {
  if (*pos >= codes->n) { tree_err = "code list exhausted"; return 0; }
  JV *cv = codes->a[*pos];
  if (cv->t != JINT) { tree_err = "non-integer code"; return 0; }
  long long code = cv->iv;
  (*pos)++;
  if (depth > TOT.maxdepth) TOT.maxdepth = depth;
  if (code == -1) {
    TOT.leaves++;
    Leaf Ltmp;
    /* expected minors: prod_g C(D+1, r_g) */
    {
      u64 prod = 1;
      int l = 0;
      while (l < M) {
        int r = 1;
        while (l + r < M && iv_eq(pat[l + r], pat[l])) r++;
        if (r > TOT.maxgroup) TOT.maxgroup = r;
        prod *= binu(DD + 1, r);
        l += r;
      }
      TOT.minors_expected += prod;
    }
    (void)Ltmp;
    if (record_leaves) {
      if (NLREC == CAPLREC) {
        CAPLREC = CAPLREC ? 2 * CAPLREC : 1024;
        LREC = realloc(LREC, CAPLREC * sizeof(LeafRec));
      }
      LREC[NLREC].top = cur_top;
      memcpy(LREC[NLREC].pat, pat, sizeof(Iv) * M);
      NLREC++;
    }
    if (sweep_this_top && !stopped) {
      if (leaf_sweep(pat)) stopped = 1;
    }
    return 1;
  }
  if (code < 0 || code >= M) { tree_err = "code out of range"; return 0; }
  if (depth >= MAXDEPTH) { tree_err = "tree too deep"; return 0; }
  TOT.internal++;
  int l = (int)code;
  /* group of intervals equal to pat[l]; must be contiguous */
  int p0 = -1, r = 0;
  for (int p = 0; p < M; p++)
    if (iv_eq(pat[p], pat[l])) {
      if (p0 < 0) p0 = p;
      else if (p != p0 + r) { tree_err = "equal intervals not contiguous"; return 0; }
      r++;
    }
  if (pat[l].e >= 60) { tree_err = "interval too fine"; return 0; }
  size_t plen = strlen(cur_path);
  int seen[MAXM + 1];
  memset(seen, 0, sizeof seen);
  for (int k = r; k >= 0; k--) {
    Iv child[MAXM];
    memcpy(child, pat, sizeof(Iv) * M);
    for (int p = p0; p < p0 + r; p++) {
      child[p].e = pat[l].e + 1;
      child[p].u = 2 * pat[l].u + (p - p0 < k ? 0 : 1);
      child[p].c = pat[l].c;
    }
    seen[k]++;
    if (plen + 16 < sizeof cur_path) snprintf(cur_path + plen, sizeof cur_path - plen, "%s%d:%d", plen ? " " : "", l, k);
    if (!walk(child, codes, pos, depth + 1)) return 0;
    cur_path[plen] = 0;
  }
  for (int k = 0; k <= r; k++)
    if (seen[k] != 1) { tree_err = "children do not cover parent"; return 0; }
  return 1;
}

/* ============================ self-tests ============================ */
static u64 rng_state = 0x9e3779b97f4a7c15ULL;
static u64 rnd(void) {
  rng_state ^= rng_state << 13;
  rng_state ^= rng_state >> 7;
  rng_state ^= rng_state << 17;
  return rng_state;
}
static long rndint(long n) { return (long)(rnd() % (u64)n); }

/* exact determinant of an n x n rational matrix by Gaussian elimination */
static void det_q(mpq_t r, mpq_t a[MAXM][MAXM], int n) {
  mpq_t t, f;
  mpq_inits(t, f, NULL);
  mpq_set_ui(r, 1, 1);
  for (int c = 0; c < n; c++) {
    int p = -1;
    for (int i = c; i < n; i++)
      if (mpq_sgn(a[i][c])) { p = i; break; }
    if (p < 0) { mpq_set_ui(r, 0, 1); break; }
    if (p != c) {
      for (int j = 0; j < n; j++) mpq_swap(a[p][j], a[c][j]);
      mpq_neg(r, r);
    }
    mpq_mul(r, r, a[c][c]);
    for (int i = c + 1; i < n; i++) {
      if (!mpq_sgn(a[i][c])) continue;
      mpq_div(f, a[i][c], a[c][c]);
      for (int j = c; j < n; j++) {
        mpq_mul(t, f, a[c][j]);
        mpq_sub(a[i][j], a[i][j], t);
      }
    }
  }
  mpq_clears(t, f, NULL);
}
/* exact integer determinant by Bareiss */
static void det_z(mpz_t r, mpz_t a[MAXM][MAXM], int n) {
  mpz_t prev, t;
  mpz_inits(prev, t, NULL);
  mpz_set_ui(prev, 1);
  int sign = 1;
  for (int k = 0; k < n - 1; k++) {
    if (!mpz_sgn(a[k][k])) {
      int p = -1;
      for (int i = k + 1; i < n; i++)
        if (mpz_sgn(a[i][k])) { p = i; break; }
      if (p < 0) { mpz_set_ui(r, 0); mpz_clears(prev, t, NULL); return; }
      for (int j = 0; j < n; j++) mpz_swap(a[p][j], a[k][j]);
      sign = -sign;
    }
    for (int i = k + 1; i < n; i++)
      for (int j = k + 1; j < n; j++) {
        mpz_mul(a[i][j], a[i][j], a[k][k]);
        mpz_submul(a[i][j], a[i][k], a[k][j]);
        mpz_divexact(a[i][j], a[i][j], prev);
      }
    mpz_set(prev, a[k][k]);
  }
  mpz_set(r, a[n - 1][n - 1]);
  if (sign < 0) mpz_neg(r, r);
  mpz_clears(prev, t, NULL);
}

static void rand_unit_rational(mpq_t t) { /* in (0,1) */
  long Q = 2 + rndint(997);
  long p = 1 + rndint(Q - 1);
  mpq_set_si(t, p, Q);
  mpq_canonicalize(t);
}
static void ival_point(mpq_t s, Iv iv, const mpq_t t) { /* s = c + (u + t)/2^e */
  mpq_t h;
  mpq_init(h);
  mpq_set_si(h, iv.u, 1);
  mpq_add(h, h, t);
  mpz_t d;
  mpz_init(d);
  mpz_ui_pow_ui(d, 2, iv.e);
  mpq_t dq;
  mpq_init(dq);
  mpq_set_z(dq, d);
  mpq_div(h, h, dq);
  mpq_set_si(s, iv.c, 1);
  mpq_add(s, s, h);
  mpq_clear(h);
  mpq_clear(dq);
  mpz_clear(d);
}
static void phi(mpq_t r, int j, const mpq_t t) { /* t^j (1-t)^{D-j} */
  mpq_t o;
  mpq_init(o);
  mpq_set_ui(o, 1, 1);
  mpq_sub(o, o, t);
  mpq_set_ui(r, 1, 1);
  for (int q = 0; q < j; q++) mpq_mul(r, r, t);
  for (int q = 0; q < DD - j; q++) mpq_mul(r, r, o);
  mpq_clear(o);
}

/* leaf-expansion test context */
typedef struct {
  const Leaf *L;
  int ng, gstart[MAXM];
  /* per group: map from column subset bitmask (over 0..D) to scaled basis det (integer) */
  mpz_t *gdet[MAXM]; /* indexed by rank among subsets -> we use a dense array of size 2^(D+1) */
  mpz_t acc, tmp;
  u64 nhook;
} ExpCtx;
static void exp_hook(void *vctx, const int *J, const mpz_t val) {
  ExpCtx *X = vctx;
  mpz_set(X->tmp, val);
  for (int g = 0; g < X->ng; g++) {
    int mask = 0;
    for (int l = X->gstart[g]; l < X->gstart[g] + X->L->gsize[g]; l++) mask |= 1 << J[l];
    mpz_mul(X->tmp, X->tmp, X->gdet[g][mask]);
  }
  mpz_add(X->acc, X->acc, X->tmp);
  X->nhook++;
}

typedef struct {
  mpz_t *vals;
  int (*Js)[MAXM];
  size_t n, cap;
} Collect;
static void collect_hook(void *vctx, const int *J, const mpz_t val) {
  Collect *C = vctx;
  if (C->n == C->cap) {
    size_t nc = C->cap ? 2 * C->cap : 4096;
    C->vals = realloc(C->vals, nc * sizeof(mpz_t));
    C->Js = realloc(C->Js, nc * sizeof(*C->Js));
    C->cap = nc;
  }
  mpz_init_set(C->vals[C->n], val);
  memcpy(C->Js[C->n], J, sizeof(int) * MAXM);
  C->n++;
}
static void collect_free(Collect *C) {
  for (size_t q = 0; q < C->n; q++) mpz_clear(C->vals[q]);
  free(C->vals);
  free(C->Js);
  memset(C, 0, sizeof *C);
}

static int expansion_test(const LeafRec *R, int npts, int *n_ok) {
  Leaf L;
  leaf_setup(&L, R->pat);
  int ok_all = 1;
  for (int pt = 0; pt < npts; pt++) {
    /* random sorted points: distinct t's within each group */
    mpq_t tl[MAXM], s[MAXM];
    for (int l = 0; l < M; l++) { mpq_init(tl[l]); mpq_init(s[l]); }
    ExpCtx X;
    memset(&X, 0, sizeof X);
    X.L = &L;
    X.ng = L.ng;
    for (int l = 0, g = 0; l < M; l++)
      if (L.first[l]) X.gstart[g++] = l;
    for (int g = 0; g < L.ng; g++) {
      int r = L.gsize[g], st = X.gstart[g];
      for (;;) { /* draw r distinct values and sort them */
        for (int q = 0; q < r; q++) rand_unit_rational(tl[st + q]);
        for (int a1 = 0; a1 < r; a1++)
          for (int b1 = a1 + 1; b1 < r; b1++)
            if (mpq_cmp(tl[st + b1], tl[st + a1]) < 0) mpq_swap(tl[st + a1], tl[st + b1]);
        int dup = 0;
        for (int q = 1; q < r; q++)
          if (!mpq_cmp(tl[st + q], tl[st + q - 1])) dup = 1;
        if (!dup) break;
      }
      for (int q = 0; q < r; q++) ival_point(s[st + q], IVS[L.ivi[st]].iv, tl[st + q]);
    }
    /* direct K(s) with the truncated-power formula */
    mpq_t mat[MAXM][MAXM], K;
    mpq_init(K);
    for (int i = 0; i < M; i++)
      for (int l = 0; l < M; l++) { mpq_init(mat[i][l]); eval_tp(mat[i][l], A + i, s[l]); }
    det_q(K, mat, M);
    /* group basis dets, scaled to integers: Delta_g * det[ phi_{j_u}(t_v) / gam_{j_u} ] */
    mpz_t Dprod;
    mpz_init_set_ui(Dprod, 1);
    int nmask = 1 << (DD + 1);
    for (int g = 0; g < L.ng; g++) {
      int r = L.gsize[g], st = X.gstart[g];
      const Ival *I = &IVS[L.ivi[st]];
      mpq_t *dq = malloc(sizeof(mpq_t) * nmask);
      X.gdet[g] = malloc(sizeof(mpz_t) * nmask);
      mpz_t den;
      mpz_init_set_ui(den, 1);
      for (int mask = 0; mask < nmask; mask++) {
        mpq_init(dq[mask]);
        mpz_init(X.gdet[g][mask]);
        if (__builtin_popcount(mask) != r) continue;
        int js[MAXM], n = 0;
        for (int j = 0; j <= DD; j++)
          if (mask >> j & 1) js[n++] = j;
        mpq_t bm[MAXM][MAXM];
        for (int u = 0; u < r; u++)
          for (int v = 0; v < r; v++) {
            mpq_init(bm[u][v]);
            phi(bm[u][v], js[u], tl[st + v]);
            mpq_div(bm[u][v], bm[u][v], I->gam[js[u]]);
          }
        det_q(dq[mask], bm, r);
        for (int u = 0; u < r; u++)
          for (int v = 0; v < r; v++) mpq_clear(bm[u][v]);
        mpz_lcm(den, den, mpq_denref(dq[mask]));
      }
      for (int mask = 0; mask < nmask; mask++) {
        if (__builtin_popcount(mask) != r) continue;
        mpz_divexact(X.gdet[g][mask], den, mpq_denref(dq[mask]));
        mpz_mul(X.gdet[g][mask], X.gdet[g][mask], mpq_numref(dq[mask]));
      }
      for (int mask = 0; mask < nmask; mask++) mpq_clear(dq[mask]);
      free(dq);
      mpz_mul(Dprod, Dprod, den);
      mpz_clear(den);
    }
    mpz_inits(X.acc, X.tmp, NULL);
    int b, W = choose_W(&L, &b);
    Cnt c = {0, 0, 0, 0, 0};
    long savemf = maxfail;
    maxfail = 1L << 62;
    if (W) ENUM_FAST[W](&L, &c, 0, exp_hook, &X);
    else enum_mpz(&L, &c, 0, exp_hook, &X);
    maxfail = savemf;
    /* compare: acc == K * Dprod */
    mpq_t lhs;
    mpq_init(lhs);
    mpq_set_z(lhs, Dprod);
    mpq_mul(lhs, lhs, K);
    mpq_t rhs;
    mpq_init(rhs);
    mpq_set_z(rhs, X.acc);
    int ok = mpq_equal(lhs, rhs) && (c.visited + c.pruned == L.nminors);
    if (!ok) {
      ok_all = 0;
      gmp_printf("  expansion mismatch: top %d K=%Qd acc=%Zd Dprod=%Zd\n", R->top, K, X.acc, Dprod);
    } else
      (*n_ok)++;
    mpq_clear(lhs);
    mpq_clear(rhs);
    for (int g = 0; g < L.ng; g++) {
      for (int mask = 0; mask < nmask; mask++) mpz_clear(X.gdet[g][mask]);
      free(X.gdet[g]);
    }
    mpz_clears(X.acc, X.tmp, Dprod, NULL);
    for (int i = 0; i < M; i++)
      for (int l = 0; l < M; l++) mpq_clear(mat[i][l]);
    mpq_clear(K);
    for (int l = 0; l < M; l++) { mpq_clear(tl[l]); mpq_clear(s[l]); }
  }
  return ok_all;
}

static void selftests(void) {
  /* C3a: Eulerian numbers E(N,k) = #perms of N+1 letters with k descents */
  {
    int ok = 1, nchk = 0;
    /* recurrence table A[n][k] for n <= 13 */
    static u64 Aeu[32][32];
    memset(Aeu, 0, sizeof Aeu);
    Aeu[1][0] = 1;
    for (int n = 2; n <= 13; n++)
      for (int k = 0; k < n; k++)
        Aeu[n][k] = (u64)(k + 1) * Aeu[n - 1][k] + (k ? (u64)(n - k) * Aeu[n - 1][k - 1] : 0);
    /* brute force for n <= 10: iterate all permutations (lexicographic next-permutation) */
    for (int n = 1; n <= 10; n++) {
      int p[16];
      u64 cntd[16];
      memset(cntd, 0, sizeof cntd);
      for (int q = 0; q < n; q++) p[q] = q;
      for (;;) {
        int d = 0;
        for (int q = 0; q + 1 < n; q++) d += p[q] > p[q + 1];
        cntd[d]++;
        int i = n - 2;
        while (i >= 0 && p[i] > p[i + 1]) i--;
        if (i < 0) break;
        int j = n - 1;
        while (p[j] < p[i]) j--;
        int tmp = p[i]; p[i] = p[j]; p[j] = tmp;
        for (int a1 = i + 1, b1 = n - 1; a1 < b1; a1++, b1--) { tmp = p[a1]; p[a1] = p[b1]; p[b1] = tmp; }
      }
      for (int k = 0; k < n; k++)
        if (cntd[k] != Aeu[n][k]) ok = 0;
    }
    int maxN = 12; /* needs M_{N+2}, N+2 <= 14 <= QB */
    mpq_t v, x;
    mpq_inits(v, x, NULL);
    mpz_t f;
    mpz_init(f);
    for (int N = 0; N <= maxN; N++) {
      mpz_fac_ui(f, N + 1);
      for (int k = -1; k <= N + 1; k++) {
        mpq_set_si(x, k + 1, 1);
        eval_pieces(v, N + 2, x);
        mpq_t fq;
        mpq_init(fq);
        mpq_set_z(fq, f);
        mpq_mul(v, v, fq);
        mpq_clear(fq);
        u64 want = (k >= 0 && k <= N) ? Aeu[N + 1][k] : 0;
        mpq_t w;
        mpq_init(w);
        mpq_set_ui(w, want, 1);
        if (!mpq_equal(v, w)) ok = 0;
        mpq_clear(w);
        nchk++;
      }
    }
    check_line("C3a", ok, "E(N,k) = (N+1)! M_{N+2}(k+1) for 0<=N<=%d, -1<=k<=N+1 (%d values; E by brute force n<=10 and recurrence n<=13)", maxN, nchk);
    mpq_clears(v, x, NULL);
    mpz_clear(f);
  }
  /* C3b: pieces vs truncated power; C3c: integral 1, partition of unity, support */
  {
    int ok = 1, n = 0;
    mpq_t x, v1, v2, t;
    mpq_inits(x, v1, v2, t, NULL);
    for (int q = 2; q <= QB; q++)
      for (int rep = 0; rep < 200; rep++) {
        long Q = 1 + rndint(97);
        long p = -3 * Q + rndint((q + 6) * Q);
        mpq_set_si(x, p, Q);
        mpq_canonicalize(x);
        eval_pieces(v1, q, x);
        eval_tp(v2, q, x);
        if (!mpq_equal(v1, v2)) ok = 0;
        n++;
      }
    check_line("C3b", ok, "B-spline pieces (convolution recursion) == truncated-power formula at %d rational points, orders 2..%d, x in [-3, q+3)", n, QB);
    int ok2 = 1;
    for (int q = 1; q <= QB; q++) {
      mpq_set_ui(v1, 0, 1);
      for (int c = 0; c < q; c++)
        for (int k = 0; k < q; k++) {
          mpq_set_ui(t, 1, k + 1);
          mpq_mul(t, t, PC[q][c][k]);
          mpq_add(v1, v1, t);
        }
      mpq_set_ui(t, 1, 1);
      if (!mpq_equal(v1, t)) ok2 = 0;
      /* partition of unity: sum_c P_{q,c}(u) == 1 as a polynomial */
      for (int k = 0; k < q; k++) {
        mpq_set_ui(v1, 0, 1);
        for (int c = 0; c < q; c++) mpq_add(v1, v1, PC[q][c][k]);
        mpq_set_ui(t, k == 0 ? 1 : 0, 1);
        if (!mpq_equal(v1, t)) ok2 = 0;
      }
      /* no pieces outside the support were created */
      for (int c = q; c <= MAXQ; c++)
        for (int k = 0; k <= MAXQ; k++)
          if (mpq_sgn(PC[q][c][k])) ok2 = 0;
      for (int k = q; k <= MAXQ; k++)
        for (int c = 0; c < q; c++)
          if (mpq_sgn(PC[q][c][k])) ok2 = 0;
    }
    check_line("C3c", ok2, "int M_q = 1, sum_c M_q(c+u) == 1, deg P_{q,c} <= q-1 and no piece outside cells 0..q-1, for q = 1..%d", QB);
    mpq_clears(x, v1, v2, t, NULL);
  }
  /* C5a: zero region: every column entry vanishes for x < 0 or x >= a+m-1 */
  {
    int ok = 1, n = 0;
    mpq_t x, v;
    mpq_inits(x, v, NULL);
    for (int rep = 0; rep < 400; rep++) {
      long Q = 1 + rndint(50);
      long p = (rep & 1) ? -(1 + rndint(40 * Q)) : (QMAX * Q + rndint(40 * Q));
      mpq_set_si(x, p, Q);
      mpq_canonicalize(x);
      for (int i = 0; i < M; i++) {
        eval_tp(v, A + i, x);
        if (mpq_sgn(v)) ok = 0;
        eval_pieces(v, A + i, x);
        if (mpq_sgn(v)) ok = 0;
        n++;
      }
    }
    check_line("C5a", ok, "M_{a+i}(x) = 0 for x<0 and x>=%d (%d evaluations, both formulas): K=0 outside the cells 0..%d", QMAX, n, DD);
    mpq_clears(x, v, NULL);
  }
  /* C4: Bernstein form vs direct evaluation on random dyadic intervals */
  {
    int ok = 1, n = 0;
    mpq_t t, s, sum, ph, direct;
    mpq_inits(t, s, sum, ph, direct, NULL);
    for (int rep = 0; rep < 60; rep++) {
      Iv iv;
      iv.c = (int)rndint(DD + 1);
      iv.e = (int)rndint(4);
      iv.u = rndint(1L << iv.e);
      int q = get_ival(iv);
      const Ival *I = &IVS[q];
      for (int pt = 0; pt < 4; pt++) {
        if (pt == 0) mpq_set_ui(t, 0, 1);
        else if (pt == 1) mpq_set_ui(t, 1, 1);
        else rand_unit_rational(t);
        ival_point(s, iv, t);
        for (int i = 0; i < M; i++) {
          mpq_set_ui(sum, 0, 1);
          for (int j = 0; j <= DD; j++) {
            phi(ph, j, t);
            mpq_t e;
            mpq_init(e);
            mpq_set_z(e, I->Ez[i][j]);
            mpq_div(e, e, I->gam[j]);
            mpq_mul(ph, ph, e);
            mpq_add(sum, sum, ph);
            mpq_clear(e);
          }
          /* direct: the closed-interval end t=1 of the last cell is the limit, use pieces of cell c */
          if (pt == 1) {
            /* evaluate the cell-c polynomial at local u = (u+1)/2^e (continuity for q >= 2) */
            mpq_t uu;
            mpq_init(uu);
            mpq_set_si(uu, iv.c, 1);
            mpq_sub(uu, s, uu);
            mpq_set_ui(direct, 0, 1);
            if (iv.c < A + i)
              for (int k = A + i - 1; k >= 0; k--) { mpq_mul(direct, direct, uu); mpq_add(direct, direct, PC[A + i][iv.c][k]); }
            mpq_clear(uu);
            mpq_t d2;
            mpq_init(d2);
            eval_tp(d2, A + i, s); /* continuity: same value */
            if (!mpq_equal(d2, direct)) ok = 0;
            mpq_clear(d2);
          } else
            eval_tp(direct, A + i, s);
          if (!mpq_equal(sum, direct)) ok = 0;
          n++;
        }
      }
    }
    check_line("C4", ok, "integer Bernstein columns / gamma == M_{a+i} (truncated-power formula) at %d (interval, point, row) triples on random dyadic intervals (levels 0..3, incl. t=0,1)", n);
    mpq_clears(t, s, sum, ph, direct, NULL);
  }
}

/* C8 tests on recorded leaves */
static void leaf_tests(void) {
  if (!NLREC) return;
  /* (i) fast enumerator == GMP enumerator, all minors without pruning, on sampled leaves;
     plus Bareiss on random minors */
  {
    int ok = 1, nleaf = 0;
    u64 nmin = 0, nbar = 0;
    for (int rep = 0; rep < 12; rep++) {
      const LeafRec *R = &LREC[rndint((long)NLREC)];
      Leaf L;
      leaf_setup(&L, R->pat);
      int b, W = choose_W(&L, &b);
      if (!W) continue;
      Collect C1 = {0}, C2 = {0};
      Cnt c1 = {0}, c2 = {0};
      long savemf = maxfail;
      maxfail = 1L << 62;
      ENUM_FAST[W](&L, &c1, 1, collect_hook, &C1);
      enum_mpz(&L, &c2, 1, collect_hook, &C2);
      maxfail = savemf;
      if (C1.n != C2.n || C1.n != L.nminors) ok = 0;
      for (size_t q = 0; q < C1.n && q < C2.n; q++) {
        if (mpz_cmp(C1.vals[q], C2.vals[q]) || memcmp(C1.Js[q], C2.Js[q], sizeof(int) * M)) { ok = 0; break; }
      }
      nmin += C1.n;
      /* Bareiss on 200 random minors */
      for (int z = 0; z < 200 && C1.n; z++) {
        size_t q = (size_t)rndint((long)C1.n);
        mpz_t mm[MAXM][MAXM], d;
        mpz_init(d);
        for (int i = 0; i < M; i++)
          for (int l = 0; l < M; l++) mpz_init_set(mm[i][l], IVS[L.ivi[l]].Ez[i][C1.Js[q][l]]);
        det_z(d, mm, M);
        if (mpz_cmp(d, C1.vals[q])) ok = 0;
        for (int i = 0; i < M; i++)
          for (int l = 0; l < M; l++) mpz_clear(mm[i][l]);
        mpz_clear(d);
        nbar++;
      }
      collect_free(&C1);
      collect_free(&C2);
      nleaf++;
    }
    check_line("C8a", ok, "fixed-width minors == GMP Laplace minors for all %llu minors (no pruning) of %d random leaves; == Bareiss for %llu random minors", (unsigned long long)nmin, nleaf, (unsigned long long)nbar);
  }
  /* (ii) K at random rational points of random leaves == leaf expansion (with pruning) */
  {
    int ok = 1, npass = 0, ntest = 0;
    /* prefer a mix: 30 random leaves (any size), plus leaves of every top that has splits */
    for (int rep = 0; rep < 30; rep++) {
      const LeafRec *R = &LREC[rndint((long)NLREC)];
      if (!expansion_test(R, 1, &npass)) ok = 0;
      ntest++;
    }
    for (size_t q = 0; q < NLREC; q++) {
      int fine = 0;
      for (int l = 0; l < M; l++)
        if (LREC[q].pat[l].e > 0) fine = 1;
      if (!fine) continue;
      if (rndint(4)) continue; /* a quarter of subdivided leaves */
      if (!expansion_test(&LREC[q], 1, &npass)) ok = 0;
      ntest++;
    }
    check_line("C8b", ok && npass == ntest, "K(s) by rational Gaussian elimination == sum_J minor_J * prod_g det[phi_J(t)]/gamma at %d random rational points of random leaves (incl. subdivided leaves)", ntest);
  }
}

/* ============================ main ============================ */
static char *read_all(const char *path, size_t *len) {
  FILE *f = strcmp(path, "-") ? fopen(path, "rb") : stdin;
  if (!f) return NULL;
  size_t cap = 1 << 20, n = 0;
  char *b = malloc(cap + 1);
  for (;;) {
    if (n == cap) { cap *= 2; b = realloc(b, cap + 1); }
    size_t r = fread(b + n, 1, cap - n, f);
    if (!r) break;
    n += r;
  }
  if (f != stdin) fclose(f);
  b[n] = 0;
  *len = n;
  return b;
}

int main(int argc, char **argv) {
  if (argc < 2) { fprintf(stderr, "usage: kcheck CERT --m M --a A [options]\n"); return 2; }
  const char *path = argv[1];
  int em = -1, ea = -1, part = 0, nparts = 1, selftest = 0, nosweep = 0;
  long seed = 1;
  char *topsarg = NULL;
  for (int i = 2; i < argc; i++) {
    if (!strcmp(argv[i], "--m") && i + 1 < argc) em = atoi(argv[++i]);
    else if (!strcmp(argv[i], "--a") && i + 1 < argc) ea = atoi(argv[++i]);
    else if (!strcmp(argv[i], "--part") && i + 1 < argc) { if (sscanf(argv[++i], "%d/%d", &part, &nparts) != 2) return 2; }
    else if (!strcmp(argv[i], "--tops") && i + 1 < argc) topsarg = argv[++i];
    else if (!strcmp(argv[i], "--maxfail") && i + 1 < argc) maxfail = atol(argv[++i]);
    else if (!strcmp(argv[i], "--selftest") && i + 1 < argc) { selftest = 1; seed = atol(argv[++i]); }
    else if (!strcmp(argv[i], "--nosweep")) nosweep = 1;
    else { fprintf(stderr, "bad argument %s\n", argv[i]); return 2; }
  }
  if (em < 1 || em > MAXM || ea < 1) { fprintf(stderr, "need --m (1..%d) and --a\n", MAXM); return 2; }
  if (nparts < 1 || part < 0 || part >= nparts) return 2;
  rng_state ^= (u64)seed * 0x2545F4914F6CDD1DULL;
  if (!rng_state) rng_state = 1;
  time_t t0 = time(NULL);

  size_t len;
  char *buf = read_all(path, &len);
  if (!buf) { fprintf(stderr, "cannot read %s\n", path); return 2; }
  JP = JB = buf;
  JE = buf + len;
  JV *root = jvalue(0);
  if (root) { jws(); if (JP != JE) { jfail("trailing data"); root = NULL; } }
  if (!root) die(jerr);
  if (root->t != JOBJ) die("top level is not an object");
  JV *jm = jget(root, "m"), *ja = jget(root, "a"), *jd = jget(root, "D"), *jt = jget(root, "tops"), *jr = jget(root, "tree");
  if (!jm || !ja || !jd || !jt || !jr) die("missing one of m, a, D, tops, tree");
  if (jm->t != JINT || ja->t != JINT || jd->t != JINT) die("m, a, D must be integers");
  M = (int)jm->iv; A = (int)ja->iv; DD = (int)jd->iv;
  int c0 = (M == em && A == ea && DD == A + M - 2 && DD + 1 <= MAXDEG);
  check_line("C0", c0, "JSON parsed (%zu bytes, no duplicate keys); m=%d a=%d D=%d (expected m=%d a=%d D=a+m-2=%d)", len, M, A, DD, em, ea, ea + em - 2);
  if (!c0) { printf("REJECTED\n"); return 1; }
  QMAX = A + M - 1;
  QB = QMAX > 14 ? QMAX : 14;
  if (QB > MAXQ) die("orders too large for this build");

  build_binom();
  build_pieces();
  build_tables();

  /* C1: tops == all nondecreasing tuples in {0..D}^m, lexicographic order */
  {
    int ok = (jt->t == JARR);
    size_t idx = 0;
    int c[MAXM];
    for (int l = 0; l < M; l++) c[l] = 0;
    size_t ntops_exp = mpz_get_ui(BIN[DD + M][M]);
    for (int done = 0; ok && !done;) {
      if (idx >= jt->n) { ok = 0; break; }
      JV *tp = jt->a[idx];
      if (tp->t != JARR || tp->n != (size_t)M) { ok = 0; break; }
      for (int l = 0; l < M; l++)
        if (tp->a[l]->t != JINT || tp->a[l]->iv != c[l]) ok = 0;
      idx++;
      /* next nondecreasing tuple */
      int l = M - 1;
      while (l >= 0 && c[l] == DD) l--;
      if (l < 0) done = 1;
      else { c[l]++; for (int p = l + 1; p < M; p++) c[p] = c[l]; }
    }
    if (ok && idx != jt->n) ok = 0;
    check_line("C1", ok && idx == ntops_exp, "tops == all nondecreasing tuples in {0..%d}^%d in lexicographic order: %zu listed, C(%d,%d) = %zu expected", DD, M, jt->n, DD + M, M, ntops_exp);
    if (!ok) { printf("REJECTED\n"); return 1; }
  }

  /* top selection */
  size_t ntops = jt->n;
  unsigned char *want = calloc(ntops, 1);
  if (topsarg) {
    char *s = strdup(topsarg), *tok = strtok(s, ",");
    while (tok) { long t = atol(tok); if (t >= 0 && (size_t)t < ntops) want[t] = 1; tok = strtok(NULL, ","); }
    free(s);
  } else
    for (size_t t = 0; t < ntops; t++) want[t] = (t % nparts == (size_t)part);
  if (nosweep) memset(want, 0, ntops);

  /* C2 + sweep: walk every tree; sweep minors on the selected tops */
  record_leaves = selftest;
  int c2 = (jr->t == JARR && jr->n == ntops);
  const char *c2msg = c2 ? "ok" : "tree length != tops length";
  size_t ntops_swept = 0;
  long last_report = 0;
  for (size_t t = 0; c2 && t < ntops; t++) {
    JV *codes = jr->a[t];
    if (codes->t != JARR) { c2 = 0; c2msg = "tree entry is not a list"; break; }
    Iv pat[MAXM];
    for (int l = 0; l < M; l++) { pat[l].c = (int)jt->a[t]->a[l]->iv; pat[l].e = 0; pat[l].u = 0; }
    cur_top = (int)t;
    cur_path[0] = 0;
    sweep_this_top = want[t];
    if (want[t]) ntops_swept++;
    size_t pos = 0;
    tree_err = NULL;
    if (!walk(pat, codes, &pos, 0)) { c2 = 0; c2msg = tree_err; printf("  tree error in top %zu: %s\n", t, tree_err); break; }
    if (pos != codes->n) { c2 = 0; c2msg = "code list not consumed exactly"; printf("  tree error in top %zu: %s (%zu of %zu)\n", t, c2msg, pos, codes->n); break; }
    long el = (long)(time(NULL) - t0);
    if (want[t] && el - last_report >= 60) {
      fprintf(stderr, "[part %d/%d] top %zu/%zu  %lds  visited=%llu pruned=%llu neg=%llu\n", part, nparts, t, ntops, el,
              (unsigned long long)TOT.cnt.visited, (unsigned long long)TOT.cnt.pruned, (unsigned long long)TOT.cnt.neg);
      last_report = el;
    }
  }
  check_line("C2", c2, "tree parsed: %zu code lists, each consumed exactly; codes in {-1,0..%d}; every split = midpoint halving of the whole equal-interval group with children k=r..0 (%s); leaves=%llu internal=%llu max depth=%d max group=%d",
             (size_t)jr->n, M - 1, c2msg, (unsigned long long)TOT.leaves, (unsigned long long)TOT.internal, TOT.maxdepth, TOT.maxgroup);
  printf("TOTAL leaves=%llu internal=%llu nodes=%llu minors_expected=%llu\n", (unsigned long long)TOT.leaves,
         (unsigned long long)TOT.internal, (unsigned long long)(TOT.leaves + TOT.internal), (unsigned long long)TOT.minors_expected);
  if (!c2) { printf("REJECTED\n"); return 1; }

  if (selftest) {
    selftests();
    leaf_tests();
  }

  if (ntops_swept) {
    int ok = (TOT.cnt.neg == 0) && !stopped && (TOT.cnt.visited + TOT.cnt.pruned == TOT.sw_minors_expected);
    check_line("C6", ok, "part %d/%d: %zu tops, %llu leaves, minors %llu = visited %llu (pos %llu, zero %llu, NEG %llu) + pruned-zero %llu",
               part, nparts, ntops_swept, (unsigned long long)TOT.sw_leaves, (unsigned long long)TOT.sw_minors_expected,
               (unsigned long long)TOT.cnt.visited, (unsigned long long)TOT.cnt.pos, (unsigned long long)TOT.cnt.zero,
               (unsigned long long)TOT.cnt.neg, (unsigned long long)TOT.cnt.pruned);
    printf("SWEEP part=%d/%d tops=%zu leaves=%llu minors=%llu visited=%llu pos=%llu zero=%llu neg=%llu pruned=%llu zero_leaves=%llu mpz_leaves=%llu maxbits=%d W:",
           part, nparts, ntops_swept, (unsigned long long)TOT.sw_leaves, (unsigned long long)TOT.sw_minors_expected,
           (unsigned long long)TOT.cnt.visited, (unsigned long long)TOT.cnt.pos, (unsigned long long)TOT.cnt.zero,
           (unsigned long long)TOT.cnt.neg, (unsigned long long)TOT.cnt.pruned, (unsigned long long)TOT.zero_leaves,
           (unsigned long long)TOT.mpz_leaves, TOT.maxbits);
    for (int w = 1; w <= MAXW; w++)
      if (TOT.Whist[w]) printf(" %d:%llu", w, (unsigned long long)TOT.Whist[w]);
    printf(" intervals=%d\n", NIV);
    int nn = 0;
    for (int q = 0; q < NIV; q++) nn += IVS[q].nneg;
    printf("INFO negative Bernstein entries over all %d intervals used: %d\n", NIV, nn);
  }
  printf("TIME %lds\n", (long)(time(NULL) - t0));
  if (n_fail) { printf("REJECTED (%d failed checks)\n", n_fail); return 1; }
  printf("ALL CHECKS PASSED\n");
  return 0;
}
