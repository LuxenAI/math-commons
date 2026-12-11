// Exact audit for odd-like quaternary QR codes. No external libraries.
#include <algorithm>
#include <array>
#include <cstdint>
#include <iostream>
#include <map>
#include <set>
#include <stdexcept>
#include <string>
#include <vector>

using Bits = std::uint64_t;
struct Word {
    Bits a{}, b{};  // coefficients a + omega*b in polynomial order
};
Word operator+(Word x, Word y) { return {x.a ^ y.a, x.b ^ y.b}; }
Word scaled(Word x, int s) {
    if (s == 1) return x;
    if (s == 2) return {x.b, x.a ^ x.b};
    if (s == 3) return {x.a ^ x.b, x.a};
    throw std::logic_error("zero scalar");
}
int digit(Word x, int i) { return ((x.a >> i) & 1) + 2 * ((x.b >> i) & 1); }
int weight(Word x) { return __builtin_popcountll(x.a | x.b); }

struct Audit {
    int p, dimension;
    Bits all, squares{};
    std::vector<int> pivots;
    std::vector<std::array<Word, 3>> rows;
    std::vector<Bits> counts;
    int minimum;
    Word witness{};
    int orbit_limit{};
    std::set<std::pair<Bits, Bits>> known;
    std::map<std::pair<int, bool>, std::pair<int, Bits>> census;
    void classify(Word x, int w) {
        int moment = 0;
        for (int j = 0; j < p; ++j) if (digit(x, j)) moment += j;
        int shift = 0;
        while ((moment + shift * w) % p != 0) ++shift;
        x = {rotate(x.a, shift), rotate(x.b, shift)};
        if (known.count({x.a, x.b})) return;
        std::set<std::pair<Bits, Bits>> orbit;
        bool reciprocal = false;
        for (int m = 1; m < p; ++m) {
            Word y{};
            bool conjugate = !((squares >> m) & 1);
            for (int j = 0; j < p; ++j) {
                int u = digit(x, j);
                if (conjugate && u >= 2) u ^= 1;
                Bits bit = Bits(1) << (m * j % p);
                if (u & 1) y.a |= bit;
                if (u & 2) y.b |= bit;
            }
            if (m == p - 1) {
                // The reciprocal conjugates symbols even when -1 is a square.
                Word reflected = conjugate ? y : Word{y.a ^ y.b, y.b};
                for (int u = 1; u <= 3; ++u) {
                    Word z = scaled(reflected, u);
                    if (z.a == x.a && z.b == x.b) reciprocal = true;
                }
            }
            for (int u = 1; u <= 3; ++u) {
                Word z = scaled(y, u);
                if (!member(z)) throw std::logic_error("affine image");
                orbit.emplace(z.a, z.b);
            }
        }
        known.insert(orbit.begin(), orbit.end());
        auto& totals = census[{w, reciprocal}];
        ++totals.first;
        totals.second += p * orbit.size();
        const auto& least = *orbit.begin();
        std::cout << "orbit p=" << p << " weight=" << w << " reciprocal=" << reciprocal
                  << " size=" << p * orbit.size() << " a=" << least.first << " b=" << least.second << '\n';
    }

    Bits rotate(Bits x, int i) const {
        return ((x << i) & all) | (x >> (p - i));
    }
    bool member(Word x) const {
        Bits value = x.a;
        for (int j = 0; j < p; ++j) if ((x.b >> j) & 1) value ^= rotate(squares, j);
        return value == 0 || value == all;
    }

    explicit Audit(int prime) : p(prime), dimension((p + 1) / 2),
        all((Bits(1) << p) - 1), counts(p + 1), minimum(p + 1) {
        int two = 1, order = 0;
        do { two = two * 2 % p; ++order; } while (two != 1);
        if (order != p - 1) throw std::logic_error("nonprimitive 2");
        std::vector<int> columns;
        for (int i = 1; i <= (p - 1) / 2; ++i) {
            int q = i * i % p;
            columns.push_back(q);
            squares |= Bits(1) << q;
        }
        for (int j = 0; j < p; ++j) if (!((squares >> j) & 1)) columns.push_back(j);
        std::vector<Word> generators{{all, 0}};
        for (int j = 0; j < p; ++j) generators.push_back({rotate(squares, j), Bits(1) << j});
        for (int col : columns) {
            int row = static_cast<int>(pivots.size());
            int k = row;
            while (k < static_cast<int>(generators.size()) && !digit(generators[k], col)) ++k;
            if (k == static_cast<int>(generators.size())) continue;
            std::swap(generators[row], generators[k]);
            const int pivot = digit(generators[row], col);
            generators[row] = scaled(generators[row], pivot == 1 ? 1 : 5 - pivot);
            for (int h = 0; h < static_cast<int>(generators.size()); ++h) {
                int factor = digit(generators[h], col);
                if (h != row && factor) generators[h] = generators[h] + scaled(generators[row], factor);
            }
            pivots.push_back(col);
        }
        Bits pivot_mask = 0;
        for (int j : pivots) pivot_mask |= Bits(1) << j;
        if (static_cast<int>(pivots.size()) != dimension || pivot_mask != (squares | 1))
            throw std::logic_error("QR information set");
        for (int j = 0; j < dimension; ++j) {
            for (int t = 0; t < dimension; ++t)
                if (digit(generators[j], pivots[t]) != (j == t)) throw std::logic_error("basis");
            rows.push_back({generators[j], scaled(generators[j], 2), scaled(generators[j], 3)});
            for (Word r : rows.back()) if (!member(r)) throw std::logic_error("syndrome");
        }
    }

    void enumerate(Word x, int first, int remaining, bool normalized) {
        if (!remaining) {
            const int w = weight(x);
            ++counts[w];
            if (w <= orbit_limit) classify(x, w);
            if (w < minimum) { minimum = w; witness = x; }
            return;
        }
        for (int j = first; j <= dimension - remaining; ++j)
            for (int s = 0; s < (normalized ? 3 : 1); ++s)
                enumerate(x + rows[j][s], j + 1, remaining - 1, true);
    }

    bool coverage(int w, int radius) const {
        // The two dilated information sets at t are Q+t and N+t, each including t.
        // Their signed difference has summed square w(p-w). If both meet the
        // support at least radius+1 times, the sum supplies the upper bound below.
        const int gap = w - 2 * (radius + 1);
        return gap < 0 || w * (p - w) > (p - w) * gap * gap + w * (gap + 1) * (gap + 1);
    }
    void run(int radius, int expected, int classify_through = 0) {
        orbit_limit = classify_through;
        for (int t = 1; t <= radius; ++t) enumerate({}, 0, t, false);
        if (minimum != expected || !member(witness)) throw std::logic_error("minimum/witness");
        for (int w = 1; w <= std::max(minimum - 1, orbit_limit); ++w)
            if (!coverage(w, radius)) throw std::logic_error("coverage gap");
        Bits expected_total = 0, binom = 1, power = 1, observed = 0;
        for (int r = 1; r <= radius; ++r) {
            binom = binom * (dimension - r + 1) / r;
            expected_total += binom * power;
            power *= 3;
        }
        for (Bits n : counts) observed += n;
        if (expected_total != observed) throw std::logic_error("candidate count");
        std::cout << "p=" << p << " k=" << dimension << " radius=" << radius << " leaves=" << observed
                  << " distance=" << minimum << " witness=";
        for (int i = 0; i < p; ++i) std::cout << digit(witness, i);
        std::cout << " pivot-set";
        for (int i : pivots) std::cout << ' ' << i;
        std::cout << '\n';
        for (auto const& entry : census)
            std::cout << "summary weight=" << entry.first.first << " reciprocal=" << entry.first.second
                      << " orbits=" << entry.second.first << " words=" << entry.second.second << '\n';
    }
};

int main(int argc, char** argv) {
    if (argc == 2 && std::string(argv[1]) == "--orbit53") {
        Audit(53).run(7, 15, 19);
        return 0;
    }
    if (argc == 2 && std::string(argv[1]) == "--orbit59") {
        Audit(59).run(7, 14, 19);
        return 0;
    }
    if (argc != 1) throw std::invalid_argument("options: --orbit53, --orbit59");
    Audit(5).run(3, 3);
    Audit(11).run(6, 5);
    Audit(53).run(6, 15);
    Audit(59).run(6, 14);
}
