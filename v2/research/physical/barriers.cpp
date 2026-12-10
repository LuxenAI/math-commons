// Enumerate the first two nonground trap levels in the aperiodic Bernasconi model.
// Standard C++17. Compile with optimization. CSV output is deterministic.
#include <algorithm>
#include <cstdint>
#include <iostream>
#include <limits>
#include <map>
#include <stdexcept>
#include <string>
#include <vector>
using U = uint32_t;
using Byte = uint8_t;
using States = std::vector<U>;

int pop(U x) { return __builtin_popcount(x); }
int energy(U x, int n, int ceiling) {
    int e = 0;
    for (int k = 1; k < n; ++k) {
        int c = n - k - 2 * pop((x ^ (x >> k)) & ((U(1) << (n-k)) - 1));
        e += c*c;
        if (e > ceiling) break;
    }
    return e;
}

struct Landscape {
    int n;
    U full, even, odd;
    States move;
    std::vector<Byte> cells;
    // The lowest two bits are fixed to zero. Flipping an entire parity class
    // preserves the energy, and acts by translation on the hypercube.
    U gauge(U x) const { return x ^ ((x & 1) ? even : 0) ^ ((x & 2) ? odd : 0); }
    U reverse(U x) const {
        U y = 0;
        for (int i = 0; i < n; ++i) { y = 2*y + (x & 1); x >>= 1; }
        return y;
    }
    explicit Landscape(int size) : n(size), full((U(1)<<n)-1),
        even(full & 0x55555555U), odd(full ^ even), cells(U(1)<<(n-2)) {
        for (int i = 0; i < n; ++i) move.push_back(gauge(U(1)<<i)>>2);
    }
    // Compute the cheapest peak on a shortest path to ANY nearest lower state.
    // Each dp entry is the optimum after exactly that subset of differing bits.
    std::pair<int,int> shortest(U x, const States& lower) const {
        States diffs;
        int d = n+1;
        for (U y : lower) for (U mask : {U(0),even,odd,full}) {
            U delta = x ^ (y<<2) ^ mask;
            if (pop(delta)<d) { d=pop(delta); diffs.clear(); }
            if (pop(delta)==d) diffs.push_back(delta);
        }
        int best = std::numeric_limits<int>::max();
        for (U delta : diffs) {
            States flip;
            for (U a=delta; a; a &= a-1) flip.push_back(a & -a);
            std::vector<int> dp(U(1)<<d);
            dp[0]=energy(x,n,std::numeric_limits<int>::max());
            for (U s=1; s<dp.size(); ++s) {
                int before = std::numeric_limits<int>::max();
                U y=x;
                for (U a=s; a; a &= a-1) {
                    y ^= flip[__builtin_ctz(a)];
                    before = std::min(before,dp[s^(a & -a)]);
                }
                dp[s] = std::max(before,energy(y,n,std::numeric_limits<int>::max()));
            }
            best=std::min(best,dp.back());
        }
        return {d,best};
    }
    void solve() {
        // Cutoffs only limit resources. Missing a tier or path aborts the run.
        constexpr int cap=150, low=80;
        std::map<int,States> levels;
        for (U z=0; z<cells.size(); ++z) {
            int e=energy(z<<2,n,cap);
            cells[z]=e>cap ? 127 : e/4;
            if (e<=low) levels[e].push_back(z);
        }
        int tier=0;
        States lower;
        for (const auto& level : levels) {
            int e=level.first;
            const auto& group=level.second;
            States seeds;
            if (!lower.empty()) for (U z : group) {
                if (gauge(reverse(z<<2)) < (z<<2)) continue;
                if (std::none_of(move.begin(),move.end(),[&](U m){return cells[z^m]<e/4;}))
                    seeds.push_back(z);
            }
            if (!seeds.empty()) {
                ++tier;
                // Flood sublevels from ALL strictly lower-energy targets.
                // At threshold h first access gives the smallest number of
                // flips among escapes of peak at most h. Parent directions
                // are temporary and stored in the high half of the byte.
                std::map<U,std::string> paths;
                std::map<U,int> peaks;
                for (int h=e; h<=cap && peaks.size()<seeds.size(); h+=4) {
                    States queue=lower;
                    for (U z : lower) cells[z]=255;
                    for (size_t j=0; j<queue.size(); ++j) {
                        U z=queue[j];
                        for (U i=0; i<move.size(); ++i) {
                            U y=z^move[i];
                            if (cells[y]>h/4) continue;
                            queue.push_back(y);
                            cells[y]=128+i;
                        }
                    }
                    for (U z : seeds) if (!peaks.count(z) && cells[z]>=128) {
                        peaks[z]=h;
                        for (U y=z; cells[y]!=255;) {
                            U i=cells[y]-128;
                            paths[z]+="0123456789ABCDEFGHIJKLMNOPQRST"[i];
                            y ^= move[i];
                        }
                    }
                    for (U z : queue) cells[z]=energy(z<<2,n,cap)/4;
                }
                if (peaks.size()!=seeds.size()) throw std::runtime_error("raise flood cap");
                for (U z : seeds) {
                    auto [d,geo]=shortest(z<<2,lower);
                    int h=peaks.at(z);
                    if (geo<h || (geo==h)!=(int(paths[z].size())==d))
                        throw std::runtime_error("geodesic and flood disagree");
                    std::cout<<n<<','<<levels.begin()->first<<','<<tier<<','<<e<<','<<(z<<2)
                             <<','<<d<<','<<h<<','<<h-e<<','<<geo<<','<<paths.at(z)<<'\n';
                }
                if (tier==2) return;
            }
            lower.insert(lower.end(),group.begin(),group.end());
        }
        throw std::runtime_error("raise tier cutoff");
    }
};
int main(int argc,char** argv) {
    std::cout<<"N,ground,tier,E,seed,distance,peak,barrier,geodesic_peak,flips\n";
    for (int n=20; n<=30; n+=2) {
        if (argc==1 || (argc==2 && std::to_string(n)==argv[1])) {
            Landscape(n).solve();
            std::cout.flush();
            if (argc==2) return 0;
        }
    }
    if (argc!=1) throw std::runtime_error("expected one of 20 22 24 26 28 30, or no arguments");
}
