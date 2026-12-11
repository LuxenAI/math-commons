// Exhaust the next two binary digits of the ternary pair condition at period 59.
// Default orbit 14. Select --orbit 15, 16, 17a, or 17b for the others.
// Explicit words: --word CENTER LOW HIGH, where bit j-1 encodes the coefficient at j (1..29).
// Optional positional arguments: first group, exclusive last group, per-group profile cap.
#include <algorithm>
#include <array>
#include <cstdint>
#include <iostream>
#include <map>
#include <stdexcept>
#include <string>
#include <vector>
using U = uint64_t;
constexpr int n = 59;
constexpr U all = (U(1) << n) - 1, positive = (U(1) << 30) - 1;
void require(bool ok, const char *s) {
    if (!ok)
        throw std::runtime_error(s);
}
struct W {
    U a = 0, b = 0;
    W operator^(W y) const { return {a ^ y.a, b ^ y.b}; }
    bool operator==(W y) const { return a == y.a && b == y.b; }
};
U turn(U x, int j) { return ((x << j) & all) | (x >> (59 - j)); }
W rot(W x, int j) { return {turn(x.a, j), turn(x.b, j)}; }
U rev(U x) {
#if defined(__clang__)
    return (x & 1) | (__builtin_bitreverse64(x & ~U(1)) >> 4);
#else
    U z = x & 1;
    for (int i = 1; i < n; i++)
        z |= ((x >> i) & 1) << (n - i);
    return z;
#endif
}
W star(W x) { return {rev(x.a ^ x.b), rev(x.b)}; }
W scale(W x, int t) { return t == 1 ? x : t == 2 ? W{x.b, x.a ^ x.b} : W{x.a ^ x.b, x.a}; }
int digit(W x, int j) { return ((x.a >> j) & 1) + 2 * ((x.b >> j) & 1); }
W impulse(int j, int c) { return {(c & 1) ? U(1) << j : 0, (c & 2) ? U(1) << j : 0}; }
W herm(int j, int c) {
    W z = impulse(j, c);
    return j ? z ^ star(z) : z;
}
W times_impulse(W x, int j, int c) { return rot(scale(x, c), j); }
W times_herm(W x, int j, int c) {
    W z = times_impulse(x, j, c);
    return j ? z ^ star(z) : z;
}
U pack(W x) { return (x.a & positive) | ((x.b & positive) << 29); }
W unpack(U x) {
    W tall{x & positive, (x >> 29) & (positive ^ 1)};
    return (tall ^ star(tall)) ^ impulse(0, x & 1);
}
W mul(W x, W y) {
    W ans;
    for (U u = y.a | y.b; u; u &= u - 1) {
        int j = __builtin_ctzll(u);
        ans = ans ^ times_impulse(x, j, digit(y, j));
    }
    return ans;
}
W sq(W x) { return mul(x, x); }
struct Basis {
    U p[59]{}, v[59]{};
    std::vector<U> null;
    void insert(U x, U t) {
        while (x) {
            int j = __builtin_ctzll(x);
            if (!p[j]) {
                p[j] = x;
                v[j] = t;
                return;
            }
            x ^= p[j];
            t ^= v[j];
        }
        null.push_back(t);
    }
    bool solve(U x, U &t) const {
        t = 0;
        while (x) {
            int j = __builtin_ctzll(x);
            if (!p[j])
                return false;
            x ^= p[j];
            t ^= v[j];
        }
        return true;
    }
};
struct Orbit {
    std::string name;
    bool center;
    std::vector<int> pos, roots;
};
const std::vector<Orbit> orbits = {{"14", false, {1, 6, 10, 16, 19, 24, 29}, {1, 3, 1, 2, 2, 2, 2}},
                                   {"15", true, {1, 2, 6, 10, 11, 27, 28}, {1, 2, 1, 2, 2, 2, 3}},
                                   {"16", false, {1, 2, 3, 12, 18, 21, 23, 27}, {1, 2, 2, 3, 3, 1, 1, 1}},
                                   {"17a", true, {1, 2, 10, 15, 18, 20, 23, 26}, {1, 3, 2, 3, 2, 2, 1, 2}},
                                   {"17b", true, {1, 3, 6, 14, 15, 16, 22, 23}, {1, 2, 3, 1, 3, 3, 3, 3}}};
struct Orientation {
    U sig;
    U rhs;
};
struct Candidate {
    W T, P0;
    std::array<W, 59> vars;
    int dim = 0;
};
struct Search {
    const Orbit &orbit;
    int pairs;
    W m, mm, ones{all, 0};
    U support = 0;
    W diagonal[30][4], kernel_zero[30][4];
    std::map<int, std::vector<Orientation>> signs;
    Basis trace;
    // Take the ordinary root lift, multiply in (Z/4)[omega], and divide by two.
    W mhalf(W H) const {
        // Add the physical root products in (Z/4)[omega], in basis 1,omega.
        U alo = 0, blo = 0, ahi = 0, bhi = 0;
        for (U r = support; r; r &= r - 1) {
            int i = __builtin_ctzll(r);
            W t = times_impulse(H, i, digit(m, i));
            U high = t.a & t.b;
            ahi ^= high ^ (alo & t.a);
            bhi ^= high ^ (blo & t.b);
            alo ^= t.a;
            blo ^= t.b;
        }
        require(!alo && !blo, "trace is not in kernel");
        return {ahi, bhi};
    }
    explicit Search(const Orbit &o) : orbit(o), pairs(o.pos.size()) {
        if (o.center)
            m = impulse(0, 1);
        for (int j = 0; j < pairs; j++)
            m = m ^ herm(orbit.pos[j], orbit.roots[j]);
        support = m.a | m.b;
        mm = sq(m);
        require(star(m) == m, "center");
        for (int j = 0; j <= 29; j++)
            for (int c = 1; c < 4; c++) {
                W p = herm(j, c);
                diagonal[j][c] = sq(p);
                kernel_zero[j][c] = times_herm(m, j, c);
                if (j == 0 && c != 1)
                    continue;
                if ((support >> j & 1) || c == 3)
                    continue;
                trace.insert(pack(mul(m, p)), pack(p));
            }
        int sum = __builtin_popcountll(m.a & ~m.b) - __builtin_popcountll(m.a & m.b);
        bool unit = sum % 2 != 0;
        for (U sig = 0; sig < (U(1) << (2 * pairs + orbit.center)); sig++) {
            W a, cc;
            int alpha = 0, beta = 0, b = 0;
            for (int j = 0; j < pairs; j++) {
                int i = orbit.pos[j];
                for (int k = 0; k < 2; k++) {
                    int l = k ? 59 - i : i, t = digit(m, l), sgn = (sig >> (2 * j + k) & 1) ? -1 : 1;
                    if (sgn < 0)
                        a = a ^ impulse(l, t);
                    alpha += sgn * ((t == 1) - (t == 3));
                    beta += sgn * ((t == 2) - (t == 3));
                }
                int pair = (sig >> (2 * j)) & 3;
                if (pair == 1 || pair == 2)
                    b |= 1 << j;
                if (pair == 3)
                    cc = cc ^ herm(i, orbit.roots[j]);
            }
            bool center_minus = orbit.center && (sig >> (2 * pairs) & 1);
            if (orbit.center) {
                alpha += center_minus ? -1 : 1;
                if (center_minus) {
                    a = a ^ impulse(0, 1);
                    cc = cc ^ impulse(0, 1);
                }
            }
            if (alpha != int(unit) || beta || (!unit && (sig & 1)))
                continue;
            signs[b].push_back({sig, pack(mul(a, star(a)) ^ mul(m, cc))});
        }
    }
    // Select the initial unchanged letters and describe their Hermitian variations.
    Candidate baseline(W h) const {
        Candidate c;
        for (int i = 0; i <= 29; i++) {
            if (support >> i & 1)
                continue;
            int d = digit(h, i);
            if (!i) {
                c.T = c.T ^ impulse(0, d ? 2 : 1);
                if (d)
                    c.vars[c.dim++] = impulse(0, 1);
                else
                    c.P0 = c.P0 ^ impulse(0, 1);
            } else {
                int fixed = d == 1 ? 2 : 1;
                int other = fixed ^ d;
                int conjugate = other == 1 ? 1 : (other ^ 1);
                c.T = c.T ^ impulse(i, fixed) ^ impulse(59 - i, conjugate);
                if (d)
                    c.vars[c.dim++] = herm(i, d);
                else {
                    c.P0 = c.P0 ^ herm(i, 1);
                    c.vars[c.dim++] = herm(i, 1);
                    c.vars[c.dim++] = herm(i, 2);
                }
            }
        }
        return c;
    }
    bool integral(W m, W T, U sig, std::array<int, 59> &u, std::array<int, 59> &v) const {
        // Use literal letters: at a changed site with sign +, X=m*omega, Y=m*omega^2.
        std::array<int, 59> x{}, y{};
        int exp[4] = {-1, 0, 1, 2};
        for (int i = 0; i < 59; i++)
            if (digit(T, i))
                x[i] = y[i] = exp[digit(T, i)];
            else
                x[i] = y[i] = -1;
        for (int j = 0; j < pairs; j++)
            for (int k = 0; k < 2; k++) {
                int i = k ? 59 - orbit.pos[j] : orbit.pos[j], e = exp[digit(m, i)],
                    flip = (sig >> (2 * j + k)) & 1;
                x[i] = (e + 1 + flip) % 3;
                y[i] = (e + 2 - flip) % 3;
            }
        if (orbit.center) {
            int flip = sig >> (2 * pairs) & 1;
            x[0] = 1 + flip;
            y[0] = 2 - flip;
        }
        bool balanced = true;
        for (const auto *w : {&x, &y}) {
            std::array<int, 3> counts{};
            for (int t : *w) {
                if (t < 0)
                    balanced = false;
                else
                    ++counts[t];
            }
            std::sort(counts.begin(), counts.end());
            balanced &= (counts == std::array<int, 3>{19, 20, 20});
        }
        for (int s = 0; s < 59; s++) {
            int counts[3]{};
            for (int j = 0; j < 59; j++)
                for (const auto *word : {&x, &y}) {
                    int a = (*word)[j], b = (*word)[(j + s) % 59];
                    if (a >= 0 && b >= 0)
                        counts[(b - a + 3) % 3]++;
                }
            u[s] = counts[0] - counts[2] + 2 - (s ? 0 : 120);
            v[s] = counts[1] - counts[2];
        }
        return balanced;
    }
    // The original pair residual is even. Its quotient by two tests the next bit.
    static U parity(const std::array<int, 59> &a, const std::array<int, 59> &b) {
        W r;
        for (int j = 0; j < 59; j++) {
            require(!(a[j] % 2) && !(b[j] % 2), "mod-four prerequisite");
            if ((a[j] / 2) % 2)
                r.a |= U(1) << j;
            if ((b[j] / 2) % 2)
                r.b |= U(1) << j;
        }
        require(star(r) == r, "residual hermitian");
        return pack(r);
    }
    void run(int b0, int b1, U cap) {
        U groups = 0, ori = 0, profiles = 0, systems = 0, good = 0, fields = 0, allowed = 0, balanced = 0,
          exact = 0;
        std::map<int, U> dims;
        std::map<int, U> next;
        U principal_signs = 0;
        for (const auto &group : signs)
            principal_signs += group.second.size();
        int msum = __builtin_popcountll(m.a & ~m.b) - __builtin_popcountll(m.a & m.b);
        std::cerr << "missing-root sum " << msum << " delta sum " << (msum % 2 != 0)
                  << " principal orientation groups " << signs.size() << " principal signs "
                  << principal_signs << " trace rank "
                  << (59 - 2 * pairs - orbit.center - trace.null.size()) << " nullity " << trace.null.size()
                  << "\n";
        for (const auto &[b, members] : signs) {
            if (b < b0 || b >= b1)
                continue;
            W bb;
            for (int j = 0; j < pairs; j++)
                if (b >> j & 1)
                    bb = bb ^ herm(orbit.pos[j], orbit.roots[j]);
            U hcode = 0;
            if (!trace.solve(pack(mul(m, bb)), hcode))
                continue;
            ++groups;
            ori += members.size();
            U gprof = 0, gsol = 0, gvalid = 0;
            for (U j = 0; j < std::min(cap, U(1) << trace.null.size()); j++) {
                if (j)
                    hcode ^= trace.null[__builtin_ctzll(j)];
                ++profiles;
                ++gprof;
                W h = unpack(hcode);
                auto c = baseline(h);
                require((c.T ^ star(c.T)) == h, "baseline trace");
                U rhs = pack(ones ^ mm ^ mul(c.T, star(c.T)) ^ mhalf(h ^ bb) ^ mul(m, c.P0));
                // The variation is P squared + hP + mP_zero.
                Basis lift;
                for (int l = 0; l < c.dim; l++) {
                    W p = c.vars[l];
                    int k = __builtin_ctzll(p.a | p.b);
                    int coeff = digit(p, k);
                    W y = times_herm(h, k, coeff) ^ diagonal[k][coeff];
                    if (digit(h, k) == 0)
                        y = y ^ kernel_zero[k][coeff];
                    lift.insert(pack(y), U(1) << l);
                }
                if (j < 4) {
                    auto rr = members.front();
                    std::array<int, 59> a, v;
                    integral(m, c.T, rr.sig, a, v);
                    require(parity(a, v) == (rhs ^ rr.rhs), "literal full baseline");
                    W checkT = c.T;
                    for (int v0 = 0; v0 < c.dim; v0++) {
                        W z = checkT ^ c.vars[v0];
                        if ((z.a | z.b) == (all ^ support)) {
                            checkT = z;
                            break;
                        }
                    }
                    integral(m, checkT, rr.sig, a, v);
                    W p = checkT ^ c.T;
                    W z0{p.a & ~(h.a | h.b), p.b & ~(h.a | h.b)};
                    require(parity(a, v) == (rhs ^ rr.rhs ^ pack(sq(p) ^ mul(h, p) ^ mul(m, z0))),
                            "literal variation");
                }
                for (auto sr : members) {
                    ++systems;
                    U masks = 0;
                    if (!lift.solve(rhs ^ sr.rhs, masks))
                        continue;
                    ++good;
                    ++gsol;
                    dims[lift.null.size()]++;
                    for (U k = 0; k < (U(1) << lift.null.size()); k++) {
                        if (k)
                            masks ^= lift.null[__builtin_ctzll(k)];
                        ++fields;
                        W T = c.T;
                        for (U v = masks; v; v &= v - 1)
                            T = T ^ c.vars[__builtin_ctzll(v)];
                        if ((T.a | T.b) != (all ^ support))
                            continue;
                        ++allowed;
                        std::array<int, 59> a, v;
                        if (!integral(m, T, sr.sig, a, v))
                            continue;
                        ++balanced;
                        ++gvalid;
                        require(parity(a, v) == 0, "literal lifted residual");
                        int err = 0, mod4 = 0;
                        for (int s = 1; s < 59; s++) {
                            err += a[s] * a[s] + v[s] * v[s] - a[s] * v[s];
                            if ((a[s] % 8) || (v[s] % 8))
                                mod4++;
                        }
                        ++next[mod4];
                        if (!err)
                            ++exact;
                        std::cout << "hit " << sr.sig << " " << T.a << " " << T.b << " " << err << " "
                                  << mod4 << "\n";
                    }
                }
            }
            std::cerr << "group " << b << " signs " << members.size() << " trace profiles " << gprof
                      << " lifted " << gsol << " balanced " << gvalid << "\n";
        }
        std::cout << "trace nullity " << trace.null.size() << " groups " << groups << " signs " << ori
                  << " profiles " << profiles << " systems " << systems << " soluble " << good
                  << " field fillings " << fields << " nonzero " << allowed << " balanced " << balanced
                  << " exact " << exact << "\n";
        for (auto [d, c] : dims)
            std::cout << "nullity " << d << " " << c << "\n";
        for (auto [d, c] : next)
            std::cout << "bad original-mod8 lags " << d << " " << c << "\n";
    }
};
int main(int argc, char **argv) {
    try {
        Orbit input = orbits.front();
        int index = 1;
        if (argc > 1 && std::string(argv[1]) == "--orbit") {
            require(argc >= 3, "--orbit requires 14,15,16,17a,17b");
            const std::string name = argv[2];
            auto it =
                std::find_if(orbits.begin(), orbits.end(), [&](const auto &o) { return o.name == name; });
            require(it != orbits.end(), "unknown orbit name");
            input = *it;
            index = 3;
        } else if (argc > 1 && std::string(argv[1]) == "--word") {
            require(argc >= 5, "--word requires center low-mask high-mask");
            const std::string center = argv[2];
            require(center == "0" || center == "1", "center must be 0 or 1");
            auto parse = [](std::string arg) {
                size_t used = 0;
                U v = std::stoull(arg, &used, 0);
                require(used == arg.size() && v < (U(1) << 29), "expected a 29-bit unsigned mask");
                return v;
            };
            U low = parse(argv[3]), high = parse(argv[4]);
            input = {"custom", center == "1", {}, {}};
            for (int i = 0; i < 29; i++) {
                int c = ((low >> i) & 1) + 2 * ((high >> i) & 1);
                if (c) {
                    input.pos.push_back(i + 1);
                    input.roots.push_back(c);
                }
            }
            require(input.center || !input.pos.empty(), "the zero difference is excluded");
            index = 5;
        }
        require(argc <= index + 3, "too many group/profile arguments");
        Search s(input);
        int groups = 1 << s.pairs;
        int lo = argc > index ? std::stoi(argv[index]) : 0,
            hi = argc > index + 1 ? std::stoi(argv[index + 1]) : groups;
        U cap = argc > index + 2 ? std::stoull(argv[index + 2]) : ~U(0);
        require(lo >= 0 && lo < hi && hi <= groups, "group range");
        if (input.name != "14") {
            std::cout << "orbit " << input.name << " center " << input.center
                      << " positive positions:roots";
            for (unsigned k = 0; k < input.pos.size(); k++)
                std::cout << " " << input.pos[k] << ":" << input.roots[k];
            std::cout << "\n";
        }
        s.run(lo, hi, cap);
    } catch (const std::exception &e) {
        std::cerr << e.what() << "\n";
        return 1;
    }
}
