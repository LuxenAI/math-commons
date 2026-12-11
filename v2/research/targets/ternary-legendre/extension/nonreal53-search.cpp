// A single-thread length-53 search and exact parity test for the specified triple family.
// Compile with c++ -O3 -std=c++17. The report gives seeds, scope and witness checks.
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>

#include <iostream>
#include <limits>
#include <stdexcept>
#include <string>
#include <vector>
using U = uint64_t;
struct Generator {
    U x;
    U next() {
        x ^= x << 13;
        x ^= x >> 7;
        x ^= x << 17;
        return x;
    }
    int below(int k) { return next() % k; }
    double fraction() { return (next() >> 11) * 0x1.0p-53; }
};
void check(bool ok, const char *why) {
    if (!ok)
        throw std::runtime_error(why);
}
struct Word {
    U one = 0, two = 0;
    int digit(int i) const { return ((one >> i) & 1) + 2 * ((two >> i) & 1); }
    bool operator==(Word b) const { return one == b.one && two == b.two; }
};
template <int P> struct Space {
    static constexpr int M = (P - 1) / 2, T0 = (2 * P - 4) / 3, T1 = (2 * P + 2) / 3;
    static constexpr U MASK = (U(1) << P) - 1;
    using Profile = std::array<std::array<int, M>, 2>;
    struct Pair {
        Word x[2];
    };
    U tested = 0;
    static Word read(const std::string &s) {
        check(s.size() == P, "length");
        Word w;
        for (int i = 0; i < P; i++) {
            check(s[i] >= '0' && s[i] <= '2', "digit");
            if (s[i] == '1')
                w.one |= U(1) << i;
            if (s[i] == '2')
                w.two |= U(1) << i;
        }
        return w;
    }
    static std::string text(Word w) {
        std::string s;
        for (int i = 0; i < P; i++)
            s += '0' + w.digit(i);
        return s;
    }
    static auto wt(U w) { return __builtin_popcountll(w); }
    static U rot(U a, int s) { return ((a << s) & MASK) | (a >> (P - s)); }
    static void balanced(Word w) {
        check(!(w.one & w.two) && wt(w.one) == (P + 1) / 3 && wt(w.two) == (P + 1) / 3, "unbalanced");
    }
    static Profile profile(Word w) {
        Profile z;
        U a = w.one, b = w.two, c = MASK ^ a ^ b;
        for (int s = 1; s <= M; s++) {
            U ra = rot(a, s), rb = rot(b, s), rc = MASK ^ ra ^ rb;
            // rot aligns the previous position i-s with the current position i.
            int g = P - wt((a ^ ra) | (b ^ rb)), n1 = wt((a & rc) | (b & ra) | (c & rb));
            z[0][s - 1] = g;
            z[1][s - 1] = (2 * n1 + g - P) / 3;
        }
        return z;
    }
    static int score(const Profile &a, const Profile &b) {
        int sum = 0;
        for (int i = 0; i < M; i++) {
            int g = a[0][i] + b[0][i] - T0, k = a[1][i] + b[1][i];
            sum += g * g + 3 * k * k;
        }
        return sum / 4;
    }
    static bool real(const Profile &a) {
        for (auto d : a[1])
            if (d)
                return false;
        return true;
    }
    static int literal(Pair p) {
        for (auto w : p.x)
            balanced(w);
        int full = 0;
        for (int s = 1; s < P; s++) {
            int c[3]{};
            for (auto w : p.x)
                for (int i = 0; i < P; i++)
                    ++c[(w.digit((i + s) % P) - w.digit(i) + 3) % 3];
            int a = c[0] - T0, b = c[1] - T1, d = c[2] - T1;
            full += a * a + b * b + d * d - a * b - b * d - d * a;
        }
        check(full == 18 * score(profile(p.x[0]), profile(p.x[1])), "score disagrees");
        return full;
    }
    static Word swap_digits(Word w, int i, int j) {
        U m = (U(1) << i) | (U(1) << j);
        if (((w.one >> i) ^ (w.one >> j)) & 1)
            w.one ^= m;
        if (((w.two >> i) ^ (w.two >> j)) & 1)
            w.two ^= m;
        return w;
    }
    static Word random(Generator &r) {
        std::string s(P, '0');
        int q = (P + 1) / 3;
        for (int i = 0; i < q; i++) {
            s[i] = '1';
            s[i + q] = '2';
        }
        for (int j = P - 1; j > 0; j--)
            std::swap(s[j], s[r.below(j + 1)]);
        return read(s);
    }
    struct Record {
        Pair best;
        int low = std::numeric_limits<int>::max(), bothlow = low;
        Pair both;
        void take(Pair p, int val, const Profile &a, const Profile &b, bool report = true) {
            if (val < low) {
                best = p;
                low = val;
                if (report)
                    std::cout << "best " << 18 * val << " " << text(p.x[0]) << " " << text(p.x[1])
                              << std::endl;
            }
            if (val < bothlow && !real(a) && !real(b)) {
                both = p;
                bothlow = val;
                if (report)
                    std::cout << "both " << 18 * val << " " << text(p.x[0]) << " " << text(p.x[1])
                              << std::endl;
            }
        }
    };
    void unrestricted(U seed, int rounds, int steps) {
        Generator r{seed};
        Record global;
        U accepted = 0;
        constexpr int buckets = 128, maxdelta = 500;
        std::array<std::array<double, maxdelta>, buckets> accept;
        for (int t = 0; t < buckets; t++) {
            double temp = 9 * std::pow(0.7 / 9, t / (buckets - 1.0));
            for (int m = 0; m < maxdelta; m++)
                accept[t][m] = std::exp(-m / temp);
        }
        for (int k = 0; k < rounds; k++) {
            Pair p = {{random(r), random(r)}};
            Profile ac[2] = {profile(p.x[0]), profile(p.x[1])};
            int val = score(ac[0], ac[1]);
            global.take(p, val, ac[0], ac[1]);
            for (int t = 0; t < steps; t++) {
                int side = r.below(2), i = r.below(P), j = r.below(P);
                while (p.x[side].digit(i) == p.x[side].digit(j))
                    j = r.below(P);
                Word q = swap_digits(p.x[side], i, j);
                auto b = profile(q);
                ++tested;
                int n = score(b, ac[1 - side]), delta = n - val;
                if (delta <= 0 ||
                    (delta < maxdelta && r.fraction() < accept[U(t) * buckets / steps][delta])) {
                    ++accepted;
                    p.x[side] = q;
                    ac[side] = b;
                    val = n;
                    global.take(p, val, ac[0], ac[1]);
                }
            }
        }
        std::cout << "proposals " << tested << " accepted " << accepted << " final " << literal(global.best)
                  << " both " << literal(global.both) << "\n";
    }
    static std::vector<Word> swaps(Word w) {
        std::vector<Word> v;
        for (int i = 0; i < P; i++)
            for (int j = 0; j < i; j++)
                if (w.digit(i) != w.digit(j))
                    v.push_back(swap_digits(w, i, j));
        return v;
    }
    static Pair polish(Pair p) {
        auto left = swaps(p.x[0]), right = swaps(p.x[1]);
        left.push_back(p.x[0]);
        right.push_back(p.x[1]);
        std::vector<Profile> tables;
        for (auto w : right)
            tables.push_back(profile(w));
        int best = score(profile(p.x[0]), profile(p.x[1]));
        Pair result = p;
        for (auto w : left) {
            auto a = profile(w);
            for (size_t j = 0; j < right.size(); j++) {
                int val = score(a, tables[j]);
                if (val < best) {
                    best = val;
                    result = {{w, right[j]}};
                }
            }
        }
        return result;
    }
    static Word reverse(Word w) {
        std::string s;
        for (int i = 0; i < P; i++)
            s += '0' + w.digit((P - i) % P);
        return read(s);
    }
    static bool affine(Word a, Word b) {
        for (int d = 1; d < P; d++)
            for (int k = 0; k < P; k++) {
                int perm[3] = {-1, -1, -1};
                bool ok = true;
                for (int j = 0; j < P && ok; j++) {
                    int x = a.digit((j * d + k) % P), y = b.digit(j);
                    if (perm[x] < 0)
                        perm[x] = y;
                    else
                        ok = perm[x] == y;
                }
                if (ok)
                    return true;
            }
        return false;
    }
    static int real_sum(Word x, Word z) {
        int total = 0;
        for (int j = 1; j <= M; j++) {
            int m = 2 * P - wt((x.one ^ rot(x.one, j)) | (x.two ^ rot(x.two, j))) -
                    wt((z.one ^ rot(z.one, j)) | (z.two ^ rot(z.two, j))) - T0;
            total += m * m;
        }
        return total / 4;
    }
    void even_difference(U seed, int runs, int steps, int kmax) {
        Generator r{seed};
        Record best, escaped;
        int released_count = 0;
        constexpr int q = (P + 1) / 3, nC = (P - 2 * q - 1) / 2;

        for (int run = 0; run < runs; run++) {
            int k = 1 + run % kmax;
            std::vector<int> ids;
            for (int j = 1; j <= M; j++)
                ids.push_back(j);
            for (int j = M - 1; j > 0; j--)
                std::swap(ids[j], ids[r.below(j + 1)]);
            std::string sx(P, '0'), sz = sx;
            std::vector<int> free;
            for (int j = nC; j < M; j++) {
                int z = ids[j];
                if (j < nC + 2 * k) {
                    for (int v : {z, P - z}) {
                        sx[v] = j < nC + k ? '1' : '2';
                        sz[v] = j < nC + k ? '2' : '1';
                    }
                } else {
                    free.push_back(z);
                    free.push_back(P - z);
                }
            }
            for (int j = int(free.size()) - 1; j > 0; j--)
                std::swap(free[j], free[r.below(j + 1)]);
            for (int j = 0; j < int(free.size()); j++)
                sx[free[j]] = sz[free[j]] = 2 * j < int(free.size()) ? '1' : '2';
            Word x = read(sx), z = read(sz);
            int energy = real_sum(x, z), local = energy;
            Pair start = {{x, reverse(z)}};
            std::array<std::array<double, 500>, 128> prob;
            for (int t = 0; t < 128; t++) {
                double temp = 7 * std::pow(.32 / 7, t / 127.0);
                for (int v = 0; v < 500; v++)
                    prob[t][v] = std::exp(-v / temp);
            }
            for (int t = 0; t < steps; t++) {
                int i, j;
                Word nx = x, nz = z;
                if (r.below(2)) {
                    i = 1 + r.below(M);
                    j = 1 + r.below(M);
                    if (i == j)
                        continue;
                    if (r.below(2))
                        j = P - j;
                    nx = swap_digits(swap_digits(x, i, j), P - i, P - j);
                    nz = swap_digits(swap_digits(z, i, j), P - i, P - j);
                } else {
                    U available = (x.one & z.one) | (x.two & z.two);
                    if (!available)
                        continue;
                    do {
                        i = r.below(P);
                    } while (!(available >> i & 1));
                    do {
                        j = r.below(P);
                    } while (!(available >> j & 1));
                    nx = swap_digits(x, i, j);
                    nz = swap_digits(z, i, j);
                }
                int h = real_sum(nx, nz), delta = h - energy;
                if (delta <= 0 || (delta < 500 && r.fraction() < prob[U(t) * 128 / steps][delta])) {
                    x = nx;
                    z = nz;
                    energy = h;
                    if (h < local) {
                        local = h;
                        start = {{x, reverse(z)}};
                    }
                    if (h < best.bothlow) {
                        Word y = reverse(z);
                        auto ax = profile(x), ay = profile(y);
                        if (!real(ax) && !real(ay) && !affine(x, y)) {
                            check(literal({{x, y}}) == 18 * h, "real-sum or sign identity");
                            best.take({{x, y}}, h, ax, ay);
                        }
                    }
                }
            }
            if (local <= 24) {
                ++released_count;
                auto left = swaps(start.x[0]), right = swaps(start.x[1]);
                left.push_back(start.x[0]);
                right.push_back(start.x[1]);
                std::vector<Profile> cache;
                for (auto w : right)
                    cache.push_back(profile(w));
                for (Word w : left) {
                    auto ax = profile(w);
                    for (unsigned j = 0; j < right.size(); j++) {
                        int h = score(ax, cache[j]);
                        if (h >= escaped.bothlow)
                            continue;
                        bool imag = false;
                        for (int k = 0; k < M; k++)
                            if (ax[1][k] + cache[j][1][k])
                                imag = true;
                        if (!imag || real(ax) || real(cache[j]) || affine(w, right[j]))
                            continue;
                        Pair q = {{w, right[j]}};
                        check(literal(q) == 18 * h, "released norm");
                        escaped.take(q, h, ax, cache[j], false);
                        std::cout << "escaped " << 18 * h << " " << text(w) << " " << text(right[j])
                                  << std::endl;
                    }
                }
            }
            if (local <= best.bothlow + 3) {
                auto end = polish(start);
                auto aa = profile(end.x[0]), bb = profile(end.x[1]);
                int h = score(aa, bb);
                if (h < best.bothlow && !real(aa) && !real(bb) && !affine(end.x[0], end.x[1]))
                    best.take(end, h, aa, bb);
            }
        }
        std::cout << "symmetric block starts " << runs << " proposal draws " << U(runs) * steps << " best "
                  << literal(best.both) << " released neighborhoods " << released_count << " best released "
                  << literal(escaped.both) << "\n";
    }
    static Word add_digits(Word x, Word y) {
        return {((x.one ^ y.one) & ~(x.two | y.two)) | (x.two & y.two),
                ((x.two ^ y.two) & ~(x.one | y.one)) | (x.one & y.one)};
    }
    static Word negate(Word w) { return {w.two, w.one}; }
    static Word filter(Word h, Word x) {
        Word y{};
        for (int i = 0; i < P; i++) {
            Word a{rot(h.one, i), rot(h.two, i)};
            if (x.digit(i))
                y = add_digits(y, x.digit(i) == 1 ? a : negate(a));
        }
        return y;
    }
    void modular() {
        Word h{36933, 1162183841030176ULL};
        Generator r{1353677};
        Record best;
        Word delta[P][P];
        for (int i = 0; i < P; i++)
            for (int j = 0; j < P; j++)
                delta[i][j] =
                    add_digits({rot(h.one, i), rot(h.two, i)}, negate({rot(h.one, j), rot(h.two, j)}));
        constexpr int rounds = 180, steps = 200000;
        auto penalty = [](Word w) {
            int a = wt(w.one) - 18, b = wt(w.two) - 18;
            return 2 * (a * a + a * b + b * b);
        };
        std::array<std::array<double, 1000>, 128> prob;
        for (int j = 0; j < 128; j++) {
            double temp = 30 * std::pow(1.8 / 30, j / 127.0);
            for (int v = 0; v < 1000; v++)
                prob[j][v] = std::exp(-v / temp);
        }
        for (int k = 0; k < rounds; k++) {
            Word x = random(r), y = filter(h, x);
            bool minus = k & 1;
            if (minus)
                y = negate(y);
            int val = score(profile(x), profile(y)) + penalty(y);
            for (int t = 0; t < steps; t++) {
                int i = r.below(P), j = r.below(P);
                while (x.digit(i) == x.digit(j))
                    j = r.below(P);
                Word nx = swap_digits(x, i, j);
                int d = (x.digit(j) - x.digit(i) + 3) % 3;
                Word dy = (d == 1) != minus ? delta[i][j] : delta[j][i], ny = add_digits(y, dy);
                auto a = profile(nx), b = profile(ny);
                int hscore = score(a, b), pen = penalty(ny), now = hscore + pen;
                int diff = now - val;
                if (diff <= 0 || (diff < 1000 && r.fraction() < prob[U(t) * 128 / steps][diff])) {
                    x = nx;
                    y = ny;
                    val = now;
                    if (!pen && hscore < best.bothlow && !real(a) && !real(b) && !affine(x, y)) {
                        check(y == (minus ? negate(filter(h, x)) : filter(h, x)) &&
                                  literal({{x, y}}) == 18 * hscore,
                              "signed multiplier and integer score");
                        best.take({{x, y}}, hscore, a, b);
                        std::cout << "multiplier sign " << (minus ? -1 : 1) << std::endl;
                    }
                }
            }
        }
        std::cout << "modular proposals " << U(rounds) * steps << " score " << literal(best.both) << "\n";
    }
    static U syndrome(Word x, Word z) {
        U result = 0;
        for (int j = 1; j <= M; j++) {
            int g = 2 * P - wt((x.one ^ rot(x.one, j)) | (x.two ^ rot(x.two, j))) -
                    wt((z.one ^ rot(z.one, j)) | (z.two ^ rot(z.two, j))) - T0;
            check(!(g % 2), "total imaginary cancellation");
            if ((g / 2) % 2)
                result |= U(1) << (j - 1);
        }
        return result;
    }
    void exact_triples() {
        Record best;
        U overall = 0, ng = 0, spaces = 0, solutions = 0, balanced_total = 0;
        for (int t : {3, 4, 5, 6, 7, 8, 11, 12}) {
            U H = 3 | (U(1) << t), m[M + 1]{};
            U count = 0, valid = 0, affines = 0;
            for (int i = 1; i <= M; i++) {
                U a = rot(H, i), b = rot(H, P - i);
                if (!(a & b))
                    m[i] = a | b;
            }
            auto test_geometry = [&](U common, U plus, U minus) {
                ++count;
                ++ng;
                U free = MASK ^ (common | plus | minus);
                Word x{plus, common}, z{minus, common};
                U base = syndrome(x, z), rhs = base, col[M]{}, comb[M]{};
                std::vector<U> null;
                for (U rem = free; rem; rem &= rem - 1) {
                    U bit = rem & -rem, relation = bit;
                    U v = base ^ syndrome({x.one | bit, common}, {z.one | bit, common});
                    while (v) {
                        int k = __builtin_ctzll(v);
                        if (!col[k]) {
                            col[k] = v;
                            comb[k] = relation;
                            break;
                        }
                        v ^= col[k];
                        relation ^= comb[k];
                    }
                    if (!v)
                        null.push_back(relation);
                }
                auto represent = [&](U value, U &mask) {
                    mask = 0;
                    while (value) {
                        int k = __builtin_ctzll(value);
                        if (!col[k])
                            return false;
                        value ^= col[k];
                        mask ^= comb[k];
                    }
                    return true;
                };
                U probe = free & 0x19936c0ef73badULL, represented = 0;
                U planted = syndrome({x.one | probe, common}, {z.one | probe, common});
                check(represent(base ^ planted, represented) &&
                          syndrome({x.one | represented, common}, {z.one | represented, common}) == planted,
                      "planted syndrome control");
                U assignment = 0;
                if (!represent(rhs, assignment))
                    return;
                ++affines;
                ++spaces;
                for (U u = 0; u < (U(1) << null.size()); u++) {
                    if (u)
                        assignment ^= null[__builtin_ctzll(u)];
                    ++solutions;
                    if (wt(assignment) != 12)
                        continue;
                    ++valid;
                    ++balanced_total;
                    Word xx{x.one | assignment, common}, zz{z.one | assignment, common}, yy = reverse(zz);
                    check(!syndrome(xx, zz), "candidate syndrome");
                    int h = real_sum(xx, zz);
                    check(literal({{xx, yy}}) == 18 * h, "candidate integer score");
                    if (h < best.low)
                        best.take({{xx, yy}}, h, profile(xx), profile(yy));
                    if (!h)
                        ++overall;
                }
            };
            std::vector<U> common_masks;
            for (int a = 1; a <= M; a++)
                for (int b = a + 1; b <= M; b++) {
                    if (!m[a] || !m[b] || (m[a] & m[b]))
                        continue;
                    for (int c = b + 1; c <= M; c++)
                        if (m[c] && !((m[a] | m[b]) & m[c]))
                            common_masks.push_back(m[a] | m[b] | m[c]);
                }
            for (U common : common_masks)
                for (int i = 1; i <= M; i++) {
                    if (!m[i] || (m[i] & common))
                        continue;
                    for (int j = i + 1; j <= M; j++)
                        if (m[j] && !(m[j] & (common | m[i])))
                            test_geometry(common, m[i], m[j]);
                }
            std::cout << "H " << t << " geometries " << count << " soluble " << affines << " balanced "
                      << valid << "\n";
        }
        std::cout << "geometries " << ng << " soluble " << spaces << " field solutions " << solutions
                  << " balanced " << balanced_total << " exact " << overall;
        if (best.low < 100000)
            std::cout << " lowest full error " << 18 * best.low;
        std::cout << "\n";
    }
};
int main(int argc, char **argv) {
    try {
        check(argc >= 2, "use control, free, structured, modular, or triple");
        std::string mode = argv[1];
        if (mode == "control" && argc == 2) {
            using S = Space<17>;
            S::Pair p = {{S::read("01012212002122101"), S::read("00210221111220120")}};
            check(S::literal(p) == 0, "positive control");
            p.x[0] = S::swap_digits(p.x[0], 0, 1);
            p.x[1] = S::swap_digits(p.x[1], 0, 2);
            int before = S::literal(p);
            p = S::polish(p);
            check(before > 0 && S::literal(p) == 0, "repair of positive control");
            std::cout << "length 17 perturbed error " << before << " repaired error 0 " << S::text(p.x[0])
                      << " " << S::text(p.x[1]) << "\n";
        } else if (mode == "free" && argc == 2) {
            Space<53> s;
            s.unrestricted(7761303, 128, 250000);
        } else if (mode == "structured" && argc == 2) {
            Space<53> s;
            s.even_difference(1573347, 1000, 170000, 7);
        } else if (mode == "modular" && argc == 2) {
            Space<53> s;
            s.modular();
        } else if (mode == "triple" && argc == 2) {
            Space<53> s;
            s.exact_triples();
        } else
            throw std::runtime_error("expected one of control, free, structured, modular, triple");
        return 0;
    } catch (const std::exception &e) {
        std::cerr << e.what() << "\n";
        return 1;
    }
}
