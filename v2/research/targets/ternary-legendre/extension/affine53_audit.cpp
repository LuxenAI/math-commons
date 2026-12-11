// Independent necklace count and direct raw-profile audit for the affine 53 search.
// Build: c++ -O3 -std=c++17 affine53_audit.cpp -o /tmp/affine53_audit
// Small control: /tmp/affine53_audit count 14
// Full count:    /tmp/affine53_audit count 79
// File audit:    /tmp/affine53_audit file 79 odd-all
// Full raw-file SHA-256 (13 signed bytes per record, d[0]..d[12]):
// 8dbf2af3beeefcc0e5c3e4bdfb76e4b1db659537f98d5b39cdc1807d768205f4
// The analogous affine53_odd --cap 14 --binary output has SHA-256
// 06cedf633e5d0f2412d306b3102e9abea27f86911d4ae6633cb4367e447a3cae.
// Check it separately with shasum -a 256 odd-all or sha256sum odd-all.
//
// Write z[i]=(-1)^i d[i]. Signed rotations of d become ordinary rotations
// and global negation of z, since the length 13 is odd. Enumerate largest
// ordinary-rotation representatives starting at +m, where m=max|z[i]|.
// With no -m in z, this counts one necklace for its signed class. With -m
// present it counts two: a nonzero odd-length necklace cannot rotate to its
// negative (iterating that rotation an odd number of times proves this).
// At cap 79 the respective totals are 29,176,004 and 26,541,194 *necklaces*.
// The number of signed classes is 29,176,004 + 26,541,194/2 = 42,446,601.
//
// The ordinary necklace recurrence maintains a prefix of period p, initially
// p=1. In the next position i a lexicographically maximal extension must
// have z[i] <= z[i-p]. Equality repeats the period. A smaller symbol makes
// the new prefix strictly greater than every proper cyclic suffix through
// the first known disagreement, and its new period is i+1. Close a necklace
// only if p divides 13. This is the usual prenecklace (FKM) recursion.
// The file audit independently checks all 26 signed rotations directly.
#include <algorithm>
#include <array>
#include <charconv>
#include <climits>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <iostream>
#include <stdexcept>
#include <string>

namespace {
constexpr int n=13, bound=8, ceiling=4608, max_cap=79, span=8000;
using Vector=std::array<int16_t,16>;
using Digits=std::array<int8_t,n>;
using Count=uint64_t;
static_assert(CHAR_BIT==8 && sizeof(Digits)==13);
const int cosine[]={512,508,498,480,456,425,388,346,298,247,192,135,76,15,
                    -45,-105,-164,-220,-273,-323,-367,-407,-441,-469,-490,-504,-511};
void require(bool ok,const char* reason){ if(!ok) throw std::runtime_error(reason); }
int rounded(int s){ s%=53; return cosine[std::min(s,53-s)]; }
int isqrt(int x){
    int lo=0,hi=1;
    while(int64_t(hi)*hi<=x) hi*=2;
    while(lo+1<hi){
        int mid=(lo+hi)/2;
        if(int64_t(mid)*mid<=x) lo=mid; else hi=mid;
    }
    return lo;
}
Vector plus(const Vector& a,const Vector& b){
    Vector sum{};
    for(size_t k=0;k<sum.size();++k) sum[k]=a[k]+b[k];
    return sum;
}

struct Grid {
    int weights[n][n]{}, root[max_cap+1]{};
    Vector increment[n][17]{}, cutoff[n][max_cap+1]{};
    unsigned last[n][2][2*span+1]{};
    Grid(){
        for(int i=0,h=1;i<n;++i,h=2*h%53) for(int k=0,r=1;k<n;++k,r=2*r%53){
            const int raw=rounded(h*r)-rounded(23*h*r);
            weights[k][i]=raw*((i%2)?-1:1);
            for(int x=-bound;x<=bound;++x) increment[i][x+bound][k]=x*weights[k][i];
        }
        for(int rem=0;rem<=max_cap;++rem) root[rem]=isqrt(rem);
        for(int k=0;k<n;++k){
            for(int i=0;i<n;++i){
                int sq=0;
                for(int j=i;j<n;++j) sq+=weights[k][j]*weights[k][j];
                require(int64_t(max_cap)*sq<INT_MAX,"square too large");
                for(int r=0;r<=max_cap;++r){
                    const int limit=ceiling-1+32+isqrt(sq*r);
                    require(limit<=INT16_MAX,"partial sum would overflow");
                    cutoff[i][r][k]=limit;
                }
            }
            for(int sign=0;sign<2;++sign){
                const int w=(sign?-1:1)*weights[k][12];
                require(bound*(std::abs(w)+1)<=span,"last-digit table too short");
                for(int t=-span;t<=span;++t) for(int x=-bound;x<=bound;++x)
                    if(w*x-std::abs(x)<=t) last[k][sign][t+span]|=1u<<(x+bound);
            }
        }
    }
    unsigned mask(int k,int side,int slack) const {
        if(slack < -span) return 0;
        if(slack > span) return (1u<<17)-1;
        return last[k][side][slack+span];
    }
};
const Grid grid;

struct Search {
    Count one=0,both=0;
    int z[n]{};
    void visit(int i,int period,int m,int rem,int l1,bool odd,bool has_minus,const Vector& total){
        const int size=std::min(m,grid.root[rem]);
        // Cauchy gives this necessary interval for the unfinished dot sum.
        // The full L1 is at most floor(sqrt(13*79)) = 32.
        if(i>=5 && i<12){
            const auto& lim=grid.cutoff[i][rem];
            bool outside=false;
            for(size_t k=0;k<total.size();++k) outside|=std::abs(total[k])>lim[k];
            if(outside) return;
        }
        const int repeat=z[i-period], hi=std::min(size,repeat);
        if(hi < -size) return;
        if(i==12){
            unsigned choices=(1u<<(hi+9))-(1u<<(8-size));
            if(!odd) choices&=0xaaaa;
            if(n%period && repeat<=hi) choices&=~(1u<<(repeat+8));
            const int slack=ceiling-1+l1;
            for(int k=0;k<n && choices;++k){
                int q=total[k], ht=std::abs(grid.weights[k][i])*size;
                if(q+ht>slack) choices&=grid.mask(k,0,slack-q);
                if(ht-q>slack) choices&=grid.mask(k,1,slack+q);
            }
            const unsigned hits=__builtin_popcount(choices);
            const unsigned doubled=has_minus?hits:((choices>>(8-m))&1u);
            both+=doubled; one+=hits-doubled;
            return;
        }
        for(int x=-size;x<=hi;++x){
            z[i]=x;
            visit(i+1,x==repeat?period:i+1,m,rem-x*x,l1+std::abs(x),odd||x%2,
                  has_minus||x==-m,plus(total,grid.increment[i][8+x]));
        }
    }
    void run(int cap){
        for(int m=1;m*m<=cap;++m){
            z[0]=m;
            visit(1,1,m,cap-m*m,m,m%2,false,grid.increment[0][8+m]);
        }
        require(both%2==0,"unpaired necklaces");
        std::cout<<"one-sign necklaces "<<one<<", two-sign necklaces "<<both
                 <<", signed classes "<<one+both/2<<'\n';
        if(cap==14) require(one==786127 && both==691422,"cap-14 count");
        if(cap==79) require(one==29176004 && both==26541194,"full count");
    }
};

void audit(int cap,const char* path){
    std::FILE* f=std::fopen(path,"rb");
    require(f,"cannot open profile file");
    std::array<Digits,8192> buf;
    Digits previous{};
    Count count=0, boundary=0; std::array<Count,9> hist{};
    for(;;){
        size_t bytes=std::fread(buf.data(),1,sizeof(buf),f);
        require(bytes%13==0,"truncated profile");
        for(size_t i=0;i<bytes/13;++i){
            const auto& d=buf[i];
            require(!count || previous<d,"unsorted or duplicate profile"); previous=d;
            int l1=0,l2=0,odd=0;
            for(int x:d){
                require(std::abs(x)<=d[0] && d[0]<=8,"digit out of range");
                l1+=std::abs(x); l2+=x*x; odd|=x;
            }
            require(l2<=cap && (odd&1),"wrong norm or parity");
            for(int k=0;k<n;++k){
                int sum=0;
                for(int j=0;j<n;++j) sum+=((j%2)?-d[j]:d[j])*grid.weights[k][j];
                const int value=std::abs(sum)-l1;
                require(value<ceiling,"spectral interval fails"); boundary+=value==ceiling-1;
            }
            for(int shift=1;shift<26;++shift) for(int j=0;j<n;++j){
                int pos=(j+shift)%26, value=pos<n?d[pos]:-d[pos-n];
                require(value<=d[j],"larger signed rotation");
                if(value<d[j]) break;
            }
            ++hist[d[0]]; ++count;
        }
        if(bytes<sizeof(buf)) break;
    }
    require(std::feof(f) && !std::ferror(f),"profile read failed"); std::fclose(f);
    std::cout<<"records "<<count<<", boundary incidences "<<boundary<<", maximum digit histogram";
    for(auto a:hist) std::cout<<" "<<a;
    std::cout<<'\n';
    if(cap==14){
        const std::array<Count,9> wanted={0,60731,1037996,33111,0,0,0,0,0};
        require(hist==wanted && count==1131838 && boundary==256,"cap-14 file coverage");
    }
    if(cap==79){
        const std::array<Count,9> wanted={0,60731,11810215,25359299,4996944,218648,764,0,0};
        require(hist==wanted && count==42446601 && boundary==119087,"full file coverage");
    }
}
}
int main(int argc,char** argv){
    try{
        require(argc==3 || argc==4,"usage: audit count CAP | audit file CAP RAW");
        const std::string mode=argv[1], cap_text=argv[2];
        int cap=0; const char* end=cap_text.data()+cap_text.size();
        auto parsed=std::from_chars(cap_text.data(),end,cap);
        require(parsed.ec==std::errc{} && parsed.ptr==end && cap>=0 && cap<=79,"expected cap 0..79");
        if(mode=="count" && argc==3) Search{}.run(cap);
        else if(mode=="file" && argc==4) audit(cap,argv[3]);
        else throw std::runtime_error("usage: audit count CAP | audit file CAP RAW");
    }catch(const std::exception& e){std::cerr<<e.what()<<'\n';return 1;}
}
