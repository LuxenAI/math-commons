// Exact joins on disjoint coordinate sets for four prescribed changes.
#define FOUR_PROGRESSIONS_LIBRARY
#include "four-progressions.cpp"
#include <cmath>
#include <random>
struct RankBasis {
    U pivot[60]{};
    int rank = 0;
    void add(U v) {
        while (v) {
            auto i = __builtin_ctzll(v);
            if (!pivot[i]) {
                pivot[i] = v;
                rank++;
                return;
            }
            v ^= pivot[i];
        }
    }
};
struct Plan {
    Solver &core;
    U all = 0;
    int full_rank = 0;
    std::mt19937_64 rng{5391959};
    struct Candidate {
        double score = 1e100;
        U left = 0;
        double l = 0, r = 0;
    };
    void insert(RankBasis &b, int i) const {
        b.add(core.contrib[i][0]);
        b.add(core.contrib[i][1]);
    }
    RankBasis basis(U sites) const {
        RankBasis r;
        while (sites) {
            auto i = __builtin_ctzll(sites);
            insert(r, i);
            sites &= sites - 1;
        }
        return r;
    }
    explicit Plan(Solver &in) : core(in) {
        for (int i = 0; i < core.p; i++)
            if (core.xfixed[i] < 0)
                all |= bit(i);
        full_rank = basis(all).rank;
    }
    Candidate cost(U a, int ra, int rb) const {
        double l = std::pow(3.0, wt(a)) / std::exp2(full_rank - rb),
               r = std::pow(3.0, wt(all ^ a)) / std::exp2(full_rank - ra);
        // Score is a search heuristic only. The final search uses literal masks.
        double sc = 1.7 * l + r + 12 * std::max(0.0, l - 4000000);
        return {sc, a, l, r};
    }
    Candidate assess(U a) const {
        return cost(a, basis(a).rank, basis(all ^ a).rank);
    }
    Candidate best_neighbor(Candidate current, bool shake) {
        U a = current.left, b = all ^ a;
        std::array<RankBasis, 60> minus{};
        for (U z = a; z; z &= z - 1) {
            int i = __builtin_ctzll(z);
            minus[i] = basis(a ^ bit(i));
        }
        for (U z = b; z; z &= z - 1) {
            int j = __builtin_ctzll(z);
            minus[j] = basis(b ^ bit(j));
        }
        Candidate best{};
        unsigned ties = 0;
        for (U x = a; x; x &= x - 1)
            for (U y = b; y; y &= y - 1) {
                int i = __builtin_ctzll(x), j = __builtin_ctzll(y);
                auto ra = minus[i], rb = minus[j];
                insert(ra, j);
                insert(rb, i);
                auto move = cost(a ^ bit(i) ^ bit(j), ra.rank, rb.rank);
                if (move.score < best.score) {
                    best = move;
                    ties = 1;
                } else if (shake && move.score == best.score && rng() % ++ties == 0)
                    best = move;
            }
        return best;
    }
    Candidate search(int tries) {
        std::vector<Candidate> seeds;
        for (int step = 1; step <= core.p / 2; step++)
            for (int center = 0; center < core.p; center++) {
                U a = 0;
                for (int r = 0; r <= core.half; r++) {
                    a |= bit(core.mod(center + step * r)) | bit(core.mod(center - step * r));
                    U x = a & all;
                    int k = wt(x), m = wt(all);
                    if (abs(2 * k - m) <= 7) {
                        seeds.push_back(assess(x));
                        seeds.push_back(assess(all ^ x));
                    }
                }
            }
        std::sort(seeds.begin(), seeds.end(), [](auto &a, auto &b) {
            return std::tie(a.score, a.left) < std::tie(b.score, b.left);
        });
        seeds.erase(
            std::unique(seeds.begin(), seeds.end(), [](auto &a, auto &b) { return a.left == b.left; }),
            seeds.end());
        auto best = seeds[0];
        int n = std::min<int>(tries, seeds.size());
        for (int i = 0; i < n; i++) {
            auto cur = seeds[i];
            for (int j = 0; j < 12; j++) {
                auto move = best_neighbor(cur, true);
                if (move.score > cur.score)
                    break;
                cur = move;
                if (cur.score < best.score)
                    best = cur;
            }
        }
        return best;
    }
};

struct PartitionSearch {
    Solver &s;
    Plan &plan;
    U a, b, fix0 = 0, fix1 = 0, target = 0, a0 = 0, b0 = 0, colormask = 0;
    int lambda = 0, countbits = 0;
    bool impossible = false;
    U countmask = 0;
    struct Item {
        U zero, one;
        unsigned next;
    };
    struct Side {
        std::vector<int> sites;
        std::vector<U> allowed;
        std::array<std::array<U, 3>, 60> pruning{}, color{};
        U target = 0, offset = 0, leaves = 0;
    } arms[2];
    std::vector<unsigned> heads;
    std::vector<Item> entries;
    U joins = 0, hits = 0;
    PartitionSearch(Solver &solver, Plan &p, U mask) : s(solver), plan(p), a(mask), b(p.all ^ mask) {
        if (a & ~plan.all)
            throw std::invalid_argument("left mask contains fixed positions");
        target = s.target;
        for (int k = 0; k < s.p; k++)
            if (s.xfixed[k] >= 0) {
                int d = s.xfixed[k];
                target ^= s.contrib[k][d];
                if (d == 0)
                    fix0 |= bit(k);
                if (d == 1)
                    fix1 |= bit(k);
            }
        Basis global;
        std::vector<U> basisCols;
        auto add = [&](int i, int v) {
            auto c = s.contrib[i][v];
            auto old = global.rank;
            global.add(c);
            if (global.rank != old)
                basisCols.push_back(c);
        };
        for (U it = b; it; it &= it - 1)
            for (int k = 0; k < 2; k++)
                add(__builtin_ctzll(it), k);
        unsigned rb = global.rank;
        for (U it = a; it; it &= it - 1)
            for (int k = 0; k < 2; k++)
                add(__builtin_ctzll(it), k);
        RankBasis targetSpace = plan.basis(plan.all);
        targetSpace.add(target);
        if (targetSpace.rank > plan.full_rank || s.deficits.empty()) {
            impossible = true;
            return;
        }
        auto targetCoords = global.encode(target);
        for (unsigned k = 0; k < basisCols.size(); k++)
            if (targetCoords & bit(k)) {
                if (k < rb)
                    b0 ^= basisCols[k];
                else
                    a0 ^= basisCols[k];
            }
        // A left-column combination whose quotient modulo the right span is zero
        // is an element of the intersection. Eliminate the quotient and carry
        // the original syndrome along as an exact representative.
        std::array<U, 60> high{}, value{};
        Basis inter;
        for (U it = a; it; it &= it - 1)
            for (int k = 0; k < 2; k++) {
                U v = s.contrib[__builtin_ctzll(it)][k], z = global.encode(v) >> rb;
                while (z) {
                    int j = __builtin_ctzll(z);
                    if (!high[j]) {
                        high[j] = z;
                        value[j] = v;
                        break;
                    }
                    z ^= high[j];
                    v ^= value[j];
                }
                if (!z)
                    inter.add(v);
            }
        lambda = inter.rank;
        if (lambda != plan.basis(a).rank + int(rb) - int(global.rank))
            throw std::logic_error("intersection rank");
        if (lambda > 27)
            throw std::length_error("table too large");
        colormask = bit(lambda) - 1;
        for (int j = 0; j < 2 * s.half; j++)
            inter.add(bit(j));
        for (int side = 0; side < 2; side++) {
            auto &ar = arms[side];
            U mask = side ? b : a, other = plan.all ^ mask, remaining = plan.all;
            while (mask) {
                int next = -1, best = 999, best2 = 999;
                for (U it = mask; it; it &= it - 1) {
                    int j = __builtin_ctzll(it);
                    U tail = remaining ^ bit(j);
                    int r = plan.basis(tail).rank;
                    if (r > best)
                        continue;
                    int r2 = r;
                    for (U it2 = mask ^ bit(j); it2; it2 &= it2 - 1)
                        r2 = std::min(r2, plan.basis(tail ^ bit(__builtin_ctzll(it2))).rank);
                    if (std::tie(r, r2) < std::tie(best, best2)) {
                        best = r;
                        best2 = r2;
                        next = j;
                    }
                }
                ar.sites.push_back(next);
                remaining ^= bit(next);
                mask ^= bit(next);
            }
            auto bestOrder = ar.sites;
            auto ordercost = [&](const std::vector<int> &ord) {
                auto r = plan.basis(other);
                double price = 0, ways = std::pow(3., ord.size());
                for (size_t k = ord.size(); k-- > 0;) {
                    price += ways / std::exp2(plan.full_rank - r.rank);
                    ways /= 3;
                    plan.insert(r, ord[k]);
                }
                return price;
            };
            double bestScore = ordercost(bestOrder);
            for (int step = 1; step <= s.half; step++)
                for (int c = 0; c < s.p; c++) {
                    std::vector<int> ord;
                    for (int k = 0; k <= s.half; k++)
                        for (int sign : {1, -1}) {
                            if (!k && sign < 0)
                                continue;
                            int j = s.mod(c + sign * k * step);
                            if ((side ? b : a) & bit(j))
                                ord.push_back(j);
                        }
                    for (int rev = 0; rev < 2; rev++) {
                        double price = ordercost(ord);
                        if (price < bestScore) {
                            bestScore = price;
                            bestOrder = ord;
                        }
                        std::reverse(ord.begin(), ord.end());
                    }
                }
            ar.sites = bestOrder;
            ar.allowed.resize(ar.sites.size());
            Basis ordered;
            auto put = [&](int i) {
                ordered.add(s.contrib[i][0]);
                ordered.add(s.contrib[i][1]);
            };
            for (U it = other; it; it &= it - 1)
                put(__builtin_ctzll(it));
            for (size_t i = ar.sites.size(); i-- > 0;) {
                ar.allowed[i] = bit(ordered.rank) - 1;
                put(ar.sites[i]);
            }
            ar.target = ordered.encode(target);
            ar.offset = inter.encode(side ? b0 : a0) & colormask;
            for (int j : ar.sites)
                for (int d = 0; d < 3; d++) {
                    ar.pruning[j][d] = ordered.encode(s.contrib[j][d]);
                    ar.color[j][d] = inter.encode(s.contrib[j][d]) & colormask;
                }
        }
        countbits = std::max(0, std::min(3, (24 - lambda) / 2));
        countmask = bit(countbits) - 1;
        heads.resize(bit(lambda + 2 * countbits));
        auto est = plan.assess(a);
        entries.reserve(std::min<U>(8000000, U(std::max(1024., est.l))));
    }
    template <int S> void walk(unsigned n, U residual, U color, U zero, U one) {
        auto &arm = arms[S];
        if (n == arm.sites.size()) {
            arm.leaves++;
            if constexpr (!S) {
                if (entries.size() >= 8000000)
                    throw std::length_error("left cap exceeded");
                U bucket =
                    ((color << countbits | (wt(zero) & countmask)) << countbits) | (wt(one) & countmask);
                entries.push_back({zero, one, heads[bucket]});
                heads[bucket] = unsigned(entries.size());
            } else {
                U z = fix0 | zero, o = fix1 | one;
                for (int u : s.deficits) {
                    int need0 = s.h - (u == 0) - wt(z), need1 = s.h - (u == 1) - wt(o);
                    if (need0 < 0 || need1 < 0)
                        continue;
                    U bucket =
                        ((color << countbits | (need0 & countmask)) << countbits) | (need1 & countmask);
                    for (unsigned r = heads[bucket]; r; r = entries[r - 1].next) {
                        const auto &e = entries[r - 1];
                        U zf = z | e.zero, of = o | e.one;
                        if (wt(e.zero) != need0 || wt(e.one) != need1)
                            continue;
                        joins++;
                        if (s.verify(Word{zf, of, s.ring ^ zf ^ of})) {
                            hits++;
                            std::cout << "pair " << s.p << " " << s.pattern << " " << s.phases << " "
                                      << zf << " " << of << "\n";
                        }
                    }
                }
            }
            return;
        }
        int j = arm.sites[n];
        U b = bit(j);
        for (int d = 0; d < 3; d++) {
            U t = residual ^ arm.pruning[j][d];
            if (t & ~arm.allowed[n])
                continue;
            walk<S>(n + 1, t, color ^ arm.color[j][d], d == 0 ? zero | b : zero, d == 1 ? one | b : one);
        }
    }
    void run() {
        if (!impossible) {
            walk<0>(0, arms[0].target, arms[0].offset, 0, 0);
            walk<1>(0, arms[1].target, arms[1].offset, 0, 0);
        }
        std::cout << "complete " << s.p << " " << s.pattern << " " << s.phases << " " << a << " "
                  << lambda << " " << arms[0].leaves << " " << arms[1].leaves << " " << joins << " "
                  << hits << "\n";
    }
};
int main(int argc, char **argv) {
    try {
        if (argc < 5)
            throw std::invalid_argument(
                "usage: four-frontier-join P SITES PHASES {plan|auto|LEFT_MASK} [site=digit ...]");
        int p = number(argv[1]);
        Solver solver(p, argv[2], argv[3], p / 4, true);
        for (int i = 5; i < argc; i++) {
            std::string pair(argv[i]);
            auto sep = pair.find('=');
            if (sep == std::string::npos)
                throw std::invalid_argument("pin must be site=digit");
            int j = number(pair.substr(0, sep).c_str()), d = number(pair.substr(sep + 1).c_str());
            if (j < 0 || j >= p || d < 0 || d > 2 || solver.xfixed[j] >= 0)
                throw std::invalid_argument("invalid or duplicate pin");
            solver.xfixed[j] = solver.yfixed[j] = d;
        }
        Plan plan(solver);
        std::string mode(argv[4]);
        U mask = 0;
        if (mode == "plan" || mode == "auto") {
            auto best = plan.search(12);
            mask = best.left;
            if (mode == "plan") {
                std::cout << "plan " << mask << " " << std::llround(best.l) << " "
                          << std::llround(best.r) << "\n";
                return 0;
            }
        } else {
            auto r = std::from_chars(mode.data(), mode.data() + mode.size(), mask);
            if (r.ec != std::errc() || r.ptr != mode.data() + mode.size())
                throw std::invalid_argument("invalid partition mask");
        }
        PartitionSearch(solver, plan, mask).run();
    } catch (const std::exception &error) {
        std::cerr << error.what() << '\n';
        return 2;
    }
}
