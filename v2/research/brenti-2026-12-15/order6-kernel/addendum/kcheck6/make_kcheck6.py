#!/usr/bin/env python3
"""Derive kcheck6.c from the order-5 checker ../../../order5/order-kernel/checker-c/kcheck.c.

kcheck.c (C + GMP) was written for m <= 5 from the definitions, without reading the generator.
The checks themselves (C0-C4) are kept unchanged.  The only changes are:
  1. MAXM 5 -> 6 (array sizes; the code is generic in m otherwise);
  2. ENTRY_BITS 48 -> 62 (int64 storage; the run-time check still enforces |entry| < 2^ENTRY_BITS);
  3. the 256-bit two's-complement ring becomes a (64*NW)-bit ring, NW = 6 limbs (384 bits),
     written as limb loops; the run-time Hadamard check becomes maxnorm^(2m) < 2^(2(64 NW - 1));
  4. an option --part P/NP that restricts the identity test and the leaf-minor sweep to leaves
     whose top index t satisfies t % NP == P (all parts together cover every leaf); the global
     checks (header, tops, tree parse, children, grid count, Bernstein data, scaling, bound) are
     always done in full.
Every replacement below must match the expected number of times, otherwise this script aborts.
Usage: python3 make_kcheck6.py ORIGINAL_kcheck.c OUT_kcheck6.c
"""
import sys

src, dst = sys.argv[1], sys.argv[2]
s = open(src).read()


def rep(old, new, count=1):
    global s
    n = s.count(old)
    assert n == count, (old[:60], n, count)
    s = s.replace(old, new)


rep(' * kcheck.c -- second, independent exact checker for the order-kernel certificates\n',
    ' * kcheck6.c -- kcheck.c of order5/order-kernel/checker-c, adapted mechanically to m = 6 by\n'
    ' *              order6-kernel/addendum/kcheck6/make_kcheck6.py (MAXM 6, ENTRY_BITS 62, a (64*NW)-bit\n'
    ' *              ring instead of 256 bits, option --part P/NP).  Original header follows.\n'
    ' * kcheck.c -- second, independent exact checker for the order-kernel certificates\n')
rep('#define MAXM 5          /* largest m supported (Hadamard bound argument below) */',
    '#define MAXM 6          /* largest m supported (Hadamard bound argument below) */')
rep('#define ENTRY_BITS 48   /* integer Bernstein vector entries must satisfy |x| < 2^48 */',
    '#define ENTRY_BITS 62   /* integer Bernstein vector entries must satisfy |x| < 2^62 */\n'
    '#define NW 6            /* ring Z/2^(64*NW) for the leaf minors */')

# ---- the ring
start = s.index('/* ------------------------------------------- 256-bit two\'s complement ring */')
end = s.index('/* exterior-product expansion tables')
s = s[:start] + r'''/* ------------------------------------- (64*NW)-bit two's complement ring */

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

''' + s[end:]
n256 = s.count('u256')
s = s.replace('u256_addmul', 'uring_addmul').replace('u256_to_mpz', 'uring_to_mpz').replace('u256', 'uring')
print('renamed u256 occurrences:', n256)
rep('{{0, 0, 0, 0}}', '{{0}}', 3)
rep('if ((acc.w[0] | acc.w[1] | acc.w[2] | acc.w[3]) == 0)', 'if (uring_iszero(&acc))')
rep('else if (acc.w[3] >> 63) {', 'else if (acc.w[NW - 1] >> 63) {')

# ---- Hadamard bound
rep('''    /* Hadamard: |det| <= prod of column norms <= maxnorm^m; need maxnorm^(2m) < 2^510 */
    mpz_pow_ui(z, g_maxnorm2, (unsigned long)m);
    mpz_ui_pow_ui(bound, 2, 510);
    if (mpz_cmp(z, bound) >= 0)
        fatal("C4.bound", "Hadamard bound not below 2^255");''',
    '''    /* Hadamard: |det| <= prod of column norms <= maxnorm^m; need maxnorm^(2m) < 2^(2(64 NW - 1)) */
    mpz_pow_ui(z, g_maxnorm2, (unsigned long)m);
    mpz_ui_pow_ui(bound, 2, (unsigned long)(2 * (64 * NW - 1)));
    if (mpz_cmp(z, bound) >= 0)
        fatal("C4.bound", "Hadamard bound not below 2^%d", 64 * NW - 1);''')
rep('''    pass("C4.bound", "primitive integer vectors, max entry %d bits (< 2^%d); Hadamard bound for every "
         "minor <= 2^%ld < 2^255, so arithmetic mod 2^256 is exact", g_entry_bits, ENTRY_BITS, hb);''',
    '''    pass("C4.bound", "primitive integer vectors, max entry %d bits (< 2^%d); Hadamard bound for every "
         "minor <= 2^%ld < 2^%d, so arithmetic mod 2^%d is exact", g_entry_bits, ENTRY_BITS, hb,
         64 * NW - 1, 64 * NW);''')
rep('''    pass("selftest.wedge", "256-bit wedge determinant = GMP Bareiss determinant on %d integer matrices "
         "(m=1..%d, entries up to 2^%d-1 in absolute value, incl. extreme and singular cases)",
         ntest, MAXM, ENTRY_BITS);''',
    '''    pass("selftest.wedge", "%d-bit wedge determinant = GMP Bareiss determinant on %d integer matrices "
         "(m=1..%d, entries up to 2^%d-1 in absolute value, incl. extreme and singular cases)",
         64 * NW, ntest, MAXM, ENTRY_BITS);''')
rep('''        fatal("C4.crosscheck", "leaf %d: 256-bit minor differs from GMP Bareiss minor", cur_leaf);''',
    '''        fatal("C4.crosscheck", "leaf %d: ring minor differs from GMP Bareiss minor", cur_leaf);''')

# ---- --part P/NP
rep('static int stop_first, first_neg_reported;',
    'static int stop_first, first_neg_reported;\nstatic int part_p = 0, part_np = 1, part_leaves = 0;')
rep('''    for (int li = 0; li < g_nleaves; li++) {
        cur_leaf = li;
        mpz_set_ui(expect, 1);''',
    '''    for (int li = 0; li < g_nleaves; li++) {
        if (g_leaves[li].top % part_np != part_p)
            continue;
        part_leaves++;
        cur_leaf = li;
        mpz_set_ui(expect, 1);''')
rep('''    pass("C4.minors", "all %llu leaf minors >= 0 exactly (positive %llu, zero %llu; %llu leaves with all minors "
         "zero); per-leaf count = prod_g C(D+1,r_g) at all %d leaves", n_minors, n_pos, n_zero, zero_leaves,
         g_nleaves);''',
    '''    pass("C4.minors", "all %llu leaf minors >= 0 exactly (positive %llu, zero %llu; %llu leaves with all minors "
         "zero); per-leaf count = prod_g C(D+1,r_g) at all %d leaves of part %d/%d (of %d leaves)", n_minors,
         n_pos, n_zero, zero_leaves, part_leaves, part_p, part_np, g_nleaves);''')
rep('''    int nl = 0;
    for (int li = 0; li < g_nleaves; li += stride) {
        identity_check_leaf(C, li, 0);''',
    '''    int nl = 0, k = 0;
    for (int li = 0; li < g_nleaves; li++) {
        if (g_leaves[li].top % part_np != part_p)
            continue;
        if (k++ % stride != 0)
            continue;
        identity_check_leaf(C, li, 0);''')
rep('''         "leaves (every %d-th; %llu terms; t = (3q+1)/(3r+1) and t = q/(r+1), the latter includes t=0)",
         nl, stride, id_terms);''',
    '''         "leaves (every %d-th leaf of part %d/%d; %llu terms; t = (3q+1)/(3r+1) and t = q/(r+1), the latter "
         "includes t=0)", nl, stride, part_p, part_np, id_terms);''')
rep('''        } else if (!strcmp(argv[ai], "--stop-first")) {''',
    '''        } else if (!strcmp(argv[ai], "--part") && ai + 1 < argc) {
            if (sscanf(argv[ai + 1], "%d/%d", &part_p, &part_np) != 2 || part_np < 1 || part_p < 0 ||
                part_p >= part_np) {
                printf("bad --part\\n");
                return 2;
            }
            ai += 2;
        } else if (!strcmp(argv[ai], "--stop-first")) {''')
rep('''    printf("summary: m=%d a=%d leaves=%d minors=%llu zero_minors=%llu splits=%lld maxL=%d entry_bits=%d "
           "wall=%.1fs (informational)\\n",
           C.m, C.a, g_nleaves, n_minors, n_zero, g_splits, g_maxL, g_entry_bits, now_s() - t0);''',
    '''    printf("summary: m=%d a=%d part=%d/%d leaves_in_part=%d (of %d) minors=%llu zero_minors=%llu splits=%lld "
           "maxL=%d entry_bits=%d wall=%.1fs (informational)\\n",
           C.m, C.a, part_p, part_np, part_leaves, g_nleaves, n_minors, n_zero, g_splits, g_maxL, g_entry_bits,
           now_s() - t0);''')
open(dst, 'w').write(s)
print('wrote', dst)
