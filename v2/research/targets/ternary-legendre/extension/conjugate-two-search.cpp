#include <algorithm>
#include <array>
#include <cstdint>
#include <cstdlib>
#include <iostream>
#include <stdexcept>
#include <string>
#include <vector>
using W = std::uint64_t;
static int pc(W w) { return __builtin_popcountll(w); }
static int first(W w) { return __builtin_ctzll(w); }
void need(bool b, const char *msg) {
  if (!b)
    throw std::logic_error(msg);
}
W choose(int n, int k) {
  if (k < 0 || k > n)
    return 0;
  W v = 1;
  for (int i = 1; i <= k; ++i)
    v = v * (n - i + 1) / i;
  return v;
}
// Positions 0,1 of X are 0,1. In P they become 1,2. Exterior words agree.
// A bit in a (resp. b) denotes a physical digit 0 (resp. 1).
struct Search {
  int p, h, m, k;
  bool rank, planted;
  W full;
  int shard = 0, parts = 1, ff[32]{};
  W areas[32][3][32]{};
  bool control = false;
  W geoms = 0, words = 0, soluble = 0, binary = 0, ternary = 0, balanced = 0,
    exact = 0;
  int maxdim = 0;
  Search(int p, int k, bool rank, bool planted)
      : p(p), h((p + 1) / 3), m(p / 2), k(k), rank(rank), planted(planted),
        full((W(1) << p) - 1) {}
  W rev(W x) const {
    W y = x;
    y = ((y & 0x5555555555555555ULL) << 1) | ((y >> 1) & 0x5555555555555555ULL);
    y = ((y & 0x3333333333333333ULL) << 2) | ((y >> 2) & 0x3333333333333333ULL);
    y = ((y & 0x0f0f0f0f0f0f0f0fULL) << 4) | ((y >> 4) & 0x0f0f0f0f0f0f0f0fULL);
    y = __builtin_bswap64(y);
    return ((y >> (63 - p)) & full) | (x & 1);
  }
  W at(int i) const { return W(1) << ((i % p + p) % p); }
  W rot(W x, int s) const { return ((x << s) & full) | (x >> (p - s)); }
  int agree(W a, W b, int s) const {
    W c = full ^ a ^ b;
    return pc(a & rot(a, s)) + pc(b & rot(b, s)) + pc(c & rot(c, s));
  }
  int total(W a, W b, int s) const {
    return agree(a, b, s) + agree(a ^ 1, b ^ 3, s);
  }
  // Half of the total agreement profile, modulo two, at lags 1 through m.
  W signature(W a, W b) const {
    W v = 0;
    for (int s = 1; s <= m; ++s) {
      int e = total(a, b, s);
      need(!(e & 1), "uncancelled parity");
      if (e & 2)
        v |= W(1) << (s - 1);
    }
    return v;
  }
  static void assign(W &a, W &b, W site, int digit) {
    if (digit == 0)
      a |= site;
    if (digit == 1)
      b |= site;
  }
  void evaluate(W a, W b, int nf, int nmid) {
    if (nmid < 0 || nf < nmid)
      return;
    ++geoms;
    words += choose(nf, nmid) << (nf - nmid);
    W target = 0, base = signature(a, b), pivot[32]{}, lift[32]{}, null[62]{},
      left[32]{}, right[32]{};
    int d = 0;
    int goal[32]{};
    W seedA = a, seedB = b;
    for (int i = 0; i < nf; ++i) {
      left[i] = at(-ff[i]);
      right[i] = at(1 + ff[i]);
    }
    if (planted)
      for (int i = 0; i < nmid; ++i) {
        seedA ^= left[i];
        seedB ^= left[i] | right[i];
      }
    for (int s = 1; s <= m; ++s) {
      goal[s] = planted ? total(seedA, seedB, s) : 2 * h - 2;
      if (goal[s] & 2)
        target |= W(1) << (s - 1);
    }
    // Each rest pair has baseline 02, and the independent alternatives 11 and
    // 20. The fast columns are the agreement changes of X modulo two. The
    // two edits relating P to X contribute zero change for either alternative.
    W c = full ^ a ^ b, ab = a ^ b, cb = c ^ b, ac = a ^ c, rab = rev(ab),
      rcb = rev(cb), rac = rev(ac);
    const W lags = (W(1) << m) - 1;
    for (int col = 0; col < 2 * nf; ++col) {
      int i = col % nf, g = ff[i];
      W v;
      if (col < nf) {
        // The right-hand change after the left 0->1 toggle sees digit 1 there.
        W corr = at(1 + 2 * g) | at(-1 - 2 * g);
        v = rot(ab, g) ^ rot(rab, p - g) ^ rot(cb, p - 1 - g) ^
            rot(rcb, 1 + g) ^ corr;
      } else
        v = rot(ac, g) ^ rot(rac, p - g) ^ rot(ac, p - 1 - g) ^ rot(rac, 1 + g);
      v = (v >> 1) & lags;
      if (control) {
        W L = left[i], R = right[i];
        need(v == (base ^ (col < nf ? signature(a ^ L, b ^ L ^ R)
                                    : signature(a ^ L ^ R, b))),
             "literal column");
      }
      W x = W(1) << col;
      while (v) {
        int t = first(v);
        if (!pivot[t]) {
          pivot[t] = v;
          lift[t] = x;
          break;
        }
        v ^= pivot[t];
        x ^= lift[t];
      }
      if (!v)
        null[d++] = x;
    }
    // Track both the output pivot and its preimage, including kernel vectors.
    W rhs = base ^ target, sol = 0;
    while (rhs) {
      int t = first(rhs);
      if (!pivot[t])
        break;
      rhs ^= pivot[t];
      sol ^= lift[t];
    }
    if (rhs) {
      need(!planted, "planted inconsistent");
      return;
    }
    ++soluble;
    maxdim = std::max(maxdim, d);
    binary += W(1) << d;
    if (rank)
      return;
    W mask = (W(1) << nf) - 1;
    bool recovered = false;
    // A simultaneous 11 and 20 selection is the invalid fourth local state.
    for (W idx = 0; idx < (W(1) << d); ++idx) {
      if (idx)
        sol ^= null[first(idx)];
      W bb = sol & mask, sw = sol >> nf;
      if (bb & sw)
        continue;
      ++ternary;
      if (pc(bb) != nmid)
        continue;
      ++balanced;
      W x = a, y = b;
      for (W z = bb; z; z &= z - 1) {
        int t = first(z);
        x ^= left[t];
        y ^= left[t] | right[t];
      }
      for (W z = sw; z; z &= z - 1) {
        int t = first(z);
        x ^= left[t] | right[t];
      }
      bool ok = true;
      for (int s = 1; s <= m && ok; ++s)
        ok = total(x, y, s) == goal[s];
      if (!ok)
        continue;
      need(pc(x) == h && pc(y) == h, "physical composition");
      auto drift = [&](W a, W b, int s) {
        W c = full ^ a ^ b;
        return pc(a & rot(b, s)) + pc(b & rot(c, s)) + pc(c & rot(a, s));
      };
      for (int s = 1; s < p; ++s)
        need(drift(x, y, s) - drift(x, y, p - s) ==
                 drift(x ^ 1, y ^ 3, s) - drift(x ^ 1, y ^ 3, p - s),
             "winding");
      ++exact;
      recovered |= (x == seedA && y == seedB);
      if (!planted)
        std::cout << "hit " << p << " " << k << " " << x << " " << y
                  << std::endl;
    }
    need(!planted || recovered, "lost planted completion");
  }
  void walk(int j, int u, int splits, int area, W a, W b, int nf) {
    if (splits > k || splits + m - j < k ||
        !(areas[j][u][k - splits] & (W(1) << (31 - area))))
      return;
    if (nf + m - j - (k - splits) < (h - 1 - k - (k % 2 == 0)) / 2)
      return;
    if (j == m) {
      if (area + u - 1 || splits != k)
        return;
      int rest = h - 1 - k - (u == 1);
      if (rest % 2)
        return;
      assign(a, b, at(m + 1), 2 - u);
      evaluate(a, b, nf, rest / 2);
      return;
    }
    W L = at(-j), R = at(1 + j);
    int z = area + u - 1;
    if (u == 1) {
      ff[nf] = j;
      walk(j + 1, u, splits, z, a | L, b, nf + 1);
    } else {
      W x = a, y = b;
      assign(x, y, L | R, 2 - u);
      walk(j + 1, u, splits, z, x, y, nf);
    }
    if (splits == k)
      return;
    if (u > 0) {
      W x = a, y = b;
      assign(x, y, L, 1);
      assign(x, y, R, u == 1 ? 2 : 0);
      walk(j + 1, u - 1, splits + 1, z, x, y, nf);
    }
    if (u < 2) {
      W x = a, y = b;
      assign(x, y, R, 1);
      assign(x, y, L, u == 1 ? 0 : 2);
      walk(j + 1, u + 1, splits + 1, z, x, y, nf);
    }
  }
  void run() {
    // At bit 31+t store achievable future signed areas t. The endpoint
    // contributes u_m-1 just like each ordinary position before it.
    for (int u = 0; u < 3; ++u)
      areas[m][u][0] = W(1) << (30 + u);
    for (int j = m - 1; j >= 1; --j)
      for (int u = 0; u < 3; ++u)
        for (int r = 0; r <= k; ++r) {
          W z = areas[j + 1][u][r];
          if (r && u)
            z |= areas[j + 1][u - 1][r - 1];
          if (r && u < 2)
            z |= areas[j + 1][u + 1][r - 1];
          areas[j][u][r] = u == 0 ? z >> 1 : u == 2 ? z << 1 : z;
        }
    if (k < 2) {
      if (!shard)
        walk(1, 1, 0, 0, 1, 2, 0);
    } else {
      // The first two asymmetric pairs are f,g. They are unique in this word.
      // Between them the state is fixed; both excursion signs are included.
      int prefix = 0;
      for (int f = 1; f < m; ++f)
        for (int g = f + 1; g < m; ++g, ++prefix) {
          if (prefix % parts != shard)
            continue;
          for (int dir : {-1, 1}) {
            W a = 1, b = 2;
            for (int j = 1; j < f; ++j) {
              ff[j - 1] = j;
              a |= at(-j);
            }
            for (int j = f; j <= g; ++j) {
              W L = at(-j), R = at(1 + j);
              if (j == f) {
                assign(a, b, L, dir > 0 ? 0 : 1);
                assign(a, b, R, dir > 0 ? 1 : 2);
              } else if (j == g) {
                assign(a, b, L, dir > 0 ? 1 : 2);
                assign(a, b, R, dir > 0 ? 0 : 1);
              } else
                assign(a, b, L | R, dir > 0 ? 0 : 2);
            }
            walk(g + 1, 1, 2, dir * (g - f), a, b, f - 1);
          }
        }
    }
    std::cout << p << " " << k << " " << shard << " " << parts << " " << geoms
              << " " << words << " " << soluble << " " << binary << " "
              << maxdim << " " << ternary << " " << balanced << " " << exact
              << std::endl;
  }
};
int main(int argc, char **argv) {
  if (argc < 3)
    return 2;
  int p = std::stoi(argv[1]), k = std::stoi(argv[2]);
  if ((p != 5 && p != 11 && p != 17 && p != 53 && p != 59) || k < 0 ||
      k > p / 2)
    return 2;
  Search z(p, k, false, false);
  for (int i = 3; i < argc; ++i) {
    std::string opt = argv[i];
    if (opt == "--rank")
      z.rank = true;
    else if (opt == "--check-columns")
      z.control = true;
    else if (opt == "--planted" && p <= 17)
      z.planted = true;
    else if (opt == "--shard" && i + 2 < argc) {
      z.shard = std::stoi(argv[++i]);
      z.parts = std::stoi(argv[++i]);
    } else
      return 2;
  }
  if (z.shard < 0 || z.shard >= z.parts)
    return 2;
  z.run();
}
