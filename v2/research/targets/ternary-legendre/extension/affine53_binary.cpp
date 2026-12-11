// Fixed 17-class filter for the odd-energy affine-copy case at 53.
// Build: c++ -std=c++17 -O3 -Wall -Wextra affine53_binary.cpp -o /tmp/affine53_binary
// --mask E processes one unsigned decimal bit mask; bit j denotes position j.
// --stdin reads one decimal E per token. --show prints real weight-18 partitions
// and their final affine test. --pilot N SEED samples random weight-17 masks.
// --selftest compares with a direct complete Gray scan of 2^25 masks per E.
// No option launches an enumeration of all E.
#include <algorithm>
#include <array>
#include <chrono>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <exception>
#include <iostream>
#include <random>
#include <stdexcept>
#include <string>
#include <vector>

namespace {
using Word = std::uint64_t;
using Row = std::uint32_t;
constexpr int p=53, half=26, variables=25;
constexpr Word ring=(Word{1}<<p)-1;
constexpr Row half_mask=(Row{1}<<half)-1, vars=(Row{1}<<variables)-1, rhs=vars+1;
int pop(Word x) {return __builtin_popcountll(x);}
int least(Word x) {return __builtin_ctzll(x);}
void check(bool x,const char* s) {if(!x) throw std::runtime_error(s);}
Word shift(Word x,int n) {return ((x<<n)&ring)|(x>>(p-n));}
Word reverse(Word x) {
    Word y=x&1; x&=~Word{1};
    while(x) {int i=least(x);y|=Word{1}<<(p-i);x&=x-1;}
    return y;
}
Word conv(Word a,Word b) {
    Word out=0;
    while(a) {out^=shift(b,least(a)); a&=a-1;}
    return out;
}
// Pull back by multiplying the position by 2. Even input positions become
// positions 0..26 and odd ones become positions 27..52.
Word compress_even(Word x) {
    x&=0x5555555555555555ULL;
    x=(x|(x>>1))&0x3333333333333333ULL;
    x=(x|(x>>2))&0x0f0f0f0f0f0f0f0fULL;
    x=(x|(x>>4))&0x00ff00ff00ff00ffULL;
    x=(x|(x>>8))&0x0000ffff0000ffffULL;
    return (x|(x>>16))&0xffffffffULL;
}
Word double_indices(Word a) {return compress_even(a)|(compress_even(a>>1)<<27);}
// Bit i-1 is a[k+i] + a[k-i], for 1 <= i <= 26. k ranges from 0 to 52.
Row neighbors(Word a,Word ar,int k) {
    return Row((shift(a,(p-k)%p)^shift(ar,k))>>1)&half_mask;
}
struct Constants {
    std::array<int,13> h{}, uh{};
    Row zero_energy=0;
    Constants() {
        Word squares=0;
        for(int i=1;i<p;++i) squares|=Word{1}<<(i*i%p);
        zero_energy=Row(squares>>1)&half_mask;
        if(zero_energy & rhs) zero_energy^=half_mask;
        int v=1;
        for(int j=0;j<13;++j) {h[j]=v;uh[j]=23*v%p;v=2*v%p;}
    }
};
const Constants fixed;
struct System {
    std::array<Row,variables> piv{};
    bool add(Row a) {
        while(a&vars) {
            int i=__builtin_ctz(a);
            if(!piv[i]) {piv[i]=a; return true;}
            a^=piv[i];
        }
        return a==0;
    }
    Row solve(Row free,bool homogeneous) const {
        Row x=free;
        for(int i=variables-1;i>=0;--i) if(piv[i]) {
            const int bit=__builtin_parity(piv[i]&x)^int(!homogeneous && (piv[i]&rhs));
            x|=Row(bit)<<i;
        }
        return x;
    }
};
struct Stats {
    Word inputs=0, consistent=0, linear=0, odd=0, weight=0, real=0, affine=0;
};
bool real(Word e,Word f) {
    for(int i=1;i<=half;++i)
        if(pop(e&shift(f,i))!=pop(f&shift(e,i))) return false;
    return true;
}
bool affine(Word e,Word f) {
    const Word g=ring^e^f;
    auto matches=[=](int s) {return pop(e&shift(e,s))+pop(f&shift(f,s))+pop(g&shift(g,s));};
    for(int j=0;j<13;++j) if(matches(fixed.h[j])+matches(fixed.uh[j])!=34) return false;
    return true;
}
Word get_f(Word e,Row r) {
    Word f=0;
    while(r) {int i=__builtin_ctz(r)+1;f^=shift(e,i)^shift(e,p-i);r&=r-1;}
    return f;
}
bool valid_e(Word e) {return !(e&~ring) && pop(e)==17;}

// t=F/E in F_(2^26) has a unique symmetric lift R with augmentation zero.
// Its variables are coefficients of Z^i+Z^-i. Interchanging F and G adds
// every basis vector, since E*(1+J)=E+J. Fix r_26=0. At a primitive root,
// Q=A*(1+t+t^2), A=E*Ebar. The invariant Q has equal binary coefficients
// at each h,23h. Equality in the field and in the full cyclic ring agree
// here since the difference has augmentation zero. Constant term 1 in the
// formula for Q denotes the multiplicative identity, not the all-ones list.
void filter(Word e, Stats& stats, bool show=false, std::vector<Row>* collected=nullptr) {
    check(valid_e(e),"E must have exactly 17 positions in 0..52");
    ++stats.inputs;
    const Word er=reverse(e), a=conv(e,er), a2=double_indices(a);
    System sys;
    for(Word z=e;z;z&=z-1)
        if(!sys.add(neighbors(e,er,least(z))&vars)) return;
    auto coef=[=](int k) {
        return neighbors(a,a,k)^neighbors(a2,a2,(k*27)%p);
    };
    for(int j=0;j<13;++j) {
        int k=fixed.h[j], l=fixed.uh[j];
        Row row=(coef(k)^coef(l))&vars;
        if(((a>>k)^(a>>l))&1) row|=rhs;
        if(!sys.add(row)) return;
    }
    ++stats.consistent;
    std::array<Row,variables> basis{};
    int dim=0;
    for(int i=0;i<variables;++i) if(!sys.piv[i]) basis[dim++]=sys.solve(Row{1}<<i,true);
    Row r=sys.solve(0,false);
    for(Row j=0;j<(Row{1}<<dim);++j) {
        if(j) r^=basis[__builtin_ctz(j)];
        ++stats.linear;
        if(collected) collected->push_back(r);
        if(r==fixed.zero_energy) continue;
        ++stats.odd;
        Word f=get_f(e,r);
        if(pop(f)!=18) continue;
        ++stats.weight;
        if(!real(e,f)) continue;
        ++stats.real;
        bool works=affine(e,f);
        stats.affine+=works;
        if(show) std::cout<<"E "<<e<<" F "<<f<<" affine "<<works<<'\n';
    }
}

// Independent literal ring implementation for the small controls.
Word literal_product(Word a,Word b) {
    Word z=0;
    for(int i=0;i<p;++i) for(int j=0;j<p;++j)
        if(((a>>i)&(b>>j)&1)!=0) z^=Word{1}<<((i+j)%p);
    return z;
}
Row defect(Word a) {
    Row r=0; int v=1;
    for(int i=0;i<13;++i) {
        r|=Row(((a>>v)^(a>>(23*v%p)))&1)<<i;v=2*v%p;
    }
    return r;
}
std::vector<Row> brute(Word e) {
    Word er=0;
    for(int j=0;j<p;++j) er|=((e>>j)&1)<<((p-j)%p);
    Word a=literal_product(e,er), f=0;
    Row residual=defect(a);
    std::array<Row,variables> synd{};
    std::array<Word,variables> columns{};
    for(int i=1;i<=variables;++i) {
        Word v=(Word{1}<<i)|(Word{1}<<(p-i));
        columns[i-1]=literal_product(e,v);
        synd[i-1]=defect(literal_product(a,v^literal_product(v,v)));
    }
    std::vector<Row> ans;
    for(Row j=0;j<(Row{1}<<variables);++j) {
        if(j) {int b=__builtin_ctz(j);f^=columns[b];residual^=synd[b];}
        if(!(f&e) && !residual) ans.push_back(j^(j>>1));
    }
    std::sort(ans.begin(),ans.end());
    return ans;
}
Word random_e(std::mt19937_64& rng) {
    Word e=0;
    // Floyd sampling: exactly 17 draws and no duplicates.
    for(int j=p-17;j<p;++j) {
        std::uniform_int_distribution<int> d(0,j);
        Word b=Word{1}<<d(rng);
        e|=(e&b)?Word{1}<<j:b;
    }
    return e;
}
void selftest() {
    std::mt19937_64 rng(53);
    Word e=1, f=0;
    for(int i=0;i<13;++i) {
        int a=fixed.h[i],b=fixed.uh[i];
        Word v=(Word{1}<<a)|(Word{1}<<(p-a));
        Word w=(Word{1}<<b)|(Word{1}<<(p-b));
        if(i<4) e|=v|w; else f|=v;
    }
    check(valid_e(e) && pop(f)==18 && !(e&f) && real(e,f),"symmetric positive control");
    for(int k=0;k<8;++k) {
        // Two asymmetric masks have a unique balanced binary completion,
        // which fails integer reality. The last five are unselected samples.
        Word x=k==0?e:(k==1?4235657058781184ULL:
                          (k==2?5390356364828696ULL:random_e(rng)));
        auto want=brute(x);
        std::vector<Row> got;Stats st;
        filter(x,st,false,&got); std::sort(got.begin(),got.end());
        check(got==want,"all exact Gray masks differed from Gaussian filter");
        for(Row r:got) {
            Word y=get_f(x,r);
            check(!(x&y) && !(pop(y)&1),"bad disjointness or augmentation");
            Word a=literal_product(x,reverse(x));
            Word q=a^literal_product(x,reverse(y))^literal_product(y,reverse(y));
            check(defect(q)==0 && ((q==ring)==(r==fixed.zero_energy)),
                  "literal energy mismatch");
        }
        if(k==0) {
            check(st.real>0 && st.affine==0,"failed symmetric positive/negative controls");
            bool found=false;
            for(Row r:got) {
                Word y=get_f(x,r);
                if((y==f || y==(ring^x^f)) && r!=fixed.zero_energy) found=true;
            }
            // If this particular orientation has even energy, swap the
            // selected +/- pair in the first non-E four-orbit. Among the two
            // partitions at most one can be the unique norm-zero partition.
            if(!found) {
                int a=fixed.h[4],b=fixed.uh[4];
                f^=(Word{1}<<a)|(Word{1}<<(p-a))|(Word{1}<<b)|(Word{1}<<(p-b));
                for(Row r:got) {
                    Word y=get_f(x,r);
                    if((y==f || y==(ring^x^f)) && r!=fixed.zero_energy) found=true;
                }
            }
            check(found,"failed to recover explicit positive symmetric witness");
        }
        if(k==1 || k==2)
            check(st.odd==1 && st.weight==1 && st.real==0,"asymmetric binary positive control");
        std::cout<<"control E "<<x<<" linear "<<st.linear<<" odd "<<st.odd
                 <<" balanced "<<st.weight<<" real "<<st.real<<" affine "<<st.affine<<'\n';
    }
}
Word number(const std::string& s) {
    check(!s.empty() && s.find_first_not_of("0123456789")==s.npos,"expected unsigned decimal integer");
    return std::stoull(s);
}
}
int main(int argc,char** argv) {
    try {
        if(argc==2 && std::string(argv[1])=="--selftest") {selftest();return 0;}
        bool show=argc>1 && std::string(argv[argc-1])=="--show";if(show) --argc;
        Stats st;
        auto start=std::chrono::steady_clock::now();
        if(argc==3 && std::string(argv[1])=="--mask") filter(number(argv[2]),st,show);
        else if(argc==2 && std::string(argv[1])=="--stdin") {
            std::string s;while(std::cin>>s) filter(number(s),st,show);
            check(std::cin.eof(),"failed to read mask stream");
        } else if(argc==4 && std::string(argv[1])=="--pilot") {
            Word n=number(argv[2]);check(n<=1000000,"pilot limit is 1000000 masks");
            std::mt19937_64 rng(number(argv[3]));
            for(Word j=0;j<n;++j) filter(random_e(rng),st,show);
        } else {
            std::fputs("affine53_binary --selftest | --mask E | --stdin | --pilot N SEED [--show]\n",stderr);
            return 2;
        }
        double sec=std::chrono::duration<double>(std::chrono::steady_clock::now()-start).count();
        std::cout<<"inputs "<<st.inputs<<" consistent "<<st.consistent<<" linear "<<st.linear
                 <<" odd "<<st.odd<<" balanced "<<st.weight<<" real "<<st.real
                 <<" affine "<<st.affine<<" seconds "<<sec<<'\n';
        return 0;
    } catch(const std::exception& e) {std::cerr<<"error: "<<e.what()<<'\n';return 2;}
}
