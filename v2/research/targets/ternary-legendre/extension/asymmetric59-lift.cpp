// Enumerate all norm-one phases for a fixed signed missing-letter mask.
#include <algorithm>
#include <array>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <stdexcept>
#include <string>
#include <vector>
#if defined(__aarch64__) && defined(__ARM_FEATURE_CRYPTO)
#include <arm_neon.h>
#elif defined(__PCLMUL__)
#include <wmmintrin.h>
#endif

using U=std::uint64_t;
struct Word {
    U a=0,b=0;
    Word operator^(Word z) const {return {a^z.a,b^z.b};}
};
void require(bool condition,const char* text) {if(!condition) throw std::runtime_error(text);}
U bit(int n) {return U{1}<<n;}
int weight(U x) {return __builtin_popcountll(x);}
Word read_word(std::istream& stream) {Word w;stream>>w.a>>w.b;return w;}
U unpack(U value,const std::vector<int>& free) {
    U res=0;
    while(value){int k=__builtin_ctzll(value);res|=bit(free.at(k));value&=value-1;}
    return res;
}
struct Search {
    int p,zero,degree,nfree,kernel_rank;
    U order,feedback,all,freemask;
    Word x,y,base;
    std::array<int,3> remaining{};
    std::vector<int> free;
    std::vector<Word> options;
    // Each table converts eleven phase coordinates at once to a candidate and syndrome.
    static constexpr int width=11;
    std::array<std::array<Word,1<<width>,6> tables{};
    std::array<U,6> digits{};
    U phases=0,consistent=0,raw=0,balanced=0,exact=0;
    U inverse_generator=0;
    std::array<Word,59> cyclic_columns{};
    std::array<U,64> low_forms{},high_forms{};
    int nsyndrome=0;

    explicit Search(std::istream& in) {
        in>>p>>zero>>degree>>order>>feedback;
        require((p==11||p==59) && degree==p-1 && (zero==0||zero==1),"bad period or phase input");
        require(order==bit(degree/2)+1 && feedback<bit(degree),"invalid field order");
        all=bit(p)-1;
        x=read_word(in);y=read_word(in);
        for(int& count: remaining)in>>count;
        in>>nfree;require(0<nfree && nfree<p,"bad free-site count");
        freemask=bit(nfree)-1;
        U used=0;
        for(int k=0;k<nfree;k++){
            int j=-1;in>>j;require(j>=0 && j<p && !(used&bit(j)),"bad free position");
            free.push_back(j);used|=bit(j);
        }
        require((x.a|x.b)==(all^used) && (y.a|y.b)==(all^used) && ((x.a^y.a)|(x.b^y.b))==(all^used),"fixed root domains");
        require(remaining[0]+remaining[1]+remaining[2]==nfree,"bad remaining counts");
        base=read_word(in);
        std::array<Word,58> columns{};
        for(int i=0;i<degree;i++)columns[i]=read_word(in);
        for(int block=0;block<6;block++){
            int bits=std::clamp(degree-block*width,0,width);
            digits[block]=bit(bits)-1;
            for(int i=1;i<(1<<bits);i++){
                int j=__builtin_ctz(static_cast<unsigned>(i));
                tables[block][i]=tables[block][i&(i-1)]^columns[block*width+j];
            }
        }
        in>>kernel_rank;require(kernel_rank>=0 && kernel_rank<=16,"unexpected kernel size");
        options.push_back({});
        for(int i=0;i<kernel_rank;i++){
            Word w=read_word(in);
            require((w.a|w.b)<=freemask,"out-of-range kernel");
            for(int j=0;j<(1<<i);j++)options.push_back(options[j]^w);
        }
        require(bool(in),"incomplete lift packet");
        in>>std::ws;
        if(in.peek()!=std::char_traits<char>::eof()){
            in>>inverse_generator;
            require(inverse_generator>0 && inverse_generator<=all,"invalid cyclic generator");
            Word sum{};
            for(int j=0;j<p;j++){
                cyclic_columns[j]=read_word(in);sum=sum^cyclic_columns[j];
                for(int i=0;i<64;i++){
                    if((cyclic_columns[j].a>>i)&1)low_forms[i]|=bit(j);
                    if((cyclic_columns[j].b>>i)&1)high_forms[i]|=bit(j);
                }
            }
            require(bool(in) && !sum.a && !sum.b,"inconsistent redundant basis");
            for(int i=nfree;i<64;i++)if(low_forms[i]||((base.a>>i)&1))nsyndrome=i-nfree+1;
            std::string extra;require(!(in>>extra),"trailing packet fields");
        }
    }
    U rotate(U word,int k) const {return ((word<<k)&all)|(word>>(p-k));}
    bool verifies(Word u,Word v) const {
        auto masks=[&](Word w) {return std::array<U,3>{w.a&~w.b,w.b&~w.a,w.a&w.b};};
        auto a=masks(u),b=masks(v);
        for(int lag=1;lag<p;lag++){
            int equal=0,plus=0;
            for(int j=0;j<3;j++){
                equal+=weight(rotate(a[j],lag)&a[j])+weight(rotate(b[j],lag)&b[j]);
                plus+=weight(rotate(a[j],lag)&a[(j+1)%3])+weight(rotate(b[j],lag)&b[(j+1)%3]);
            }
            if(equal!=2*((p+1)/3)-2 || plus!=2*((p+1)/3))return false;
        }
        return true;
    }
    void physical(Word w) {
        ++raw;
        if(weight(w.a&~w.b)!=remaining[0]||weight(w.b&~w.a)!=remaining[1])return;
        ++balanced;
        Word t{unpack(w.a,free),unpack(w.b,free)};
        if(verifies(x^t,y^t)){
            ++exact;
            std::cout<<"pair "<<(x.a^t.a)<<' '<<(x.b^t.b)<<' '<<(y.a^t.a)<<' '<<(y.b^t.b)<<'\n';
        }
    }
    void examine(Word candidate) {
        if(candidate.a>>nfree)return;
        ++consistent;
        for(auto v:options){
            Word w=candidate^v;
            if((w.a|w.b)!=freemask)continue;
            physical(w);
        }
    }
    U polynomial_product(U a,U b) const {
#if defined(__aarch64__) && defined(__ARM_FEATURE_CRYPTO)
        uint64x2_t product=vreinterpretq_u64_p128(vmull_p64(a,b));
        U lo=vgetq_lane_u64(product,0),hi=vgetq_lane_u64(product,1);
#elif defined(__PCLMUL__)
        __m128i product=_mm_clmulepi64_si128(_mm_set_epi64x(0,a),_mm_set_epi64x(0,b),0);
        U lo=static_cast<U>(_mm_cvtsi128_si64(product));
        U hi=static_cast<U>(_mm_cvtsi128_si64(_mm_srli_si128(product,8)));
#else
        U res=0;
        while(b){int k=__builtin_ctzll(b);res^=rotate(a,k);b&=b-1;}
        return res;
#endif
#if (defined(__aarch64__) && defined(__ARM_FEATURE_CRYPTO)) || defined(__PCLMUL__)
        return (lo^(lo>>p)^(hi<<(64-p)))&all;
#endif
    }
    U functional(U inverse,U form,U offset,int i) const {
        return polynomial_product(inverse,form)^(((offset>>i)&1)?all:0);
    }
    Word point(U inverse,int lag) const {
        Word value=base;
        while(inverse){
            int j=__builtin_ctzll(inverse);
            value=value^cyclic_columns[(p+lag-j)%p];
            inverse&=inverse-1;
        }
        return value;
    }
    void coset(U inverse) {
        U ok=all;
        for(int i=nfree;i<nfree+nsyndrome && ok;i++)
            ok&=~functional(inverse,low_forms[i],base.a,i);
        consistent+=weight(ok);
        if(!ok)return;
        // Each bit follows one phase in the order-p subgroup. A null-space choice
        // is viable exactly when both free digit planes never vanish together.
        std::array<U,256> alive{};
        require(options.size()<=alive.size(),"too many kernel choices for cyclic mode");
        std::fill_n(alive.begin(),options.size(),ok);
        for(int j=0;j<nfree && ok;j++){
            U a=functional(inverse,low_forms[j],base.a,j);
            U b=functional(inverse,high_forms[j],base.b,j);
            std::array<U,4> valid{a|b,~a|b,a|~b,~a|~b};
            ok=0;
            for(std::size_t i=0;i<options.size();i++){
                unsigned d=((options[i].a>>j)&1)+2*((options[i].b>>j)&1);
                alive[i]&=valid[d];ok|=alive[i];
            }
        }
        for(std::size_t i=0;i<options.size();i++){
            U phases_here=alive[i];
            while(phases_here){
                int j=__builtin_ctzll(phases_here);phases_here&=phases_here-1;
                Word word=point(inverse,j)^options[i];
                require((word.a|word.b)==freemask,"cyclic and point evaluations disagree");
                physical(word);
            }
        }
    }
    void run_cyclic(U limit){
        require(inverse_generator!=0,"missing cyclic packet section");
        if(zero){examine(base);phases=1;return;}
        require(order%p==0,"missing root subgroup");
        U inverse=1,cosets=std::min(order/static_cast<U>(p),limit);
        for(U i=0;i<cosets;i++){
            coset(inverse);
            inverse=polynomial_product(inverse,inverse_generator);
            phases+=p;
        }
        if(phases==order){
            // A cyclic binary representation of a monomial may differ by J.
            require(weight(inverse)==1||weight(inverse^all)==1,"coset traversal did not close");
        }
    }
    U advance(U phase) const {
        U high=phase>>(degree-1);
        return ((phase<<1)&(bit(degree)-1))^(feedback&(U{0}-high));
    }
    void run(U limit) {
        if(zero){examine(base);phases=1;return;}
        U phase=1;
        const U max=std::min(order,limit);
        for(U i=0;i<max;i++){
            Word value=base;
            U blocks=phase;
            for(int j=0;j<6;j++){value=value^tables[j][blocks&digits[j]];blocks>>=width;}
            examine(value);phase=advance(phase);++phases;
        }
        if(phases==order)require(phase==1,"orbit did not close");
    }
};
int main(int argc,char** argv){
    try{
        require(argc>=2 && argc<=4,"use PACKET [PHASE_LIMIT] or PACKET --cyclic [COSET_LIMIT]");
        std::ifstream in(argv[1]);require(bool(in),"packet not found");
        Search search(in);
        if(argc>=3 && std::string(argv[2])=="--cyclic")search.run_cyclic(argc==4?std::stoull(argv[3]):search.order);
        else{
            require(argc<=3,"unknown mode");
            search.run(argc==3?std::stoull(argv[2]):search.order);
        }
        std::cout<<"complete "<<search.p<<" phases "<<search.phases<<" expected "<<(search.zero?1:search.order)
                 <<" kernel "<<search.options.size()<<" consistent "<<search.consistent
                 <<" nonzero "<<search.raw<<" balanced "<<search.balanced<<" exact "<<search.exact<<'\n';
    }catch(const std::exception& e){std::cerr<<e.what()<<'\n';return 1;}
}
