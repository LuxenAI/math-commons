// C++17 fixed-class enumeration of asymmetric balanced real words of period 53.
#include "real53_catalog.hpp"

#include <algorithm>
#include <array>
#include <chrono>
#include <cstdint>
#include <cstdlib>
#include <iostream>
#include <random>
#include <stdexcept>
#include <string>
#include <vector>

namespace unrestricted53 {
using Mask = std::uint64_t;
constexpr int length = 53;
constexpr Mask ring = (Mask{1} << length) - 1;
void require(bool ok, const char* message) {
    if (!ok) throw std::runtime_error(message);
}
int weight(Mask v) { return __builtin_popcountll(v); }
int low(Mask v) { return __builtin_ctzll(v); }
Mask rotate(Mask v, int by) { return ((v << by) & ring) | (v >> (length - by)); }
Mask reverse(Mask v) {
    Mask result = v & 1;
    for (v &= ~Mask{1}; v; v &= v - 1) result |= Mask{1} << (length - low(v));
    return result;
}
// If E is reflection invariant, its unique reflection sends x to c-x, where
// 17*c = 2 sum(E) mod 53. 25 is 17^(-1) mod 53.
bool has_reflection(Mask e) {
    int sum = 0;
    for (Mask v = e; v; v &= v - 1) sum += low(v);
    return rotate(reverse(e), sum * 50 % length) == e;
}
struct Totals {
    Mask inputs = 0, symmetric = 0, linear = 0, balanced = 0, reals = 0;
    std::array<Mask, 26> dimensions{};
};
struct Kernel {
    std::array<Mask, 25> basis{};
    int dim = 0;
    explicit Kernel(Mask e) {
        std::array<Mask, length> pivot{};
        for (int j = 1; j <= 25; ++j) {
            Mask column = rotate(e,j) ^ rotate(e,length-j);
            while (Mask on_e = column & e) {
                Mask& found = pivot[low(on_e)];
                if (!found) { found = column; break; }
                column ^= found;
            }
            if (!(column & e)) {
                require(column != 0, "unexpected zero digit direction");
                basis[dim++] = column;
            }
        }
    }
};
struct Differences {
    std::array<Mask, 26> positive{}, negative{};
    explicit Differences(Mask e) {
        for (int s=1; s<=26; ++s) {
            Mask a = rotate(e,s), b = rotate(e,length-s);
            positive[s-1] = a & ~(b|e);
            negative[s-1] = b & ~(a|e);
        }
    }
    bool real(Mask f, int first) const {
        for (int s=first; s<26; ++s) {
            if (weight(positive[s]&f) != weight(negative[s]&f)) return false;
        }
        return true;
    }
};
struct Enumerate {
    Totals totals;
    std::ostream* output = nullptr;
    std::vector<Mask>* recording = nullptr;
    void accept(Mask e, Mask f) {
        ++totals.reals;
        if (output) *output << "word " << e << ' ' << f << '\n';
        if (recording) recording->push_back(f);
    }
    void visit(Mask e) {
        require(!(e & ~ring) && weight(e)==17, "E must be a 53-bit set of weight 17");
        ++totals.inputs;
        if (has_reflection(e)) { ++totals.symmetric; return; }
        Kernel k(e);
        require(k.dim>=9, "disjointness generated too many independent equations");
        ++totals.dimensions[k.dim];
        const unsigned count = 1u << k.dim;
        totals.linear += count;
        Differences d(e);
        // Six low Gray bits give a small cache-resident vector and amortize
        // the changing high mask. Partition all 2^dim states exactly once.
        std::array<Mask,64> body{};
        for (int i=1; i<64; ++i) body[i] = body[i-1] ^ k.basis[__builtin_ctz(i)];
        Mask top=0;
        for (unsigned j=0; j<count/64; ++j) {
            if (j) top ^= k.basis[6+__builtin_ctz(j)];
            // Keep the survivors of each cheap test contiguously. A failed
            // store is overwritten by the next candidate. The first five
            // integer comparisons avoid a branch per nearly random outcome.
            Mask selected[64];
            unsigned active = 0;
            for (Mask val : body) {
                Mask f = top ^ val;
                selected[active] = f;
                active += weight(f)==18;
            }
            totals.balanced += active;
            for (int lag=0; lag<5; ++lag) {
                unsigned remain = 0;
                for (unsigned i=0; i<active; ++i) {
                    Mask f = selected[i];
                    selected[remain] = f;
                    remain += weight(d.positive[lag]&f)==weight(d.negative[lag]&f);
                }
                active = remain;
            }
            for (unsigned i=0; i<active; ++i) {
                Mask f = selected[i];
                if (d.real(f,5)) accept(e,f);
            }
        }
    }
};
Mask random_set(std::mt19937_64& rng) {
    Mask e=0;
    for (int j=length-17; j<length; ++j) {
        std::uniform_int_distribution<int> pick(0,j);
        Mask b = Mask{1}<<pick(rng);
        e |= (e&b) ? Mask{1}<<j : b;
    }
    return e;
}
// Independent reference: variables are literal digits at the 35 available
// sites after fixing F to zero at the first site outside E. Build every
// cyclic difference-count row using indices, rather than convolution masks.
std::vector<Mask> reference(Mask e, Mask& linear, Mask& balanced) {
    std::vector<int> sites;
    bool fixed_zero=false;
    for (int j=0; j<length; ++j) if (!(e & (Mask{1}<<j))) {
        if (fixed_zero) sites.push_back(j);
        fixed_zero=true;
    }
    require(sites.size()==35, "reference complement has the wrong size");
    std::vector<Mask> equations(27);
    equations.back() = (Mask{1}<<35)-1;
    for (int i=0; i<35; ++i) for (int s=1; s<=26; ++s) {
        int j = sites[i];
        int left = (e>>((j+s)%length))&1;
        int right = (e>>((j+length-s)%length))&1;
        if (left!=right) equations[s-1] |= Mask{1}<<i;
    }
    std::vector<int> pivots;
    for (int i=0; i<35; ++i) {
        unsigned rank = pivots.size(), t=rank;
        while (t<equations.size() && !((equations[t]>>i)&1)) ++t;
        if (t==equations.size()) continue;
        std::swap(equations[rank],equations[t]);
        for (unsigned j=0; j<equations.size(); ++j)
            if (j!=rank && ((equations[j]>>i)&1)) equations[j] ^= equations[rank];
        pivots.push_back(i);
    }
    std::vector<int> free;
    for (int i=0; i<35; ++i)
        if (!std::binary_search(pivots.begin(),pivots.end(),i)) free.push_back(i);
    require(free.size()<20, "reference control dimension too large");
    linear=Mask{1}<<free.size(); balanced=0;
    std::vector<Mask> matches;
    for (Mask j=0; j<linear; ++j) {
        Mask vars=0, f=0;
        for (unsigned k=0; k<free.size(); ++k) if ((j>>k)&1) vars |= Mask{1}<<free[k];
        for (unsigned k=0; k<pivots.size(); ++k)
            if (weight(vars&equations[k])&1) vars |= Mask{1}<<pivots[k];
        if (weight(vars)!=18) continue;
        ++balanced;
        for (int k=0; k<35; ++k) if ((vars>>k)&1) f |= Mask{1}<<sites[k];
        std::array<int,length> digits{};
        for (int k=0; k<length; ++k) digits[k] = (e>>k)&1 ? 0 : ((f>>k)&1 ? 1 : 2);
        bool real=true;
        for (int lag=1; lag<length && real; ++lag) {
            std::array<int,3> differences{};
            for (int k=0; k<length; ++k)
                ++differences[(digits[(k+lag)%length] - digits[k] + 3) % 3];
            real = differences[1]==differences[2];
        }
        if (real) matches.push_back(std::min(f,ring^e^f));
    }
    std::sort(matches.begin(),matches.end());
    return matches;
}
Mask transform(Mask e,int a,int b) {
    Mask r=0;
    for (;e;e&=e-1) r|=Mask{1}<<((a*low(e)+b)%length);
    return r;
}
void selftest() {
    const std::string example="10010112010221100200222122101110012112220220010201122";
    Mask positive_e=0,positive_f=0;
    for (int j=0;j<length;++j) {
        if (example[j]=='0') positive_e|=Mask{1}<<j;
        if (example[j]=='1') positive_f|=Mask{1}<<j;
    }
    std::mt19937_64 rng(523);
    for (int c=0;c<12;++c) {
        int a=1,b=0;
        if (c==1) { a=3;b=41; }
        if (c==2) { a=52;b=17; }
        Mask e=c<3 ? transform(positive_e,a,b) : random_set(rng);
        require(!has_reflection(e),"control must be asymmetric");
        Mask linear=0, balanced=0;
        auto ref=reference(e,linear,balanced);
        std::vector<Mask> fast;
        Enumerate solver; solver.recording=&fast; solver.visit(e);
        for (Mask& f:fast) f=std::min(f,ring^e^f);
        std::sort(fast.begin(),fast.end());
        require(ref==fast && solver.totals.linear==linear && solver.totals.balanced==balanced,
                "independent control disagrees");
        if (c<3) {
            Mask f=transform(positive_f,a,b);
            require(std::binary_search(fast.begin(),fast.end(),std::min(f,ring^e^f)),
                    "lost explicit asymmetric real word");
        }
        std::cout<<"control "<<c<<" E "<<e<<" kernel "<<linear<<" balanced "<<balanced
                 <<" asymmetric_real "<<fast.size()<<'\n';
    }
    Mask symmetric=(Mask{1}<<17)-1;
    for (auto e:{symmetric,transform(symmetric,5,32)}) {
        require(has_reflection(e),"positive reflection control");
        Enumerate solver; solver.visit(e);
        require(solver.totals.symmetric==1 && solver.totals.linear==0,"reflection shortcut failed");
    }
}
Mask decimal(const std::string& s) {
    require(!s.empty() && s.find_first_not_of("0123456789")==s.npos, "invalid decimal integer");
    return std::stoull(s);
}
}
int main(int argc, char** argv) {
    using namespace unrestricted53;
    try {
        if (argc>=2 && std::string(argv[1])=="--scan") {
            const std::array<const char*,5> names={"inputs","symmetric_skipped","linear","balanced","real"};
            return real53_catalog::scan(argc,argv,"unrestricted-v1",names,
                [](Word e, int stabilizer, std::array<Word,5>& counts, std::ostream& out) {
                    Enumerate run;
                    run.output=&out;
                    run.visit(e);
                    const auto& t=run.totals;
                    require(bool(t.symmetric)==(stabilizer%2==0),
                            "orbit stabilizer disagrees with direct reflection test");
                    counts[0]+=t.inputs; counts[1]+=t.symmetric; counts[2]+=t.linear;
                    counts[3]+=t.balanced; counts[4]+=t.reals;
                });
        }
        if (argc==2 && std::string(argv[1])=="--selftest") { unrestricted53::selftest(); return 0; }
        Enumerate run;
        if (argc>1 && std::string(argv[argc-1])=="--show") { run.output=&std::cout; --argc; }
        auto start=std::chrono::steady_clock::now();
        if (argc==3 && std::string(argv[1])=="--mask") run.visit(decimal(argv[2]));
        else if (argc==2 && std::string(argv[1])=="--stdin") {
            std::string s; while (std::cin>>s) run.visit(decimal(s));
            require(std::cin.eof(), "could not read mask stream");
        } else if (argc==4 && std::string(argv[1])=="--pilot") {
            Mask count=decimal(argv[2]); require(count<=10000000, "fixed-class pilot limit is 10 million");
            std::mt19937_64 rng(decimal(argv[3]));
            for (Mask i=0; i<count; ++i) run.visit(random_set(rng));
        } else {
            std::cerr << "real53_all --selftest | --mask E | --stdin | --pilot COUNT SEED [--show] | --scan [orbit options]\n";
            return 2;
        }
        const Totals& s=run.totals;
        std::cerr << "inputs " << s.inputs << " symmetric " << s.symmetric << " linear " << s.linear
                  << " balanced " << s.balanced << " asymmetric_real " << s.reals << " dimensions";
        for (int i=0; i<=25; ++i) if (s.dimensions[i]) std::cerr << ' ' << i << ':' << s.dimensions[i];
        std::cerr << " seconds " << std::chrono::duration<double>(std::chrono::steady_clock::now()-start).count() << '\n';
    } catch(const std::exception& e) { std::cerr << e.what() << '\n'; return 2; }
}
