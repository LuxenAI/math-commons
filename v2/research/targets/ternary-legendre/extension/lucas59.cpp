// Bounded split attempt for 59-point norms. Compile with -O3 -std=c++17.
// Read decimal n in [1,20^29], print n d n/d, with d=1 on any miss.
// This is a speed aid only. The caller checks every split, fully factors
// both pieces and proves primality independently, even after a miss.
#include <algorithm>
#include <array>
#include <cstdint>
#include <iostream>
#include <stdexcept>
#include <string>
#include <vector>

namespace {
using U = __uint128_t;
using L = std::uint64_t;
constexpr U bound() {
    U n=1;
    for (int i=0; i<29; ++i) n*=20;
    return n;
}
static_assert(bound()<(U(1)<<126));

U parse(const std::string& s) {
    U x=0;
    for (char c: s) {
        if (c<'0' || c>'9' || x>(bound()-unsigned(c-'0'))/10)
            throw std::invalid_argument("invalid norm");
        x=10*x+unsigned(c-'0');
    }
    if (!x) throw std::invalid_argument("zero norm");
    return x;
}

std::string decimal(U n) {
    std::string out;
    do { out.push_back(char('0'+n%10)); n/=10; } while (n);
    std::reverse(out.begin(),out.end());
    return out;
}

U gcd(U a, U b) {
    while (b) { U r=a%b; a=b; b=r; }
    return a;
}

// Two-limb Montgomery arithmetic with radix 2^128. For each low limb t0
// of the running product, add u*n making that limb zero, then shift by 64.
// The carry from low(t)+low(u*n) is exactly the indicator low(t)!=0.
// Since n<2^126 both high limbs are below 2^62. The accumulator after
// each step is below 2*n, so the intervening additions fit in 128 bits.
struct Ring {
    U n, one, two;
    L m;
    explicit Ring(U value): n(value), m(1) {
        for (int i=0; i<6; ++i) m*=2-L(n)*m;
        m=-m;
        one=((~U(0))%n+1)%n;
        two=add(one,one);
    }
    U add(U a,U b) const { U c=a+b; return c<n?c:c-n; }
    U sub(U a,U b) const { return a>=b?a-b:n+a-b; }
    U mul(U a,U b) const {
        const L ah=L(a>>64), al=L(a), bl=L(b), bh=L(b>>64);
        const L nl=L(n), nh=L(n>>64);
        U t=U(al)*bl;
        L u=L(t)*m;
        const U h=U(ah)*bl+U(u)*nh+(t>>64)+((U(u)*nl)>>64)+(L(t)!=0);
        t=U(al)*bh+L(h);
        u=L(t)*m;
        U z=(h>>64)+U(ah)*bh+U(u)*nh+(t>>64)+((U(u)*nl)>>64)+(L(t)!=0);
        return z<n?z:z-n;
    }
    U initial() const {
        // -29/15 = 1/15 - 2. Split the quotient to avoid overflowing.
        for (int i=0; i<15; ++i) {
            int rem=int(one%15)+i*int(n%15);
            if (rem%15==0) return sub(one/15+(n/15)*i+rem/15,two);
        }
        throw std::logic_error("noninvertible denominator");
    }
    // If p=w+1/w, compute V_k(p)=w^k+w^(-k) by binary doubling.
    U trace(U p,int k) const {
        U a=p, b=sub(mul(p,p),two);
        for (int i=30-__builtin_clz(unsigned(k)); i>=0; --i) {
            U c=sub(mul(a,b),p);
            if ((k>>i)&1) { a=c; b=sub(mul(b,b),two); }
            else { b=c; a=sub(mul(a,a),two); }
        }
        return a;
    }
};

// The discriminant of T^2-(-29/15)T+1 is -59/225. Reciprocity gives
// (-59/q)=(q/59). At q=1 or -1 mod 59 a root therefore has order
// dividing q-1 or q+1 respectively. Either group order contains 59.
struct Stage {
    static constexpr int step=420;
    std::vector<int> powers;
    std::vector<std::vector<int>> offsets;
    Stage(int b1,int b2): offsets(b2/step+2) {
        std::vector<bool> prime(b2+1,true);
        powers.push_back(59);
        for (int q=2; q<=b2; ++q) {
            if (!prime[q]) continue;
            for (int j=q+q; j<=b2; j+=q) prime[j]=false;
            if (q<=b1) {
                int t=q;
                while (t<=b1/q) t*=q;
                powers.push_back(t);
            } else {
                int j=(q+step/2)/step;
                offsets[j].push_back(std::abs(j*step-q));
            }
        }
        for (auto& v: offsets) {
            std::sort(v.begin(),v.end());
            v.erase(std::unique(v.begin(),v.end()),v.end());
        }
    }
    U attempt(const Ring& f) const {
        U p=f.initial();
        for (int k: powers) p=f.trace(p,k);
        U d=gcd(f.sub(p,f.two),f.n);
        if (d>1 && d<f.n) return d;
        if (d==f.n) return 1;

        // A single extra prime j*step +/- i in the order makes
        // V_(j*step)(p)-V_i(p) vanish. Batch the gcd of those differences.
        std::array<U,step/2+1> v;
        v[0]=f.two; v[1]=p;
        for (int i=2; i<=step/2; ++i) v[i]=f.sub(f.mul(p,v[i-1]),v[i-2]);
        const U stride=f.trace(v[step/2],2);
        U prev=stride, cur=f.two, prod=f.one;
        for (const auto& row: offsets) {
            for (int i: row) prod=f.mul(prod,f.sub(cur,v[i]));
            U next=f.sub(f.mul(cur,stride),prev);
            prev=cur;
            cur=next;
        }
        d=gcd(prod,f.n);
        return d>1 && d<f.n?d:1;
    }
};

U split(U n) {
    if (n==1) return 1;
    for (int p: {2,3,5,59}) if (n%p==0) return n==U(p)?1:U(p);
    static const Stage stages[]={{500,30000},{2500,160000},{8000,620000}};
    const Ring ring(n);
    for (const Stage& s: stages) {
        U d=s.attempt(ring);
        if (d>1) return d;
    }
    return 1;
}
} // namespace

int main() {
    std::ios::sync_with_stdio(false);
    std::cin.tie(nullptr);
    try {
        std::string line;
        while (std::getline(std::cin,line)) {
            const U n=parse(line);
            const U d=split(n);
            if (!d || n%d || (d>1 && d>=n))
                throw std::logic_error("invalid split");
            std::cout << decimal(n) << ' ' << decimal(d) << ' ' << decimal(n/d) << '\n';
        }
        std::cout.flush();
        if (!std::cin.eof() || !std::cout) throw std::runtime_error("stream error");
    } catch (const std::exception& e) {
        std::cerr << e.what() << '\n';
        return 1;
    }
}
