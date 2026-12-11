// Complete a prescribed projective block and recover all punctures up to finite affine maps.
#include <algorithm>
#include <array>
#include <cstdint>
#include <iostream>
#include <stdexcept>
#include <string>
#include <unordered_set>
#include <vector>

using Mask = std::uint64_t;
constexpr int p = 59;
constexpr Mask bit(int j) { return Mask{1} << j; }
constexpr Mask full = bit(p)-1;
constexpr Mask anchor = bit(0) | bit(1) | bit(2) | bit(5) | bit(11);
int first(Mask t) { return __builtin_ctzll(t); }
int weight(Mask t) { return __builtin_popcountll(t); }
void require(bool ok, const char *why) { if (!ok) throw std::runtime_error(why); }
Mask rotate(Mask t, int j) { return ((t << j) & full) | (t >> (p-j)); }

struct Part { Mask mask, image; };
using Buckets = std::array<std::vector<Part>,32>;

struct Geometry {
    std::array<int,p> inverse{};
    std::array<Mask,p> columns{};
    std::array<int,54> free_sites{};

    Geometry() {
        Mask squares = 0;
        for (int x = 1; x < p; ++x) {
            squares |= bit(x*x%p);
            for (int y = 1; y < p; ++y)
                if (x*y % p == 1) inverse[x] = y;
        }
        int n = 0;
        for (int j = 0; j < p; ++j) {
            columns[j] = rotate(squares, j);
            if (!(anchor & bit(j))) free_sites[n++] = j;
        }
        require(n == 54 && weight(squares) == 29, "bad coordinate data");
    }

    Mask product(Mask a) const {
        Mask out = 0;
        for (; a; a &= a-1) out ^= columns[first(a)];
        return out;
    }

    static int syndrome(Mask image) {
        return int(image & 7) | int((image & bit(5)) >> 2) | int((image & bit(11)) >> 7);
    }

    void subsets(int start, int end, int left, Part partial, Buckets& buckets) const {
        if (!left) {
            buckets[syndrome(partial.image)].push_back(partial);
            return;
        }
        for (int i = start; i <= end-left; ++i) {
            int j = free_sites[i];
            subsets(i+1,end,left-1,{partial.mask | bit(j),partial.image ^ columns[j]},buckets);
        }
    }

    static Mask choose(int n, int k) {
        Mask value = 1;
        for (int j = 1; j <= k; ++j) value = value * (n-j+1) / j;
        return value;
    }

    void cut(int left) const {
        require(left >= 0 && left <= 14, "invalid split");
        // Include the five required finite sites only on the left.
        Buckets a, b;
        subsets(0,27,left,{anchor,product(anchor)},a);
        subsets(27,54,14-left,{0,0},b);
        Mask generated_a = 0, generated_b = 0, tested = 0, physical = 0;
        std::vector<Mask> hits;
        for (int s = 0; s < 32; ++s) {
            const auto& l = a[s];
            const auto& r = b[s^31];
            generated_a += l.size();
            generated_b += r.size();
            tested += l.size() * r.size();
            std::cout << "bucket " << s << ' ' << l.size() << ' ' << r.size() << '\n';
            // Keep a tile of the right side in cache as the left side streams by.
            constexpr std::size_t tile = 16384;
            for (std::size_t start = 0; start < r.size(); start += tile) {
                std::size_t end = std::min(start+tile,r.size());
                for (Part x : l) {
                    for (std::size_t j = start; j < end; ++j) {
                        Mask sites = x.mask | r[j].mask;
                        Mask image = x.image ^ r[j].image;
                        if (sites & ~image) continue;
                        ++physical;
                        if (weight(image) == 39) hits.push_back(sites);
                    }
                }
            }
        }
        require(generated_a == choose(27,left) && generated_b == choose(27,14-left), "half coverage");
        std::sort(hits.begin(),hits.end());
        require(std::adjacent_find(hits.begin(),hits.end()) == hits.end(), "repeated input");
        for (Mask a : hits) std::cout << "row " << a << '\n';
        std::cout << "cut " << left << ' ' << generated_a << ' ' << generated_b << ' '
                  << tested << ' ' << physical << ' ' << hits.size() << '\n';
    }

    static Mask dilate(Mask a, int d) {
        Mask out = 0;
        for (; a; a &= a-1) out |= bit(first(a)*d%p);
        return out;
    }

    Mask canonical(Mask a) const {
        int total = 0;
        for (Mask t = a; t; t &= t-1) total += first(t);
        int center = total*inverse[19]%p;
        Mask centered = rotate(a, (p-center)%p);
        Mask best = centered;
        for (int d = 2; d < p; ++d) best = std::min(best,dilate(centered,d));
        return best;
    }

    std::array<Mask,3> extend(Mask a) const {
        require(a <= full && weight(a) == 19, "deficient size");
        Mask b = full ^ product(a);
        require(!(a & b) && weight(b) == 20, "nonphysical or unbalanced");
        return {a | bit(p), b, full ^ a ^ b};
    }

    // x -> 1/(x-t) sends the puncture t to infinity and infinity to zero.
    Mask transform(Mask block, int t) const {
        if (t == p) return block;
        Mask out = 0;
        for (; block; block &= block-1) {
            int j = first(block);
            out |= bit(j == p ? 0 : j == t ? p : inverse[(p+j-t)%p]);
        }
        return out;
    }

    void expand() const {
        std::unordered_set<Mask> rows, inputs;
        Mask a;
        int projective = 0;
        Mask projective_mass = 0;
        while (std::cin >> a) {
            require((a & anchor) == anchor && inputs.insert(a).second, "duplicate or missing anchor");
            auto partition = extend(a);
            Mask key = canonical(a);
            if (rows.count(key)) continue;
            ++projective;
            int same = 0;
            std::unordered_set<Mask> orbit;
            for (int point = 0; point <= p; ++point) {
                auto moved = partition;
                for (Mask& block : moved) block = transform(block,point);
                std::sort(moved.begin(),moved.end());
                Mask image = moved.back() ^ bit(p);
                auto expected = extend(image);
                std::sort(expected.begin(),expected.end());
                require(moved == expected, "failed block reconstruction");
                Mask id = canonical(image);
                if (id == key) ++same;
                orbit.insert(id);
            }
            for (Mask id : orbit)
                require(rows.insert(id).second, "partially overlapping projective orbits");
            // Each returning puncture admits |Stab_aff(key)| projective maps back.
            int stabilizer = 0;
            for (int d = 1; d < p; ++d)
                if (dilate(key,d) == key) stabilizer += same;
            constexpr int group = (p+1)*p*(p-1);
            require(stabilizer > 0 && group % stabilizer == 0, "projective stabilizer");
            projective_mass += group/stabilizer;
        }
        require(std::cin.eof() && !rows.empty(), "incomplete input");
        // Recreate every anchored mask using the preimages of 0 and 1.
        std::vector<Mask> sorted(rows.begin(),rows.end());
        std::sort(sorted.begin(),sorted.end());
        std::unordered_set<Mask> generated;
        Mask total = 0;
        for (Mask m : sorted) {
            int stabilizer = 0;
            for (int d = 1; d < p; ++d) {
                Mask x = dilate(m,d);
                if (x == m) ++stabilizer;
                Mask starts = x;
                for (int j : {1,2,5,11}) starts &= rotate(x,p-j);
                for (; starts; starts &= starts-1)
                    generated.insert(rotate(x,(p-first(starts))%p));
            }
            require(stabilizer > 0 && 58 % stabilizer == 0, "affine stabilizer");
            total += 59 * (58 / stabilizer);
            std::cout << "mask " << m << ' ' << stabilizer << '\n';
        }
        require(total == projective_mass, "inconsistent orbit masses");
        require(inputs == generated, "projective closure failed anchored comparison");
        std::cout << "complete " << inputs.size() << ' ' << projective << ' '
                  << rows.size() << ' ' << total << '\n';
    }
};

int main(int argc, char **argv) {
    try {
        Geometry g;
        if (argc == 3 && std::string(argv[1]) == "cut") g.cut(std::stoi(argv[2]));
        else if (argc == 2 && std::string(argv[1]) == "expand") g.expand();
        else throw std::runtime_error("use cut LEFT or expand on one decimal mask per line");
    } catch (const std::exception& error) {
        std::cerr << error.what() << '\n';
        return 1;
    }
}
