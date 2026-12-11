// Proper-subfield reduced energies of balanced, asymmetric, real words at 53.
// Build: c++ -std=c++17 -O3 -Wall -Wextra real53_subfield.cpp -o /tmp/real53
#include "real53_catalog.hpp"
#include <tuple>

namespace subfield {
constexpr const char* names[]={"zero","one","f4","f8192"};
struct Hit {
    Word e,f,q;
    int field;
    bool operator<(const Hit& b) const {return std::tie(e,f,q,field)<std::tie(b.e,b.f,b.q,b.field);}
    bool operator==(const Hit& b) const {return std::tie(e,f,q,field)==std::tie(b.e,b.f,b.q,b.field);}
};
void emit(std::ostream& out,const Hit& h) {
    out<<"word "<<h.e<<' '<<h.f<<" phase "<<names[h.field]<<" Q "<<h.q<<'\n';
}
struct Counts {
    Word asymmetric=0,linear[2]{},real_words=0,fields[4]{};
};
// Two right-hand sides use the same pivots. The two live bits refer to
// sigma(Q)+Q equal to 0 or 1 at a primitive root, respectively.
struct TwoSystems {
    Row piv[variables]{};
    unsigned live=3;
    bool add(Row a) {
        while(a&vars) {
            int i=__builtin_ctz(a);
            if(!piv[i]) {piv[i]=a;return true;}
            a^=piv[i];
        }
        live&=~(a>>variables);
        return live!=0;
    }
    Row solve(Row free,int branch) const {
        Row x=free;
        for(int i=variables-1;i>=0;--i) if(piv[i]) {
            unsigned b=__builtin_parity(piv[i]&x);
            if(branch>=0) b^=(piv[i]>>(variables+branch))&1;
            x|=b<<i;
        }
        return x;
    }
};
Word square_positions() {
    Word x=0; for(int i=1;i<p;++i) x|=Word{1}<<(i*i%p);return x;
}
const Word sq=square_positions();
// In the odd-augmentation lift, 0 is J and 1 is the delta at 0. Fixed
// points of k -> 4k have constant coefficients on each square/nonsquare
// orbit modulo signs. The two remaining F4 lifts are 1+QR and 1+NQR.
int degree_class(Word q,int branch) {
    if(branch==0) return q==ring?0:(q==1?1:3);
    return (q==(sq|1) || q==(ring^sq))?2:-1;
}
bool reflected(Word e) {
    int sum=0;
    for(Word bits=e;bits;bits&=bits-1) sum+=least(bits);
    // 17*25 == 1 mod 53. A reflection center must equal the centroid.
    return shift(reverse(e),(2*25*sum)%p)==e;
}
void scan_word(Word e,Counts& counts,std::vector<Hit>& hits,bool redundant=false) {
    ++counts.asymmetric;
    Word er=reverse(e),a=conv(e,er),a2=double_indices(a);
    TwoSystems sys;
    // Integer reality and the weights give absolute trace zero. Only F2
    // elements of F4 have trace zero. The extra branch is for controls.
    sys.live=redundant?3:1;
    for(Word z=e;z;z&=z-1) sys.add(neighbors(e,er,least(z))&vars);
    auto coef=[=](int k){return neighbors(a,a,k)^neighbors(a2,a2,(27*k)%p);};
    for(int j=0;j<13;++j) {
        int k=fixed.h[j],l=fixed.uh[j];
        unsigned c=((a>>k)^(a>>l))&1;
        Row r=((coef(k)^coef(l))&vars)|(rhs<<(1-c));
        if(!sys.add(r)) return;
    }
    std::array<Row,variables> basis{};
    int dim=0;
    for(int i=0;i<variables;++i)
        if(!sys.piv[i]) basis[dim++]=sys.solve(Row{1}<<i,-1);
    for(int branch=0;branch<2;++branch) if(sys.live&(1u<<branch)) {
        Row r=sys.solve(0,branch);
        counts.linear[branch]+=Row{1}<<dim;
        for(Row j=0;j<(Row{1}<<dim);++j) {
            if(j) r^=basis[__builtin_ctz(j)];
            Word f=get_f(e,r);
            if(pop(f)!=18 || !real(e,f)) continue;
            ++counts.real_words;
            Word fr=reverse(f),q=a^conv(e,fr)^conv(f,fr);
            int field=degree_class(q,branch);
            if(field<0) continue;
            Word g=ring^e^f;
            hits.push_back({e,std::min(f,g),q,field});
            ++counts.fields[field];
        }
    }
}
int direct_class(Word q) {
    bool fixed13=true,fixed2=true;
    for(int k=1;k<p;++k) {
        fixed13 &= (((q>>k)^(q>>(23*k%p)))&1)==0;
        fixed2 &= (((q>>k)^(q>>(4*k%p)))&1)==0;
    }
    if(q==ring)return 0;
    if(q==1)return 1;
    if(fixed2)return 2;
    return fixed13?3:-1;
}
// Independent oracle for a reflected E centered at 0. Real E=bar(E)
// forces F=bar(F) at zeta and therefore coefficientwise (equal sums).
std::vector<Hit> symmetric_oracle(Word e) {
    check((e&1) && e==reverse(e),"positive control E is not symmetric");
    std::array<Word,18> pairs{};
    int n=0;
    for(int i=1;i<=half;++i) if(!((e>>i)&1)) {
        check(n<18,"too many pairs");pairs[n++]=(Word{1}<<i)|(Word{1}<<(p-i));
    }
    check(n==18,"unexpected number of pairs");
    std::vector<Hit> got;
    for(unsigned mask=0;mask<(1u<<17);++mask) if(pop(mask)==9) {
        Word f=0;for(unsigned v=mask;v;v&=v-1) f|=pairs[least(v)];
        // Literal coefficient counts modulo 2 at each shift.
        Word q=0;
        for(int s=0;s<p;++s) {
            int c=pop(e&shift(e,s))+pop(e&shift(f,s))+pop(f&shift(f,s));
            q|=Word(c%2)<<s;
        }
        int field=direct_class(q);
        if(field>=0) got.push_back({e,std::min(f,ring^e^f),q,field});
    }
    std::sort(got.begin(),got.end());return got;
}
const std::array<const char*,8> labels={"asymmetric","linear13","linear_trace_one",
    "balanced_real_before_f4_check","zero","one","f4","f8192"};
void report(const Counts& n){
    std::cerr<<" asymmetric "<<n.asymmetric<<" linear13 "<<n.linear[0]<<" linear_trace_one "<<n.linear[1]
             <<" balanced_real_before_f4_check "<<n.real_words;
    for(int i=0;i<4;++i)std::cerr<<' '<<names[i]<<' '<<n.fields[i];
}
int run(int argc,char** argv) {
    check(argc>=2,"expected --mask E | --stdin | --selftest | --scan");
    std::string op=argv[1];Counts counts;std::vector<Hit> hits;
    if(op=="--scan") {
        return real53_catalog::scan(argc,argv,"real53-proper-subfield-v1",labels,
            [&](Word e,int stab,std::array<Word,8>& sum,std::ostream& out){
                if(stab%2==0)return;
                Counts single;scan_word(e,single,hits);
                sum[0]+=single.asymmetric;sum[1]+=single.linear[0];sum[2]+=single.linear[1];
                sum[3]+=single.real_words;
                for(int i=0;i<4;++i)sum[4+i]+=single.fields[i];
                for(const auto& h:hits)emit(out,h);
                hits.clear();
            });
    }
    if(op=="--selftest") {
        std::array<int,4> found{};
        for(Word e:{7424453650694551ULL,246847664832961ULL,1805403472008601ULL}) {
            if(e!=reverse(e)){
                for(int s=1;s<p;++s) if(shift(e,s)==reverse(shift(e,s))){e=shift(e,s);break;}
            }
            auto expected=symmetric_oracle(e);hits.clear();scan_word(e,counts,hits);
            std::sort(hits.begin(),hits.end());
            check(hits==expected,"reflected control differs from direct integer oracle");
            auto fast=hits;hits.clear();scan_word(e,counts,hits,true);
            std::sort(hits.begin(),hits.end());
            check(hits==fast,"redundant second RHS changed a reflected answer");
            for(const Hit& h:hits) ++found[h.field];
        }
        for(int i=0;i<4;++i) std::cout<<names[i]<<' '<<found[i]<<'\n';
        check(found[0]>0 && found[1]>0 && found[2]==0 && found[3]>0,"missing positive controls");
        for(Word q:{sq|1,ring^sq})check(direct_class(q)==2 && degree_class(q,1)==2,
                                        "positive synthetic F4 energy control");
        for(Word e:{4235657058781184ULL,5390356364828696ULL}) {
            check(!reflected(e),"asymmetric control has a reflection");
            Counts fresh;hits.clear();scan_word(e,fresh,hits,true);
            check(hits.empty() && fresh.linear[0]==1,"asymmetric integer negative control");
        }
        return 0;
    }
    auto process=[&](Word e){
        check(valid_e(e),"unsigned 17-bit subset of 0..52 required");
        if(!reflected(e)) scan_word(e,counts,hits);
        for(auto h:hits)emit(std::cout,h);
        hits.clear();
    };
    if(op=="--mask" && argc==3) process(number(argv[2]));
    else if(op=="--stdin" && argc==2) {
        std::string s;while(std::cin>>s)process(number(s));
        check(std::cin.eof(),"failed to read input");
    } else if(op=="--pilot" && argc==4) {
        std::mt19937_64 rng(number(argv[3]));
        Word n=number(argv[2]);check(n<=1000000,"pilot limited to one million masks");
        for(Word i=0;i<n;++i)process(random_e(rng));
    } else throw std::runtime_error("unsupported options");
    report(counts);std::cerr<<'\n';
    return 0;
}
}
int main(int argc,char** argv) {
    try{return subfield::run(argc,argv);}
    catch(const std::exception& e){std::cerr<<"error: "<<e.what()<<'\n';return 2;}
}
