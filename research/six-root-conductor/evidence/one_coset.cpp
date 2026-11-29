// Finite certificate for the one-coset step at lengths five and six.
// Build with c++ -std=c++17 -O3 -Wall -Wextra -pedantic one_coset.cpp -o /tmp/one_coset
#include <algorithm>
#include <array>
#include <cstdint>
#include <iostream>
#include <numeric>
#include <stdexcept>
#include <vector>

namespace {
constexpr int order = 210;
constexpr int prime = 65521;
constexpr int compulsory_unit = 169;
constexpr std::array<int, 4> prime_factors = {2, 3, 5, 7};

void require(bool condition, const char* reason) {
    if (!condition) throw std::runtime_error(reason);
}

int power_mod(std::int64_t base, int exponent) {
    std::int64_t result = 1;
    while (exponent > 0) {
        if (exponent % 2 == 1) result = result * base % prime;
        base = base * base % prime;
        exponent /= 2;
    }
    return static_cast<int>(result);
}

int root_order(int exponent) {
    return order / std::gcd(order, exponent);
}

struct FiniteField {
    std::array<std::array<int, order>, order> conjugates{};
    std::array<int, prime> signatures{};
    std::array<int, order + 1> degrees{};
    std::vector<int> units;

    FiniteField() {
        for (int d = 2; d <= prime / d; ++d) require(prime % d != 0, "reduction modulus is composite");
        int generator = 1;
        while (generator < prime) {
            bool primitive = power_mod(generator, order) == 1;
            for (int q : prime_factors) primitive &= power_mod(generator, order / q) != 1;
            if (primitive) break;
            ++generator;
        }
        require(generator < prime, "no primitive 210th root found");
        for (int u = 1; u < order; ++u) {
            if (std::gcd(u, order) != 1) continue;
            units.push_back(u);
            for (int a = 0; a < order; ++a) conjugates[u][a] = power_mod(generator, (u*a) % order);
        }
        for (int z = 0; z < prime; ++z) signatures[z] = power_mod(z, order);
        for (int m = 1; m <= order; ++m) {
            if (order % m != 0) continue;
            for (int x = 1; x <= m; ++x) degrees[m] += std::gcd(x,m) == 1;
        }
        require(units.size() == 48 && 43*43 % order == compulsory_unit
                && compulsory_unit*compulsory_unit % order == 1, "group parameters disagree");
    }

    template<std::size_t K>
    int signature(const std::array<int,K>& terms, int u) const {
        int sum = 0;
        for (int e : terms) sum += conjugates[u][e];
        return signatures[sum % prime];
    }
};

// At least half of the distinct vertices, strictly, of a prime polygon are
// required. Multiplicity never inflates the count of occupied vertices.
template<std::size_t K>
bool has_shortening(const std::array<int,K>& terms) {
    for (int q : prime_factors) {
        int step = order / q;
        for (int anchor : terms) {
            unsigned int occupied = 0;
            int distinct = 0;
            for (int e : terms) {
                int distance = (e - anchor + order) % order;
                if (distance % step != 0) continue;
                unsigned int bit = 1u << (distance / step);
                if ((occupied & bit) == 0) {
                    occupied |= bit;
                    ++distinct;
                }
            }
            if (2*distinct > q) return true;
        }
    }
    return false;
}

struct Counts {
    std::int64_t tuples = 0;
    std::int64_t compulsory_matches = 0;
    std::int64_t tested_all_units = 0;
    int largest_tested_upper_bound = 0;
};

template<std::size_t K>
void evaluate(const std::array<int,K>& terms, const FiniteField& field, Counts& counts) {
    ++counts.tuples;
    const int original = field.signature(terms, 1);
    // Every subgroup of the 48 units with order >12 contains this square of order two.
    if (field.signature(terms, compulsory_unit) != original) return;
    ++counts.compulsory_matches;
    int common = order;
    for (int e : terms) common = std::gcd(common, e);
    int degree = field.degrees[order/common];
    if (degree <= 12 || has_shortening(terms)) return;
    ++counts.tested_all_units;
    int matches = 0;
    for (int u : field.units) matches += field.signature(terms,u) == original;
    int fiber = 48 / degree;
    require(48 % degree == 0 && matches % fiber == 0, "restriction fiber mismatch");
    int upper = matches / fiber;
    counts.largest_tested_upper_bound = std::max(counts.largest_tested_upper_bound, upper);
    if (upper > 12) {
        std::cerr << "Unexpected bound " << upper << " for exponents";
        for (int e : terms) std::cerr << ' ' << e;
        std::cerr << '\n';
        throw std::runtime_error("the sieve leaves a candidate above 12");
    }
}

template<std::size_t K>
void complete(std::array<int,K>& terms, std::size_t filled, std::size_t start,
              const std::vector<int>& allowed, const FiniteField& field, Counts& counts) {
    if (filled == K) {
        evaluate(terms, field, counts);
        return;
    }
    for (std::size_t i = start; i < allowed.size(); ++i) {
        terms[filled] = allowed[i];
        complete(terms, filled+1, i, allowed, field, counts);
    }
}

template<std::size_t K>
Counts run(const FiniteField& field) {
    Counts counts;
    for (int d = 1; d <= order; ++d) {
        if (order % d != 0) continue;
        const int largest_pair_order = order / d;
        std::array<int,K> terms{};
        terms[1] = d % order;
        std::vector<int> allowed;
        for (int x = 0; x < order; ++x) {
            if (root_order(x) <= largest_pair_order && root_order(x-d) <= largest_pair_order)
                allowed.push_back(x);
        }
        complete(terms, 2, 0, allowed, field, counts);
    }
    std::cout << "length " << K << ", tuples " << counts.tuples
              << ", compulsory matches " << counts.compulsory_matches
              << ", full tests " << counts.tested_all_units
              << ", largest bound among full tests " << counts.largest_tested_upper_bound << '\n';
    return counts;
}
}

int main() {
    const FiniteField field;
    const auto five = run<5>(field);
    const auto six = run<6>(field);
    require(five.tuples == 2057565 && five.compulsory_matches == 31143 &&
            five.tested_all_units == 8850 && five.largest_tested_upper_bound == 12,
            "five-term counts changed");
    require(six.tuples == 97608603 && six.compulsory_matches == 613930 &&
            six.tested_all_units == 286761 && six.largest_tested_upper_bound == 8,
            "six-term counts changed");
}
