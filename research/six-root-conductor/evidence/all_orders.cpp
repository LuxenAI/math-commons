// Prove upper bound 12 for every shortest five- or six-term sum in a coset
// of the 210th roots, with no classification of short vanishing relations.
// Build: c++ -std=c++17 -O3 -Wall -Wextra -pedantic all_orders.cpp -o checker
#include <algorithm>
#include <array>
#include <cstdint>
#include <iostream>
#include <numeric>
#include <stdexcept>
#include <string>
#include <vector>

constexpr int root_count = 210;
constexpr int group_order = 48;

void require(bool truth, const char* message) {
    if (!truth) throw std::runtime_error(message);
}

int power_mod(int base, int exponent, int modulus) {
    std::int64_t result = 1;
    std::int64_t factor = base;
    while (exponent) {
        if (exponent % 2) result = result * factor % modulus;
        factor = factor * factor % modulus;
        exponent /= 2;
    }
    return static_cast<int>(result);
}

struct Field {
    std::array<std::array<int, root_count>, root_count> powers{};
    std::array<int, root_count + 1> totient{};
    std::vector<int> units;
    std::vector<int> multiplicative_coset;
    int prime;

    Field(int p, int generator) : multiplicative_coset(p), prime(p) {
        for (int d = 2; d <= p / d; ++d)
            require(p % d != 0, "composite finite-field modulus");
        require(power_mod(generator, root_count, p) == 1, "generator order too large");
        for (int q : {2, 3, 5, 7})
            require(power_mod(generator, root_count/q, p) != 1, "generator order too small");
        for (int u = 1; u < root_count; ++u) {
            if (std::gcd(u, root_count) != 1) continue;
            units.push_back(u);
            for (int a = 0; a < root_count; ++a)
                powers[u][a] = power_mod(generator, u*a % root_count, p);
        }
        require(units.size() == group_order, "wrong number of units");
        for (int m = 1; m <= root_count; ++m)
            for (int a = 1; a <= m; ++a)
                totient[m] += std::gcd(a, m) == 1;

        // Label each nonzero residue by its coset modulo the 210th roots.
        // Label zero separately. If a reduced sum is zero, then every match
        // with another zero is retained; every true projective match survives.
        int label = 1;
        for (int a = 1; a < p; ++a) {
            if (multiplicative_coset[a]) continue;
            for (int j = 0; j < root_count; ++j) {
                const int x = static_cast<int>(std::int64_t(a)*powers[1][j] % p);
                multiplicative_coset[x] = label;
            }
            ++label;
        }
        require((label - 1)*root_count == p - 1, "wrong coset partition");
    }

    template<std::size_t K>
    int signature(const std::array<int,K>& terms, int u) const {
        int value = 0;
        for (int a : terms) value += powers[u][a];
        return multiplicative_coset[value % prime];
    }
};

template<std::size_t K>
bool admits_prime_shortening(const std::array<int,K>& terms) {
    std::array<bool, root_count> occupied{};
    for (int a : terms) occupied[a] = true;
    for (int q : {2, 3, 5, 7}) {
        for (int a : terms) {
            int vertices = 0;
            for (int j = 0; j < q; ++j)
                vertices += occupied[(a + j*(root_count/q)) % root_count];
            if (2*vertices > q) return true;
        }
    }
    return false;
}

// Independent count: after choosing the largest gap g as the last gap,
// the other K-1 gaps are in [0,g] and have sum 210-g. A product of K-1
// finite geometric series gives the exact number of those gap lists.
template<std::size_t K>
std::int64_t expected_configurations() {
    std::int64_t total = 0;
    for (int g = (root_count + K - 1)/K; g <= root_count; ++g) {
        std::array<std::int64_t,root_count+1> combinations{};
        combinations[0] = 1;
        for (std::size_t i = 0; i < K-1; ++i) {
            std::array<std::int64_t,root_count+1> next{};
            for (int sum = 0; sum <= root_count-g; ++sum)
                for (int gap = 0; gap <= std::min(g, sum); ++gap)
                    next[sum] += combinations[sum-gap];
            combinations = next;
        }
        total += combinations[root_count-g];
    }
    return total;
}

template<std::size_t K>
struct Enumeration {
    const Field& field;
    std::array<int,K> terms{};
    std::int64_t visited = 0;
    std::int64_t first_matches = 0;
    std::int64_t large_degrees = 0;
    std::int64_t full_tests = 0;
    std::int64_t survivors = 0;

    void evaluate() {
        ++visited;
        // For K=5 test |H|>12, and for K=6 test |H|>8. The possible
        // subgroup orders divide 48. In the second case the smallest
        // large order is 12, and the lift has index at most four.
        constexpr int ceiling = K == 5 ? 12 : 8;
        const int target = field.signature(terms, 1);
        // Quotients of orders 1, 2 and 3 kill 17^2 or 17^3. Orders
        // 1, 2, 3 and 4 kill 17^3 or 17^4. Include 17^2 for both.
        if (field.signature(terms, 79) != target && field.signature(terms, 83) != target) {
            if constexpr (K == 5) return;
            if (field.signature(terms, 151) != target) return;
        }
        ++first_matches;
        int common = root_count;
        for (int a : terms) common = std::gcd(common, a);
        const int degree = field.totient[root_count / common];
        if (degree <= ceiling) return;
        ++large_degrees;
        if (admits_prime_shortening(terms)) return;
        ++full_tests;
        int matches = 0;
        for (int u : field.units) matches += field.signature(terms, u) == target;
        const int fiber_size = group_order / degree;
        require(matches % fiber_size == 0, "incomplete restriction fibers");
        // A raw count of 9, 10 or 11 can occur after reduction, but
        // none divides 48. True subgroup orders divide the degree.
        constexpr int least_forbidden_order = K == 5 ? 16 : 12;
        if (matches / fiber_size >= least_forbidden_order) {
            ++survivors;
            std::cout << "requires verification:";
            for (int a : terms) std::cout << ' ' << a;
            std::cout << '\n';
        }
    }

    // The largest gap is fixed after terms[K-1], before terms[0]=0.
    // At each position include exactly the exponents that can still reach
    // the prescribed endpoint using enough nonnegative gaps of size <=g.
    template<std::size_t I>
    void extend(int g, int last) {
        if constexpr (I == K-1) {
            evaluate();
        } else {
            constexpr int remaining = static_cast<int>(K-1-I);
            const int lower = std::max(terms[I-1], last - remaining*g);
            const int upper = std::min(terms[I-1] + g, last);
            for (int exponent = lower; exponent <= upper; ++exponent) {
                terms[I] = exponent;
                extend<I+1>(g, last);
            }
        }
    }

    void run() {
        for (int g = (root_count + K - 1)/K; g <= root_count; ++g) {
            const int last = root_count - g;
            terms[K-1] = last;
            extend<1>(g, last);
        }
        require(visited == expected_configurations<K>(), "gap enumeration count mismatch");
        std::cout << "length " << K << ", modulus " << field.prime
                  << ", configurations " << visited << ", first matches " << first_matches
                  << ", degree above ceiling " << large_degrees << ", full tests " << full_tests
                  << ", survivors " << survivors << '\n';
        require(survivors == 0, "some candidates require a new argument");
    }
};

int main(int argc, char** argv) {
    require(argc==1 || (argc==2 && std::string(argv[1])=="--second-prime"),
            "usage: checker [--second-prime]");
    require(17*17 % root_count == 79 && 17*17*17 % root_count == 83 && 17*17*17*17 % root_count == 151 &&
            std::gcd(17,root_count)==1, "incorrect unit powers");
    Field field = argc == 1 ? Field(1650601,1368034) : Field(600601,55611);
    Enumeration<5>{field}.run();
    Enumeration<6>{field}.run();
}
