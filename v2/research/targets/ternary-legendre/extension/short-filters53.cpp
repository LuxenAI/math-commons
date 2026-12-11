// Short norm-minus-one multipliers and signed filter pairs at length 53.
// Compile with c++ -O3 -std=c++17 short-filters53.cpp -o short-filters53.
// Run with 'norm', 'pairs', or 'pairs --list'. All modes use one thread.
// The polynomial arithmetic and folded-exponent minimum come from the
// constant-agreement census. This program performs different integer tests.
#define main hopping_constant_original_main
#include "hopping_constant.cpp"
#undef main
#include <map>
using Key = std::array<U, 2>;
using R53 = Ring<53>;

// Minimize the two masks over common dilations, position shifts and sign.
Key signed_class(W w) {
    Key best{R53::mask, R53::mask};
    for (int a = 1; a < 53; a++) {
        W y{};
        for (int i = 0; i < 53; i++) {
            y.a |= ((w.a >> i) & 1) << (a * i % 53);
            y.b |= ((w.b >> i) & 1) << (a * i % 53);
        }
        for (int j = 0; j < 53; j++) {
            W z = R53::trans(y, j);
            best = std::min({best, Key{z.a, z.b}, Key{z.b, z.a}});
        }
    }
    return best;
}
void all_multipliers() {
    constexpr U n = 53, A = 5, B = 4795973261ULL, m = 26, block = 65536;
    U g = 1;
    for (int i = 0; i < 26; i++)
        g *= 3;
    U order = g + 1;
    require(order == 2 * n * A * B && prime(B) && prime(A), "factorization");
    require(minimum(0, B, m), "zero index");
    for (U q : {U(n), U(B)}) {
        U x = 1;
        for (int i = 1; i <= 52; i++) {
            x = 3 * x % q;
            require((x == 1) == (i == 52), "Frobenius order");
        }
    }
    W a{}, b{};
    for (int j = 2; j < 53; j++) {
        W z = R53::poww(W{3, U(1) << j}, g - 1);
        a = R53::poww(z, order / A);
        b = R53::poww(z, order / B);
        if (!(a == unit) && !(b == unit))
            break;
    }
    require(!(a == unit) && !(b == unit) && R53::poww(a, A) == unit && R53::poww(b, B) == unit,
            "generator order");
    W chi{};
    for (int i = 1; i < 53; i++)
        chi.a |= U(1) << (i * i % 53);
    chi.b = (R53::mask ^ 1) ^ chi.a;
    const W e{R53::mask ^ 1, 1};
    require(R53::mul(chi, R53::star(chi)) == flip(e), "seed norm");
    R53::Table step(b);
    std::vector<W> baby[A];
    for (int i = 0; i < A; i++) {
        W c = R53::mul(chi, R53::poww(a, i));
        for (int j = 0; j < block; j++) {
            baby[i].push_back(c);
            c = step(c);
        }
        require(c == R53::mul(baby[i][0], R53::poww(b, block)), "baby endpoint");
    }
    std::array<U, 54> histogram{};
    int best = 53;
    std::map<Key, U> leaders;
    U reps = 0, words = 0;
    for (U start = 0; start <= B / 4; start += block) {
        R53::Table giant(R53::poww(b, start));
        for (U j = start; j < std::min(B / 4 + 1, start + block); j++)
            if (minimum(j, B, m)) {
                ++reps;
                // For nonzero j the Frobenius orbit has length 52. At j=0
                // all five inner exponents are retained, each with 106 lifts by signs and shifts.
                U multiplicity = j ? 52 * 106 : 106;
                for (int i = 0; i < A; i++) {
                    W w = giant(baby[i][j - start]);
                    ++words;
                    U zero = R53::mask ^ w.a ^ w.b;
                    int weights[3] = {53 - __builtin_popcountll(zero), 53 - __builtin_popcountll(w.a),
                                      53 - __builtin_popcountll(w.b)};
                    for (int t = 0; t < 3; t++) {
                        int weight = weights[t];
                        histogram[weight] += multiplicity;
                        if (weight > best)
                            continue;
                        if (weight < best) {
                            best = weight;
                            leaders.clear();
                        }
                        W lift = t == 0 ? w : t == 1 ? W{w.b, zero} : W{zero, w.a};
                        require(__builtin_popcountll(lift.a | lift.b) == best &&
                                    R53::mul(lift, R53::star(lift)) ==
                                        (weight % 3 == 0 ? W{R53::mask ^ 1, 0} : W{1, R53::mask ^ 1}),
                                "leader norm");
                        ++leaders[signed_class(lift)];
                    }
                }
            }
    }
    require(reps == (B - 1) / 52 + 1 && words == A * reps, "orbit coverage");
    U total = 0, first_moment = 0;
    for (int w = 0; w <= 53; w++) {
        total += histogram[w];
        first_moment += w * histogram[w];
    }
    require(first_moment == 106 * order, "sum of weights of all three lifts");
    require(total == 3 * order, "all lifts");
    std::cout << "quotient representatives " << words << " lifts " << total << " minimum " << best
              << " classes " << leaders.size() << "\n";
    for (auto [k, count] : leaders)
        std::cout << "leader " << k[0] << " " << k[1] << " quotient hits " << count << "\n";
    for (int w = 0; w <= 53; w++)
        if (histogram[w])
            std::cout << "weight " << w << " all signed filters " << histogram[w] << "\n";
}
#include <set>
#include <unordered_map>
#include <unordered_set>
#include <tuple>
constexpr unsigned M26 = (1u << 26) - 1;
struct Profile {
    unsigned one = 0, two = 0;
};
static Profile pfplus(Profile x, Profile y) {
    return {((x.one ^ y.one) & ~(x.two | y.two)) | (x.two & y.two),
            ((x.two ^ y.two) & ~(x.one | y.one)) | (x.one & y.one)};
}
static U pkey(Profile x) {
    U best = (U(x.one) << 26) | x.two;
    for (int i = 1; i < 26; i++) {
        x.one = (x.one >> 1) | ((x.one & 1) << 25);
        x.two = (x.two >> 1) | ((x.two & 1) << 25);
        best = std::min(best, (U(x.one) << 26) | x.two);
    }
    return best;
}
static U complement(U key, int c) {
    unsigned a = key >> 26, b = key & M26, z = M26 ^ a ^ b;
    return pkey(c == 0 ? Profile{b, a} : c == 1 ? Profile{z, b} : Profile{a, z});
}
struct Enumerate {
    int n, inv[53]{}, v[10]{};
    unsigned C[54][9]{}, lagbits[53][53]{};
    std::vector<U> marked;
    U shapes = 0, patterns = 0;
    explicit Enumerate(int weight) : n(weight) {
        for (int i = 0; i <= 53; i++) {
            C[i][0] = 1;
            for (int j = 1; j <= i && j <= 8; j++)
                C[i][j] = C[i - 1][j - 1] + C[i - 1][j];
        }
        for (int i = 1; i < 53; i++)
            for (int j = 1; j < 53; j++)
                if (i * j % 53 == 1)
                    inv[i] = j;
        unsigned bydiff[53]{};
        for (int k = 0, t = 1; k < 26; k++, t = 2 * t % 53) {
            bydiff[t] = bydiff[53 - t] = 1u << k;
        }
        for (int i = 0; i < 53; i++)
            for (int j = 0; j < 53; j++)
                lagbits[i][j] = bydiff[(i - j + 53) % 53];
        if (n >= 2)
            marked.resize((C[51][n - 2] + 63) / 64);
    }
    // Colexicographic rank after removing the anchored positions 0 and 1.
    unsigned rank(U tail) {
        unsigned rank = 0;
        int k = 1;
        while (tail) {
            int t = __builtin_ctzll(tail);
            rank += C[t - 2][k++];
            tail &= tail - 1;
        }
        return rank;
    }
    bool new_shape(U supp) {
        unsigned r = rank(supp ^ 3);
        if ((marked[r / 64] >> (r % 64)) & 1)
            return false;
        for (int i = 0; i < n; i++)
            for (int j = 0; j < n; j++)
                if (i != j) {
                    int d = inv[(v[j] + 53 - v[i]) % 53];
                    U image = 0;
                    for (int k = 0; k < n; k++)
                        image |= U(1) << ((v[k] + 53 - v[i]) * d % 53);
                    r = rank(image ^ 3);
                    marked[r / 64] |= U(1) << (r % 64);
                }
        return true;
    }
    template <class F> void signs(int k, Profile x, unsigned neg, U signed_neg, U supp, F &use) {
        if (k == n) {
            ++patterns;
            use(pkey(x), W{supp ^ signed_neg, signed_neg});
            return;
        }
        Profile add{};
        for (int i = 0; i < k; i++) {
            unsigned bit = lagbits[v[i]][v[k]];
            bool minus = neg & (1u << i);
            add = pfplus(add, minus ? Profile{0, bit} : Profile{bit, 0});
        }
        signs(k + 1, pfplus(x, add), neg, signed_neg, supp, use);
        signs(k + 1, pfplus(x, {add.two, add.one}), neg | (1u << k), signed_neg | (U(1) << v[k]), supp,
              use);
    }
    template <class F> void choose(int k, U supp, F &use) {
        if (k == n) {
            if (new_shape(supp)) {
                ++shapes;
                signs(1, {}, 0, 0, supp, use);
            }
            return;
        }
        for (int j = v[k - 1] + 1; j <= 53 - (n - k); j++) {
            v[k] = j;
            choose(k + 1, supp | (U(1) << j), use);
        }
    }
    // At total weight 12 every singleton difference must be supplied by
    // the smaller support. Lower totals here require all but at most one
    // lag to be covered by the large support. Track both tests exactly.
    template <class F> void thin(int k, U supp, U rev, U covered, U singleton, F &use) {
        constexpr U lags = (U(1) << 27) - 2;
        for (int j = v[k - 1] + 1; j <= 53 - (n - k); j++) {
            U left = R53::rot(supp, 53 - j) & lags, right = R53::rot(rev, j) & lags;
            U added = left | right;
            U next_single = (singleton & ~added) | ((left ^ right) & ~covered);
            U next_supp = supp | (U(1) << j);
            v[k] = j;
            if (k + 1 == n) {
                int allowance = n == 9 ? 3 : 1;
                U missing = lags ^ (covered | added);
                bool broad_cover = n == 9 ? !(missing & (missing - 1)) : missing == 0;
                if ((broad_cover || __builtin_popcountll(next_single) <= allowance) &&
                    new_shape(next_supp)) {
                    ++shapes;
                    signs(1, {}, 0, 0, next_supp, use);
                }
            } else
                thin(k + 1, next_supp, rev | (U(1) << (53 - j)), covered | added, next_single, use);
        }
    }
    template <class F> void run(F use) {
        v[0] = 0;
        v[1] = 1;
        if (n == 1) {
            shapes = patterns = 1;
            use(0, W{1, 0});
        } else if (n >= 9)
            thin(2, 3, 1 | (U(1) << 52), 2, 2, use);
        else
            choose(2, 3, use);
    }
};
using Classes = std::map<U, std::set<Key>>;
using PairKey = std::array<Key, 2>;
W dilate(W x, int d) {
    W z{};
    for (int i = 0; i < 53; i++) {
        z.a |= ((x.a >> i) & 1) << (d * i % 53);
        z.b |= ((x.b >> i) & 1) << (d * i % 53);
    }
    return z;
}
Key necklace(W w) {
    Key best{R53::mask, R53::mask};
    for (int j = 0; j < 53; j++) {
        W z = R53::trans(w, j);
        best = std::min({best, Key{z.a, z.b}, Key{z.b, z.a}});
    }
    return best;
}
struct Images {
    std::array<Key, 53> rotated{};
    std::array<W, 53> correlations{};
    explicit Images(Key key) {
        W w{key[0], key[1]}, c = R53::mul(w, R53::star(w));
        for (int d = 1; d < 53; d++) {
            rotated[d] = necklace(dilate(w, d));
            correlations[d] = dilate(c, d);
        }
    }
};
int largest_left(int right) {
    if (right <= 7)
        return right;
    if (right == 8)
        return 6;
    return 12 - right;
}
void pairs(bool list) {
    std::vector<U> profiles[11];
    std::unordered_set<U> targets[11], needed[11];
    Classes hits[11];
    for (int n = 1; n <= 7; n++) {
        Enumerate e(n);
        auto &p = profiles[n];
        e.run([&](U k, W w) { p.push_back(k); });
        std::sort(p.begin(), p.end());
        p.erase(std::unique(p.begin(), p.end()), p.end());
        std::cout << "weight " << n << " shapes " << e.shapes << " sign patterns " << e.patterns
                  << " profile orbits " << p.size() << std::endl;
        if (n <= 6)
            for (U key : p)
                targets[8].insert(complement(key, (8 + n) % 3));
        for (int t = 9; t <= 10; t++)
            if (n <= 12 - t)
                for (U key : p)
                    targets[t].insert(complement(key, (t + n) % 3));
    }
    for (int n = 8; n <= 10; n++) {
        Enumerate e(n);
        e.run([&](U k, W w) {
            if (targets[n].count(k))
                hits[n][k].insert(signed_class(w));
        });
        for (const auto &[key, words] : hits[n])
            profiles[n].push_back(key);
        std::cout << "weight " << n << (n >= 9 ? " eligible shapes " : " shapes ") << e.shapes
                  << " sign patterns " << e.patterns << " compatible profile orbits " << profiles[n].size()
                  << std::endl;
    }
    std::vector<std::tuple<int, int, U, U>> links;
    for (int t = 1; t <= 10; t++)
        for (int s = 1; s <= largest_left(t); s++) {
            for (U a : profiles[s]) {
                U b = complement(a, (s + t) % 3);
                if (std::binary_search(profiles[t].begin(), profiles[t].end(), b)) {
                    needed[s].insert(a);
                    needed[t].insert(b);
                    links.push_back({s, t, a, b});
                }
            }
        }
    for (int n = 1; n <= 7; n++)
        if (!needed[n].empty()) {
            Enumerate e(n);
            e.run([&](U k, W w) {
                if (needed[n].count(k))
                    hits[n][k].insert(signed_class(w));
            });
        }
    std::map<Key, Images> cache;
    auto image = [&](Key k) -> const Images & { return cache.try_emplace(k, k).first->second; };
    int joined[11][11]{};
    std::set<PairKey> classes[11][11], unord[11][11];
    for (auto [s, t, ka, kb] : links) {
        ++joined[s][t];
        for (Key ka0 : hits[s].at(ka))
            for (Key kb0 : hits[t].at(kb)) {
                const Images &a = image(ka0), &b = image(kb0);
                int c = (s + t) % 3;
                W want{c == 1 ? R53::mask : 0, c == 2 ? R53::mask : 0};
                bool found = false;
                for (int d = 1; d < 53; d++)
                    if (plusw(a.correlations[1], b.correlations[d]) == want) {
                        found = true;
                        PairKey best{Key{R53::mask, R53::mask}, Key{R53::mask, R53::mask}}, swapped = best;
                        for (int u = 1; u < 53; u++) {
                            Key l = a.rotated[u], r = b.rotated[d * u % 53];
                            best = std::min(best, PairKey{l, r});
                            swapped = std::min(swapped, PairKey{r, l});
                        }
                        classes[s][t].insert(best);
                        unord[s][t].insert(s == t ? std::min(best, swapped) : best);
                    }
                require(found, "profile join failed literal check");
            }
    }
    for (int t = 1; t <= 10; t++)
        for (int s = 1; s <= largest_left(t); s++) {
            std::cout << "pair " << s << " " << t << " matched profile keys " << joined[s][t]
                      << " ordered classes " << classes[s][t].size() << " unordered classes "
                      << unord[s][t].size() << "\n";
            if (list)
                for (const auto &x : classes[s][t])
                    std::cout << "filter " << s << " " << t << " " << x[0][0] << " " << x[0][1] << " "
                              << x[1][0] << " " << x[1][1] << "\n";
        }
}

int main(int argc, char **argv) {
    try {
        if (argc == 2 && std::string(argv[1]) == "norm")
            all_multipliers();
        else if ((argc == 2 || argc == 3) && std::string(argv[1]) == "pairs") {
            require(argc == 2 || std::string(argv[2]) == "--list", "unknown pair option");
            pairs(argc == 3);
        } else
            throw std::runtime_error("expected norm or pairs [--list]");
        return 0;
    } catch (const std::exception &error) {
        std::cerr << error.what() << '\n';
        return 1;
    }
}
