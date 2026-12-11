#include <algorithm>
#include <array>
#include <cstdint>
#include <iostream>
#include <map>
#include <stdexcept>
#include <string>
using W = std::uint64_t;
using Masks = std::array<W, 3>;
using Counts = std::array<W, 5>;
int pop(W x) { return __builtin_popcountll(x); }
int first(W x) { return __builtin_ctzll(x); }
void need(bool v, const char *s) {
  if (!v)
    throw std::runtime_error(s);
}
// Groups record the unordered pair of left and relabeled right digits.
struct Search {
  int p, m, h, id, limit, q0, frame;
  std::array<int, 3> x, y, sigma;
  W all;
  Masks X{}, P{};
  int groups[4][3]{}, which[32]{};
  int fx[32]{}, c[32][32][9]{};
  using State = std::array<W, 2>;
  std::array<State, 81> next[32][4]{};
  State end{};
  bool planted = false, recovered_physical = false;
  std::string plant;
  Masks plantX{}, plantP{};
  int goal[60]{};
  W hits = 0, soluble = 0, typed = 0, skeletons = 0, binary = 0;
  W bit(int j) const { return W(1) << ((j % p + p) % p); }
  W rot(W v, int j) const {
    j = (j % p + p) % p;
    return ((v << j) & all) | (v >> (p - j));
  }
  W rev(W x) const {
    W y = x;
    y = ((y & 0x5555555555555555ULL) << 1) | ((y >> 1) & 0x5555555555555555ULL);
    y = ((y & 0x3333333333333333ULL) << 2) | ((y >> 2) & 0x3333333333333333ULL);
    y = ((y & 0x0f0f0f0f0f0f0f0fULL) << 4) | ((y >> 4) & 0x0f0f0f0f0f0f0f0fULL);
    return ((__builtin_bswap64(y) >> (63 - p)) & all) | (x & 1);
  }
  W profile(const Masks &a, const Masks &b, bool residue) const {
    W v = 0;
    for (int s = 1; s < p; ++s) {
      int t = 0;
      for (int i = 0; i < 3; ++i)
        t += pop(a[(i + 1) % 3] & rot(a[i], s)) +
             pop(b[(i + 2) % 3] & rot(b[i], s));
      if (residue && t % 2)
        v |= bit(s);
      if (!residue && t != goal[s])
        return 0;
    }
    return residue ? v : 1;
  }
  struct Flip {
    int j, l, r, u, v;
  };
  void apply(Masks &z, const Flip &f) {
    W L = bit(-f.j), R = bit(f.j);
    z[f.l] ^= L;
    z[f.u] ^= L;
    z[f.r] ^= R;
    z[f.v] ^= R;
  }
  // One change toggles forward and backward comparisons with every matching
  // neighbor. Correct the two comparisons involving both changed sites.
  W col(const Masks &a, const Masks &b, const Flip &f) const {
    auto single = [&](int t, int x, int y) {
      W fwd = a[(x + 1) % 3] ^ a[(y + 1) % 3] ^ b[(x + 2) % 3] ^ b[(y + 2) % 3];
      W back =
          a[(x + 2) % 3] ^ a[(y + 2) % 3] ^ b[(x + 1) % 3] ^ b[(y + 1) % 3];
      return rot(fwd, -t) ^ rev(rot(back, -t));
    };
    int correction = (f.l == f.r) ^ (f.l == f.v) ^ (f.u == f.r) ^ (f.u == f.v);
    return (single(-f.j, f.l, f.u) ^ single(f.j, f.r, f.v) ^
            (correction ? (bit(2 * f.j) | bit(-2 * f.j)) : W(0))) &
           ~W(1);
  }
  // One or two alternatives per site are represented by separate Boolean
  // columns. Two simultaneous alternatives at the same site are invalid.
  void solve() {
    ++skeletons;
    Masks a = X, b = P;
    Flip f[62]{};
    int n = 0;
    W invalid = 0;
    for (int j = 2; j <= m; ++j) {
      int group = which[j];
      int base = groups[group][0], l = base / 3, r = base % 3;
      a[l] |= bit(-j);
      b[l] |= bit(-j);
      a[r] |= bit(j);
      b[r] |= bit(j);
      if (!group)
        invalid |= W(1) << n;
      for (int i = 1; i < (group ? 2 : 3); ++i) {
        int u = groups[group][i];
        f[n++] = {j, l, r, u / 3, u % 3};
      }
    }
    W z = profile(a, b, true), pivot[62]{}, lift[62]{}, null[62]{}, sol = 0;
    int d = 0;
    for (int s = 1; s < p; ++s)
      if (goal[s] % 2)
        z ^= bit(s);
    if (planted)
      z = 0;
    for (int i = 0; i < n; ++i) {
      W v = col(a, b, f[i]), u = W(1) << i;
      if (p <= 17) {
        Masks x = a, y = b;
        apply(x, f[i]);
        apply(y, f[i]);
        need(v == (profile(a, b, true) ^ profile(x, y, true)), "direct column");
      }
      while (v) {
        int q = first(v);
        if (!pivot[q]) {
          pivot[q] = v;
          lift[q] = u;
          break;
        }
        v ^= pivot[q];
        u ^= lift[q];
      }
      if (!v)
        null[d++] = u;
    }
    while (z) {
      int q = first(z);
      if (!pivot[q])
        return;
      z ^= pivot[q];
      sol ^= lift[q];
    }
    ++soluble;
    binary += W(1) << d;
    bool recovered = false;
    for (W t = 0; t < (W(1) << d); ++t) {
      if (t)
        sol ^= null[first(t)];
      if (sol & (sol >> 1) & invalid)
        continue;
      Masks ax = a, by = b;
      for (W u = sol; u; u &= u - 1) {
        int e = first(u);
        apply(ax, f[e]);
        apply(by, f[e]);
      }
      if (planted) {
        need(profile(ax, by, true) == profile(a, b, true), "typed residue");
        recovered |= sol == 0;
        continue;
      }
      bool ok = true;
      for (int i = 0; i < 3; ++i)
        ok &= (pop(ax[i]) == h || pop(ax[i]) == h - 1) &&
              (pop(by[i]) == h || pop(by[i]) == h - 1);
      if (!ok)
        continue;
      ++typed;
      if (profile(ax, by, false)) {
        ++hits;
        recovered_physical |= ax == plantX && by == plantP;
        std::cout << "hit " << p << " " << id << " " << ax[0] << " " << ax[1]
                  << " " << by[0] << " " << by[1] << std::endl;
      }
    }
    need(!planted || recovered, "planted baseline");
  }
  // State bit 9*a+b records the last two physical opposed-pair digits.
  void walk(int j, State state, int q) {
    if (q > limit || q + m - j + 1 < q0)
      return;
    if (j > m) {
      if ((state[0] & end[0]) || (state[1] & end[1]))
        solve();
      return;
    }
    for (int group = 0; group < 4; ++group) {
      if (group && q == limit)
        continue;
      State dest{};
      for (int a = 0; a < 2; ++a)
        for (W v = state[a]; v; v &= v - 1) {
          auto tmp = next[j][group][64 * a + first(v)];
          dest[0] |= tmp[0];
          dest[1] |= tmp[1];
        }
      if (dest[0] || dest[1]) {
        which[j] = group;
        walk(j + 1, dest, q + int(group != 0));
      }
    }
  }
  void run() {
    static const char *words[] = {"001120", "001210", "010102", "012120"};
    int w[] = {0, 1, -1};
    m = p / 2;
    h = (p + 1) / 3;
    all = (W(1) << p) - 1;
    for (int i = 0; i < 3; ++i) {
      x[i] = words[id][i] - '0';
      y[i] = words[id][3 + i] - '0';
      X[x[i]] |= bit(i - 1);
      P[y[i]] |= bit(i - 1);
    }
    for (int s = 1; s < p; ++s)
      goal[s] = 2 * h;
    if (!plant.empty()) {
      need(int(plant.size()) == p, "plant length");
      for (int j = 0; j < p; ++j) {
        int d = plant[j] - '0';
        need(d >= 0 && d <= 2, "plant digit");
        plantX[d] |= bit(j);
      }
      for (int i = 0; i < 3; ++i) {
        need((plantX[i] & X[i]) == X[i], "plant edits");
        plantP[i] = (plantX[i] & ~(bit(-1) | bit(0) | bit(1))) | P[i];
      }
      for (int i = 0; i < 3; ++i)
        need((pop(plantX[i]) == h || pop(plantX[i]) == h - 1) &&
                 (pop(plantP[i]) == h || pop(plantP[i]) == h - 1),
             "plant counts");
      for (int s = 1; s < p; ++s) {
        goal[s] = 0;
        for (int i = 0; i < 3; ++i)
          goal[s] += pop(plantX[(i + 1) % 3] & rot(plantX[i], s)) +
                     pop(plantP[(i + 2) % 3] & rot(plantP[i], s));
      }
      for (int s = 1; s < p; ++s)
        need(goal[s] == goal[p - s], "plant winding");
    }
    sigma = {0, 1, 2};
    if (frame && id == 3)
      sigma = {0, 2, 1};
    for (int i = 0; i < 3; ++i)
      groups[0][i] = 3 * i + sigma[i];
    int k = 0;
    for (int a = 0; a < 3; ++a)
      for (int b = a + 1; b < 3; ++b) {
        ++k;
        groups[k][0] = 3 * a + sigma[b];
        groups[k][1] = 3 * b + sigma[a];
      }
    auto site = [&](int t) { return t == p - 1 ? 0 : t < 2 ? t + 1 : -1; };
    for (int s = 1; s <= m; ++s)
      for (int t = 0; t < p; ++t) {
        int u = (t + s) % p, i = site(t), g = site(u);
        if (i >= 0 && g >= 0) {
          fx[s] += w[(y[g] - y[i] + 3) % 3] - w[(x[g] - x[i] + 3) % 3];
          continue;
        }
        if (i < 0 && g < 0)
          continue;
        int e = i >= 0 ? u : t, z = i >= 0 ? i : g, sign = i >= 0 ? 1 : -1,
            j = std::min(e, p - e);
        for (int n = 0; n < 9; ++n) {
          int b = e == j ? n % 3 : n / 3;
          c[s][j][n] += sign * (w[(b - y[z] + 3) % 3] - w[(b - x[z] + 3) % 3]);
        }
      }
    for (int j = 2; j <= m; ++j)
      for (int g = 0; g < 4; ++g)
        for (int z = 0; z < 81; ++z)
          for (int i = 0; i < (g ? 2 : 3); ++i) {
            int t = groups[g][i];
            if (fx[j - 1] + c[j - 1][j - 2][z / 9] + c[j - 1][j - 1][z % 9] +
                    c[j - 1][j][t] ==
                0) {
              int nxt = (z % 9) * 9 + t;
              next[j][g][z][nxt / 64] |= W(1) << (nxt % 64);
            }
          }
    for (int z = 0; z < 81; ++z)
      if (fx[m] + c[m][m - 1][z / 9] + c[m][m][z % 9] == 0)
        end[z / 64] |= W(1) << (z % 64);
    walk(2, {1, 0}, 0);
    need(plant.empty() || recovered_physical, "physical plant not recovered");
    std::cout << p << " " << id << " " << frame << " " << q0 << " " << limit
              << " " << skeletons << " " << soluble << " " << binary << " "
              << typed << " " << hits << std::endl;
  }
};
int main(int argc, char **argv) {
  if (argc < 6 || argc > 8)
    return 2;
  Search a{};
  a.p = std::stoi(argv[1]);
  a.id = std::stoi(argv[2]);
  a.frame = std::stoi(argv[3]);
  a.q0 = std::stoi(argv[4]);
  a.limit = std::stoi(argv[5]);
  a.planted = argc == 7 && std::string(argv[6]) == "--planted";
  if (argc == 8 && std::string(argv[6]) == "--plant" && a.p <= 17)
    a.plant = argv[7];
  else if (argc > 6 && !a.planted)
    return 2;
  if ((a.p != 5 && a.p != 11 && a.p != 17 && a.p != 53 && a.p != 59) ||
      a.id < 0 || a.id >= 4 || a.frame < 0 || a.frame > 1 || a.q0 < 0 ||
      a.limit < a.q0 || a.limit >= a.p / 2)
    return 2;
  a.run();
}
