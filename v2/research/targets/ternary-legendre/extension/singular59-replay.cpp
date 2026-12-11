// Second enumeration of the anchored deficient sets via the nonsquare period.
// Use interleaved sites, numeric combination order and direct character columns.
#include <algorithm>
#include <array>
#include <cstdint>
#include <iostream>
#include <stdexcept>
#include <vector>

namespace {
using M = std::uint64_t;
constexpr M unit(int j) { return M{1} << j; }
constexpr M anchor = unit(0)+unit(1)+unit(2)+unit(5)+unit(11);
void check(bool ok, const char* why) { if (!ok) throw std::runtime_error(why); }
struct Part {
    M sites = 0, odd = 0;
    Part operator+(Part other) const { return {sites|other.sites,odd^other.odd}; }
};

Part singleton(int j) {
    M odd = 0;
    for (int i = 0; i < 59; ++i) {
        int residue = 1;
        for (int k = 0; k < 29; ++k) residue = residue*(59+i-j)%59;
        if (residue == 58) odd |= unit(i);
    }
    return {unit(j),odd};
}

using Buckets = std::array<std::vector<Part>,32>;
struct Half {
    // Enumerate every nine-bit word independently in each group of nine sites.
    Part table[3][512]{};
    explicit Half(std::vector<Part> sites) {
        check(sites.size() == 27, "site split");
        for (int b = 0; b < 3; ++b)
            for (int n = 0; n < 512; ++n)
                for (int k = 0; k < 9; ++k)
                    if (n & (1<<k)) table[b][n] = table[b][n]+sites[9*b+k];
    }

    void fill(Buckets& groups, int w, Part fixed) const {
        M count = 0;
        for (M x = unit(w)-1; x < unit(27); ) {
            Part item = fixed+table[0][x&511]+table[1][(x>>9)&511]+table[2][x>>18];
            int label = 0;
            for (int j : {11,5,2,1,0}) label = 2*label+int((item.odd>>j)&1);
            groups[label].push_back(item);
            ++count;
            if (x == 0) break;
            // Next integer having the same number of one bits.
            M low = x & -x, next = x+low;
            x = next | (((next^x)>>2)/low);
        }
        M expected = 1;
        for (int i = 0; i < w; ++i) expected = expected*(27-i)/(i+1);
        check(count == expected, "combination count");
    }
};

void replay() {
    std::vector<M> reference, found;
    M m;
    while (std::cin >> m) {
        check((m&anchor) == anchor && m<unit(59) && __builtin_popcountll(m)==19, "reference row");
        reference.push_back(m);
    }
    check(std::cin.eof() && !reference.empty(), "need the anchored decimal masks");
    std::sort(reference.begin(),reference.end());
    check(std::adjacent_find(reference.begin(),reference.end()) == reference.end(), "duplicate input");
    std::vector<Part> halves[2];
    Part fixed;
    int next = 0;
    for (int j = 0; j < 59; ++j) {
        if (anchor & unit(j)) fixed = fixed+singleton(j);
        else halves[next++%2].push_back(singleton(j));
    }
    Half left(halves[0]), right(halves[1]);
    M total = 0, physical = 0;
    for (int w = 0; w <= 14; ++w) {
        Buckets ab,cd;
        left.fill(ab,w,{});
        right.fill(cd,14-w,fixed);
        M tested = 0, good = 0, start = found.size();
        for (int j = 0; j < 32; ++j) {
            auto& a = ab[j];
            auto& b = cd[31-j];
            tested += a.size()*b.size();
            // Stream the longer bucket outside and keep the shorter one in cache.
            if (a.size() < b.size()) a.swap(b);
            for (Part u : a) {
                for (Part v : b) {
                    M outside = ~(u.odd^v.odd);
                    if (outside & (u.sites|v.sites)) continue;
                    ++good;
                    if (__builtin_popcountll(outside & (unit(59)-1)) == 20)
                        found.push_back(u.sites|v.sites);
                }
            }
        }
        total += tested;
        physical += good;
        std::cout << "interleaved " << w << ' ' << tested << ' ' << good << ' '
                  << found.size()-start << std::endl;
    }
    std::sort(found.begin(),found.end());
    check(reference == found, "raw masks disagree");
    std::cout << "same " << total << ' ' << physical << ' ' << found.size() << '\n';
}
}

int main() {
    try {
        replay();
    } catch (const std::exception& error) {
        std::cerr << error.what() << '\n';
        return 1;
    }
}
