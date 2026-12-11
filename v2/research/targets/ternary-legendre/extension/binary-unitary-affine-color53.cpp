// Enumerate the remaining two colors from a basis of physical binary lifts.
#include <array>
#include <cstdint>
#include <iostream>
#include <stdexcept>
#include <vector>

using Mask = std::uint64_t;
constexpr int period = 53;
constexpr Mask full = (Mask{1} << period) - 1;
using Colors = std::array<Mask, 3>;

Mask rotate(Mask mask, int lag) {
    return ((mask << lag) & full) | (mask >> (period - lag));
}

bool passes(const Colors& x, const Colors& y, int lag) {
    int equal = 0, forward = 0;
    for (const auto* row : {&x, &y}) {
        for (int color = 0; color < 3; ++color) {
            Mask shifted = rotate((*row)[color], lag);
            equal += __builtin_popcountll(shifted & (*row)[color]);
            forward += __builtin_popcountll(shifted & (*row)[(color + 1) % 3]);
        }
    }
    return equal == 34 && forward == 36;
}

struct Lift { Mask f, g; };

int main() {
    Mask a, b;
    int dim;
    if (!(std::cin >> a >> b >> dim) || dim < 0 || dim > 35 ||
        (a | b) > full || __builtin_popcountll(a) != __builtin_popcountll(b)) return 1;
    int first_size = __builtin_popcountll(a);
    if (first_size != 17 && first_size != 18) return 1;
    const int second_size = 35 - first_size;
    std::vector<Lift> basis(dim);
    for (auto& v : basis) {
        if (!(std::cin >> v.f >> v.g) || (v.f | v.g) > full ||
            (a & v.f) || (b & v.g)) return 1;
    }
    std::array<Mask, 55> counts{};
    Mask f = 0, g = 0;
    counts[0] = Mask{1} << dim;
    for (Mask i = 0; i < counts[0]; ++i) {
        if (i) {
            const auto& v = basis[__builtin_ctzll(i)];
            f ^= v.f;
            g ^= v.g;
        }
        if (__builtin_popcountll(f) != second_size) continue;
        ++counts[1];
        if (__builtin_popcountll(g) != second_size) continue;
        ++counts[2];
        Colors x{a, f, full ^ a ^ f}, y{b, g, full ^ b ^ g};
        int lag = 1;
        for (; lag < period && passes(x, y, lag); ++lag) ++counts[2 + lag];
        if (lag == period) std::cout << "pair " << f << ' ' << g << '\n';
    }
    std::cout << "counts";
    for (auto n : counts) std::cout << ' ' << n;
    std::cout << '\n';
}
