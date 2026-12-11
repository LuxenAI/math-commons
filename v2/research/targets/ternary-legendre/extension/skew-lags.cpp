// Exact fixed-class scan for at most one undirected nonreal lag at length 53.
// Include the shared core first, before renaming the standalone word solver.
#include "real53_catalog.hpp"
// The imported standalone main relies on the C++ implicit return from main.
// Its renamed copy is never called here.
#if defined(__GNUC__)
#pragma GCC diagnostic push
#pragma GCC diagnostic ignored "-Wreturn-type"
#endif
#define main unrestricted53_standalone
#include "real53_all.cpp"
#undef main
#if defined(__GNUC__)
#pragma GCC diagnostic pop
#endif

#include <tuple>

namespace skew53 {
using unrestricted53::Mask;
using unrestricted53::weight;
using unrestricted53::require;
using unrestricted53::length;
using unrestricted53::Kernel;
using unrestricted53::Differences;
using Record=std::tuple<Mask,int,int>;
using Counts=std::array<Word,7>;
constexpr std::array<const char*,7> names={
    "inputs","symmetric_skipped","linear","balanced","zero","single","single_peak_eligible"
};
// D(s) = #(E -> F at +s) - #(F -> E at +s).
int skew(const Differences& d, Mask f, int lag) {
    return weight(f&d.positive[lag])-weight(f&d.negative[lag]);
}
struct Scan {
    Counts count{};
    std::ostream* out=nullptr;
    std::vector<Record>* record=nullptr;

    void finish(Mask e, Mask f, int t, int a) {
        require(!(a%2),"binary reality failed");
        ++count[t ? 5 : 4];
        if(t && std::abs(a)<=10) ++count[6];
        if(out) *out<<"word "<<e<<' '<<f<<' '<<t<<' '<<a<<'\n';
        if(record) record->emplace_back(f,t,a);
    }
    void visit(Mask e) {
        require(!(e&~unrestricted53::ring) && weight(e)==17,"invalid 17-set");
        ++count[0];
        if(unrestricted53::has_reflection(e)) { ++count[1];return; }
        Kernel k(e);
        require(k.dim>=9,"unexpected disjointness rank");
        const unsigned states=1u<<k.dim;
        count[2]+=states;
        Differences d(e);
        std::array<Mask,64> body{};
        for(unsigned i=1;i<body.size();++i) body[i]=body[i-1]^k.basis[__builtin_ctz(i)];
        Mask high=0;
        for(unsigned block=0;block<states/body.size();++block) {
            if(block) high^=k.basis[6+__builtin_ctz(block)];
            std::array<Mask,64> clean, used;
            unsigned nc=0,nu=0;
            for(Mask low:body) {
                const Mask f=low^high;
                clean[nc]=f;nc+=weight(f)==18;
            }
            count[3]+=nc;
            // Keep disjoint buckets for zero or one disagreement. A rejected
            // slot is overwritten before it can become active.
            constexpr int early=7;
            for(int s=0;s<early;++s) {
                unsigned keep=0;
                for(unsigned i=0;i<nu;++i) {
                    Mask f=used[i];used[keep]=f;keep+=skew(d,f,s)==0;
                }
                nu=keep;keep=0;
                for(unsigned i=0;i<nc;++i) {
                    Mask f=clean[i];bool equal=skew(d,f,s)==0;
                    clean[keep]=f;keep+=equal;
                    used[nu]=f;nu+=!equal;
                }
                nc=keep;
            }
            for(unsigned i=0;i<nu;++i) {
                Mask f=used[i];if(!d.real(f,early)) continue;
                for(int s=0;s<early;++s) {
                    int a=skew(d,f,s);if(a) {finish(e,f,s+1,a);break;}
                }
            }
            for(unsigned i=0;i<nc;++i) {
                Mask f=clean[i];int t=0,a=0;
                for(int s=early;s<26;++s) {
                    int diff=skew(d,f,s);if(!diff) continue;
                    if(t) {t=-1;break;} t=s+1;a=diff;
                }
                if(t>=0) finish(e,f,t,a);
            }
        }
    }
};

// Every one of the 2^25 raw T masks is visited, using literal column creation
// and direct ternary transition counts instead of disjointness elimination.
std::vector<Record> reference(Mask e) {
    std::array<Mask,25> columns{};
    for(int l=1;l<=25;++l)for(int j=0;j<length;++j)
        if(((e>>((j+l)%length))^(e>>((j+length-l)%length)))&1)
            columns[l-1]|=Mask{1}<<j;
    std::vector<Record> results;
    Mask f=0;
    for(unsigned i=0;i<(1u<<25);++i){
        if(i)f^=columns[__builtin_ctz(i)];
        if((f&e) || weight(f)!=18)continue;
        std::array<int,length> digits{};
        for(int j=0;j<length;++j) digits[j]=(e>>j)&1 ? 0 : ((f>>j)&1 ? 1 : 2);
        int t=0,a=0;
        for(int s=1;s<=26;++s){
            int plus=0,minus=0;
            for(int j=0;j<length;++j){
                int v=(digits[(j+s)%length]-digits[j]+3)%3;
                plus+=v==1;minus+=v==2;
            }
            int d=plus-minus;
            require(d%3==0,"direct winding not integral");
            if(!d)continue;
            if(t){t=-1;break;}t=s;a=d/3;
        }
        if(t>=0)results.emplace_back(f,t,a);
    }
    std::sort(results.begin(),results.end());
    return results;
}
void selftest() {
    std::mt19937_64 rng(5317);
    for(Mask e:{Mask{4520253034857473ULL},Mask{319874132884998ULL},Mask{379338089137430ULL},
                unrestricted53::transform(4520253034857473ULL,7,23),unrestricted53::random_set(rng)}){
        auto literal=reference(e);
        Scan fast;std::vector<Record> computed;fast.record=&computed;fast.visit(e);
        std::sort(computed.begin(),computed.end());
        require(literal==computed,"literal complete Gray test disagrees");
        if(e==4520253034857473ULL)require(std::binary_search(computed.begin(),computed.end(),
            Record{335144947550684ULL,12,2}),"lost positive-skew witness");
        if(e==319874132884998ULL)require(std::binary_search(computed.begin(),computed.end(),
            Record{1205075302105256ULL,20,-2}),"lost negative-skew witness");
        if(e==379338089137430ULL)require(fast.count[4]==12,"lost real control");
        std::cout<<"control E "<<e<<" zero "<<fast.count[4]<<" single "<<fast.count[5]<<'\n';
    }
}

int run(int argc,char** argv) {
    if(argc==2 && std::string(argv[1])=="--selftest"){selftest();return 0;}
    if(argc>=2 && std::string(argv[1])=="--scan")
        return real53_catalog::scan(argc,argv,"single-skew-v1",names,
            [](Word e,int stabilizer,Counts& total,std::ostream& out) {
                Scan one;one.out=&out;one.visit(e);
                require(bool(one.count[1])==(stabilizer%2==0),"reflection disagreement");
                for(unsigned i=0;i<total.size();++i)total[i]+=one.count[i];
            });
    Scan run;
    if(argc>1 && std::string(argv[argc-1])=="--show"){run.out=&std::cout;--argc;}
    auto start=std::chrono::steady_clock::now();
    if(argc==3 && std::string(argv[1])=="--mask") run.visit(unrestricted53::decimal(argv[2]));
    else if(argc==2 && std::string(argv[1])=="--stdin") {
        std::string s;while(std::cin>>s)run.visit(unrestricted53::decimal(s));
        require(std::cin.eof(),"invalid mask stream");
    } else if(argc==4 && std::string(argv[1])=="--pilot") {
        auto n=unrestricted53::decimal(argv[2]);require(n<=10000000,"pilot limit exceeded");
        std::mt19937_64 rng(unrestricted53::decimal(argv[3]));
        for(Mask i=0;i<n;++i)run.visit(unrestricted53::random_set(rng));
    } else {std::cerr<<"skew-lags --selftest | --mask E | --stdin | --pilot COUNT SEED [--show] | --scan [orbit options]\n";return 2;}
    for(unsigned i=0;i<names.size();++i)std::cerr<<names[i]<<' '<<run.count[i]<<' ';
    std::cerr<<"seconds "<<std::chrono::duration<double>(std::chrono::steady_clock::now()-start).count()<<'\n';
    return 0;
}
}
int main(int argc,char** argv) {
    try{return skew53::run(argc,argv);}
    catch(const std::exception& e){std::cerr<<e.what()<<'\n';return 2;}
}
