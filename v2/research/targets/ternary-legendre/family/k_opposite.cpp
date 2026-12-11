// Opposite largest primes in the square-free three-by-three case.
// Integer bounds are derived in k-opposite-search.md. GCC or Clang C++17.
#include <algorithm>
#include <array>
#include <cstdint>
#include <iostream>
#include <numeric>
#include <stdexcept>
#include <string>
#include <vector>

using I = std::int64_t;
using W = __int128_t;
using Counts = std::array<I,9>;

constexpr I cap = 100000000000000LL;
constexpr I last = 3*35*59*97;

struct Ratio {
    I n,d;
    bool operator<(const Ratio& rhs) const { return W(n)*rhs.d < W(rhs.n)*d; }
};

static I inverse(I a, I modulus) {
    I n=modulus, r=a%modulus, x=0, y=1;
    while (r) {
        I q=n/r, t=x-q*y;
        x=y; y=t; t=n%r; n=r; r=t;
    }
    if (n!=1) throw std::logic_error("non-coprime modulus");
    return x<0 ? x+modulus : x;
}

static std::vector<I> make_primes() {
    std::vector<bool> prime(last+1,true);
    std::vector<I> list;
    for (I i=2; i<=last; ++i) if (prime[i]) {
        for (I j=i*i; j<=last; j+=i) prime[j]=false;
        if (i>=5 && i!=17) list.push_back(i);
    }
    return list;
}

// Both unknown primes exceed 464. No primality assumption is made on
// the remaining cofactors, which may include composites.
static inline bool small_factor(std::uint64_t x, std::uint64_t y) {
#define BAD(z) (!(x%z) || !(y%z))
    return BAD(5)||BAD(7)||BAD(11)||BAD(13)||BAD(17)||BAD(19)||BAD(23)||
           BAD(29)||BAD(31)||BAD(37)||BAD(41)||BAD(43)||BAD(47)||BAD(53)||
           BAD(59)||BAD(61)||BAD(67)||BAD(71)||BAD(73)||BAD(79)||BAD(83)||
           BAD(89)||BAD(97)||BAD(101)||BAD(103)||BAD(107)||BAD(109)||BAD(113);
#undef BAD
}

// At row P, the side F of the column split omitting Y divides c.
// Recover the least x from 3G^2 x+3F^2 y=L. Only positive lifts are valid.
static bool projected(I P, I F, I G, I d, I e, W L) {
    I f=F*F;
    if (10*W(P)>=33*W(f)) return false;
    W g=W(G)*G;
    I u=(W(8)-17*W(e)*d)%f;
    if (u<0) u+=f;
    I z=W(u)*inverse((12*g)%f,f)%f;
    for (W x=z?z:f; 3*g*x<L; x+=f) {
        if ((3*x-f)%P==0) {
            if ((L-3*g*x)%(3*W(f))) throw std::logic_error("projection mismatch");
            return true;
        }
    }
    return false;
}

static bool any_split(I P, I c1, I c2, I Y, I d, I e, W L) {
    return projected(P,c1,c2*Y,d,e,L) || projected(P,c2,c1*Y,d,e,L)
        || projected(P,c1*c2,Y,d,e,L);
}

static void scan(I a1, I a2, I c1, I c2, I t, I m, Ratio bound, Counts& count) {
    I a=a1*a2, c=c1*c2;
    I low=std::max({t+1, I(100000000/a+1), (c*t+1)/(8*a)+1, I(465)});
    I high=(cap-1)/a;
    auto cut=[&](W h){ if (h<high) high=I(h); };
    cut(33*W(c)*c/10);
    cut((18*W(a)*a*c+1)/(8*a));
    cut(std::max(70*W(m),(70*W(m)*c+1)/(8*a)));
    // 1/X+1/Y > bound - 1/t, and 1/Y < c/(7aX).
    W gap=W(t)*bound.n-bound.d;
    if (gap>0) cut(W(7*a+c)*bound.d*t/(7*a*gap));
    if (high<low) return;
    ++count[2];

    I step=24*c, v=24-a%24;
    I delta=(8*a*v+1)%c;
    I first=v+24*(W(c-delta)*inverse(192*a,c)%c);
    for (I e : {1,-1}) {
        I X=e==1 ? first : step-first;
        if (X<low) X+=((low-X+step-1)/step)*step;
        if (X>high) continue;
        I Y=(8*a*X+e)/c;
        if (c*Y!=8*a*X+e || (a*X+e)%24 || Y<=t) throw std::logic_error("CRT");
        count[3]+=1+(high-X)/step;
        for (; X<=high; X+=step,Y+=192*a) {
            if (small_factor(X,Y)) continue;
            ++count[4];
            if (Y%c1==0 || Y%c2==0 || X%a1==0 || X%a2==0) continue;
            ++count[5];
            I k=a*X,d=c*Y;
            W L=34*W(k)*d+2;
            if (!any_split(X,c1,c2,Y,d,e,L)) continue;
            ++count[6];
            if (!any_split(a2,c1,c2,Y,d,e,L)) continue;
            ++count[7];
            std::cout << "penultimate " << a1 << ' ' << a2 << ' ' << X << ' '
                      << c1 << ' ' << c2 << ' ' << Y << ' ' << e << std::endl;
            if (!any_split(a1,c1,c2,Y,d,e,L)) continue;
            ++count[8];
            std::cout << "candidate " << a1 << ' ' << a2 << ' ' << X << ' '
                      << c1 << ' ' << c2 << ' ' << Y << ' ' << e << std::endl;
        }
    }
}

static Counts run(I lower, I upper) {
    const auto primes=make_primes();
    Counts counts{};
    for (I q : primes) {
        if (q>59 || q>upper) break;
        if (q<lower) continue;
        for (I r : primes) {
            if (r>97) break;
            if (r<=q) continue;
            for (I s : primes) {
                if (s>=140*q) break;
                if (s<=r) continue;
                W top=W(s-1)*(s-1)*(s-1)*(s-1), bot=W(s)*s*s*s;
                if (17*(q-1)*(r-1)*top>=16*q*r*bot || 34*(r-1)*top>=33*r*bot) break;
                if (s>4057) throw std::logic_error("changed third prime limit");
                ++counts[0];
                I m=q*r*s, u=17*(q-1)*(r-1)*(s-1), w=34*(r-1)*(s-1);
                Ratio b=std::max({Ratio{1,35*q*r},Ratio{s-35*q,35*q*s},
                                  Ratio{u-16*m,u},Ratio{w-33*r*s,w}});
                for (auto i=std::upper_bound(primes.begin(),primes.end(),s);
                     i!=primes.end() && *i*b.n<3*b.d; ++i) {
                    I t=*i;
                    ++counts[1];
                    scan(q,r,s,t,t,m,b,counts);
                    scan(q,s,r,t,t,m,b,counts);
                    scan(q,t,r,s,t,m,b,counts);
                    scan(r,s,q,t,t,m,b,counts);
                    scan(r,t,q,s,t,m,b,counts);
                    scan(s,t,q,r,t,m,b,counts);
                }
            }
        }
        std::cout << "through " << q;
        for (I n : counts) std::cout << ' ' << n;
        std::cout << std::endl;
    }
    return counts;
}

int main(int argc, char** argv) {
    if (argc!=1 && argc!=3) return 2;
    I first=argc==3?std::stoll(argv[1]):5, end=argc==3?std::stoll(argv[2]):59;
    if (first<5 || end>59 || first>end) return 2;
    auto counts=run(first,end);
    constexpr Counts expected{14896,20183080,84286142,4933462787LL,566718226,
                              565322080,1826,3,0};
    if (first==5 && end==59 && counts!=expected) throw std::logic_error("coverage");
    return counts.back()!=0;
}
