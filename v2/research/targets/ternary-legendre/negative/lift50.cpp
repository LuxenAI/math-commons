// Independent lift from the width-25 data. See README.md for the sign convention.
// C++17 with GCC or Clang. The driver checks the SHA-256 before invocation.
#include <cstdint>
#include <cstdlib>
#include <iostream>

using W = std::uint64_t;
constexpr W bit(int j) { return W{1} << j; }
constexpr W sites = bit(50) - 1;
W low(W x) { return x & -x; }
int pop(W x) { return __builtin_popcountll(x); }
void check(bool ok, const char *why) {
    if (!ok) {
        std::cerr << why << '\n';
        std::exit(1);
    }
}

// Two adjacent 25-bit rows. Output j on each row is input j+k (mod 25).
W rotate(W x, int k) {
    W mask = (bit(25) - 1) >> k;
    mask |= mask << 25;
    return ((x >> k) & mask) | ((x << (25-k)) & (sites ^ mask));
}

struct Totals {
    W parents = 0, no_solution = 0, dimension[33] = {}, orientations = 0;
    W all = 0, omit[12] = {};
};

// The final five bits give the second row's relative unit. The integer
// preceding them gives 50 big-endian digits in base six, including zeros.
int unpack(const unsigned char record[17], int digits[50]) {
    int mask = record[16] & 31;
    check(pop(mask) == 1, "expected one alignment");
    unsigned a[17];
    for (int i = 0; i < 17; ++i)
        a[i] = record[i] >> 5 | (i ? (record[i-1] & 31) << 3 : 0);
    for (int i = 49; i >= 0; --i) {
        unsigned rem = 0;
        for (auto &byte : a) {
            unsigned value = rem * 256 + byte;
            byte = value / 6;
            rem = value % 6;
        }
        digits[i] = rem;
    }
    for (auto byte : a) check(!byte, "unexpected high bits");
    return 1 + 10 * __builtin_ctz(mask);
}

void solve(const unsigned char record[17], Totals &out) {
    int digits[50], colour[2][25], weight[2][25];
    int u = unpack(record, digits);
    W missing[3] = {}, allowed = 0;
    ++out.parents;
    for (int r = 0; r < 2; ++r) {
        W used = 0;
        int counts[3] = {};
        for (int j = 0; j < 25; ++j) {
            int v = digits[r ? 25 + u*j % 25 : j];
            // Codes 0,1,2,3,4,5 mean 00,11,22,01,02,12.
            int c = colour[r][j] = v < 3 ? v : 5 - v;
            weight[r][j] = v < 3 ? 2 : -1;
            if (v < 3) counts[c] += 2;
            else {
                used |= bit(25*r+j);
                missing[c] |= bit(25*r+j);
                for (int k = 0; k < 3; ++k) counts[k] += (k != c);
            }
        }
        check(counts[0] == 16 && counts[1] == 17 && counts[2] == 17 && used,
              "invalid row inventory");
        allowed |= used ^ low(used);  // One fixed sign per row.
    }
    check(pop(allowed) == 32, "incorrect number of unlike columns");
    for (int s = 1; s <= 12; ++s) {
        int fold[3] = {};
        for (int r = 0; r < 2; ++r) {
            for (int j = 0; j < 25; ++j) {
                int k = (j+s) % 25;
                fold[(3+colour[r][j]-colour[r][k]) % 3] += weight[r][j]*weight[r][k];
            }
        }
        check(fold[0] - fold[2] == -4 && fold[1] == fold[2], "incorrect fold");
    }

    // Each of the 24 equations occupies bits 0..49, with RHS in bit 50.
    W basis[50] = {}, pivots = 0, bins[12][3] = {};
    int constant[12][2];
    for (int s = 1; s <= 12; ++s) {
        W *b = bins[s-1];
        for (int c = 0; c < 3; ++c)
            for (int t = 0; t < 3; ++t)
                b[(3+c-t)%3] |= missing[c] & rotate(missing[t], s);
        for (int c = 0; c < 2; ++c) {
            int a = constant[s-1][c] = pop(b[c]) - pop(b[2]);
            check(a % 2 == 0, "odd coefficient");
            W edges = b[c] | b[2];
            W eq = ((edges ^ rotate(edges, 25-s)) & allowed)
                 | (W((a/2) % 2 != 0) << 50);
            while (eq & sites) {
                int k = __builtin_ctzll(eq);
                if (!basis[k]) {
                    basis[k] = eq;
                    pivots |= bit(k);
                    break;
                }
                eq ^= basis[k];
            }
            if (eq == bit(50)) {
                ++out.no_solution;
                return;
            }
        }
    }

    // First solve with RHS present and free bits zero. Then solve each
    // homogeneous problem with one free bit set, in descending pivot order.
    W gen[33] = {bit(50)};
    int m = 0;
    for (W f = allowed ^ pivots; f; f ^= low(f)) gen[++m] = low(f);
    for (int i = 0; i <= m; ++i) {
        W x = gen[i];
        for (W p = pivots; p;) {
            int k = 63 - __builtin_clzll(p);
            p ^= bit(k);
            if (pop(basis[k] & x) % 2) x |= bit(k);
        }
        gen[i] = x & sites;
    }
    ++out.dimension[m];
    out.orientations += bit(m);

    // A binary reflected Gray code changes one free bit per step.
    W x = gen[0];
    for (W i = 0; i < bit(m); ++i) {
        if (i) x ^= gen[1+__builtin_ctzll(i)];
        int failed = -1;
        for (int s = 1; s <= 12; ++s) {
            W crossed = x ^ rotate(x, s), *b = bins[s-1];
            int d = 2*pop(b[2] & crossed);
            int a = constant[s-1][0] + d - 2*pop(b[0] & crossed);
            int h = constant[s-1][1] + d - 2*pop(b[1] & crossed);
            check(a % 4 == 0 && h % 4 == 0, "orientation fails parity");
            if (a % 3 || h % 3) {
                if (failed >= 0) { failed = 12; break; }
                failed = s-1;
            }
        }
        if (failed == -1) ++out.all;
        else if (failed < 12) ++out.omit[failed];
    }
}

int main() {
    Totals t;
    unsigned char b[17];
    while (std::cin.read(reinterpret_cast<char *>(b), 17)) solve(b, t);
    check(std::cin.eof() && !std::cin.bad() && !std::cin.gcount(), "truncated stream");
    std::cout << "parents " << t.parents << ", inconsistent " << t.no_solution << '\n';
    for (int i = 0; i <= 32; ++i)
        if (t.dimension[i]) std::cout << "dimension " << i << " " << t.dimension[i] << '\n';
    std::cout << "parity " << t.orientations << "\nall " << t.all << "\nomit";
    for (auto n : t.omit) std::cout << " " << n + t.all;
    std::cout << '\n';
    check(t.parents == 1641451 && t.no_solution == 3970 &&
          t.dimension[8] == 1633200 && t.dimension[9] == 4273 && t.dimension[10] == 8 &&
          t.orientations == 420295168 && t.all == 0,
          "unexpected totals");
    constexpr W expected[12] = {3, 5, 5, 2, 1, 4, 6, 5, 2, 4, 3, 6};
    for (int i = 0; i < 12; ++i) check(t.omit[i] == expected[i], "wrong omission count");
}
