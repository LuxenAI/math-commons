// Reconstruct a color from another color and the prescribed reflection differences.
#include <algorithm>
#include <array>
#include <cstdint>
#include <cstdlib>
#include <iostream>
#include <stdexcept>
#include <string>
#include <unordered_map>
#include <utility>
#include <vector>

using Mask = std::uint64_t;
using Count = std::uint64_t;

static int weight(Mask x) { return __builtin_popcountll(x); }
static Mask bit(int j) { return Mask(1) << j; }
static void need(bool ok, const char* why) { if (!ok) throw std::runtime_error(why); }

struct Ring {
    int p;
    Mask full;
    explicit Ring(int period): p(period), full(bit(period)-1) {}
    Mask rot(Mask x,int s) const {
        s=(s%p+p)%p;
        return ((x<<s)&full)|(x>>(p-s));
    }
    Mask canon(Mask x) const { return (x&bit(p-1)) ? x^full : x; }
    Mask product(Mask x,Mask y) const {
        Mask v=0;
        while(x) {
            v^=rot(y,__builtin_ctzll(x));
            x&=x-1;
        }
        return v;
    }
    Mask power(Mask a,Mask n) const {
        Mask b=1;
        while(n) {
            if(n&1) b=canon(product(a,b));
            a=canon(product(a,a)); n>>=1;
        }
        return b;
    }
};

struct Term { Mask chosen, image; int used; };

static std::vector<Term> subsets(const std::vector<Term>& pairs, int begin, int end) {
    std::vector<Term> out{{0,0,0}};
    out.reserve(std::size_t(1)<<(end-begin));
    for(int j=begin;j<end;++j) {
        const Term& t=pairs[j];
        auto old=out.size();
        for(std::size_t i=0;i<old;++i) {
            Term u=out[i]; out.push_back({u.chosen^t.chosen,u.image^t.image,u.used+1});
        }
    }
    return out;
}

static Mask compress(Mask value,Mask sites) {
    Mask ret=0, next=1;
    while(sites) {
        Mask b=sites&-sites;
        if(value&b) ret|=next;
        sites^=b; next<<=1;
    }
    return ret;
}

static Count choose(int n,int k) {
    Count a=1;
    for(int i=0;i<std::min(k,n-k);++i) a=a*(n-i)/(i+1);
    return a;
}

struct Search {
    const Ring z;
    int half,split;
    std::vector<int> cosines;

    Search(int p,int k):z(p),half((p-1)/2),split(k),cosines(half+1) {
        for(auto& x:cosines) need(bool(std::cin>>x),"missing certified cosines");
        int a=2,order=1;
        while(a!=1) { a=2*a%p;++order; }
        need(order==p-1,"binary cyclotomic factor must be irreducible");
    }

    bool power_pass(const std::array<Mask,3>& rows) const {
        constexpr long long scale=1<<24;
        std::vector<int> coeff(half+1);
        long long margin=0;
        for(int s=1;s<=half;++s) {
            int same=0;
            for(Mask a:rows) same+=weight(a&z.rot(a,s));
            coeff[s]=3*same-z.p;
            margin+=std::abs(coeff[s]);
        }
        for(int k=1;k<=half;++k) {
            long long v=z.p*scale;
            for(int s=1;s<=half;++s) {
                int j=k*s%z.p;
                v+=static_cast<long long>(coeff[s])*cosines[std::min(j,z.p-j)];
            }
            // An interval touching the ceiling stays in the output.
            if(v-margin>2*(z.p+1)*scale) return false;
        }
        return true;
    }

    void test(int index,int first_site) const {
        const int h=(z.p+1)/3;
        std::array<int,3> size{h-1,h,h};
        std::array<Mask,3> assigned{},skew{};
        Mask sites=1;
        for(int i=0;i<split;++i) {
            int j=first_site,a,b;
            if(i) need(bool(std::cin>>j),"truncated positions");
            need(bool(std::cin>>a>>b) && 1<=j && j<=half && !(sites&bit(j)) &&
                 0<=a && a<3 && 0<=b && b<3 && a!=b,"invalid split pair");
            Mask m=bit(j)|bit(z.p-j);
            assigned[a]|=bit(j);assigned[b]|=bit(z.p-j);
            skew[a]|=m;skew[b]|=m;sites|=m;
        }
        int center=-1;
        for(int c=0;c<3;++c) {
            need(skew[c] && size[c]>=weight(assigned[c]),"symmetric color or impossible weight");
            if((size[c]-weight(assigned[c]))%2) {
                need(center<0,"multiple centers required"); center=c;
            }
        }
        need(center>=0,"missing center"); assigned[center]|=1;
        int n=half-split,ec=0;
        std::array<int,3> picks{};
        for(int c=0;c<3;++c) {
            picks[c]=(size[c]-weight(assigned[c]))/2;
            need(0<=picks[c] && picks[c]<=n,"unfillable color");
            if(choose(n,picks[c])<choose(n,picks[ec])) ec=c;
        }
        int fc=(ec+1)%3, gc=(ec+2)%3;
        Mask inv=z.power(z.canon(skew[ec]),bit(z.p-1)-2);
        Mask ratio=z.canon(z.product(inv,skew[fc]));
        need(z.canon(z.product(ratio,skew[ec]))==z.canon(skew[fc]),"failed field division");
        Mask base=z.product(assigned[ec],ratio);
        if((weight(base)-size[fc])%2) base^=z.full;
        std::vector<Term> terms;
        for(int j=1;j<=half;++j) if(!(sites&bit(j))) {
            Mask b=bit(j)|bit(z.p-j);
            terms.push_back({b,z.product(b,ratio),1});
        }
        auto left=subsets(terms,0,n/2),right=subsets(terms,n/2,n);
        int width=weight(sites);
        std::unordered_map<Mask,std::vector<Term>> table;
        for(Term t:left) if(t.used<=picks[ec])
            table[(Mask(t.used)<<width)|compress(t.image,sites)].push_back(t);
        Count binary=0,weights=0,real=0,fourier=0;
        for(Term t:right) {
            int want=picks[ec]-t.used;
            if(want<0 || want>n/2) continue;
            Mask rhs=compress(base^t.image^assigned[fc],sites);
            auto it=table.find((Mask(want)<<width)|rhs);
            if(it==table.end()) continue;
            for(const Term& u:it->second) {
                ++binary;
                Mask e=assigned[ec]^t.chosen^u.chosen, f=base^t.image^u.image;
                if((e&f) || weight(f)!=size[fc]) continue;
                ++weights;
                bool ok=true;
                for(int s=1;s<=half && ok;++s)
                    ok=weight(e&z.rot(f,s))==weight(f&z.rot(e,s));
                if(!ok) continue;
                ++real;
                std::array<Mask,3> rows{};
                rows[ec]=e;rows[fc]=f;rows[gc]=z.full^e^f;
                if(power_pass(rows)) {
                    ++fourier;
                    std::cout<<"row "<<index<<' '<<rows[0]<<' '<<rows[1]<<'\n';
                }
            }
        }
        std::cout<<"case "<<index<<' '<<binary<<' '<<weights<<' '<<real<<' '<<fourier<<'\n';
    }
};

int main(int argc,char** argv) {
    try {
        need(argc==3,"expected period and number of split pairs");
        int p=std::stoi(argv[1]),k=std::stoi(argv[2]);
        need((p==5 || p==11 || p==53 || p==59) && 1<=k && k<=5,"unsupported scope");
        Search search(p,k); int j,n=0;
        while(std::cin>>j) search.test(n++,j);
        need(std::cin.eof(),"invalid trailing input");
    } catch(const std::exception& e) {
        std::cerr<<e.what()<<'\n';return 1;
    }
}
