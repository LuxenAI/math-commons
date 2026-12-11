// A second replay of k-ratio.md. Enumerate V first and solve for b instead of a.
#include <array>
#include <cstdint>
#include <iostream>
#include <numeric>
#include <stdexcept>
#include <vector>

using I = std::int64_t;
using W = __int128_t;

static I inverse(I p, I m) {
    I u = 1, v = 0, mod = m;
    while (m) {
        I q = p/m, r = p%m, t = u-q*v;
        u = v; v = t; p = m; m = r;
    }
    if (p != 1) throw std::logic_error("nonunit in a coprime split");
    return (u+mod)%mod;
}

static std::vector<I> projection(I F, I G, I e, I k) {
    I f = F*F, g = G*G;
    // 4L = (17FG-17e)FG+8. Solve 12g b = 8-17eFG modulo f.
    I b = (W(8-17*e*F*G)*inverse((12*g)%f,f))%f;
    if (b <= 0) b += f;
    W L = 34*W(k)*F*G+2;
    std::vector<I> result;
    for (; 3*W(b)*g < L; b += f) {
        if ((L-3*W(b)*g)%(3*W(f))) throw std::logic_error("nonintegral a");
        I r = std::gcd(3*b-f,k);
        if (r > 1) result.push_back(r);
    }
    return result;
}

int main() {
    constexpr I top = 35000000000LL, maxv = 3180394;
    static_assert((maxv/17)*(maxv/17) <= top && (maxv/17+1)*(maxv/17+1) > top);
    std::vector<int> divisor(maxv+1);
    std::array<std::vector<I>,192> bucket;
    std::vector<I> powers;
    for (I p=2; p<=maxv; ++p)
        if (!divisor[p])
            for (I v=p; v<=maxv; v+=p) divisor[v]=p;
    for (I n=11; n<=maxv; ++n) {
        if (std::gcd(n,I(3570))>1) continue;
        I r=n;
        while (r%divisor[n]==0) r/=divisor[n];
        if (r!=1) continue;
        bucket[n%192].push_back(n);
        powers.push_back(n);
    }
    I runs[2]={}, second[2]={}, hit[2]={};
    for (I V : powers) for (I e : {-1,1}) {
        I residue = (e*inverse(V%192,192)*inverse(35,192)*(-7)%192+192)%192;
        for (I U : bucket[residue]) {
            if (U>=V || 35*U*V>8*top+1) break;
            if (std::gcd(U,V)>1) continue;
            I k = (35*U*V-e)/8;
            if ((k+e)%24 || 8*k+e!=35*U*V) throw std::logic_error("bad row count");
            if (k%17==0 || k<=100000000) continue;
            bool pruned = V<=1265*U && U*V<=1226*(V+35*U);
            ++runs[0]; runs[1]+=pruned;
            for (I A : {1,5}) {
                I B=35/A;
                auto a=projection(A*U,B*V,e,k);
                if (a.empty()) continue;
                ++second[0]; second[1]+=pruned;
                auto b=projection(B*U,A*V,e,k);
                for (I x : a) for (I y : b)
                    if (W(x)*y%k==0) { ++hit[0]; hit[1]+=pruned; }
            }
        }
    }
    for (int i=0; i<2; ++i)
        std::cout << runs[i] << ' ' << second[i] << ' ' << hit[i] << '\n';
    return runs[0]!=8658820 || second[0]!=699059 || runs[1]!=706138 ||
           second[1]!=56718 || hit[0] || hit[1];
}
