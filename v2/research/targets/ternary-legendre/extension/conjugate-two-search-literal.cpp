#include <array>
#include <cstdint>
#include <iostream>
#include <stdexcept>
using W = std::uint32_t;
struct Word {
  int p, h, m;
  W all;
  std::array<unsigned, 32> eligible{}, wind{}, binary{}, exact{};
  W rot(W x, int s) const { return ((x << s) & all) | (x >> (p - s)); }
  static int bits(W x) { return __builtin_popcount(x); }
  std::pair<int, int> count(W a, W b, int s) const {
    W c = all ^ a ^ b;
    int eq = bits(a & rot(a, s)) + bits(b & rot(b, s)) + bits(c & rot(c, s));
    int pos = bits(b & rot(a, s)) + bits(c & rot(b, s)) + bits(a & rot(c, s));
    return {eq, 2 * pos + eq - p};
  }
  template <class F> void subsets(W sites, int n, W sofar, F &emit) {
    if (!n) {
      emit(sofar);
      return;
    }
    for (int count = bits(sites); count >= n; --count) {
      W bit = sites & -sites;
      sites ^= bit;
      subsets(sites, n - 1, sofar | bit, emit);
    }
  }
  void run(int size) {
    p = size;
    h = (p + 1) / 3;
    m = p / 2;
    all = (W(1) << p) - 1;
    W exterior = all & ~W(3);
    auto visit_a = [&](W a) {
      auto visit_b = [&](W b) {
        int k = 0;
        for (int j = 1; j < m; ++j)
          k += ((b >> (p - j)) ^ (b >> (1 + j))) & 1;
        ++eligible[k];
        bool winding = true, modfour = true, equal = true;
        for (int s = 1; s <= m; ++s) {
          auto x = count(a | 1, b | 2, s), y = count(a, b | 1, s);
          winding &= x.second == y.second;
          int delta = x.first + y.first - (2 * h - 2);
          modfour &= (delta % 4 == 0);
          equal &= delta == 0;
        }
        if (winding)
          ++wind[k];
        if (winding && modfour)
          ++binary[k];
        if (winding && equal)
          ++exact[k];
      };
      subsets(exterior ^ a, h - 1, 0, visit_b);
    };
    subsets(exterior, h - 1, 0, visit_a);
    for (int k = 0; k < h; ++k)
      std::cout << p << " " << k << " " << eligible[k] << " " << wind[k] << " "
                << binary[k] << " " << exact[k] << "\n";
  }
};
int main() {
  for (int p : {5, 11, 17})
    Word().run(p);
}
