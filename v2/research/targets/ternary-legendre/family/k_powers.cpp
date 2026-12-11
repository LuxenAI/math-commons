// Exact small-power tests in the two-by-four distribution. See k-powers.md.
// Bounds on the *full powers* S,U,V. The --control mode tests the prime-only
// branches of k_three.py by solving the other projection congruence.
#include <algorithm>
#include <array>
#include <cstdint>
#include <iostream>
#include <numeric>
#include <stdexcept>
#include <string>
#include <utility>
#include <vector>

using I = std::int64_t;
using W = __int128_t;
using List = std::vector<I>;

static I inverse(I a, I modulus) {
    I n = modulus, r = a%modulus, x = 0, y = 1;
    while (r) {
        I q = n/r;
        I t = x-q*y;
        x = y; y = t; t = n%r; n = r; r = t;
    }
    if (n != 1) throw std::logic_error("nonunit");
    return x < 0 ? x+modulus : x;
}

struct Test {
    I maxS, maxU, maxV, limit;
    std::vector<bool> power;
    List small;
    std::array<I,3> stats{};
    bool control;

    explicit Test(bool prime_only)
        : maxS(prime_only?102:1000), maxU(prime_only?102:700), maxV(prime_only?102:650),
          limit(33*49*maxU*maxU/10), power(limit+1, true), control(prime_only) {
        if (limit < std::max(17*maxS,(17*7*maxV*maxV+1)/8))
            throw std::logic_error("incomplete sieve");
        power[0]=power[1]=false;
        for (I n=2; n*n<=limit; ++n) if (power[n])
            for (I i=n*n; i<=limit; i+=n) power[i]=false;
        power[2]=power[3]=power[17]=false;
        if (!control) {
            List extra;
            for (I q=5; q*q<=limit; ++q) if (power[q])
                for (I v=q*q; v<=limit; v*=q) extra.push_back(v);
            for (I n : extra) power[n]=true;
        }
        for (I n=5; n<=limit; ++n) if (power[n]) small.push_back(n);
    }

    // Solve for x using 4L = 17d(d-e)+8. The smaller modulus avoids
    // taking a square of the full complementary factor in 64 bits.
    static bool projected(I F, I G, I P, I d, I e, W L) {
        I f=F*F;
        W g=W(G)*G;
        I a=(W(8)-17*W(e)*d)%f;
        if (a<0) a+=f;
        I x=W(a)*inverse((12*g)%f,f)%f;
        if (!x) x=f;
        for (; 3*g*x<L; x+=f) {
            if ((L-3*g*x)%(3*W(f))) throw std::logic_error("nonintegral companion");
            if ((3*x-f)%P==0) return true;
        }
        return false;
    }

    void inspect(I P, I Q, I U, I N, I H, I e, bool fixed) {
        I k=P*Q, d=H*U*N;
        if (8*k+e!=d || (k+e)%24) throw std::logic_error("invalid residue");
        if (k<=100000000 || k%17==0 || d%17==0 ||
            std::gcd(H*U,N)!=1 || std::gcd(H,U)!=1) return;
        ++stats[0];
        W L=34*W(k)*d+2;
        for (int j=0; j<(fixed?1:2); ++j) {
            if (projected(U,H*N,P,d,e,L)) {
                ++stats[1];
                if (projected(H*U,N,Q,d,e,L)) {
                    ++stats[2];
                    std::cout << "candidate " << P << ' ' << Q << ' ' << U
                              << ' ' << N << ' ' << H << ' ' << e << std::endl;
                }
            }
            std::swap(P,Q);
        }
    }

    void first(I H) {
        for (I S : small) {
            if (S>maxS) break;
            if (S%H==0) continue;
            I m=192*S;
            List cols, inv;
            for (I R : small) {
                if (R>=17*S) break;
                if (std::gcd(R,S*H)!=1) continue;
                cols.push_back(R);
                inv.push_back(inverse(R,m));
            }
            // S^2=1 mod 24, so HUVZ = e(1-8S^2) mod 192S.
            I start=((1-8*S*S)%m+m)*inverse(H,m)%m;
            for (size_t i=0; i<cols.size(); ++i) {
                I U=cols[i], c=start*inv[i]%m;
                for (size_t j=0; j<cols.size(); ++j) {
                    I V=cols[j], Z=c*inv[j]%m, e=1;
                    if (Z>=V) { Z=m-Z; e=-1; }
                    if (Z>=V || !power[Z] || Z==U || U==V || Z==H) continue;
                    I T=(H*U*V*Z-e)/(8*S);
                    if (T>S) inspect(S,T,U,V*Z,H,e,false);
                }
            }
        }
    }

    // Residue for Q when e=+1, reversed when e=-1.
    static I residue(I P, I R) {
        I q=24-P%24;
        I b=(8*P*q+1)%R;
        return q+24*((R-b)*inverse(192*P,R)%R);
    }

    void isolated(I H) {
        for (I U : small) {
            if (U>maxU) break;
            if (U%H==0) continue;
            I R=H*U, cap=33*R*R/10;
            for (I P : small) {
                if (P>33*U*U/10) break;
                if (P<=maxS || std::gcd(P,R)!=1) continue;
                I start=residue(P,R);
                for (I e : {1,-1}) {
                    for (I Q=(e==1?start:24*R-start); Q<=cap; Q+=24*R) {
                        if (Q<=maxS || P==Q || !power[Q]) continue;
                        inspect(P,Q,U,(8*P*Q+e)/R,H,e,true);
                    }
                }
            }
        }
    }

    // Precompute CRT terms for Q modulo each short modulus.
    static List offsets(I m, I R) {
        List table(m);
        I other=R/m, a=other*inverse(other%m,m);
        for (I i=1; i<m; ++i) if (std::gcd(i,m)==1)
            table[i]=(a*(m-inverse(8*i,m)))%R;
        return table;
    }

    void paired(I H) {
        for (I V : small) {
            if (V>maxV) break;
            if (V%H==0) continue;
            for (I Z : small) {
                if (Z>=V) break;
                if (std::gcd(Z,V*H)!=1) continue;
                I N=V*Z, R=H*N, cap=(17*R+1)/8;
                I inv24=inverse(24,R);
                auto h=offsets(H,R), v=offsets(V,R), z=offsets(Z,R);
                for (I S : small) {
                    if (S>cap) break;
                    if (S<=maxS) continue;
                    I x=h[S%H], y=v[S%V], w=z[S%Z];
                    if (!x || !y || !w) continue;
                    I q=24-S%24;
                    I T=q+24*((x+y+w+R-q)*inv24%R), e=1;
                    if (T>cap) { T=24*R-T; e=-1; }
                    if (T<=S || T>cap || !power[T]) continue;
                    I U=(8*S*T+e)/R;
                    if (U>maxU && U<17*S) inspect(S,T,U,N,H,e,false);
                }
            }
        }
    }

    void run() {
        const std::array<std::array<I,3>,6> primes = {{
            {7923,121,0},{601872,169,0},{10669,2,0},
            {9306,156,0},{836802,278,0},{16333,4,0}
        }};
        const std::array<std::array<I,3>,6> all = {{
            {6706571,15081,0},{608410485,9282,0},{10120281,250,0},
            {6792752,15586,0},{833239695,12611,0},{13744584,247,0}
        }};
        size_t i=0;
        for (I H : {5,7}) {
            for (auto check : {&Test::first,&Test::isolated,&Test::paired}) {
                stats={};
                (this->*check)(H);
                std::cout << H << ' ' << stats[0] << ' ' << stats[1] << ' '
                          << stats[2] << std::endl;
                if (stats != (control ? primes : all)[i++])
                    throw std::logic_error("coverage or projection mismatch");
            }
        }
    }
};

int main(int argc, char** argv) {
    bool control=argc==2 && std::string(argv[1])=="--control";
    if (argc!=1 && !control) return 2;
    Test(control).run();
}
