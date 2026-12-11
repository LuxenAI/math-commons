// Bounded PSD pilot for all balanced words whose windings are even.
#include "real53_catalog.hpp"
#if defined(__GNUC__)
#pragma GCC diagnostic push
#pragma GCC diagnostic ignored "-Wreturn-type"
#endif
#define main even53_unused_unrestricted_main
#include "real53_all.cpp"
#undef main
#if defined(__GNUC__)
#pragma GCC diagnostic pop
#endif

#include <iomanip>
namespace even53 {
using unrestricted53::Mask;
using unrestricted53::require;
using I64 = std::int64_t;
constexpr int scale = 1<<24;
constexpr int cosine[80]={
    16777216,16764118,16724845,16659458,16568060,16450792,16307838,16139422,
    15945806,15727292,15484222,15216975,14925969,14611658,14274532,13915118,
    13533978,13131706,12708930,12266310,11804539,11324336,10826451,10311662,
    9780773,9234612,8674032,8099909,7513139,6914638,6305341,5686198,
    5058177,4422259,3779435,3130711,2477098,1819618,1159296,497165,
    -165743,-828392,-1489748,-2148778,-2804452,-3455748,-4101648,-4741144,
    -5373237,-5996940,-6611280,-7215297,-7808048,-8388608,-8956070,-9509548,
    -10048179,-10571120,-11077556,-11566695,-12037774,-12490058,-12922840,-13335445,
    -13727228,-14097577,-14445915,-14771697,-15074415,-15353596,-15608804,-15839641,
    -16045746,-16226798,-16382513,-16512649,-16617003,-16695411,-16747751,-16773941
};
constexpr int sine[80]={
    0,662811,1324587,1984295,2640904,3293390,3940734,4581925,
    5215961,5841854,6458625,7065312,7660967,8244661,8815481,9372537,
    9914959,10441900,10952538,11446074,11921738,12378788,12816510,13234221,
    13631268,14007031,14360924,14692394,15000924,15286032,15547272,15784237,
    15996556,16183900,16345973,16482525,16593341,16678248,16737115,16769848,
    16776397,16756752,16710943,16639042,16541162,16417454,16268112,16093369,
    15893499,15668813,15419661,15146434,14849558,14529495,14186747,13821847,
    13435367,13027909,12600109,12152635,11686187,11201492,10699307,10180417,
    9645631,9095785,8531736,7954367,7364577,6763289,6151440,5529987,
    4899900,4262161,3617768,2967726,2313051,1654764,993893,331470
};
constexpr int chunks=7, byte_values=256;
constexpr I64 upper2=I64(6*scale+25)*(6*scale+25);
constexpr I64 lower2=I64(6*scale-25)*(6*scale-25);
constexpr I64 emax2=I64(12*scale+25)*(12*scale+25);

Mask pack(int x,int y) {
    return std::uint32_t(x+scale) | (Mask(std::uint32_t(y+scale))<<32);
}
Mask term(int phase,bool subtract) {
    int x=phase%159;
    const bool conjugate=x>79;
    if(conjugate)x=159-x;
    int a=cosine[x],b=conjugate?-sine[x]:sine[x];
    return subtract?pack(-a,-b):pack(a,b);
}
int real(Mask z){return int(std::uint32_t(z));}
int imag(Mask z){return int(z>>32);}
I64 norm2(I64 x,I64 y){return x*x+y*y;}

// Rotations with phase 0 are the contributions of F. The other tables
// supply -omega E and -omega^2 E, one for each member of a conjugate pair.
struct Table {
    Mask chunk[chunks][byte_values]{};
    void init(int k,int phase) {
        for(int j=0;j<chunks;++j)for(int x=1;x<byte_values;++x){
            int i=8*j+__builtin_ctz(x);
            Mask next=i<53?term(3*i*k+phase,phase!=0):0;
            chunk[j][x]=chunk[j][x&(x-1)]+next;
        }
    }
    Mask eval(Mask f) const {
        return chunk[0][f&255]+chunk[1][(f>>8)&255]+chunk[2][(f>>16)&255]
             +chunk[3][(f>>24)&255]+chunk[4][(f>>32)&255]+chunk[5][(f>>40)&255]+chunk[6][f>>48];
    }
};
Table table[26][3];
void init(){
    for(int j=0;j<26;++j)for(int q=0;q<3;++q)table[j][q].init(j+1,53*q);
}
struct Mode {
    const Table* f;
    int x1,y1,x2,y2;
    I64 separation;
    Mode()=default;
    Mode(int k,Mask e):f(&table[k][0]) {
        Mask a=table[k][1].eval(e), b=table[k][2].eval(e);
        x1=real(a)-35*scale;y1=imag(a)-35*scale;
        x2=real(b)-35*scale;y2=imag(b)-35*scale;
        separation=norm2(x1-x2,y1-y2);
    }
    I64 peak(Mask v)const{
        Mask x=f->eval(v);int a=real(x),b=imag(x);
        return std::max(norm2(a+x1,b+y1),norm2(a+x2,b+y2));
    }
};
struct Stats {
    Mask inputs=0,e_pass=0,kernel=0,balanced=0,certified=0,uncertain=0,mode_pairs=0;
    std::array<Mask,27> support{};
};
struct Search {
    Stats counts[2];
    bool show=false;
    std::ostream* journal=nullptr;
    void scan(Mask e, Stats& st) {
        require(!(e&~unrestricted53::ring) && unrestricted53::weight(e)==17,"invalid 17-set");
        ++st.inputs;
        std::array<Mode,26> mode;
        for(int k=0;k<26;++k){
            mode[k]=Mode(k,e);
            if(mode[k].separation>emax2) return;
        }
        ++st.e_pass;
        std::sort(mode.begin(),mode.end(),[](const Mode&a,const Mode&b){return a.separation>b.separation;});
        unrestricted53::Kernel kernel(e);
        unsigned size=1u<<kernel.dim;
        require(kernel.dim>=9,"disjointness rank");
        st.kernel+=size;
        Mask basis[64]={};
        for(unsigned i=1;i<64;++i)basis[i]=basis[i-1]^kernel.basis[__builtin_ctz(i)];
        Mask high=0;
        for(unsigned i=0;i<size/64;++i) {
            if(i) high^=kernel.basis[6+__builtin_ctz(i)];
            Mask words[64];unsigned active=0;
            for(Mask low:basis){
                Mask f=high^low;words[active]=f;active+=unrestricted53::weight(f)==18;
            }
            st.balanced+=active;
            for(const Mode& m:mode) {
                if(!active)break;
                st.mode_pairs+=active;
                unsigned kept=0;
                for(unsigned j=0;j<active;++j) {
                    Mask f=words[j];words[kept]=f;kept+=m.peak(f)<=upper2;
                }
                active=kept;
            }
            for(unsigned j=0;j<active;++j) {
                Mask f=words[j];bool settled=true;
                for(const Mode& m:mode)if(m.peak(f)>lower2){settled=false;break;}
                if(settled)++st.certified;else ++st.uncertain;
                int skew=0;
                for(int k=1;k<=26;++k){
                    int d=unrestricted53::weight(f&unrestricted53::rotate(e,k))
                         -unrestricted53::weight(e&unrestricted53::rotate(f,k));
                    require(!(d%2),"word has odd winding");
                    skew+=d!=0;
                }
                ++st.support[skew];
                if(journal)*journal<<"word "<<e<<' '<<f<<' '<<skew<<' '<<int(settled)<<'\n';
                if(show)std::cout<<(settled?"pass ":"boundary ")<<e<<' '<<f<<' '<<skew<<'\n';
            }
        }
    }
    void sample(Mask e){scan(e,counts[unrestricted53::has_reflection(e)]);}
};
Mask sample_reflected(std::mt19937_64& r) {
    Mask half=0,e=1;
    for(int i=18;i<26;++i){
        std::uniform_int_distribution<int> pick(0,i);unsigned j=pick(r);
        if(half&(Mask{1}<<j))j=i;
        half|=Mask{1}<<j;e|=(Mask{1}<<(j+1))|(Mask{1}<<(52-j));
    }
    return e;
}
void report(const char* name,const Stats& s) {
    std::cerr<<name<<" inputs "<<s.inputs<<" E_pass "<<s.e_pass<<" kernel_after_E "<<s.kernel
        <<" balanced_after_E "<<s.balanced<<" mode_pairs "<<s.mode_pairs<<" certified "<<s.certified
        <<" uncertain "<<s.uncertain<<" skew_lags";
    for(unsigned i=0;i<s.support.size();++i)if(s.support[i])std::cerr<<' '<<i<<':'<<s.support[i];
    std::cerr<<'\n';
}
int run(int argc,char**argv) {
    init();Search s;
    if(argc>=2 && std::string(argv[1])=="--scan") {
        const std::array<const char*,9> names={"inputs","symmetric_skipped","E_pass","kernel","balanced",
                                              "paired_probes","certified","boundary","zero_winding"};
        return real53_catalog::scan(argc,argv,"even-windings-psd-v1",names,
            [&](Mask e,int stabilizer,std::array<Mask,9>& counters,std::ostream& rows){
                ++counters[0];
                if(stabilizer%2==0) {++counters[1];return;}
                Stats item;
                s.journal=&rows;
                s.scan(e,item);
                counters[2]+=item.e_pass;counters[3]+=item.kernel;counters[4]+=item.balanced;
                counters[5]+=item.mode_pairs;counters[6]+=item.certified;counters[7]+=item.uncertain;
                counters[8]+=item.support[0];
            });
    }
    if(argc>1 && std::string(argv[argc-1])=="--show"){s.show=true;--argc;}
    auto start=std::chrono::steady_clock::now();
    if(argc==3 && std::string(argv[1])=="--mask")s.sample(unrestricted53::decimal(argv[2]));
    else if(argc==4 && (std::string(argv[1])=="--pilot" || std::string(argv[1])=="--reflected")) {
        bool reflected=std::string(argv[1])=="--reflected";
        Mask count=unrestricted53::decimal(argv[2]);require(count<=(reflected?256:500000),"pilot limit");
        std::mt19937_64 r(unrestricted53::decimal(argv[3]));
        for(Mask i=0;i<count;++i)s.sample(reflected?sample_reflected(r):unrestricted53::random_set(r));
    }else{std::cerr<<"even-windings53 --mask E | --pilot COUNT SEED | --reflected COUNT SEED [--show] | --scan [orbit options]\n";return 2;}
    report("asymmetric",s.counts[0]);report("reflection",s.counts[1]);
    std::cerr<<"seconds "<<std::chrono::duration<double>(std::chrono::steady_clock::now()-start).count()<<'\n';
    return 0;
}
}
int main(int argc,char**argv){
    try{return even53::run(argc,argv);}catch(const std::exception& e){std::cerr<<e.what()<<'\n';return 2;}
}
