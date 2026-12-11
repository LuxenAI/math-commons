// Period 59, weight 14. Run without arguments for the complete centered representative;
// optional arguments are first group, exclusive last group, and per-group profile limit.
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
const int pos[7] = {1, 6, 10, 16, 19, 24, 29}, roots[7] = {1, 3, 1, 2, 2, 2, 2};
struct Orientation {
    int sig;
    U rhs;
};
struct Candidate {
    W T, P0;
    std::array<W, 50> vars;
    int dim = 0;
};
struct Search {
    W m, mm, ones{all, 0};
    U support = 0;
    W diagonal[30][4], kernel_zero[30][4];
    std::vector<Orientation> signs[128];
    Basis trace;
    // Multiply the ordinary root lift of a Hermitian trace profile by m, then divide by two.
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
    Search() {
        for (int j = 0; j < 7; j++)
            m = m ^ herm(pos[j], roots[j]);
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
        for (int sig = 0; sig < 1 << 14; sig++) {
            W a, cc;
            int alpha = 0, beta = 0, b = 0;
            for (int j = 0; j < 7; j++) {
                int i = pos[j];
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
                    cc = cc ^ herm(i, roots[j]);
            }
            if (alpha != 1 || beta)
                continue;
            signs[b].push_back({sig, pack(mul(a, star(a)) ^ mul(m, cc))});
        }
    }
    // h is supported on unchanged sites. Fix one root choice for each allowed trace.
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
    static void integral(W m, W T, int sig, std::array<int, 59> &u, std::array<int, 59> &v) {
        // Use literal letters: at a changed site with sign +, X=m*omega, Y=m*omega^2.
        std::array<int, 59> x{}, y{};
        int exp[4] = {-1, 0, 1, 2};
        for (int i = 0; i < 59; i++)
            if (digit(T, i))
                x[i] = y[i] = exp[digit(T, i)];
            else
                x[i] = y[i] = -1;
        for (int j = 0; j < 7; j++)
            for (int k = 0; k < 2; k++) {
                int i = k ? 59 - pos[j] : pos[j], e = exp[digit(m, i)], flip = (sig >> (2 * j + k)) & 1;
                x[i] = (e + 1 + flip) % 3;
                y[i] = (e + 2 - flip) % 3;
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
    }
    // The original pair residual is already even. Its half tests the next binary digit.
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
        for (int b = b0; b < b1; b++) {
            if (signs[b].empty())
                continue;
            W bb;
            for (int j = 0; j < 7; j++)
                if (b >> j & 1)
                    bb = bb ^ herm(pos[j], roots[j]);
            U hcode = 0;
            if (!trace.solve(pack(mul(m, bb)), hcode))
                continue;
            ++groups;
            ori += signs[b].size();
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
                // The linear part of the residual is P squared + hP + mP_zero in GF(4).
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
                    auto rr = signs[b].front();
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
                for (auto sr : signs[b]) {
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
                        if (__builtin_popcountll(T.a & ~T.b) != 15 ||
                            __builtin_popcountll(T.b & ~T.a) != 15)
                            continue;
                        ++balanced;
                        ++gvalid;
                        std::array<int, 59> a, v;
                        integral(m, T, sr.sig, a, v);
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
            std::cerr << "group " << b << " signs " << signs[b].size() << " trace profiles " << gprof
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
        Search s;
        int lo = argc > 1 ? std::stoi(argv[1]) : 0, hi = argc > 2 ? std::stoi(argv[2]) : 128;
        U cap = argc > 3 ? std::stoull(argv[3]) : ~U(0);
        s.run(lo, hi, cap);
    } catch (const std::exception &e) {
        std::cerr << e.what() << "\n";
        return 1;
    }
}
