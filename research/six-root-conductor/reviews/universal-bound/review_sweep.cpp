// Independent finite-field sweep for shortest representations in one rotated copy of mu_210.
// Build with c++ -std=c++17 -O3 -Wall -Wextra -pedantic review_sweep.cpp -o review_sweep
// The three reported modular exceptions require the companion characteristic-zero check.

#include <algorithm>
#include <array>
#include <cstdint>
#include <iostream>
#include <numeric>
#include <stdexcept>
#include <vector>

namespace {

constexpr int prime = 63211;
constexpr int max_order = 210;
constexpr int max_degree = 48;
constexpr int max_length = 6;
constexpr int max_required_images = 6;

void check(bool condition, const char* message) {
    if (!condition) throw std::runtime_error(message);
}

int power_mod(int base, int exponent) {
    std::int64_t value = 1;
    std::int64_t factor = base;
    while (exponent > 0) {
        if (exponent % 2) value = value * factor % prime;
        factor = factor * factor % prime;
        exponent /= 2;
    }
    return static_cast<int>(value);
}

int root_of_exact_order(int order) {
    for (int base = 2; base < prime; ++base) {
        if (power_mod(base, order) != 1) continue;
        bool exact = true;
        for (int q : {2, 3, 5, 7}) {
            if (order % q == 0 && power_mod(base, order / q) == 1) exact = false;
        }
        if (exact) return base;
    }
    throw std::runtime_error("No reduction root of the requested order");
}

std::uint64_t multiset_count(int alphabet_size, int draws) {
    // Stars and bars: choose(alphabet_size + draws - 1, draws).
    std::uint64_t count = 1;
    for (int i = 1; i <= draws; ++i) count = count * (alphabet_size + i - 1) / i;
    return count;
}

using Presentation = std::vector<int>;

struct Counts {
    std::uint64_t visited = 0;
    std::uint64_t bounded_by_norm = 0;
    std::uint64_t bounded_by_phases = 0;
    std::uint64_t shortened = 0;
    std::vector<Presentation> residual;
};

class Sweep {
public:
    Sweep(int order, int length, int limit)
        : order_(order), length_(length), limit_(limit) {
        const int root = root_of_exact_order(order_);
        // Pair the embeddings indexed by u and -u so their product is an image of B*conj(B).
        for (int u = 1; 2 * u < order_; ++u) {
            if (std::gcd(u, order_) != 1) continue;
            for (int unit : {u, order_ - u}) {
                for (int e = 0; e < order_; ++e) {
                    images_[ambient_degree_][e] = power_mod(root, unit * e % order_);
                }
                ++ambient_degree_;
            }
        }
        check(ambient_degree_ == (order_ == 42 ? 12 : 48), "Unexpected ambient field degree");
        check((ambient_degree_ + limit_ - 1) / limit_ <= max_required_images,
              "Distinct-image buffer too small");
        for (int x = 0; x < prime; ++x) phase_signature_[x] = power_mod(x, order_);
    }

    void run(const std::vector<int>& anchors, const std::vector<Presentation>& expected_residual) {
        for (int anchor : anchors) {
            terms_[0] = 0;
            terms_[1] = anchor;
            choose_terms(2, 0);
        }

        check(counts_.visited == anchors.size() * multiset_count(order_, length_ - 2),
              "Incomplete multiset enumeration");
        check(counts_.visited == counts_.bounded_by_norm + counts_.bounded_by_phases
                                 + counts_.shortened + counts_.residual.size(),
              "Unaccounted presentation");

        std::cout << "order=" << order_ << " length=" << length_ << " limit=" << limit_
                  << " visited=" << counts_.visited << " norm=" << counts_.bounded_by_norm
                  << " phases=" << counts_.bounded_by_phases << " shortened=" << counts_.shortened
                  << " residual=" << counts_.residual.size() << '\n';
        for (const Presentation& terms : counts_.residual) {
            std::cout << "  residual";
            for (int exponent : terms) std::cout << ' ' << exponent;
            std::cout << '\n';
        }
        check(counts_.residual == expected_residual, "Exact-check input list changed");
    }

private:
    int order_;
    int length_;
    int limit_;
    int ambient_degree_ = 0;
    int images_[max_degree][max_order]{};
    int phase_signature_[prime]{};
    std::array<int, max_length> terms_{};
    Counts counts_;

    // Only the last test uses minimal length. A coset of mu_q consists of one
    // residue class modulo order_/q. Replacing all occupied, distinct vertices
    // by the negatives of the missing vertices shortens if a majority is present.
    bool has_polygon_shortening() const {
        for (int q : {2, 3, 5, 7}) {
            if (order_ % q) continue;
            std::array<bool, max_order> seen{};
            std::array<int, max_order> occupancy{};
            for (int i = 0; i < length_; ++i) {
                const int exponent = terms_[i];
                if (seen[exponent]) continue;
                seen[exponent] = true;
                const int polygon = exponent % (order_ / q);
                ++occupancy[polygon];
                if (2 * occupancy[polygon] > q) return true;
            }
        }
        return false;
    }

    // For 210 the two anchors force the ratio order to be divisible by 35.
    // It has degree 48 if a normalized exponent is nonzero modulo 3, and 24
    // otherwise. For 42 the anchors force divisibility by 21, hence degree 12.
    int ratio_field_degree(bool active_three) const {
        if (order_ == 42) return 12;
        return active_three ? 48 : 24;
    }

    void choose_terms(int position, int lower) {
        if (position == length_ - 1) {
            finish_last_term(lower);
            return;
        }
        for (int exponent = lower; exponent < order_; ++exponent) {
            terms_[position] = exponent;
            choose_terms(position + 1, exponent);
        }
    }

    void finish_last_term(int lower) {
        std::array<int, max_degree> prefix_images{};
        for (int j = 0; j < ambient_degree_; ++j) {
            for (int i = 0; i < length_ - 1; ++i) prefix_images[j] += images_[j][terms_[i]];
        }
        bool prefix_active_three = false;
        for (int i = 0; i < length_ - 1; ++i) {
            if (terms_[i] % 3 != 0) prefix_active_three = true;
        }

        for (int last = lower; last < order_; ++last) {
            ++counts_.visited;
            terms_[length_ - 1] = last;
            const int degree = ratio_field_degree(prefix_active_three || last % 3 != 0);

            // Every projective symmetry fixes B*conj(B). Distinct reductions
            // prove distinct exact conjugates, so s images imply |H| <= degree/s.
            const int required = (degree + limit_ - 1) / limit_;
            std::array<int, max_required_images> distinct{};
            int size = 0;
            for (int j = 0; j < ambient_degree_; j += 2) {
                const std::int64_t value = prefix_images[j] + images_[j][last];
                const std::int64_t opposite = prefix_images[j + 1] + images_[j + 1][last];
                const int image = static_cast<int>(value * opposite % prime);
                if (std::find(distinct.begin(), distinct.begin() + size, image)
                    == distinct.begin() + size) {
                    distinct[size++] = image;
                    if (size == required) break;
                }
            }
            if (size == required) {
                ++counts_.bounded_by_norm;
                continue;
            }

            // Every root-of-unity phase in the ratio field is an n-th root for
            // this ambient order n. A genuine projective match thus has the
            // same n-th power after reduction, even if the sum reduces to zero.
            const int signature = phase_signature_[(prefix_images[0] + images_[0][last]) % prime];
            int matches = 0;
            for (int j = 0; j < ambient_degree_; ++j) {
                const int value = (prefix_images[j] + images_[j][last]) % prime;
                if (phase_signature_[value] == signature) ++matches;
            }
            // Each ratio-field automorphism has ambient_degree_/degree lifts.
            if (matches * degree <= limit_ * ambient_degree_) {
                ++counts_.bounded_by_phases;
                continue;
            }
            if (has_polygon_shortening()) {
                ++counts_.shortened;
                continue;
            }
            counts_.residual.emplace_back(terms_.begin(), terms_.begin() + length_);
        }
    }
};

}  // namespace

int main() {
    for (int i = 2; i * i <= prime; ++i) check(prime % i != 0, "Composite reduction modulus");

    // If both 5 and 7 occur in the ratio order, two terms differ in both
    // residues. After a unit and translation their exponents are 0 and a
    // divisor of 6. Otherwise the ratio field has degree <=8, except for
    // ratio orders 21 and 42, handled with the analogous distinct 3,7 pair.
    Sweep(42, 6, 8).run({1, 2}, {});
    Sweep(210, 5, 12).run({1, 2, 3, 6}, {});
    Sweep(210, 6, 8).run({1, 2, 3, 6},
                         {{0, 1, 31, 91, 120, 150},
                          {0, 1, 42, 121, 151, 196},
                          {0, 2, 28, 84, 152, 196}});
}
