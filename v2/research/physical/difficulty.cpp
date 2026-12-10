// Upper certificate for the maximum of B(x)/(E(x)-E*) over every nonground x.
// C++17 with the Clang/GCC popcount builtin.
#include <algorithm>
#include <cstdint>
#include <iostream>
#include <stdexcept>
#include <vector>

using U = uint32_t;
constexpr unsigned marked = 1u<<15;

int cost(U x, int n) {
    int e=0;
    for (int len=1; len<n; ++len) {
        int c=len-2*__builtin_popcount((x^(x>>(n-len))) & ((1u<<len)-1));
        e+=c*c;
    }
    return e;
}

void prove(int n,int twice_bound) {
    // Representatives pinned at the top two positions. Every flip is
    // translated back to the pinned cube by inverting its parity class.
    U size=1u<<(n-2);
    std::vector<uint16_t> a(size);
    std::vector<U> flips;
    for (int i=0; i<n-2; ++i) flips.push_back(1u<<i);
    flips.push_back(0x55555555u & (size-1));
    flips.push_back(0xaaaaaaaau & (size-1));
    for (U x=0; x<size; ++x) a[x]=cost(x,n);
    int ground=*std::min_element(a.begin(),a.end());
    std::vector<U> goals;
    for (U x=0; x<size; ++x) if (a[x]==ground) goals.push_back(x);
    U starts=0, local=0, largest=0;
    std::vector<U> q;
    for (U x=0; x<size; ++x) {
        int e=a[x];
        if (e==ground) continue;
        ++starts;
        if (std::any_of(flips.begin(),flips.end(),[&](U m){return a[x^m]<e;}))
            continue;
        ++local;
        int ceiling=e+twice_bound*(e-ground)/2;
        // Above the first tier prove a strict inequality. Try to reach
        // a ground state by flipping mismatches greedily before flooding.
        if (e>ground+8) --ceiling;
        bool shortcut=false;
        for (U goal : goals) {
            U z=x;
            while (a[z]>=e) {
                U pick=0;
                int best=ceiling;
                for (U bits=z^goal; bits; bits &= bits-1) {
                    U m=bits & -bits;
                    if (a[z^m]<=best) { pick=m; best=a[z^m]; }
                }
                if (!pick) break;
                z^=pick;
            }
            if (a[z]<e) { shortcut=true; break; }
        }
        if (shortcut) continue;
        q.clear();
        q.push_back(x);
        a[x]|=marked;
        bool escaped=false;
        for (size_t j=0; j<q.size() && !escaped; ++j) {
            for (U m : flips) {
                U y=q[j]^m;
                int w=a[y];
                if (w<e) { escaped=true; break; }
                if ((w & marked) || w>ceiling) continue;
                q.push_back(y);
                a[y]|=marked;
            }
        }
        if (!escaped) throw std::runtime_error("bound fails at "+std::to_string(x));
        largest=std::max(largest,U(q.size()));
        for (U y : q) a[y]&=~marked;
    }
    std::cout<<n<<' '<<ground<<' '<<twice_bound<<" / 2 "<<starts<<' '<<local<<' '<<largest<<std::endl;
}

int main() {
    prove(20,11);
    prove(22,12);
    prove(24,13);
    prove(26,14);
    prove(28,16);
    prove(30,20);
}
