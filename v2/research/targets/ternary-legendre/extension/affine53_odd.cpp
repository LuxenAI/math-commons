// Odd-energy profiles for cyclic affine copies at length 53. C++17.
// --plan (default) computes an exact count before spectral and orbit filters.
// --count runs the search. --binary FILE writes one signed byte per coordinate,
// in d[0]..d[12] order, to a NEW file. Use --binary - for a stream.
// --cap N restricts sum(d[i]^2) to N (default 79). --prefix 4,-1,2 fixes
// any leading coordinates. --slice I/N processes the triples with
// ((d[0]*17+d[1]+8)*17+d[2]+8) mod N = I. Zero-based slices are disjoint.
// Statistics and progress are on stderr. Check progress after completed triples.
#include <algorithm>
#include <array>
#include <charconv>
#include <chrono>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <exception>
#include <sstream>
#include <stdexcept>
#include <string>
#include <vector>

namespace {
constexpr int dim = 13, bound = 8, width = 17, limit = 79, threshold = 18*256;
constexpr int all = (1 << width) - 1;
using Digits = std::array<std::int8_t, dim>;
using Vector = std::array<std::int16_t, 16>;
using Clock = std::chrono::steady_clock;
using U64 = std::uint64_t;

int integer(const std::string& text) {
    int x;
    auto end = text.data()+text.size();
    const auto r = std::from_chars(text.data(), end, x);
    if (r.ec != std::errc{} || r.ptr != end) throw std::runtime_error("bad integer: "+text);
    return x;
}
struct Options {
    enum Mode {plan, count, binary} mode = plan;
    int cap = limit, slice = 0, slices = 1, progress = 30;
    std::vector<int> prefix;
    std::string output;
};
const char help[] =
    "affine53_odd [--plan | --count | --binary FILE|-] [--cap 0..79] "
    "[--prefix d0,d1,...] [--slice I/N] [--progress SECONDS]\n"
    "Defaults to planning only. All statistics go to stderr. Binary records are 13 signed bytes.\n";
Options parse(int argc, char** argv) {
    Options o;
    int modes = 0;
    for (int i=1; i<argc; ++i) {
        std::string arg = argv[i];
        auto next = [&]() -> std::string {
            if (++i >= argc) throw std::runtime_error("missing argument for "+arg);
            return argv[i];
        };
        if (arg == "--plan") { o.mode = Options::plan; ++modes; }
        else if (arg == "--count") { o.mode = Options::count; ++modes; }
        else if (arg == "--binary") { o.mode = Options::binary; ++modes; o.output=next(); }
        else if (arg == "--cap") o.cap = integer(next());
        else if (arg == "--progress") o.progress = integer(next());
        else if (arg == "--prefix") {
            std::string p=next();
            if (p.empty() || p.back()==',') throw std::runtime_error("empty prefix coordinate");
            std::istringstream parts(p);
            std::string v;
            while (std::getline(parts,v,',')) o.prefix.push_back(integer(v));
        } else if (arg == "--slice") {
            std::string p=next(); auto pos=p.find('/');
            if (pos==p.npos) throw std::runtime_error("expected --slice I/N");
            o.slice=integer(p.substr(0,pos)); o.slices=integer(p.substr(pos+1));
        } else if (arg=="--help" || arg=="-h") { std::fputs(help,stdout); std::exit(0); }
        else throw std::runtime_error("unexpected argument: "+arg);
    }
    if (modes>1 || o.cap<0 || o.cap>limit || o.slice<0 || o.slice>=o.slices ||
        o.progress<0 || o.prefix.size()>dim)
        throw std::runtime_error("invalid range or incompatible modes");
    for (int x:o.prefix) if (x < -bound || x > bound) throw std::runtime_error("bad prefix digit");
    return o;
}

// These are parameters(53)[:27] from affine53_norm.py, certified by
// reflect.py using signs of an integer polynomial in disjoint intervals.
// Each entry is 256*(z^i+z^-i) rounded with absolute error below 1/2.
constexpr int cosine[27] = {512,508,498,480,456,425,388,346,298,247,192,135,76,15,
                            -45,-105,-164,-220,-273,-323,-367,-407,-441,-469,-490,-504,-511};
int c(int n) { n %= 53; return cosine[std::min(n,53-n)]; }

struct Tables {
    Vector delta[dim][width]{};
    int max_digit[limit+1]{}, max_l1[dim+1][limit+1]{};
    Vector partial_limit[dim+1][limit+1]{};
    U64 paths[bound+1][dim+1][limit+1][2]{};
    // For the last digit x, upper[k][sign][t+span] flags the integers
    // with (+/- w[k][12])*x-|x| <= t. Beyond the table all/none are allowed.
    static constexpr int span = 8200;
    std::uint32_t upper[dim][2][2*span+1]{};
    Tables() {
        int h[dim]={1}; for (int i=1;i<dim;++i) h[i]=2*h[i-1]%53;
        for (int i=0;i<dim;++i) for (int k=0;k<dim;++k) {
            int w=c(h[i]*h[k])-c(23*h[i]*h[k]);
            for(int x=-bound;x<=bound;++x) delta[i][bound+x][k]=w*x;
        }
        for (int r=0;r<=limit;++r) {
            while ((1+max_digit[r])*(1+max_digit[r])<=r) ++max_digit[r];
            for(int n=1;n<=dim;++n) for(int x=0;x<=max_digit[r];++x)
                max_l1[n][r]=std::max(max_l1[n][r],x+max_l1[n-1][r-x*x]);
        }
        for(int m=0;m<=bound;++m) for(int n=0;n<=dim;++n)
            for(int r=0;r<=limit;++r) for(int odd=0;odd<2;++odd) {
                if(n==0) { paths[m][n][r][odd]=odd; continue; }
                int top=std::min(m,max_digit[r]);
                for(int x=-top;x<=top;++x)
                    paths[m][n][r][odd]+=paths[m][n-1][r-x*x][int(odd||x%2!=0)];
            }
        for(int i=0;i<=dim;++i) for(int k=0;k<dim;++k) {
            int ss=0;
            for(int j=i;j<dim;++j) { int w=delta[j][bound+1][k]; ss+=w*w; }
            // Cauchy gives |unknown dot| <= floor(sqrt(r*ss)); unused
            // vector lanes have both zero sum and zero limit.
            for(int r=0;r<=limit;++r) {
                int low=0, high=32000;
                while(low+1<high) {
                    int mid=(low+high)/2;
                    if(1LL*mid*mid<=1LL*r*ss) low=mid; else high=mid;
                }
                partial_limit[i][r][k]=threshold-1+max_l1[dim][limit]+low;
            }
        }
        for(int k=0;k<dim;++k) for(int sign=0;sign<2;++sign) {
            int w=delta[dim-1][bound+1][k]*(sign?-1:1);
            for(int x=-bound;x<=bound;++x) {
                int v=w*x-std::abs(x);
                if(std::abs(v)>=span) throw std::logic_error("incomplete last-digit table");
                upper[k][sign][v+span]|=1u<<(x+bound);
            }
            for(int t=1;t<=2*span;++t) upper[k][sign][t]|=upper[k][sign][t-1];
        }
    }
    unsigned mask(int k,int sign,int t) const {
        if(t>=span) return all;
        if(t < -span) return 0;
        return upper[k][sign][t+span];
    }
};
const Tables tab;
bool canonical(const Digits& d) {
    for(int s=1;s<2*dim;++s) for(int j=0;j<dim;++j) {
        int p=(j+s)%(2*dim), value=p<dim?d[p]:-d[p-dim];
        if(value>d[j]) return false;
        if(value<d[j]) break;
    }
    return true;
}
struct Search {
    const Options& opt;
    FILE* out;
    Digits d{};
    U64 plan=0, done=0, leaves=0, accepted=0;
    Clock::time_point start=Clock::now(), last=start;
    explicit Search(const Options& o,FILE* f):opt(o),out(f){}
    void report(const char* mode) {
        const double secs=std::chrono::duration<double>(Clock::now()-start).count();
        std::fprintf(stderr,"%s raw=%llu prefiltered_odd=%llu profiles=%llu triples=%llu seconds=%.3f\n",
                     mode,(unsigned long long)plan,(unsigned long long)leaves,
                     (unsigned long long)accepted,(unsigned long long)done,secs);
    }
    void keep() {
        if(!canonical(d)) return;
        ++accepted;
        if(out && std::fwrite(d.data(),sizeof(d[0]),dim,out)!=dim)
            throw std::runtime_error("profile write failed");
    }
    void tail(int r,int l1,bool odd,const Vector& sum,int low,int high) {
        int m=std::min<int>(d[0],tab.max_digit[r]);
        low=std::max(low,-m); high=std::min(high,m);
        if(low>high) return;
        unsigned mask=((1u<<(high+bound+1))-(1u<<(low+bound)));
        if(!odd) mask &= 0xaaaa; // bit x+8 is odd exactly when x is odd
        const int slack=threshold-1+l1;
        for(int k=0;k<dim && mask;++k) {
            int q=sum[k], a=std::abs(tab.delta[dim-1][bound+m][k]);
            if(q+a>slack) mask &=tab.mask(k,0,slack-q);
            if(a-q>slack) mask &=tab.mask(k,1,slack+q);
        }
        while(mask) {
            unsigned bit=__builtin_ctz(mask); mask&=mask-1;
            ++leaves; d[dim-1]=int(bit)-bound; keep();
        }
    }
    // At each prefix exclude a signed suffix only after a known first
    // difference proves it greater. Unknown wraparound is checked at keep().
    void visit(int i,int r,int l1,bool odd,const Vector& sum,unsigned plus,unsigned minus) {
        if(i==dim) { // Only reached for a fully specified prefix.
            for(int k=0;k<dim;++k) if(std::abs(int(sum[k]))-l1>=threshold) return;
            if(odd) {++leaves; keep();} return;
        }
        if(i>=5 && i<dim-1) {
            const auto& lim=tab.partial_limit[i][r];
            for(int k=0;k<dim;++k) if(std::abs(int(sum[k]))>lim[k]) return;
        }
        int m=std::min<int>(d[0],tab.max_digit[r]), low=-m, high=m;
        for(unsigned p=plus;p;p&=p-1) high=std::min<int>(high,d[__builtin_ctz(p)]);
        for(unsigned p=minus;p;p&=p-1) low=std::max<int>(low,-d[__builtin_ctz(p)]);
        if(i<int(opt.prefix.size())) {
            low=std::max(low,opt.prefix[i]); high=std::min(high,opt.prefix[i]);
        }
        if(i==dim-1) { tail(r,l1,odd,sum,low,high); return; }
        for(int x=low;x<=high;++x) {
            unsigned p2=x==d[0]?2u:0u, m2=-x==d[0]?2u:0u;
            for(unsigned p=plus;p;p&=p-1) {
                int t=__builtin_ctz(p);
                if(x==d[t]) p2|=1u<<(t+1);
            }
            for(unsigned p=minus;p;p&=p-1) {
                int t=__builtin_ctz(p);
                if(-x==d[t]) m2|=1u<<(t+1);
            }
            Vector t{};
            for(std::size_t k=0;k<t.size();++k) t[k]=sum[k]+tab.delta[i][bound+x][k];
            d[i]=x; visit(i+1,r-x*x,l1+std::abs(x),odd||x%2!=0,t,p2,m2);
        }
    }
    void triple(int a,int b,int c) {
        d[0]=a; d[1]=b; d[2]=c;
        for(int t=0;t<3 && t<int(opt.prefix.size());++t) if(opt.prefix[t]!=d[t]) return;
        int code=(a*width+b+bound)*width+c+bound;
        if(code%opt.slices!=opt.slice) return;
        int r=opt.cap-a*a-b*b-c*c;
        bool odd=(a%2 || b%2 || c%2);
        for(int t=3;t<int(opt.prefix.size());++t) {
            int x=opt.prefix[t]; if(std::abs(x)>a) return;
            r-=x*x; odd|=x%2!=0;
        }
        if(r<0) return;
        int fixed=std::max<int>(3,opt.prefix.size());
        plan+=tab.paths[a][dim-fixed][r][odd]; ++done;
        if(opt.mode==Options::plan) return;
        // Reconstruct unresolved suffixes for this triple and reject a
        // noncanonical comparison within it before starting recursion.
        if((b==a && c>b) || (-b==a && -c>b)) return;
        unsigned plus=(c==a?2u:0u)|((b==a && c==b)?4u:0u);
        unsigned minus=(-c==a?2u:0u)|((-b==a && -c==b)?4u:0u);
        Vector sum{};
        for(int k=0;k<dim;++k) sum[k]=tab.delta[0][bound+a][k]+
            tab.delta[1][bound+b][k]+tab.delta[2][bound+c][k];
        visit(3,opt.cap-a*a-b*b-c*c,a+std::abs(b)+std::abs(c),(a%2 || b%2 || c%2),
              sum,plus,minus);
        if(opt.progress && Clock::now()-last>=std::chrono::seconds(opt.progress)) {
            report("progress"); last=Clock::now();
        }
    }
    void run() {
        for(int a=1;a<=tab.max_digit[opt.cap];++a)
            for(int b=-a;b<=a;++b) for(int c=-a;c<=a;++c) triple(a,b,c);
        report(opt.mode==Options::plan?"plan":"complete");
    }
};
}
int main(int argc,char** argv) {
    try {
        auto o=parse(argc,argv); FILE* out=nullptr;
        if(o.mode==Options::binary) {
            out=o.output=="-"?stdout:std::fopen(o.output.c_str(),"wbx");
            if(!out) throw std::runtime_error("cannot create new binary output "+o.output);
        }
        Search(o,out).run();
        if(out && std::fclose(out)!=0) throw std::runtime_error("profile flush/close failed");
        return 0;
    } catch(const std::exception& x) {
        std::fprintf(stderr,"error: %s\n",x.what()); return 2;
    }
}
