// Enumerate every constant-agreement word of length 59 up to the actions
// explained in affine59-search.md. Build with c++ -O3 -std=c++17 -pthread.
#include <algorithm>
#include <array>
#include <atomic>
#include <cstdint>
#include <iostream>
#include <mutex>
#include <stdexcept>
#include <string>
#include <thread>
#include <vector>

using U = std::uint64_t;
constexpr int P=59, A=28537, B=20381027;
constexpr U M=(U(1)<<P)-1, GROUP=68630377364882ULL;
struct Word { U one=0,two=0; };
static bool operator==(Word x,Word y) { return x.one==y.one && x.two==y.two; }
static Word neg(Word x) { return {x.two,x.one}; }
static Word add(Word x,Word y) {
    return {((x.one^y.one)&~(x.two|y.two))|(x.two&y.two),
            ((x.two^y.two)&~(x.one|y.one))|(x.one&y.one)};
}
static U rot(U x,int s) { return ((x<<s)&M)|(x>>(P-s)); }
static Word shift(Word x,int s) { return {rot(x.one,s),rot(x.two,s)}; }
static Word reverse(Word x) {
    Word y=x;
    y.one&=1; y.two&=1;
    for (int j=1;j<P;++j) {
        y.one|=((x.one>>j)&1)<<(P-j);
        y.two|=((x.two>>j)&1)<<(P-j);
    }
    return y;
}
static Word mul(Word x,Word y) {
    Word w;
    for (int j=0;j<P;++j) {
        if ((y.one>>j)&1) w=add(w,shift(x,j));
        if ((y.two>>j)&1) w=add(w,neg(shift(x,j)));
    }
    return w;
}
constexpr Word ID{1,0};
static Word power(Word x,U n) {
    Word r=ID;
    while (n) { if (n&1) r=mul(x,r); x=mul(x,x); n>>=1; }
    return r;
}
static void require(bool x,const char* why) { if (!x) throw std::logic_error(why); }
static bool isprime(int n) {
    for (int i=2;i<=n/i;++i) if (!(n%i)) return false;
    return n>=2;
}
// For a scalar word x, each table gives x times one five-digit window.
struct Multiply {
    std::array<std::array<Word,1024>,12> tab{};
    explicit Multiply(Word x) {
        for (int k=0;k<12;++k) {
            std::array<Word,5> s{};
            for (int j=0;j<5 && 5*k+j<P;++j) s[j]=shift(x,5*k+j);
            for (int v=1;v<1024;++v) {
                if (v&(v>>5)&31) continue;
                int b=__builtin_ctz(v);
                tab[k][v]=add(tab[k][v&(v-1)],b<5?s[b]:neg(s[b-5]));
            }
        }
    }
    Word operator()(Word x) const {
        Word y;
        for (int k=0;k<12;++k,x.one>>=5,x.two>>=5)
            y=add(y,tab[k][(x.one&31)|((x.two&31)<<5)]);
        return y;
    }
};
using Count=std::array<U,32>; // total, ones, twos, then lags 1..29
static void test(Word x, Count& c) {
    ++c[0];
    if (__builtin_popcountll(x.one)!=20) return;
    ++c[1];
    if (__builtin_popcountll(x.two)!=20) return;
    ++c[2];
    for (int s=1;s<=29;++s) {
        U unequal=(x.one^rot(x.one,s))|(x.two^rot(x.two,s));
        if (__builtin_popcountll(unequal)!=40) return;
        ++c[2+s];
    }
}
static std::vector<int> representatives() {
    std::vector<bool> taken(A,false);
    std::vector<int> ids;
    for (int i=0;i<A;++i) if (!taken[i]) {
        ids.push_back(i);
        int j=i;
        for (int k=0;k<29;++k,j=3*j%A) {
            if (i) require(!taken[j] && !taken[A-j],"unexpected small orbit");
            taken[j]=true; taken[(A-j)%A]=true;
        }
        require(j==i,"small orbit did not close");
    }
    require(ids.size()==493,"small orbit coverage");
    return ids;
}
static void show(const char* label,Word x) {
    std::cout << label << ' ' << x.one << ' ' << x.two << '\n';
}
int main(int argc,char** argv) {
    bool sample=argc==2 && std::string(argv[1])=="--controls";
    if (!sample && argc!=1 && argc!=5) return 2;
    int begin=argc==5?std::stoi(argv[1]):0,end=argc==5?std::stoi(argv[2]):493,
        limit=argc==5?std::stoi(argv[3]):B,workers=argc==5?std::stoi(argv[4]):1;
    if (begin<0 || begin>=end || end>493 || limit<1 || limit>B || workers<1 || workers>32)
        return 2;
    U pow3=1; for(int i=0;i<29;++i) pow3*=3;
    require(GROUP==pow3-1 && GROUP==118*U(A)*B && isprime(A) && isprime(B),"factorization");
    constexpr Word h{3,U(1)<<3};
    Word v=mul(h,power(reverse(h),GROUP-1));
    require(mul(v,reverse(v))==ID && mul(v,reverse(h))==h,"norm-one generator");
    Word a=power(v,GROUP/A), b=power(v,GROUP/B);
    require(!(a==ID) && !(b==ID) && power(a,A)==ID && power(b,B)==ID,"group orders");
    Word seed;
    for (int d=1;d<P;++d) seed.one|=U(1)<<(d*d%P);
    seed.two=(M^1)^seed.one;
    require(mul(seed,reverse(seed))==Word{1,M^1},"seed modular autocorrelation");
    auto reps=representatives();
    if (sample) {
        for (int n=0;n<12;++n) {
            int i=reps[n];
            Word initial=mul(seed,power(a,i)), raw=ID;
            Multiply apply(initial), step(b);
            for (int j=0;j<32;++j,raw=step(raw)) {
                Word x=apply(raw);
                std::cout<<i<<' '<<j<<' ';
                for(int t=0;t<P;++t) std::cout<<(((x.one>>t)&1)+2*((x.two>>t)&1));
                int w1=__builtin_popcountll(x.one),w2=__builtin_popcountll(x.two);
                std::cout<<' '<<P-w1-w2<<' '<<w1<<' '<<w2;
                for (int s=1;s<=29;++s)
                    std::cout<<' '<<P-__builtin_popcountll((x.one^rot(x.one,s))|(x.two^rot(x.two,s)));
                std::cout<<'\n';
            }
        }
        return 0;
    }
    show("seed",seed); show("first-generator",a); show("second-generator",b);
    std::vector<Word> powers(limit);
    Multiply multiply_b(b);
    Word cur=ID;
    for (int j=0;j<limit;++j) {
        powers[j]=cur;
        if (!(j%65537)) require(cur==power(b,j),"large orbit control");
        cur=multiply_b(cur);
    }
    require(cur==power(b,limit),"large orbit endpoint");
    std::cout<<"window "<<begin<<' '<<end<<' '<<limit<<std::endl;
    std::atomic<int> next{begin},finished{0};
    std::mutex mu;
    std::vector<Count> results(end-begin);
    auto run=[&]() {
        while (true) {
            int n=next++; if (n>=end) return;
            Word initial=mul(seed,power(a,reps[n]));
            Multiply transform(initial);
            Count& count=results[n-begin];
            for (int j=0;j<limit;++j) {
                Word x=transform(powers[j]);
                if (j==0 || j==limit-1 || j==19) {
                    require(x==mul(initial,power(b,j)) && !(x.one&x.two),"product control");
                    require(mul(x,reverse(x))==Word{1,M^1},"modular word control");
                }
                U previous=count.back(), prev18=count[20];
                test(x,count);
                if (count[20]!=prev18) {
                    std::lock_guard<std::mutex> lock(mu);
                    std::cout<<"through18 "<<reps[n]<<' '<<j<<' '<<x.one<<' '<<x.two<<std::endl;
                }
                if (count.back()!=previous) {
                    std::lock_guard<std::mutex> lock(mu);
                    std::cout<<"word "<<n<<' '<<reps[n]<<' '<<j<<' '<<x.one<<' '<<x.two;
                    for (int k=0;k<P;++k) std::cout<<(k?",":" ")<<(((x.one>>k)&1)+2*((x.two>>k)&1));
                    std::cout<<std::endl;
                }
            }
            int done=++finished;
            if (!(done%25) || done==end-begin) {
                std::lock_guard<std::mutex> lock(mu);
                std::cout<<"batches "<<done<<'/'<<end-begin<<std::endl;
            }
        }
    };
    std::vector<std::thread> threads;
    for (int j=0;j<std::min(workers,end-begin);++j) threads.emplace_back(run);
    for (auto& t:threads) t.join();
    Count counts{};
    for (const auto& c:results) for (int i=0;i<32;++i) counts[i]+=c[i];
    require(counts[0]==U(end-begin)*limit,"batch coverage");
    std::cout<<"counts"; for (U z:counts) std::cout<<' '<<z; std::cout<<std::endl;
    constexpr Count expected{10047846311ULL,3277295433,1232659137,409014848,135281942,
        44946239,14881264,4953590,1643944,549195,182330,60734,20536,6874,
        2276,767,264,86,23,11,3,1,0,0,0,0,0,0,0,0,0,0};
    if (begin==0 && end==493 && limit==B) require(counts==expected,"full search coverage");
    return 0;
}
