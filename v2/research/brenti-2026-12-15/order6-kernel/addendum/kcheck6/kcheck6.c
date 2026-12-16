/*
 * kcheck6.c -- kcheck.c of order5/order-kernel/checker-c, adapted mechanically to m = 6 by
 *              order6-kernel/addendum/kcheck6/make_kcheck6.py (MAXM 6, ENTRY_BITS 62, a (64*NW)-bit
 *              ring instead of 256 bits, option --part P/NP).  Original header follows.
 * kcheck.c -- second, independent exact checker for the order-kernel certificates
 *             certifier/cert_m{2,3,4,5}_a{1,4,5,7}.json  (Theorem A: K_{m,a} >= 0).
 *
 * Written from the mathematical definitions only (see README.md in this directory).
 * Exact arithmetic throughout: GMP rationals for B-spline pieces and Bernstein data,
 * and for the leaf minors either 256-bit two's-complement integers (exact by a
 * run-time-verified Hadamard bound, see build_interval_table() and sweep()) or GMP Bareiss elimination
 * (cross-check).  No floating point is used for any mathematical quantity.
 *
 * Usage:
 *   kcheck [--xcheck-stride S] [--stop-first] CERT.json   check a certificate
 *   kcheck --selftest                                      self-tests only
 *   kcheck --top-only M A OUT.json                         write a top-patterns-only certificate
 *   kcheck --mutate KIND IN.json OUT.json                  write a corrupted copy (negative controls)
 *          KIND = leafify:K | overwrite:K | droptop | swaptops | extracode
 * Exit status 0 and a final line "VERIFIED" only if every check passes.
 */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <stdarg.h>
#include <time.h>
#include <gmp.h>

#define MAXM 6          /* largest m supported (Hadamard bound argument below) */
#define QMAX 16         /* B-spline orders 1..QMAX are built */
#define CMAX 20         /* unit cells 0..CMAX */
#define PMAX 17         /* polynomial coefficient slots, degree <= PMAX-1 */
#define MAXDP1 16       /* D+1 <= MAXDP1 */
#define LMAX_ALLOWED 30 /* dyadic level limit */
#define ENTRY_BITS 62   /* integer Bernstein vector entries must satisfy |x| < 2^62 */
#define NW 6            /* ring Z/2^(64*NW) for the leaf minors */

typedef unsigned __int128 u128;

/* ------------------------------------------------------------------ output */

static void pass(const char *name, const char *fmt, ...)
{
    va_list ap;
    printf("[PASS] %s: ", name);
    va_start(ap, fmt);
    vprintf(fmt, ap);
    va_end(ap);
    printf("\n");
    fflush(stdout);
}

static void fatal(const char *name, const char *fmt, ...)
{
    va_list ap;
    printf("[FAIL] %s: ", name);
    va_start(ap, fmt);
    vprintf(fmt, ap);
    va_end(ap);
    printf("\nREJECTED\n");
    fflush(stdout);
    exit(1);
}

static void *xmalloc(size_t n)
{
    void *p = malloc(n ? n : 1);
    if (!p) {
        printf("out of memory\nREJECTED\n");
        exit(2);
    }
    return p;
}

static void *xrealloc(void *q, size_t n)
{
    void *p = realloc(q, n ? n : 1);
    if (!p) {
        printf("out of memory\nREJECTED\n");
        exit(2);
    }
    return p;
}

static double now_s(void) /* wall clock, informational only */
{
    struct timespec ts;
    clock_gettime(CLOCK_MONOTONIC, &ts);
    return (double)ts.tv_sec + 1e-9 * (double)ts.tv_nsec;
}

/* ------------------------------------------------------------- minimal JSON */

enum { JNULL, JBOOL, JINT, JNUM, JSTR, JARR, JOBJ };
typedef struct jv {
    int t;
    long long i;
    int n, cap;
    struct jv **a;
    char **k;
} jv;

static const char *jp, *jend;

static void jws(void)
{
    while (jp < jend && (*jp == ' ' || *jp == '\n' || *jp == '\r' || *jp == '\t'))
        jp++;
}

static char *jstring(void)
{
    if (jp >= jend || *jp != '"')
        fatal("json.parse", "expected string");
    jp++;
    const char *s = jp;
    while (jp < jend && *jp != '"') {
        if (*jp == '\\') {
            jp++;
            if (jp >= jend)
                break;
        }
        jp++;
    }
    if (jp >= jend)
        fatal("json.parse", "unterminated string");
    size_t n = (size_t)(jp - s);
    char *r = xmalloc(n + 1);
    memcpy(r, s, n);
    r[n] = 0;
    jp++;
    return r;
}

static void jpush(jv *v, jv *c, char *key)
{
    if (v->n == v->cap) {
        v->cap = v->cap ? 2 * v->cap : 8;
        v->a = xrealloc(v->a, (size_t)v->cap * sizeof(jv *));
        if (v->t == JOBJ)
            v->k = xrealloc(v->k, (size_t)v->cap * sizeof(char *));
    }
    v->a[v->n] = c;
    if (v->t == JOBJ)
        v->k[v->n] = key;
    v->n++;
}

static jv *jparse(int depth)
{
    if (depth > 64)
        fatal("json.parse", "nesting too deep");
    jws();
    if (jp >= jend)
        fatal("json.parse", "unexpected end of input");
    jv *v = xmalloc(sizeof(jv));
    memset(v, 0, sizeof(jv));
    char ch = *jp;
    if (ch == '{' || ch == '[') {
        v->t = (ch == '{') ? JOBJ : JARR;
        char close = (ch == '{') ? '}' : ']';
        jp++;
        jws();
        if (jp < jend && *jp == close) {
            jp++;
            return v;
        }
        for (;;) {
            char *key = NULL;
            jws();
            if (v->t == JOBJ) {
                key = jstring();
                jws();
                if (jp >= jend || *jp != ':')
                    fatal("json.parse", "expected ':'");
                jp++;
            }
            jv *c = jparse(depth + 1);
            jpush(v, c, key);
            jws();
            if (jp < jend && *jp == ',') {
                jp++;
                continue;
            }
            if (jp < jend && *jp == close) {
                jp++;
                return v;
            }
            fatal("json.parse", "expected ',' or closing bracket");
        }
    }
    if (ch == '"') {
        v->t = JSTR;
        free(jstring());
        return v;
    }
    if (ch == '-' || (ch >= '0' && ch <= '9')) {
        const char *s = jp;
        int neg = 0;
        if (*jp == '-') {
            neg = 1;
            jp++;
        }
        const char *d0 = jp;
        while (jp < jend && *jp >= '0' && *jp <= '9')
            jp++;
        int nd = (int)(jp - d0);
        if (nd == 0)
            fatal("json.parse", "bad number");
        if (nd > 1 && *d0 == '0')
            fatal("json.parse", "leading zero in number");
        int isint = 1;
        if (jp < jend && *jp == '.') {
            isint = 0;
            jp++;
            while (jp < jend && *jp >= '0' && *jp <= '9')
                jp++;
        }
        if (jp < jend && (*jp == 'e' || *jp == 'E')) {
            isint = 0;
            jp++;
            if (jp < jend && (*jp == '+' || *jp == '-'))
                jp++;
            while (jp < jend && *jp >= '0' && *jp <= '9')
                jp++;
        }
        if (isint) {
            if (nd > 18)
                fatal("json.parse", "integer too long");
            long long x = 0;
            for (const char *q = d0; q < d0 + nd; q++)
                x = 10 * x + (*q - '0');
            v->t = JINT;
            v->i = neg ? -x : x;
        } else {
            v->t = JNUM;
        }
        (void)s;
        return v;
    }
    if (jend - jp >= 4 && !strncmp(jp, "true", 4)) {
        v->t = JBOOL;
        jp += 4;
        return v;
    }
    if (jend - jp >= 5 && !strncmp(jp, "false", 5)) {
        v->t = JBOOL;
        jp += 5;
        return v;
    }
    if (jend - jp >= 4 && !strncmp(jp, "null", 4)) {
        v->t = JNULL;
        jp += 4;
        return v;
    }
    fatal("json.parse", "unexpected character '%c'", ch);
    return NULL;
}

static jv *jload(const char *path)
{
    FILE *f = fopen(path, "rb");
    if (!f)
        fatal("json.read", "cannot open %s", path);
    size_t cap = 1 << 16, n = 0;
    char *buf = xmalloc(cap);
    for (;;) {
        if (n == cap) {
            cap *= 2;
            buf = xrealloc(buf, cap);
        }
        size_t r = fread(buf + n, 1, cap - n, f);
        if (r == 0)
            break;
        n += r;
    }
    fclose(f);
    jp = buf;
    jend = buf + n;
    jv *v = jparse(0);
    jws();
    if (jp != jend)
        fatal("json.parse", "trailing data after top-level value");
    return v;
}

/* --------------------------------------------------------- certificate data */

typedef struct {
    int m, a, D;
    int ntops;
    int (*tops)[MAXM];
    int *tlen;
    int **codes;
} cert;

static long long binom_ll(int n, int k)
{
    if (k < 0 || k > n)
        return 0;
    long long r = 1;
    for (int i = 1; i <= k; i++)
        r = r * (n - k + i) / i;
    return r;
}

static void load_cert(const char *path, cert *C)
{
    jv *root = jload(path);
    if (root->t != JOBJ)
        fatal("json.schema", "top-level value is not an object");
    jv *vm = NULL, *va = NULL, *vD = NULL, *vt = NULL, *vtr = NULL;
    int seen_stats = 0;
    for (int i = 0; i < root->n; i++) {
        const char *k = root->k[i];
        jv **slot = NULL;
        if (!strcmp(k, "m"))
            slot = &vm;
        else if (!strcmp(k, "a"))
            slot = &va;
        else if (!strcmp(k, "D"))
            slot = &vD;
        else if (!strcmp(k, "tops"))
            slot = &vt;
        else if (!strcmp(k, "tree"))
            slot = &vtr;
        else if (!strcmp(k, "stats")) {
            if (seen_stats++)
                fatal("json.schema", "duplicate key stats");
            continue; /* informational only, never read */
        } else
            fatal("json.schema", "unknown key \"%s\"", k);
        if (*slot)
            fatal("json.schema", "duplicate key \"%s\"", k);
        *slot = root->a[i];
    }
    if (!vm || !va || !vD || !vt || !vtr)
        fatal("json.schema", "missing one of m, a, D, tops, tree");
    if (vm->t != JINT || va->t != JINT || vD->t != JINT)
        fatal("json.schema", "m, a, D must be integers");
    C->m = (int)vm->i;
    C->a = (int)va->i;
    C->D = (int)vD->i;
    if (vm->i < 1 || vm->i > MAXM)
        fatal("C1.header", "m=%lld outside 1..%d", vm->i, MAXM);
    if (va->i < 1 || va->i > 64)
        fatal("C1.header", "a=%lld outside 1..64", va->i);
    if (C->D != C->a + C->m - 2)
        fatal("C1.header", "D=%d but a+m-2=%d", C->D, C->a + C->m - 2);
    if (C->a + C->m - 1 > QMAX - 2 || C->D + 1 > MAXDP1 || C->D + 3 > CMAX)
        fatal("C1.header", "(m,a)=(%d,%d) too large for this checker's tables", C->m, C->a);
    if (vt->t != JARR || vtr->t != JARR)
        fatal("json.schema", "tops and tree must be arrays");
    C->ntops = vt->n;
    C->tops = xmalloc((size_t)vt->n * sizeof(*C->tops));
    for (int t = 0; t < vt->n; t++) {
        jv *e = vt->a[t];
        if (e->t != JARR || e->n != C->m)
            fatal("C1.tops", "top %d is not an array of length m=%d", t, C->m);
        for (int l = 0; l < C->m; l++) {
            if (e->a[l]->t != JINT)
                fatal("C1.tops", "top %d entry %d is not an integer", t, l);
            if (e->a[l]->i < -1000000 || e->a[l]->i > 1000000)
                fatal("C1.tops", "top %d entry %d out of range", t, l);
            C->tops[t][l] = (int)e->a[l]->i;
        }
    }
    if (vtr->n != vt->n)
        fatal("C2.tree", "tree has %d code lists but tops has %d entries", vtr->n, vt->n);
    C->tlen = xmalloc((size_t)vtr->n * sizeof(int));
    C->codes = xmalloc((size_t)vtr->n * sizeof(int *));
    for (int t = 0; t < vtr->n; t++) {
        jv *e = vtr->a[t];
        if (e->t != JARR)
            fatal("C2.tree", "tree[%d] is not an array", t);
        C->tlen[t] = e->n;
        C->codes[t] = xmalloc((size_t)e->n * sizeof(int));
        for (int i = 0; i < e->n; i++) {
            if (e->a[i]->t != JINT)
                fatal("C2.tree", "tree[%d][%d] is not an integer", t, i);
            if (e->a[i]->i < -1 || e->a[i]->i >= C->m)
                fatal("C2.tree", "tree[%d][%d]=%lld is not in [-1, m-1]", t, i, e->a[i]->i);
            C->codes[t][i] = (int)e->a[i]->i;
        }
    }
}

/* C1: tops must be exactly all nondecreasing tuples in {0..D}^m, lexicographic order */
static void check_tops(const cert *C)
{
    int m = C->m, D = C->D;
    int cur[MAXM];
    for (int l = 0; l < m; l++)
        cur[l] = 0;
    long long expect = binom_ll(D + m, m);
    int t = 0;
    for (;;) {
        if (t >= C->ntops)
            fatal("C1.tops", "only %d tops, expected %lld", C->ntops, expect);
        for (int l = 0; l < m; l++)
            if (C->tops[t][l] != cur[l])
                fatal("C1.tops", "top %d differs from the %d-th nondecreasing tuple", t, t);
        t++;
        /* next nondecreasing tuple in lexicographic order */
        int l = m - 1;
        while (l >= 0 && cur[l] == D)
            l--;
        if (l < 0)
            break;
        cur[l]++;
        for (int q = l + 1; q < m; q++)
            cur[q] = cur[l];
    }
    if (t != C->ntops)
        fatal("C1.tops", "%d tops, expected %d", C->ntops, t);
    if ((long long)t != expect)
        fatal("C1.tops", "enumeration count %d != C(D+m,m)=%lld", t, expect);
    pass("C1.tops", "%d = C(%d,%d) top patterns, exactly the nondecreasing tuples of {0..%d}^%d in "
         "lexicographic order; cells cover [0,%d) = [0,a+m-1)", t, D + m, m, D, m, D + 1);
}

/* ------------------------------------------------------- dyadic intervals */

typedef struct {
    int c, num, L;
} ival; /* [c + num/2^L, c + (num+1)/2^L) */

static int ival_eq(ival x, ival y) { return x.c == y.c && x.num == y.num && x.L == y.L; }

static int ival_strictly_left(ival x, ival y) /* sup x <= inf y */
{
    long long hx = ((long long)x.c << LMAX_ALLOWED) + ((long long)(x.num + 1) << (LMAX_ALLOWED - x.L));
    long long ly = ((long long)y.c << LMAX_ALLOWED) + ((long long)y.num << (LMAX_ALLOWED - y.L));
    return hx <= ly;
}

static int ival_inside_cell(ival x, int c)
{
    return x.c == c && x.L >= 0 && x.L <= LMAX_ALLOWED && x.num >= 0 && (long long)x.num < (1LL << x.L);
}

typedef struct {
    int top;
    ival p[MAXM];
} leaf_t;

static leaf_t *g_leaves;
static int g_nleaves, g_capleaves;
static long long g_nodes, g_splits, g_children;
static int g_maxL;

/* split-node spans, recorded for the mutation tool */
typedef struct {
    int top, start, end;
} span_t;
static span_t *g_spans;
static int g_nspans, g_capspans;

static void check_pattern(const cert *C, int t, const ival *p)
{
    for (int l = 0; l < C->m; l++)
        if (!ival_inside_cell(p[l], C->tops[t][l]))
            fatal("C2.pattern", "top %d: interval %d not inside its top cell", t, l);
    for (int l = 0; l + 1 < C->m; l++)
        if (!ival_eq(p[l], p[l + 1]) && !ival_strictly_left(p[l], p[l + 1]))
            fatal("C2.pattern", "top %d: intervals %d,%d neither equal nor ordered", t, l, l + 1);
}

static void walk(const cert *C, int t, int *pos, const ival *p)
{
    int m = C->m;
    check_pattern(C, t, p);
    if (*pos >= C->tlen[t])
        fatal("C2.tree", "top %d: code list exhausted before the tree is complete", t);
    int start = *pos;
    int code = C->codes[t][(*pos)++];
    g_nodes++;
    if (code == -1) {
        if (g_nleaves == g_capleaves) {
            g_capleaves = g_capleaves ? 2 * g_capleaves : 1024;
            g_leaves = xrealloc(g_leaves, (size_t)g_capleaves * sizeof(leaf_t));
        }
        g_leaves[g_nleaves].top = t;
        memcpy(g_leaves[g_nleaves].p, p, sizeof(ival) * (size_t)m);
        for (int l = 0; l < m; l++)
            if (p[l].L > g_maxL)
                g_maxL = p[l].L;
        g_nleaves++;
        return;
    }
    if (code < 0 || code >= m)
        fatal("C2.tree", "top %d: bad code %d", t, code);
    g_splits++;
    int g0 = code, g1 = code;
    while (g0 > 0 && ival_eq(p[g0 - 1], p[code]))
        g0--;
    while (g1 + 1 < m && ival_eq(p[g1 + 1], p[code]))
        g1++;
    int r = g1 - g0 + 1;
    ival I = p[code];
    if (I.L + 1 > LMAX_ALLOWED)
        fatal("C2.tree", "top %d: dyadic level exceeds %d", t, LMAX_ALLOWED);
    ival Lh = {I.c, 2 * I.num, I.L + 1}, Rh = {I.c, 2 * I.num + 1, I.L + 1};
    /* the halves are disjoint, Lh strictly left of Rh, union = I */
    if (!ival_strictly_left(Lh, Rh) || ival_eq(Lh, Rh))
        fatal("C2.children", "internal: halves not ordered");
    int seen[MAXM + 1] = {0};
    for (int k = r; k >= 0; k--) {
        ival ch[MAXM];
        memcpy(ch, p, sizeof(ival) * (size_t)m);
        for (int q = 0; q < r; q++)
            ch[g0 + q] = (q < k) ? Lh : Rh;
        /* explicit child-structure checks */
        int nleft = 0, seen_right = 0;
        for (int l = 0; l < m; l++) {
            if (l < g0 || l > g1) {
                if (!ival_eq(ch[l], p[l]))
                    fatal("C2.children", "top %d: child changed a position outside the group", t);
            } else if (ival_eq(ch[l], Lh)) {
                if (seen_right)
                    fatal("C2.children", "top %d: left-half point after right-half point", t);
                nleft++;
            } else if (ival_eq(ch[l], Rh)) {
                seen_right = 1;
            } else
                fatal("C2.children", "top %d: group position not in a half", t);
        }
        if (nleft != k)
            fatal("C2.children", "top %d: child has %d left points, expected %d", t, nleft, k);
        seen[k]++;
        g_children++;
        walk(C, t, pos, ch);
    }
    for (int k = 0; k <= r; k++)
        if (seen[k] != 1)
            fatal("C2.children", "top %d: left-count %d visited %d times", t, k, seen[k]);
    if (g_nspans == g_capspans) {
        g_capspans = g_capspans ? 2 * g_capspans : 64;
        g_spans = xrealloc(g_spans, (size_t)g_capspans * sizeof(span_t));
    }
    g_spans[g_nspans].top = t;
    g_spans[g_nspans].start = start;
    g_spans[g_nspans].end = *pos;
    g_nspans++;
}

static int *g_leaf_first; /* first leaf index of each top, size ntops+1 */

static void parse_trees(const cert *C)
{
    g_leaf_first = xmalloc((size_t)(C->ntops + 1) * sizeof(int));
    for (int t = 0; t < C->ntops; t++) {
        ival p[MAXM];
        for (int l = 0; l < C->m; l++)
            p[l] = (ival){C->tops[t][l], 0, 0};
        int pos = 0;
        g_leaf_first[t] = g_nleaves;
        walk(C, t, &pos, p);
        if (pos != C->tlen[t])
            fatal("C2.tree", "top %d: %d codes consumed but the list has %d", t, pos, C->tlen[t]);
    }
    g_leaf_first[C->ntops] = g_nleaves;
}

/* grid count check: on a grid of G points per unit cell, sum over leaves of the number of
   strictly increasing grid tuples equals that of the top region (Vandermonde convolution) */
static void grid_count_check(const cert *C)
{
    int m = C->m;
    unsigned long G = (unsigned long)m << (g_maxL + 1);
    mpz_t top, sum, term, b;
    mpz_inits(top, sum, term, b, NULL);
    for (int t = 0; t < C->ntops; t++) {
        mpz_set_ui(top, 1);
        for (int l = 0; l < m;) {
            int r = 1;
            while (l + r < m && C->tops[t][l + r] == C->tops[t][l])
                r++;
            mpz_bin_uiui(b, G, (unsigned long)r);
            mpz_mul(top, top, b);
            l += r;
        }
        mpz_set_ui(sum, 0);
        for (int li = g_leaf_first[t]; li < g_leaf_first[t + 1]; li++) {
            const ival *p = g_leaves[li].p;
            mpz_set_ui(term, 1);
            for (int l = 0; l < m;) {
                int r = 1;
                while (l + r < m && ival_eq(p[l + r], p[l]))
                    r++;
                mpz_bin_uiui(b, G >> p[l].L, (unsigned long)r);
                mpz_mul(term, term, b);
                l += r;
            }
            mpz_add(sum, sum, term);
        }
        if (mpz_cmp(sum, top) != 0)
            fatal("C2.gridcount", "top %d: leaves count != top count on the grid G=%lu", t, G);
    }
    mpz_clears(top, sum, term, b, NULL);
    pass("C2.gridcount", "for every top, sum over its leaves of #(increasing grid tuples) equals the "
         "top's count, grid of G=%lu points per unit cell", G);
}

/* ------------------------------------------------- B-spline pieces (exact) */

static mpq_t P[QMAX + 1][CMAX + 1][PMAX]; /* P[q][c][e]: coefficient of x^e of M_q on [c,c+1) */
static mpz_t BIN[64][64];

static void poly_eval(mpq_t r, mpq_t *p, int n, const mpq_t x) /* sum_{e<n} p[e] x^e */
{
    mpq_set_ui(r, 0, 1);
    for (int e = n - 1; e >= 0; e--) {
        mpq_mul(r, r, x);
        mpq_add(r, r, p[e]);
    }
}

/* out[k] = coefficients of p(lo + h t) in t, n slots */
static void poly_affine(mpq_t *out, mpq_t *p, int n, const mpq_t lo, const mpq_t h)
{
    mpq_t lop[PMAX], hp, tmp, bq;
    mpq_inits(hp, tmp, bq, NULL);
    for (int e = 0; e < n; e++)
        mpq_init(lop[e]);
    mpq_set_ui(lop[0], 1, 1);
    for (int e = 1; e < n; e++)
        mpq_mul(lop[e], lop[e - 1], lo);
    mpq_set_ui(hp, 1, 1);
    for (int k = 0; k < n; k++) {
        mpq_set_ui(out[k], 0, 1);
        for (int e = k; e < n; e++) {
            mpq_set_z(bq, BIN[e][k]);
            mpq_mul(tmp, p[e], bq);
            mpq_mul(tmp, tmp, lop[e - k]);
            mpq_add(out[k], out[k], tmp);
        }
        mpq_mul(out[k], out[k], hp);
        mpq_mul(hp, hp, h);
    }
    for (int e = 0; e < n; e++)
        mpq_clear(lop[e]);
    mpq_clears(hp, tmp, bq, NULL);
}

/* Build M_q pieces from the convolution definition M_1 = 1_[0,1), M_{q+1}(x) = int_{x-1}^x M_q.
   On [c,c+1): M_{q+1}(x) = [A_c(x) - A_c(c)] + [A_{c-1}(c) - A_{c-1}(x-1)],  A_c' = P[q][c]. */
static void build_pieces(void)
{
    for (int n = 0; n < 64; n++)
        for (int k = 0; k < 64; k++) {
            mpz_init(BIN[n][k]);
            if (k <= n)
                mpz_bin_uiui(BIN[n][k], (unsigned long)n, (unsigned long)k);
        }
    for (int q = 0; q <= QMAX; q++)
        for (int c = 0; c <= CMAX; c++)
            for (int e = 0; e < PMAX; e++)
                mpq_init(P[q][c][e]);
    mpq_set_ui(P[1][0][0], 1, 1);
    mpq_t A[CMAX + 1][PMAX], sh[PMAX], v1, v2, xc, mone, one;
    for (int c = 0; c <= CMAX; c++)
        for (int e = 0; e < PMAX; e++)
            mpq_init(A[c][e]);
    for (int e = 0; e < PMAX; e++)
        mpq_init(sh[e]);
    mpq_inits(v1, v2, xc, mone, one, NULL);
    mpq_set_si(mone, -1, 1);
    mpq_set_ui(one, 1, 1);
    for (int q = 1; q < QMAX; q++) {
        for (int c = 0; c <= CMAX; c++) {
            mpq_set_ui(A[c][0], 0, 1);
            for (int e = 0; e + 1 < PMAX; e++) {
                mpq_set_ui(v1, 1, (unsigned long)(e + 1));
                mpq_mul(A[c][e + 1], P[q][c][e], v1);
            }
        }
        for (int c = 0; c <= CMAX; c++) {
            mpq_set_ui(xc, (unsigned long)c, 1);
            for (int e = 0; e < PMAX; e++)
                mpq_set(P[q + 1][c][e], A[c][e]);
            poly_eval(v1, A[c], PMAX, xc);
            mpq_sub(P[q + 1][c][0], P[q + 1][c][0], v1);
            if (c >= 1) {
                poly_eval(v2, A[c - 1], PMAX, xc);
                mpq_add(P[q + 1][c][0], P[q + 1][c][0], v2);
                poly_affine(sh, A[c - 1], PMAX, mone, one); /* A_{c-1}(x-1) */
                for (int e = 0; e < PMAX; e++)
                    mpq_sub(P[q + 1][c][e], P[q + 1][c][e], sh[e]);
            }
        }
    }
    for (int c = 0; c <= CMAX; c++)
        for (int e = 0; e < PMAX; e++)
            mpq_clear(A[c][e]);
    for (int e = 0; e < PMAX; e++)
        mpq_clear(sh[e]);
    mpq_clears(v1, v2, xc, mone, one, NULL);
}

/* M_q(x) for rational x, from the pieces (half-open cells) */
static void Mq_eval(mpq_t r, int q, const mpq_t x)
{
    mpz_t fl;
    mpz_init(fl);
    mpz_fdiv_q(fl, mpq_numref(x), mpq_denref(x));
    if (mpz_sgn(fl) < 0 || mpz_cmp_ui(fl, CMAX) > 0)
        mpq_set_ui(r, 0, 1);
    else
        poly_eval(r, P[q][mpz_get_ui(fl)], PMAX, x);
    mpz_clear(fl);
}

/* --------------------------------------------------------------- self-tests */

static void bareiss_det(mpz_t det, mpz_t A[MAXM][MAXM], int n);

static void selftest_pieces(void)
{
    mpq_t v, w, x, t, tmp;
    mpq_inits(v, w, x, t, tmp, NULL);
    /* (d) support: piece of M_q on cells c >= q is the zero polynomial; degree <= q-1 */
    for (int q = 1; q <= QMAX; q++)
        for (int c = 0; c <= CMAX; c++)
            for (int e = 0; e < PMAX; e++) {
                if ((c >= q || e > q - 1) && mpq_sgn(P[q][c][e]) != 0)
                    fatal("selftest.support", "M_%d piece on cell %d has nonzero x^%d coefficient", q, c, e);
            }
    pass("selftest.support", "piece of M_q on every cell c in [q,%d] is 0 and deg <= q-1, q=1..%d "
         "(so K=0 if some s_l >= a+m-1; M_q=0 on x<0 by definition)", CMAX, QMAX);

    /* (a) Eulerian numbers: E(N,k) = (N+1)! M_{N+2}(k+1), both adjacent pieces */
    long long Aeu[16][16];
    memset(Aeu, 0, sizeof(Aeu));
    Aeu[1][0] = 1;
    for (int n = 2; n <= 14; n++)
        for (int k = 0; k < n; k++)
            Aeu[n][k] = (long long)(k + 1) * Aeu[n - 1][k] + (k ? (long long)(n - k) * Aeu[n - 1][k - 1] : 0);
    int ntest = 0;
    for (int N = 0; N <= 12; N++) {
        long long fact = 1;
        for (int i = 2; i <= N + 1; i++)
            fact *= i;
        long long tot = 0;
        for (int k = 0; k <= N + 1; k++) {
            long long E = (k <= N) ? Aeu[N + 1][k] : 0;
            tot += E;
            int q = N + 2;
            mpq_set_ui(x, (unsigned long)(k + 1), 1);
            for (int side = 0; side < 2; side++) {
                int cell = side ? k : k + 1; /* right piece and left piece at the knot k+1 */
                poly_eval(v, P[q][cell], PMAX, x);
                mpq_set_ui(tmp, (unsigned long)fact, 1);
                mpq_mul(v, v, tmp);
                mpq_set_si(w, E, 1);
                if (!mpq_equal(v, w))
                    fatal("selftest.eulerian", "N=%d k=%d side=%d: (N+1)! M_{N+2}(k+1) != E(N,k)=%lld", N, k, side, E);
                ntest++;
            }
        }
        if (tot != fact)
            fatal("selftest.eulerian", "N=%d: Eulerian numbers do not sum to (N+1)!", N);
    }
    pass("selftest.eulerian", "(N+1)! M_{N+2}(k+1) = E(N,k) for 0<=k<=N+1, 0<=N<=12, from both adjacent "
         "pieces (%d exact comparisons; E by the descent recurrence, rows sum to (N+1)!)", ntest);

    /* (b) truncated-power formula at rational points */
    static const int tn[] = {0, 1, 1, 5, 7, 99}, td[] = {1, 3, 2, 7, 8, 100};
    ntest = 0;
    for (int q = 2; q <= QMAX; q++)
        for (int c = -1; c <= q + 1 && c <= CMAX; c++)
            for (int z = 0; z < 6; z++) {
                mpq_set_si(x, (long)c * td[z] + tn[z], (unsigned long)td[z]);
                mpq_canonicalize(x);
                /* direct: (1/(q-1)!) sum_{i=0}^{q} (-1)^i C(q,i) (x-i)_+^{q-1} */
                mpq_set_ui(w, 0, 1);
                for (int i = 0; i <= q; i++) {
                    mpq_set_si(tmp, i, 1);
                    mpq_sub(t, x, tmp);
                    if (mpq_sgn(t) <= 0)
                        continue; /* (x-i)_+^{q-1} = 0 for x <= i, q >= 2 */
                    mpq_set_ui(tmp, 1, 1);
                    for (int e = 0; e < q - 1; e++)
                        mpq_mul(tmp, tmp, t);
                    mpq_t bq;
                    mpq_init(bq);
                    mpq_set_z(bq, BIN[q][i]);
                    mpq_mul(tmp, tmp, bq);
                    mpq_clear(bq);
                    if (i & 1)
                        mpq_sub(w, w, tmp);
                    else
                        mpq_add(w, w, tmp);
                }
                long long f = 1;
                for (int i = 2; i <= q - 1; i++)
                    f *= i;
                mpq_set_ui(tmp, 1, (unsigned long)f);
                mpq_mul(w, w, tmp);
                Mq_eval(v, q, x);
                if (!mpq_equal(v, w))
                    fatal("selftest.truncpower", "M_%d at a test point disagrees with truncated-power formula", q);
                ntest++;
            }
    pass("selftest.truncpower", "convolution pieces = truncated-power formula at %d rational points "
         "(q=2..%d, cells -1..q+1)", ntest, QMAX);

    /* (c) partition of unity sum_{c=0}^{q-1} M_q(t+c) = 1 as polynomials in t */
    mpq_t sh[PMAX], acc[PMAX], lo, h;
    for (int e = 0; e < PMAX; e++) {
        mpq_init(sh[e]);
        mpq_init(acc[e]);
    }
    mpq_inits(lo, h, NULL);
    for (int q = 1; q <= QMAX; q++) {
        for (int e = 0; e < PMAX; e++)
            mpq_set_ui(acc[e], 0, 1);
        for (int c = 0; c < q && c <= CMAX; c++) {
            mpq_set_ui(lo, (unsigned long)c, 1);
            mpq_set_ui(h, 1, 1);
            poly_affine(sh, P[q][c], PMAX, lo, h);
            for (int e = 0; e < PMAX; e++)
                mpq_add(acc[e], acc[e], sh[e]);
        }
        for (int e = 0; e < PMAX; e++)
            if (mpq_cmp_ui(acc[e], e == 0 ? 1 : 0, 1) != 0)
                fatal("selftest.unity", "partition of unity fails for q=%d", q);
    }
    pass("selftest.unity", "sum_{c<q} M_q(t+c) = 1 identically in t, q=1..%d", QMAX);
    for (int e = 0; e < PMAX; e++) {
        mpq_clear(sh[e]);
        mpq_clear(acc[e]);
    }
    mpq_clears(lo, h, NULL);
    mpq_clears(v, w, x, t, tmp, NULL);
}

/* K_{3,3}(31/32, 33/32, 9/8) < 0, evaluated exactly (witness for negative control (a)) */
static void selftest_k33_witness(void)
{
    static const long sn[3] = {31, 33, 9}, sd[3] = {32, 32, 8};
    mpq_t M[3][3], x, f;
    mpq_inits(x, f, NULL);
    for (int i = 0; i < 3; i++)
        for (int l = 0; l < 3; l++) {
            mpq_init(M[i][l]);
            mpq_set_si(x, sn[l], (unsigned long)sd[l]);
            mpq_canonicalize(x);
            Mq_eval(M[i][l], 3 + i, x);
        }
    /* exact 3x3 determinant by the rule of Sarrus */
    mpq_t det, tmp;
    mpq_inits(det, tmp, NULL);
    static const int pr[6][3] = {{0, 1, 2}, {1, 2, 0}, {2, 0, 1}, {0, 2, 1}, {2, 1, 0}, {1, 0, 2}};
    for (int s = 0; s < 6; s++) {
        mpq_set(tmp, M[0][pr[s][0]]);
        mpq_mul(tmp, tmp, M[1][pr[s][1]]);
        mpq_mul(tmp, tmp, M[2][pr[s][2]]);
        if (s < 3)
            mpq_add(det, det, tmp);
        else
            mpq_sub(det, det, tmp);
    }
    if (mpq_sgn(det) >= 0)
        fatal("selftest.k33witness", "K_{3,3}(31/32,33/32,9/8) is not negative");
    char *s = mpq_get_str(NULL, 10, det);
    pass("selftest.k33witness", "K_{3,3}(31/32, 33/32, 9/8) = %s < 0 (exact)", s);
    free(s);
    for (int i = 0; i < 3; i++)
        for (int l = 0; l < 3; l++)
            mpq_clear(M[i][l]);
    mpq_clears(x, f, det, tmp, NULL);
}

/* -------------------------------------------- Bernstein data on intervals */

/* b[i][j], rows i=0..m-1 (M_{a+i}), j=0..D, on interval I, by Taylor composition then
   t^k = sum_{j>=k} C(j,k)/C(D,k) B^D_j(t). */
static void bern_taylor(mpq_t b[MAXM][MAXDP1], int a, int m, int D, ival I)
{
    mpq_t lo, h, coef[PMAX], tmp;
    mpq_inits(lo, h, tmp, NULL);
    for (int e = 0; e < PMAX; e++)
        mpq_init(coef[e]);
    mpq_set_si(lo, ((long)I.c << I.L) + I.num, 1UL << I.L);
    mpq_canonicalize(lo);
    mpq_set_ui(h, 1, 1UL << I.L);
    mpq_canonicalize(h);
    for (int i = 0; i < m; i++) {
        poly_affine(coef, P[a + i][I.c], PMAX, lo, h);
        for (int e = D + 1; e < PMAX; e++)
            if (mpq_sgn(coef[e]) != 0)
                fatal("C3.bernstein", "piece degree exceeds D");
        for (int j = 0; j <= D; j++) {
            mpq_set_ui(b[i][j], 0, 1);
            for (int k = 0; k <= j; k++) {
                mpq_set_z(tmp, BIN[j][k]);
                mpz_mul(mpq_denref(tmp), mpq_denref(tmp), BIN[D][k]);
                mpq_canonicalize(tmp);
                mpq_mul(tmp, tmp, coef[k]);
                mpq_add(b[i][j], b[i][j], tmp);
            }
        }
    }
    for (int e = 0; e < PMAX; e++)
        mpq_clear(coef[e]);
    mpq_clears(lo, h, tmp, NULL);
}

/* cross-checks of the Bernstein data of one interval:
   (1) sum_j b_j C(D,j) t^j (1-t)^(D-j) == M_q(lo + h t) at rational t (direct evaluation);
   (2) for L >= 1, de Casteljau halving of the parent's coefficients gives the same b. */
static void bern_crosscheck(mpq_t b[MAXM][MAXDP1], int a, int m, int D, ival I)
{
    static const int tn[] = {0, 1, 1, 3, 9, 999}, td[] = {1, 3, 2, 4, 10, 1000};
    mpq_t t, omt, x, s, tmp, pw, val, lo, h;
    mpq_inits(t, omt, x, s, tmp, pw, val, lo, h, NULL);
    mpq_set_si(lo, ((long)I.c << I.L) + I.num, 1UL << I.L);
    mpq_canonicalize(lo);
    mpq_set_ui(h, 1, 1UL << I.L);
    mpq_canonicalize(h);
    for (int z = 0; z < 6; z++) {
        mpq_set_ui(t, (unsigned long)tn[z], (unsigned long)td[z]);
        mpq_canonicalize(t);
        mpq_set_ui(omt, 1, 1);
        mpq_sub(omt, omt, t);
        mpq_mul(x, h, t);
        mpq_add(x, x, lo);
        for (int i = 0; i < m; i++) {
            mpq_set_ui(s, 0, 1);
            for (int j = 0; j <= D; j++) {
                mpq_set_z(pw, BIN[D][j]);
                for (int e = 0; e < j; e++)
                    mpq_mul(pw, pw, t);
                for (int e = 0; e < D - j; e++)
                    mpq_mul(pw, pw, omt);
                mpq_mul(tmp, pw, b[i][j]);
                mpq_add(s, s, tmp);
            }
            Mq_eval(val, a + i, x);
            if (!mpq_equal(s, val))
                fatal("C3.bernstein", "interval (%d,%d,%d) row %d: Bernstein form != M_q at t=%d/%d",
                      I.c, I.num, I.L, i, tn[z], td[z]);
        }
    }
    if (I.L >= 1) {
        ival par = {I.c, I.num >> 1, I.L - 1};
        int right = I.num & 1;
        mpq_t pb[MAXM][MAXDP1];
        for (int i = 0; i < m; i++)
            for (int j = 0; j <= D; j++)
                mpq_init(pb[i][j]);
        bern_taylor(pb, a, m, D, par);
        for (int i = 0; i < m; i++)
            for (int j = 0; j <= D; j++) {
                mpq_set_ui(s, 0, 1);
                if (!right) { /* left_j = 2^-j sum_{u<=j} C(j,u) b_u */
                    for (int u = 0; u <= j; u++) {
                        mpq_set_z(tmp, BIN[j][u]);
                        mpq_mul(tmp, tmp, pb[i][u]);
                        mpq_add(s, s, tmp);
                    }
                    mpq_set_ui(tmp, 1, 1UL << j);
                } else { /* right_j = 2^-(D-j) sum_{u>=j} C(D-j,u-j) b_u */
                    for (int u = j; u <= D; u++) {
                        mpq_set_z(tmp, BIN[D - j][u - j]);
                        mpq_mul(tmp, tmp, pb[i][u]);
                        mpq_add(s, s, tmp);
                    }
                    mpq_set_ui(tmp, 1, 1UL << (D - j));
                }
                mpq_mul(s, s, tmp);
                if (!mpq_equal(s, b[i][j]))
                    fatal("C3.bernstein", "interval (%d,%d,%d): de Casteljau halving disagrees", I.c, I.num, I.L);
            }
        for (int i = 0; i < m; i++)
            for (int j = 0; j <= D; j++)
                mpq_clear(pb[i][j]);
    }
    mpq_clears(t, omt, x, s, tmp, pw, val, lo, h, NULL);
}

typedef struct {
    ival I;
    int64_t V[MAXDP1][MAXM]; /* V[j][i]: primitive integer multiple of b^I_j */
    mpq_t mult[MAXDP1];      /* V[j] = mult[j] * b^I_j, mult[j] > 0 (1 for a zero vector) */
} itab_t;
static itab_t *g_it;
static int g_nit;
static int (*g_leaf_iv)[MAXM];
static int g_entry_bits;
static mpz_t g_maxnorm2;

static int itab_find(ival I)
{
    for (int k = 0; k < g_nit; k++)
        if (ival_eq(g_it[k].I, I))
            return k;
    return -1;
}

static void build_interval_table(const cert *C)
{
    int m = C->m, D = C->D;
    g_it = xmalloc(sizeof(itab_t) * (size_t)(g_nleaves * m + 1));
    g_leaf_iv = xmalloc(sizeof(*g_leaf_iv) * (size_t)(g_nleaves + 1));
    for (int li = 0; li < g_nleaves; li++)
        for (int l = 0; l < m; l++) {
            int k = itab_find(g_leaves[li].p[l]);
            if (k < 0) {
                k = g_nit++;
                g_it[k].I = g_leaves[li].p[l];
            }
            g_leaf_iv[li][l] = k;
        }
    mpq_t b[MAXM][MAXDP1];
    for (int i = 0; i < m; i++)
        for (int j = 0; j <= D; j++)
            mpq_init(b[i][j]);
    mpz_t den, g, z, bound, n2, sq;
    mpz_inits(den, g, z, bound, n2, sq, NULL);
    mpz_init_set_ui(g_maxnorm2, 0);
    mpz_ui_pow_ui(bound, 2, ENTRY_BITS);
    g_entry_bits = 0;
    for (int k = 0; k < g_nit; k++) {
        ival I = g_it[k].I;
        bern_taylor(b, C->a, m, D, I);
        bern_crosscheck(b, C->a, m, D, I);
        for (int j = 0; j <= D; j++) {
            mpz_set_ui(den, 1);
            for (int i = 0; i < m; i++)
                mpz_lcm(den, den, mpq_denref(b[i][j]));
            mpz_set_ui(g, 0);
            mpz_t ent[MAXM];
            for (int i = 0; i < m; i++) {
                mpz_init(ent[i]);
                mpz_divexact(ent[i], den, mpq_denref(b[i][j]));
                mpz_mul(ent[i], ent[i], mpq_numref(b[i][j]));
                mpz_gcd(g, g, ent[i]);
            }
            /* multiplier den/g > 0: signs of all minors are preserved */
            mpz_set_ui(n2, 0);
            for (int i = 0; i < m; i++) {
                if (mpz_sgn(g) > 0)
                    mpz_divexact(ent[i], ent[i], g);
                if (mpz_cmpabs(ent[i], bound) >= 0)
                    fatal("C4.bound", "integer Bernstein entry exceeds 2^%d", ENTRY_BITS);
                int bits = (int)mpz_sizeinbase(ent[i], 2);
                if (mpz_sgn(ent[i]) != 0 && bits > g_entry_bits)
                    g_entry_bits = bits;
                g_it[k].V[j][i] = (int64_t)mpz_get_si(ent[i]);
                mpz_mul(sq, ent[i], ent[i]);
                mpz_add(n2, n2, sq);
                mpz_clear(ent[i]);
            }
            if (mpz_cmp(n2, g_maxnorm2) > 0)
                mpz_set(g_maxnorm2, n2);
            /* record the multiplier and re-verify V[j] = mult * b_j exactly, mult > 0 */
            mpq_init(g_it[k].mult[j]);
            if (mpz_sgn(g) > 0) {
                mpq_set_num(g_it[k].mult[j], den);
                mpq_set_den(g_it[k].mult[j], g);
                mpq_canonicalize(g_it[k].mult[j]);
            } else
                mpq_set_ui(g_it[k].mult[j], 1, 1);
            if (mpq_sgn(g_it[k].mult[j]) <= 0)
                fatal("C3.scaling", "non-positive multiplier");
            {
                mpq_t pr, vq;
                mpq_inits(pr, vq, NULL);
                for (int i = 0; i < m; i++) {
                    mpq_mul(pr, g_it[k].mult[j], b[i][j]);
                    mpq_set_si(vq, (long)g_it[k].V[j][i], 1);
                    if (!mpq_equal(pr, vq))
                        fatal("C3.scaling", "integer vector is not mult * b_j");
                }
                mpq_clears(pr, vq, NULL);
            }
        }
    }
    for (int i = 0; i < m; i++)
        for (int j = 0; j <= D; j++)
            mpq_clear(b[i][j]);
    /* Hadamard: |det| <= prod of column norms <= maxnorm^m; need maxnorm^(2m) < 2^(2(64 NW - 1)) */
    mpz_pow_ui(z, g_maxnorm2, (unsigned long)m);
    mpz_ui_pow_ui(bound, 2, (unsigned long)(2 * (64 * NW - 1)));
    if (mpz_cmp(z, bound) >= 0)
        fatal("C4.bound", "Hadamard bound not below 2^%d", 64 * NW - 1);
    long hb = (long)(mpz_sizeinbase(z, 2) + 1) / 2;
    pass("C3.bernstein", "%d distinct leaf intervals; Bernstein coefficients (Taylor composition) agree with "
         "direct evaluation at 6 rational t per row and with de Casteljau halving of the parent", g_nit);
    pass("C3.scaling", "every integer vector V^I_j equals mult^I_j * b^I_j exactly with mult^I_j > 0 "
         "(so sign det[V_J] = sign det[b_J])");
    pass("C4.bound", "primitive integer vectors, max entry %d bits (< 2^%d); Hadamard bound for every "
         "minor <= 2^%ld < 2^%d, so arithmetic mod 2^%d is exact", g_entry_bits, ENTRY_BITS, hb,
         64 * NW - 1, 64 * NW);
    mpz_clears(den, g, z, bound, n2, sq, NULL);
}

/* ------------------------------------- (64*NW)-bit two's complement ring */

typedef struct {
    uint64_t w[NW];
} uring;

/* acc += sgn * x * a  (mod 2^(64 NW)), x int64 with |x| < 2^63, sgn = +-1 */
static inline void uring_addmul(uring *acc, const uring *a, int64_t x, int negate)
{
    uint64_t u = (x < 0) ? (uint64_t)(-x) : (uint64_t)x;
    int neg = (x < 0) ^ negate;
    uint64_t p[NW], c = 0;
    for (int i = 0; i < NW; i++) {
        u128 t = (u128)a->w[i] * u + c;
        p[i] = (uint64_t)t;
        c = (uint64_t)(t >> 64);
    }
    if (!neg) {
        uint64_t cy = 0;
        for (int i = 0; i < NW; i++) {
            u128 t = (u128)acc->w[i] + p[i] + cy;
            acc->w[i] = (uint64_t)t;
            cy = (uint64_t)(t >> 64);
        }
    } else {
        uint64_t br = 0;
        for (int i = 0; i < NW; i++) {
            u128 sb = (u128)p[i] + br;
            br = (u128)acc->w[i] < sb;
            acc->w[i] = (uint64_t)((u128)acc->w[i] - sb);
        }
    }
}

static inline int uring_iszero(const uring *a)
{
    uint64_t o = 0;
    for (int i = 0; i < NW; i++)
        o |= a->w[i];
    return o == 0;
}

static void uring_to_mpz(mpz_t r, const uring *a)
{
    uring v = *a;
    int neg = (int)(v.w[NW - 1] >> 63);
    if (neg) { /* two's complement negate */
        for (int i = 0; i < NW; i++)
            v.w[i] = ~v.w[i];
        for (int i = 0; i < NW; i++)
            if (++v.w[i] != 0)
                break;
    }
    mpz_import(r, NW, -1, sizeof(uint64_t), 0, 0, v.w);
    if (neg)
        mpz_neg(r, r);
}

/* exterior-product expansion tables: for a row subset S (bitmask) with |S| = p,
   wedge_p[S] = sum_q (-1)^(q+p-1) v[s_q] wedge_{p-1}[S \ s_q], s_0 < ... < s_{p-1} the rows of S
   (Laplace expansion along the last column). */
typedef struct {
    int nt;
    int row[MAXM], neg[MAXM], sub[MAXM];
} terms_t;
static terms_t TL[1 << MAXM];
static int MASKS[MAXM + 1][1 << MAXM], NMASK[MAXM + 1];

static void build_terms(int m)
{
    memset(NMASK, 0, sizeof(NMASK));
    for (int S = 0; S < (1 << m); S++) {
        int p = __builtin_popcount((unsigned)S);
        MASKS[p][NMASK[p]++] = S;
        TL[S].nt = 0;
        int q = 0;
        for (int i = 0; i < m; i++)
            if (S >> i & 1) {
                int k = TL[S].nt++;
                TL[S].row[k] = i;
                TL[S].neg[k] = ((q + p - 1) & 1);
                TL[S].sub[k] = S & ~(1 << i);
                q++;
            }
    }
}

/* determinant of the matrix with columns col[0..m-1] (each m entries), by the wedge recursion */
static void wedge_det(uring *out, const int64_t *const *col, int m)
{
    static uring W[MAXM + 1][1 << MAXM];
    memset(&W[0][0], 0, sizeof(uring));
    W[0][0].w[0] = 1;
    for (int k = 0; k < m; k++)
        for (int s = 0; s < NMASK[k + 1]; s++) {
            int S = MASKS[k + 1][s];
            uring acc = {{0}};
            for (int q = 0; q < TL[S].nt; q++)
                uring_addmul(&acc, &W[k][TL[S].sub[q]], col[k][TL[S].row[q]], TL[S].neg[q]);
            W[k + 1][S] = acc;
        }
    *out = W[m][(1 << m) - 1];
}

/* Bareiss fraction-free elimination; A is destroyed */
static void bareiss_det(mpz_t det, mpz_t A[MAXM][MAXM], int n)
{
    int sign = 1;
    mpz_t prev, t1, t2;
    mpz_inits(prev, t1, t2, NULL);
    mpz_set_ui(prev, 1);
    for (int k = 0; k + 1 < n; k++) {
        if (mpz_sgn(A[k][k]) == 0) {
            int r = -1;
            for (int i = k + 1; i < n; i++)
                if (mpz_sgn(A[i][k]) != 0) {
                    r = i;
                    break;
                }
            if (r < 0) {
                mpz_set_ui(det, 0);
                mpz_clears(prev, t1, t2, NULL);
                return;
            }
            for (int j = 0; j < n; j++)
                mpz_swap(A[k][j], A[r][j]);
            sign = -sign;
        }
        for (int i = k + 1; i < n; i++)
            for (int j = k + 1; j < n; j++) {
                mpz_mul(t1, A[i][j], A[k][k]);
                mpz_mul(t2, A[i][k], A[k][j]);
                mpz_sub(t1, t1, t2);
                mpz_divexact(A[i][j], t1, prev);
            }
        mpz_set(prev, A[k][k]);
    }
    mpz_set(det, A[n - 1][n - 1]);
    if (sign < 0)
        mpz_neg(det, det);
    mpz_clears(prev, t1, t2, NULL);
}

static uint64_t rng_state = 0x9E3779B97F4A7C15ULL;
static uint64_t rng(void)
{
    rng_state ^= rng_state << 13;
    rng_state ^= rng_state >> 7;
    rng_state ^= rng_state << 17;
    return rng_state;
}

static void selftest_wedge(void)
{
    int ntest = 0;
    mpz_t A[MAXM][MAXM], d1, d2;
    for (int i = 0; i < MAXM; i++)
        for (int j = 0; j < MAXM; j++)
            mpz_init(A[i][j]);
    mpz_inits(d1, d2, NULL);
    for (int m = 1; m <= MAXM; m++) {
        build_terms(m);
        for (int rep = 0; rep < 4000; rep++) {
            int64_t cols[MAXM][MAXM];
            const int64_t *cp[MAXM];
            int mode = rep % 4;
            for (int l = 0; l < m; l++)
                for (int i = 0; i < m; i++) {
                    int64_t v = (int64_t)(rng() & ((1ULL << ENTRY_BITS) - 1));
                    if (mode == 1)
                        v &= 15;
                    if (mode == 3 && (rng() & 3) == 0)
                        v = 0;
                    if (rng() & 1)
                        v = -v;
                    if (rep % 7 == 0)
                        v = (int64_t)((1ULL << ENTRY_BITS) - 1) * ((rng() & 1) ? 1 : -1);
                    cols[l][i] = v;
                }
            if (mode == 2 && m >= 2) /* repeated column: det 0 */
                memcpy(cols[m - 1], cols[0], sizeof(cols[0]));
            for (int l = 0; l < m; l++)
                cp[l] = cols[l];
            uring w;
            wedge_det(&w, cp, m);
            uring_to_mpz(d1, &w);
            for (int i = 0; i < m; i++)
                for (int l = 0; l < m; l++)
                    mpz_set_si(A[i][l], cols[l][i]);
            bareiss_det(d2, A, m);
            if (mpz_cmp(d1, d2) != 0)
                fatal("selftest.wedge", "wedge det != Bareiss det (m=%d, rep=%d)", m, rep);
            if (mode == 2 && m >= 2 && mpz_sgn(d1) != 0)
                fatal("selftest.wedge", "repeated column gave nonzero det");
            ntest++;
        }
    }
    pass("selftest.wedge", "%d-bit wedge determinant = GMP Bareiss determinant on %d integer matrices "
         "(m=1..%d, entries up to 2^%d-1 in absolute value, incl. extreme and singular cases)",
         64 * NW, ntest, MAXM, ENTRY_BITS);
    for (int i = 0; i < MAXM; i++)
        for (int j = 0; j < MAXM; j++)
            mpz_clear(A[i][j]);
    mpz_clears(d1, d2, NULL);
}

/* ------------------------------------------------------- leaf minor sweep */

static int Lm, LD;
static const itab_t *Lcol[MAXM];
static int Lsame[MAXM];
static int Lj[MAXM];
static uring LW[MAXM + 1][1 << MAXM];
static unsigned long long n_minors, n_zero, n_neg, n_pos, leaf_minors, leaf_nonzero;
static unsigned long long xc_stride, xc_count, global_idx;
static int stop_first, first_neg_reported;
static int part_p = 0, part_np = 1, part_leaves = 0;
static int cur_leaf;
static mpz_t XA[MAXM][MAXM], xd1, xd2;

static void report_negative(const uring *val)
{
    if (first_neg_reported)
        return;
    first_neg_reported = 1;
    mpz_t z;
    mpz_init(z);
    uring_to_mpz(z, val);
    char *s = mpz_get_str(NULL, 10, z);
    printf("       first negative minor: leaf %d (top %d), intervals", cur_leaf, g_leaves[cur_leaf].top);
    for (int l = 0; l < Lm; l++) {
        ival I = g_leaves[cur_leaf].p[l];
        printf(" [%d+%d/2^%d]", I.c, I.num, I.L);
    }
    printf(", J = (");
    for (int l = 0; l < Lm; l++)
        printf("%s%d", l ? "," : "", Lj[l]);
    printf("), det = %s\n", s);
    free(s);
    mpz_clear(z);
}

static void crosscheck_minor(const uring *val)
{
    for (int i = 0; i < Lm; i++)
        for (int l = 0; l < Lm; l++)
            mpz_set_si(XA[i][l], Lcol[l]->V[Lj[l]][i]);
    bareiss_det(xd2, XA, Lm);
    uring_to_mpz(xd1, val);
    if (mpz_cmp(xd1, xd2) != 0)
        fatal("C4.crosscheck", "leaf %d: ring minor differs from GMP Bareiss minor", cur_leaf);
    xc_count++;
}

static void sweep(int k, int jprev)
{
    int jstart = (k > 0 && Lsame[k]) ? jprev + 1 : 0;
    const itab_t *T = Lcol[k];
    for (int j = jstart; j <= LD; j++) {
        const int64_t *v = T->V[j];
        Lj[k] = j;
        if (k == Lm - 1) {
            int S = (1 << Lm) - 1;
            uring acc = {{0}};
            for (int q = 0; q < TL[S].nt; q++) {
                int64_t x = v[TL[S].row[q]];
                if (x)
                    uring_addmul(&acc, &LW[k][TL[S].sub[q]], x, TL[S].neg[q]);
            }
            leaf_minors++;
            if (uring_iszero(&acc))
                n_zero++;
            else if (acc.w[NW - 1] >> 63) {
                n_neg++;
                report_negative(&acc);
                if (stop_first)
                    fatal("C4.minors", "negative leaf minor found (stopping at the first one)");
            } else {
                n_pos++;
                leaf_nonzero = 1;
            }
            if (xc_stride && (global_idx % xc_stride) == 0)
                crosscheck_minor(&acc);
            global_idx++;
            continue;
        }
        for (int s = 0; s < NMASK[k + 1]; s++) {
            int S = MASKS[k + 1][s];
            uring acc = {{0}};
            for (int q = 0; q < TL[S].nt; q++) {
                int64_t x = v[TL[S].row[q]];
                if (x)
                    uring_addmul(&acc, &LW[k][TL[S].sub[q]], x, TL[S].neg[q]);
            }
            LW[k + 1][S] = acc;
        }
        sweep(k + 1, j);
    }
}

static void check_leaves(const cert *C)
{
    Lm = C->m;
    LD = C->D;
    build_terms(Lm);
    for (int i = 0; i < MAXM; i++)
        for (int j = 0; j < MAXM; j++)
            mpz_init(XA[i][j]);
    mpz_inits(xd1, xd2, NULL);
    memset(LW, 0, sizeof(LW));
    LW[0][0].w[0] = 1;
    unsigned long long zero_leaves = 0;
    mpz_t expect, b;
    mpz_inits(expect, b, NULL);
    for (int li = 0; li < g_nleaves; li++) {
        if (g_leaves[li].top % part_np != part_p)
            continue;
        part_leaves++;
        cur_leaf = li;
        mpz_set_ui(expect, 1);
        for (int l = 0; l < Lm; l++) {
            Lcol[l] = &g_it[g_leaf_iv[li][l]];
            Lsame[l] = (l > 0 && g_leaf_iv[li][l] == g_leaf_iv[li][l - 1]);
        }
        for (int l = 0; l < Lm;) {
            int r = 1;
            while (l + r < Lm && Lsame[l + r])
                r++;
            mpz_bin_uiui(b, (unsigned long)(LD + 1), (unsigned long)r);
            mpz_mul(expect, expect, b);
            l += r;
        }
        leaf_minors = 0;
        leaf_nonzero = 0;
        sweep(0, -1);
        if (mpz_cmp_ui(expect, leaf_minors) != 0)
            fatal("C4.count", "leaf %d: %llu minors computed, prod C(D+1,r_g) expected", li, leaf_minors);
        n_minors += leaf_minors;
        if (!leaf_nonzero)
            zero_leaves++;
    }
    mpz_clears(expect, b, NULL);
    if (n_neg)
        fatal("C4.minors", "%llu of %llu leaf minors are NEGATIVE", n_neg, n_minors);
    pass("C4.minors", "all %llu leaf minors >= 0 exactly (positive %llu, zero %llu; %llu leaves with all minors "
         "zero); per-leaf count = prod_g C(D+1,r_g) at all %d leaves of part %d/%d (of %d leaves)", n_minors,
         n_pos, n_zero, zero_leaves, part_leaves, part_p, part_np, g_nleaves);
    if (xc_stride)
        pass("C4.crosscheck", "%llu minors (every %llu-th in sweep order) recomputed by GMP Bareiss "
             "elimination from the same integer vectors: all equal", xc_count, xc_stride);
}

/* -------------------------------- end-to-end test of the leaf identity (C3) */

/* exact determinant over Q by Gaussian elimination; A is destroyed */
static void mpq_det(mpq_t det, mpq_t A[MAXM][MAXM], int n)
{
    mpq_t f, t;
    mpq_inits(f, t, NULL);
    mpq_set_ui(det, 1, 1);
    for (int c = 0; c < n; c++) {
        int p = -1;
        for (int r = c; r < n; r++)
            if (mpq_sgn(A[r][c]) != 0) {
                p = r;
                break;
            }
        if (p < 0) {
            mpq_set_ui(det, 0, 1);
            break;
        }
        if (p != c) {
            for (int j = 0; j < n; j++)
                mpq_swap(A[c][j], A[p][j]);
            mpq_neg(det, det);
        }
        mpq_mul(det, det, A[c][c]);
        for (int r = c + 1; r < n; r++) {
            if (mpq_sgn(A[r][c]) == 0)
                continue;
            mpq_div(f, A[r][c], A[c][c]);
            for (int j = c; j < n; j++) {
                mpq_mul(t, f, A[c][j]);
                mpq_sub(A[r][j], A[r][j], t);
            }
        }
    }
    mpq_clears(f, t, NULL);
}

/* For one leaf and one sample point s in its region, check exactly
     K(s) = sum_J det[b^{I_0}_{j_0},...,b^{I_{m-1}}_{j_{m-1}}] prod_g det[B^D_{j_k}(t_l)]_{k,l in g},
   J strictly increasing inside each group.  det[b_J] = det[V_J] / prod mult (V from the sweep data). */
static unsigned long long id_terms;
static void identity_check_leaf(const cert *C, int li, int variant)
{
    int m = C->m, D = C->D, a = C->a;
    const int *iv = g_leaf_iv[li];
    int ng = 0, gpos[MAXM], gr[MAXM];
    for (int l = 0; l < m;) {
        int r = 1;
        while (l + r < m && iv[l + r] == iv[l])
            r++;
        gpos[ng] = l;
        gr[ng] = r;
        ng++;
        l += r;
    }
    mpq_t tl[MAXM], s, lo, h, lhs, rhs, term, tmp, A[MAXM][MAXM];
    mpq_inits(s, lo, h, lhs, rhs, term, tmp, NULL);
    for (int i = 0; i < MAXM; i++)
        for (int j = 0; j < MAXM; j++)
            mpq_init(A[i][j]);
    for (int l = 0; l < m; l++)
        mpq_init(tl[l]);
    /* sample point: q-th point of a group of size r at t = (3q+1)/(3r+1) or q/(r+1) */
    for (int g = 0; g < ng; g++)
        for (int q = 0; q < gr[g]; q++) {
            if (variant == 0)
                mpq_set_ui(tl[gpos[g] + q], (unsigned long)(3 * q + 1), (unsigned long)(3 * gr[g] + 1));
            else
                mpq_set_ui(tl[gpos[g] + q], (unsigned long)q, (unsigned long)(gr[g] + 1));
            mpq_canonicalize(tl[gpos[g] + q]);
        }
    for (int l = 0; l < m; l++) {
        ival I = g_it[iv[l]].I;
        mpq_set_si(lo, ((long)I.c << I.L) + I.num, 1UL << I.L);
        mpq_canonicalize(lo);
        mpq_set_ui(h, 1, 1UL << I.L);
        mpq_canonicalize(h);
        mpq_mul(s, h, tl[l]);
        mpq_add(s, s, lo);
        for (int i = 0; i < m; i++)
            Mq_eval(A[i][l], a + i, s);
    }
    mpq_det(lhs, A, m);
    /* per group: all increasing index tuples and their Bernstein collocation minors */
    int ntup[MAXM];
    int (*tup[MAXM])[MAXM];
    mpq_t *bm[MAXM];
    for (int g = 0; g < ng; g++) {
        int r = gr[g];
        int n = (int)binom_ll(D + 1, r);
        ntup[g] = n;
        tup[g] = xmalloc(sizeof(*tup[g]) * (size_t)n);
        bm[g] = xmalloc(sizeof(mpq_t) * (size_t)n);
        int cur[MAXM];
        for (int q = 0; q < r; q++)
            cur[q] = q;
        for (int u = 0; u < n; u++) {
            memcpy(tup[g][u], cur, sizeof(cur));
            for (int k = 0; k < r; k++)
                for (int l = 0; l < r; l++) { /* B^D_j(t) = C(D,j) t^j (1-t)^(D-j) */
                    int j = cur[k];
                    mpq_set_z(A[k][l], BIN[D][j]);
                    for (int e = 0; e < j; e++)
                        mpq_mul(A[k][l], A[k][l], tl[gpos[g] + l]);
                    mpq_set_ui(tmp, 1, 1);
                    mpq_sub(tmp, tmp, tl[gpos[g] + l]);
                    for (int e = 0; e < D - j; e++)
                        mpq_mul(A[k][l], A[k][l], tmp);
                }
            mpq_init(bm[g][u]);
            mpq_det(bm[g][u], A, r);
            if (mpq_sgn(bm[g][u]) < 0)
                fatal("C3.identity", "negative Bernstein collocation minor");
            int k = r - 1; /* next increasing tuple */
            while (k >= 0 && cur[k] == D + 1 - r + k)
                k--;
            if (k < 0)
                break;
            cur[k]++;
            for (int q = k + 1; q < r; q++)
                cur[q] = cur[q - 1] + 1;
        }
    }
    mpq_set_ui(rhs, 0, 1);
    int idx[MAXM] = {0};
    mpz_t dz;
    mpz_init(dz);
    for (;;) {
        int J[MAXM];
        const int64_t *col[MAXM];
        mpq_set_ui(term, 1, 1);
        for (int g = 0; g < ng; g++) {
            for (int q = 0; q < gr[g]; q++)
                J[gpos[g] + q] = tup[g][idx[g]][q];
            mpq_mul(term, term, bm[g][idx[g]]);
        }
        if (mpq_sgn(term) != 0) {
            for (int l = 0; l < m; l++) {
                col[l] = g_it[iv[l]].V[J[l]];
                mpq_div(term, term, g_it[iv[l]].mult[J[l]]);
            }
            uring w;
            wedge_det(&w, col, m);
            uring_to_mpz(dz, &w);
            mpq_set_z(tmp, dz);
            mpq_mul(term, term, tmp);
            mpq_add(rhs, rhs, term);
        }
        id_terms++;
        int g = ng - 1;
        while (g >= 0 && idx[g] == ntup[g] - 1) {
            idx[g] = 0;
            g--;
        }
        if (g < 0)
            break;
        idx[g]++;
    }
    if (!mpq_equal(lhs, rhs))
        fatal("C3.identity", "leaf %d: K(s) differs from the Bernstein-minor expansion", li);
    mpz_clear(dz);
    for (int g = 0; g < ng; g++) {
        for (int u = 0; u < ntup[g]; u++)
            mpq_clear(bm[g][u]);
        free(bm[g]);
        free(tup[g]);
    }
    for (int i = 0; i < MAXM; i++)
        for (int j = 0; j < MAXM; j++)
            mpq_clear(A[i][j]);
    for (int l = 0; l < m; l++)
        mpq_clear(tl[l]);
    mpq_clears(s, lo, h, lhs, rhs, term, tmp, NULL);
}

static void identity_check(const cert *C, int stride)
{
    build_terms(C->m);
    int nl = 0, k = 0;
    for (int li = 0; li < g_nleaves; li++) {
        if (g_leaves[li].top % part_np != part_p)
            continue;
        if (k++ % stride != 0)
            continue;
        identity_check_leaf(C, li, 0);
        identity_check_leaf(C, li, 1);
        nl++;
    }
    pass("C3.identity", "K(s) = sum_J det[b_J] prod_g det[B^D_{j_k}(t_l)] exactly at 2 points of each of %d "
         "leaves (every %d-th leaf of part %d/%d; %llu terms; t = (3q+1)/(3r+1) and t = q/(r+1), the latter "
         "includes t=0)", nl, stride, part_p, part_np, id_terms);
}

/* -------------------------------------------------------------- JSON writer */

static void write_cert(const char *path, int m, int a, int D, int ntops, int (*tops)[MAXM],
                       int *tlen, int **codes)
{
    FILE *f = fopen(path, "w");
    if (!f) {
        printf("cannot write %s\n", path);
        exit(2);
    }
    fprintf(f, "{\"m\": %d, \"a\": %d, \"D\": %d, \"tops\": [", m, a, D);
    for (int t = 0; t < ntops; t++) {
        fprintf(f, "%s[", t ? ", " : "");
        for (int l = 0; l < m; l++)
            fprintf(f, "%s%d", l ? ", " : "", tops[t][l]);
        fprintf(f, "]");
    }
    fprintf(f, "], \"tree\": [");
    for (int t = 0; t < ntops; t++) {
        fprintf(f, "%s[", t ? ", " : "");
        for (int i = 0; i < tlen[t]; i++)
            fprintf(f, "%s%d", i ? ", " : "", codes[t][i]);
        fprintf(f, "]");
    }
    fprintf(f, "]}\n");
    fclose(f);
}

static int main_top_only(int m, int a, const char *out)
{
    int D = a + m - 2;
    int n = (int)binom_ll(D + m, m);
    int(*tops)[MAXM] = xmalloc(sizeof(*tops) * (size_t)n);
    int *tlen = xmalloc(sizeof(int) * (size_t)n);
    int **codes = xmalloc(sizeof(int *) * (size_t)n);
    int cur[MAXM] = {0};
    for (int t = 0; t < n; t++) {
        memcpy(tops[t], cur, sizeof(cur));
        tlen[t] = 1;
        codes[t] = xmalloc(sizeof(int));
        codes[t][0] = -1;
        int l = m - 1;
        while (l >= 0 && cur[l] == D)
            l--;
        if (l < 0)
            break;
        cur[l]++;
        for (int q = l + 1; q < m; q++)
            cur[q] = cur[l];
    }
    write_cert(out, m, a, D, n, tops, tlen, codes);
    printf("wrote %s: (m,a)=(%d,%d), %d top patterns, every tree = [-1]\n", out, m, a, n);
    return 0;
}

static int main_mutate(const char *kind, const char *in, const char *out)
{
    cert C;
    load_cert(in, &C);
    parse_trees(&C);
    if (!strncmp(kind, "leafify:", 8) || !strncmp(kind, "overwrite:", 10)) {
        int leafify = (kind[0] == 'l');
        int K = atoi(strchr(kind, ':') + 1);
        if (K < 0 || K >= g_nspans) {
            printf("split index %d out of range (%d split nodes)\n", K, g_nspans);
            return 2;
        }
        /* spans are recorded in post-order; sort by (top, start) to get preorder numbering */
        for (int i = 0; i < g_nspans; i++)
            for (int j = i + 1; j < g_nspans; j++)
                if (g_spans[j].top < g_spans[i].top ||
                    (g_spans[j].top == g_spans[i].top && g_spans[j].start < g_spans[i].start)) {
                    span_t tmp = g_spans[i];
                    g_spans[i] = g_spans[j];
                    g_spans[j] = tmp;
                }
        span_t sp = g_spans[K];
        int t = sp.top;
        if (leafify) {
            int removed = sp.end - sp.start - 1;
            int *nc = xmalloc(sizeof(int) * (size_t)(C.tlen[t] - removed));
            int n = 0;
            for (int i = 0; i < C.tlen[t]; i++) {
                if (i == sp.start)
                    nc[n++] = -1;
                else if (i > sp.start && i < sp.end)
                    continue;
                else
                    nc[n++] = C.codes[t][i];
            }
            C.codes[t] = nc;
            C.tlen[t] = n;
            printf("split node %d of %d (top %d, tops[%d] = [", K, g_nspans, t, t);
            for (int l = 0; l < C.m; l++)
                printf("%s%d", l ? "," : "", C.tops[t][l]);
            printf("], code position %d) turned into a leaf; %d subtree codes removed\n", sp.start, removed);
        } else {
            C.codes[t][sp.start] = -1;
            printf("split node %d of %d (top %d, code position %d) overwritten by -1, subtree kept\n", K,
                   g_nspans, t, sp.start);
        }
    } else if (!strcmp(kind, "droptop")) {
        C.ntops--;
        printf("last top pattern and its tree removed\n");
    } else if (!strcmp(kind, "swaptops")) {
        int tmp[MAXM];
        memcpy(tmp, C.tops[0], sizeof(tmp));
        memcpy(C.tops[0], C.tops[1], sizeof(tmp));
        memcpy(C.tops[1], tmp, sizeof(tmp));
        int tl = C.tlen[0];
        C.tlen[0] = C.tlen[1];
        C.tlen[1] = tl;
        int *tc = C.codes[0];
        C.codes[0] = C.codes[1];
        C.codes[1] = tc;
        printf("first two top patterns (and their trees) swapped\n");
    } else if (!strcmp(kind, "extracode")) {
        int *nc = xmalloc(sizeof(int) * (size_t)(C.tlen[0] + 1));
        memcpy(nc, C.codes[0], sizeof(int) * (size_t)C.tlen[0]);
        nc[C.tlen[0]] = -1;
        C.codes[0] = nc;
        C.tlen[0]++;
        printf("extra code -1 appended to tree[0]\n");
    } else {
        printf("unknown mutation %s\n", kind);
        return 2;
    }
    write_cert(out, C.m, C.a, C.D, C.ntops, C.tops, C.tlen, C.codes);
    printf("wrote %s\n", out);
    return 0;
}

/* -------------------------------------------------------------------- main */

static void run_selftests(void)
{
    build_pieces();
    selftest_pieces();
    selftest_k33_witness();
    selftest_wedge();
}

int main(int argc, char **argv)
{
    int ai = 1, id_stride = 0;
    xc_stride = 997;
    if (argc >= 2 && !strcmp(argv[1], "--top-only")) {
        if (argc != 5)
            return 2;
        return main_top_only(atoi(argv[2]), atoi(argv[3]), argv[4]);
    }
    if (argc >= 2 && !strcmp(argv[1], "--mutate")) {
        if (argc != 5)
            return 2;
        build_pieces();
        return main_mutate(argv[2], argv[3], argv[4]);
    }
    if (argc >= 2 && !strcmp(argv[1], "--selftest")) {
        run_selftests();
        printf("SELFTESTS PASSED\n");
        return 0;
    }
    while (ai < argc && !strncmp(argv[ai], "--", 2)) {
        if (!strcmp(argv[ai], "--xcheck-stride") && ai + 1 < argc) {
            xc_stride = strtoull(argv[ai + 1], NULL, 10);
            ai += 2;
        } else if (!strcmp(argv[ai], "--identity-stride") && ai + 1 < argc) {
            id_stride = atoi(argv[ai + 1]);
            ai += 2;
        } else if (!strcmp(argv[ai], "--part") && ai + 1 < argc) {
            if (sscanf(argv[ai + 1], "%d/%d", &part_p, &part_np) != 2 || part_np < 1 || part_p < 0 ||
                part_p >= part_np) {
                printf("bad --part\n");
                return 2;
            }
            ai += 2;
        } else if (!strcmp(argv[ai], "--stop-first")) {
            stop_first = 1;
            ai++;
        } else {
            printf("unknown option %s\n", argv[ai]);
            return 2;
        }
    }
    if (ai + 1 != argc) {
        printf("usage: kcheck [--xcheck-stride S] [--stop-first] CERT.json | --selftest | "
               "--top-only M A OUT | --mutate KIND IN OUT\n");
        return 2;
    }
    const char *path = argv[ai];
    double t0 = now_s();
    printf("kcheck: %s\n", path);
    run_selftests();
    cert C;
    load_cert(path, &C);
    pass("C1.header", "m=%d a=%d D=%d=a+m-2; key 'stats' (if present) is ignored", C.m, C.a, C.D);
    check_tops(&C);
    parse_trees(&C);
    pass("C2.tree", "%d code lists consumed exactly; nodes=%lld, split nodes=%lld, children=%lld, leaves=%d, "
         "max dyadic level=%d", C.ntops, g_nodes, g_splits, g_children, g_nleaves, g_maxL);
    pass("C2.children", "every split: children = r+1 valid patterns, child k has exactly the first k group "
         "points in the left half, k = r..0 each once, other positions unchanged");
    grid_count_check(&C);
    build_interval_table(&C);
    identity_check(&C, id_stride > 0 ? id_stride : (C.m <= 4 ? 1 : 31));
    check_leaves(&C);
    printf("summary: m=%d a=%d part=%d/%d leaves_in_part=%d (of %d) minors=%llu zero_minors=%llu splits=%lld "
           "maxL=%d entry_bits=%d wall=%.1fs (informational)\n",
           C.m, C.a, part_p, part_np, part_leaves, g_nleaves, n_minors, n_zero, g_splits, g_maxL, g_entry_bits,
           now_s() - t0);
    printf("VERIFIED\n");
    return 0;
}
