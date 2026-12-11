// Necessary Fourier ceilings for an ordinary reflection splitting one opposed pair.
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>
#include <cstdlib>
#include <iostream>
#include <stdexcept>
#include <string>
#include <vector>

using U=std::uint64_t;
using I=std::int64_t;
constexpr I scale=I(1)<<24;
static U bit(int i) {return U(1)<<i;}
static int wt(U m) {return __builtin_popcountll(m);}
static void need(bool b,const char* s) {if(!b) throw std::runtime_error(s);}
static I isqrt(I x) {
    need(x>=0,"negative radicand");
    I r=static_cast<I>(std::sqrt(static_cast<long double>(x)));
    while((r+1)*(r+1)<=x) ++r;
    while(r*r>x) --r;
    return r;
}
struct Search {
    int p,h,half,maxruns;
    bool fill;
    U all;
    struct Tally {U anchors=0,power=0,assigned=0,passing=0;};
    std::array<Tally,64> counts{};
    std::array<I,32> cos{},sine_floor{};
    std::array<std::array<I,32>,32> term{};
    U tested=0;
    int shard=0,shards=1;
    Search(int n,int r,bool digits,int j,int total):p(n),h((p+1)/3),half((p-1)/2),maxruns(r),
        fill(digits),all(bit(p)-1),shard(j),shards(total) {
        for(int k=0;k<=half;++k) need(bool(std::cin>>cos[k]),"missing cosine");
        for(int k=1;k<=half;++k) {
            I c=std::min(scale,std::abs(cos[k])+1);
            sine_floor[k]=2*isqrt(3*(scale*scale-c*c));
            for(int j=1;j<=half;++j) {
                int a=j*k%p; term[j][k]=2*cos[std::min(a,p-a)];
            }
        }
    }
    U rotate(U a,int j) const {return ((a<<j)&all)|(a>>(p-j));}
    static U choose(int n,int k) {
        U v=1;for(int i=0;i<std::min(k,n-k);++i) v=v*(n-i)/(i+1);return v;
    }
    struct Bound {int k;I limit;};
    void fillings(U anchor,int run,std::array<I,32> limits) {
        std::vector<int> free;
        for(int j=2;j<=half;++j) if(!(anchor&bit(j))) free.push_back(j);
        int n=free.size(),a=n/2,b=n-a;
        need(n%2==0,"unbalanced signs outside split");
        counts[run].assigned+=choose(n,n/2);
        std::vector<Bound> order;
        for(int k=1;k<=half;++k) order.push_back({k,limits[k]});
        std::sort(order.begin(),order.end(),[](auto x,auto y){return x.limit<y.limit;});
        struct Half {U sites=0;std::array<I,32> sums{};};
        auto make=[&](int start,int width) {
            std::vector<std::vector<Half>> bins(width+1);
            std::vector<Half> work(bit(width));
            for(int j=0;j<width;++j) for(int u=0;u<half;++u)
                work[0].sums[u]-=term[free[start+j]][order[u].k];
            for(U s=0;s<work.size();++s) {
                if(s) {
                    int j=__builtin_ctzll(s);
                    const Half& prev=work[s&(s-1)];
                    int site=free[start+j];
                    work[s].sites=prev.sites|bit(site)|bit(p-site);
                    for(int u=0;u<half;++u) work[s].sums[u]=prev.sums[u]+2*term[site][order[u].k];
                }
                bins[wt(s)].push_back(work[s]);
            }
            return bins;
        };
        auto left=make(0,a),right=make(a,b);
        for(int l=0;l<=a;++l) {
            if(n/2-l<0 || n/2-l>b) continue;
            for(const Half& x:left[l]) for(const Half& y:right[n/2-l]) {
                int i=0;
                while(i<half && std::abs(x.sums[i]+y.sums[i]-scale)<=order[i].limit) ++i;
                if(i!=half) continue;
                ++counts[run].passing;
                // Anchor digit 0 is a majority, digit 1 is deficient and occupies +1.
                std::cout<<"row "<<run<<' '<<anchor<<' '<<(x.sites|y.sites|bit(1))<<'\n';
            }
        }
    }
    void visit(U anchor,int run,const std::array<I,32>& amplitudes) {
        ++counts[run].anchors;
        constexpr I per_unit=scale*scale;
        std::array<I,32> limits{};
        for(int k=1;k<=half;++k) {
            I bound=3*std::max<I>(0,std::abs(amplitudes[k])-h)+sine_floor[k];
            I remainder=I(8)*(p+1)*per_unit-bound*bound;
            if(remainder<0) return;
            limits[k]=isqrt(remainder/3)+(p-h-2);
        }
        ++counts[run].power;
        if(fill) fillings(anchor,run,limits);
    }
    void generate(int pos,int count,int blocks,bool last,U word,std::array<I,32>& a) {
        if(blocks*2>maxruns || count<0 || count>half-pos) return;
        if(count==0) {
            if(tested++%shards==static_cast<unsigned>(shard)) visit(word,2*blocks,a);
            return;
        }
        generate(pos+1,count,blocks,false,word,a);
        int j=2*pos%p; j=std::min(j,p-j);
        for(int k=1;k<=half;++k) a[k]+=term[j][k];
        generate(pos+1,count-1,blocks+!last,true,word|bit(j)|bit(p-j),a);
        for(int k=1;k<=half;++k) a[k]-=term[j][k];
    }
    void run() {
        std::array<I,32> a{};
        generate(1,h/2,0,false,0,a);
        U expected=0;
        for(int r=1;r<=h/2 && 2*r<=maxruns;++r) {
            U size=choose(h/2-1,r-1)*choose(half-h/2,r);
            expected+=size;
            auto c=counts[2*r];
            if(shards==1) need(c.anchors==size,"anchor composition census");
            std::cout<<"runs "<<2*r<<" total "<<size<<" assigned_anchors "<<c.anchors<<" anchor_power "<<c.power
                     <<" balanced_words "<<c.assigned<<" possible_words "<<c.passing<<'\n';
        }
        need(tested==expected,"incorrect number of eligible anchors");
    }
};
int main(int argc,char** argv) {
    try {
        need(argc==4 || argc==6,"use PERIOD MAX_RUNS anchors|digits [SHARD TOTAL]");
        int p=std::stoi(argv[1]),r=std::stoi(argv[2]);
        need(p==5||p==11||p==17||p==53||p==59,"unsupported period");
        std::string mode=argv[3];
        need(mode=="anchors"||mode=="digits","unknown mode");
        int j=argc==6?std::stoi(argv[4]):0,total=argc==6?std::stoi(argv[5]):1;
        need(0<=j && j<total && r>=2 && r<=p,"invalid shard or scope");
        Search(p,r,mode=="digits",j,total).run();
    } catch(const std::exception& e) {std::cerr<<e.what()<<'\n';return 1;}
}
