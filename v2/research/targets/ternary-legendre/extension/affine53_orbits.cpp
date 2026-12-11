// Exhaust cyclic affine orbits of 17-subsets at length 53. C++17.
// The binary filter is unchanged; only its stand-alone entry point is renamed.
#define main affine53_binary_standalone_main
#include "affine53_binary.cpp"
#undef main

#include <cerrno>
#include <fcntl.h>
#include <fstream>
#include <iomanip>
#include <limits>
#include <memory>
#include <sstream>
#include <sys/file.h>
#include <unistd.h>

namespace orbits {
constexpr int n=52, tail=20, split=n-tail;
constexpr Word ring52=(Word{1}<<n)-1;
constexpr Word inf=std::numeric_limits<Word>::max();
Word mix(Word x) {
    x+=0x9e3779b97f4a7c15ULL; x=(x^(x>>30))*0xbf58476d1ce4e5b9ULL;
    x=(x^(x>>27))*0x94d049bb133111ebULL;return x^(x>>31);
}
enum class Mode { plan, list, count, solve, emit };
struct Options {
    Mode mode=Mode::plan;
    int cut=16, weight=-1; // -1 means nonzero weights 16 and 17 together.
    Word lo=0, hi=inf, shard=0, shards=1;
    std::string checkpoint;
    bool detail=false;
};
const char help[] =
  "affine53_orbits [--plan|--list|--count|--solve|--emit] [--cut 8..20]\n"
  "  [--range FIRST:END] [--slice I/N] [--weight both|1..20]\n"
  "  [--checkpoint FILE] [--details]\n"
  "--plan is the default. Cut IDs are zero-based in descending prefix order.\n"
  "--range is half open; --slice chooses IDs congruent to I modulo N.\n"
  "--list gives each selected ID, prefix and centered-completion upper bound.\n"
  "--count generates all representatives; --solve also tests the affine pair.\n"
  "--emit prints the masks; it is for independent small checks. --solve uses\n"
  "weights 16,17 (add position zero at weight 16). Other weights are controls.\n"
  "Checkpoint files save aggregate counts after each completed cut, plus the\n"
  "first affirmative witness; rerun with identical options to resume.\n";
std::pair<Word,Word> pairnum(const std::string& s,char sep) {
    auto j=s.find(sep);check(j!=s.npos,"bad range or slice");
    return {number(s.substr(0,j)),number(s.substr(j+1))};
}
Options options(int argc,char** argv) {
    Options o;int modes=0;
    for(int j=1;j<argc;++j) {
        std::string a=argv[j];
        auto val=[&]() -> std::string {check(++j<argc,"missing option argument");return argv[j];};
        if(a=="--plan") {o.mode=Mode::plan;++modes;}
        else if(a=="--list") {o.mode=Mode::list;++modes;}
        else if(a=="--count") {o.mode=Mode::count;++modes;}
        else if(a=="--solve") {o.mode=Mode::solve;++modes;}
        else if(a=="--emit") {o.mode=Mode::emit;++modes;}
        else if(a=="--details") o.detail=true;
        else if(a=="--checkpoint") o.checkpoint=val();
        else if(a=="--cut") {auto x=number(val());check(x>=8 && x<=20,"cut outside 8..20");o.cut=int(x);}
        else if(a=="--weight") {auto v=val();if(v=="both") o.weight=-1;else {
            auto w=number(v);check(w>=1 && w<=20,"weight outside 1..20");o.weight=int(w);}}
        else if(a=="--range") {auto v=pairnum(val(),':');o.lo=v.first;o.hi=v.second;}
        else if(a=="--slice") {auto v=pairnum(val(),'/');o.shard=v.first;o.shards=v.second;}
        else if(a=="--help" || a=="-h") {std::cout<<help;std::exit(0);}
        else throw std::runtime_error("unexpected option "+a);
    }
    check(modes<=1 && o.shard<o.shards && o.lo<=o.hi,"bad modes or interval");
    check(o.mode!=Mode::solve || o.weight==-1 || o.weight==16 || o.weight==17,
          "solving requires 17-element sets");
    check(o.checkpoint.empty() || o.mode==Mode::count || o.mode==Mode::solve,
          "checkpoint mode must be --count or --solve");
    return o;
}

struct Prefix {
    Word bits=1, positions=2; int ones=1, residue=1, period=1;
};
int powers[n];
void extend(const Prefix& z,int j,int bit,Prefix& y) {
    y=z; int ref=(z.bits>>(j-z.period))&1;
    if(bit!=ref) y.period=j+1;
    if(bit) {
        y.bits|=Word{1}<<j;y.positions|=Word{1}<<powers[j];++y.ones;
        y.residue+=powers[j];if(y.residue>=p) y.residue-=p;
    }
}
// A prefix of a maximal necklace can copy its current period, or insert
// a smaller bit at the first difference and start a longer period. We
// check the whole necklace again; the prefix rule only prunes forced losses.
void make_cuts(std::vector<Prefix>& cuts,Prefix z,int j,int cut) {
    if(j==cut) {cuts.push_back(z);return;}
    int top=(z.bits>>(j-z.period))&1;
    for(int bit=top;bit>=0;--bit) {Prefix y;extend(z,j,bit,y);make_cuts(cuts,y,j+1,cut);}
}
// If a competing rotation first differs by a one against the current zero,
// the present representative is smaller. For a current one only the tied
// rotations with a one survive. Return the number of identical rotations.
int stabilizer_if_max(Word w) {
    Word tied=ring52, rot=w, at=w;
    for(int i=0;i<n;++i) {
        if(at&1) tied&=rot; else if(tied&rot) return 0;
        if(tied==1) return 1;
        at>>=1;rot=(rot>>1)|((rot&1)<<(n-1));
    }
    return pop(tied);
}

struct Tail {Word positions;std::uint32_t bits;};
struct Suffixes {
    std::vector<Tail> by[tail+1][p];
    Suffixes() {fill(0,0,0,0,0);}
    void fill(int j,int weight,int residue,std::uint32_t bits,Word pos) {
        if(j==tail) {by[weight][residue].push_back({pos,bits});return;}
        fill(j+1,weight,residue,bits,pos);
        int k=powers[split+j], r=residue+k;
        fill(j+1,weight+1,r>=p?r-p:r,bits|(1u<<j),pos|(Word{1}<<k));
    }
};
struct Total {
    Word cuts=0, joined=0, reps=0, centered=0, sumhash=0, xorhash=0, first_e=0, first_f=0;
    Stats st{};
};
void write_total(std::ostream& os,const Total& t) {
    os<<t.cuts<<' '<<t.joined<<' '<<t.reps<<' '<<t.centered<<' '<<t.sumhash<<' '<<t.xorhash
      <<' '<<t.first_e<<' '<<t.first_f<<' '<<t.st.inputs<<' '<<t.st.consistent<<' '<<t.st.linear
      <<' '<<t.st.odd<<' '<<t.st.weight<<' '<<t.st.real<<' '<<t.st.affine;
}
bool read_total(std::istream& is,Total& t) {
    return bool(is>>t.cuts>>t.joined>>t.reps>>t.centered>>t.sumhash>>t.xorhash>>t.first_e
                  >>t.first_f>>t.st.inputs>>t.st.consistent>>t.st.linear>>t.st.odd
                  >>t.st.weight>>t.st.real>>t.st.affine);
}
Word checksum(const std::string& s) {
    Word v=14695981039346656037ULL;
    for(unsigned char c:s) v=(v^c)*1099511628211ULL;
    return v;
}
struct Checkpoint {
    std::string file,signature; int lock=-1;
    explicit Checkpoint(const Options& o):file(o.checkpoint) {
        if(file.empty()) return;
        std::ostringstream ss;ss<<"affine53-orbits-v1 "<<int(o.mode)<<' '<<o.cut<<' '<<o.weight
            <<' '<<o.lo<<' '<<o.hi<<' '<<o.shard<<' '<<o.shards;
        signature=ss.str();
        lock=::open((file+".lock").c_str(),O_CREAT|O_RDWR,0600);
        check(lock>=0 && flock(lock,LOCK_EX|LOCK_NB)==0,"checkpoint is in use or unavailable");
    }
    ~Checkpoint() {if(lock>=0) ::close(lock);}
    void load(Word& next,Total& t) const {
        if(file.empty()) return;
        errno=0;std::ifstream in(file);
        if(!in) {check(errno==ENOENT,"cannot read checkpoint");return;}
        std::string key,data,crc,extra;
        check(bool(std::getline(in,key)) && key==signature && bool(std::getline(in,data)) &&
              bool(std::getline(in,crc)) && !std::getline(in,extra) &&
              checksum(key+'\n'+data)==number(crc),"wrong or damaged checkpoint");
        std::istringstream fields(data);
        check(bool(fields>>next) && read_total(fields,t) && !(fields>>extra),"bad checkpoint totals");
    }
    void save(Word next,const Total& t) const {
        if(file.empty()) return;
        std::ostringstream row;row<<next<<' ';write_total(row,t);
        std::string data=signature+'\n'+row.str();
        std::string tmp=file+".tmp";
        std::ofstream out(tmp,std::ios::trunc);
        out<<data<<'\n'<<checksum(data)<<'\n';out.close();
        check(bool(out) && std::rename(tmp.c_str(),file.c_str())==0,"checkpoint commit failed");
    }
};

struct IgnoreRepresentative {
    void operator()(Word, int) const {}
};
template<class Observer=IgnoreRepresentative>
struct Search {
    const Options& opt;const Suffixes& suffix;Total total;
    Observer observe;
    int one,two;
    Search(const Options& o,const Suffixes& s,Observer callback={}):opt(o),suffix(s),observe(callback),
        one(o.weight==-1?16:o.weight),two(o.weight==-1?17:o.weight){}
    void accept(Word e,int stabilizer) {
        ++total.reps;total.centered+=n/stabilizer;
        Word h=mix(e);total.sumhash+=h;total.xorhash^=h;
        observe(e,stabilizer);
        if(opt.mode==Mode::emit) std::cout<<e<<'\n';
        if(opt.mode!=Mode::solve) return;
        Word before=total.st.affine; filter(e,total.st);
        if(total.st.affine==before) return;
        // Recover each rare affirmative witness and keep the first in the checkpoint.
        std::vector<Row> rows;Stats again;filter(e,again,false,&rows);
        for(Row r:rows) if(r!=fixed.zero_energy) {
            Word f=get_f(e,r);
            if(pop(f)==18 && real(e,f) && affine(e,f)) {
                std::cout<<"word E "<<e<<" F "<<f<<std::endl;
                if(!total.first_e) {total.first_e=e;total.first_f=f;}
            }
        }
    }
    void prefix(const Prefix& z,int j) {
        if(z.ones>two || z.ones+n-j<one) return;
        if(j==split) {
            for(int w=one;w<=two;++w) {
                int k=w-z.ones;if(k<0 || k>tail) continue;
                const auto& bucket=suffix.by[k][z.residue?p-z.residue:0];
                total.joined+=bucket.size();
                for(const Tail& b:bucket) {
                    Word v=z.bits|(Word(b.bits)<<split);
                    int count=stabilizer_if_max(v);
                    if(count) accept(z.positions|b.positions|Word(w==16),count);
                }
            }
            return;
        }
        int top=(z.bits>>(j-z.period))&1;
        for(int bit=top;bit>=0;--bit) {Prefix y;extend(z,j,bit,y);prefix(y,j+1);}
    }
};
struct Bound {
    Word d[21][p]{};
    Bound(int cut) {
        d[0][0]=1;
        for(int i=cut;i<n;++i) for(int w=20;w>=1;--w) for(int r=0;r<p;++r)
            d[w][(r+powers[i])%p]+=d[w-1][r];
    }
    Word get(const Options& o,const Prefix& z) const {
        int lo=o.weight<0?16:o.weight, hi=o.weight<0?17:o.weight;
        Word ans=0;
        for(int w=lo;w<=hi;++w) if(w>=z.ones) ans+=d[w-z.ones][(p-z.residue)%p];
        return ans;
    }
};
int run(int argc,char** argv) {
    Options o=options(argc,argv);powers[0]=1;for(int j=1;j<n;++j)powers[j]=powers[j-1]*2%p;
    std::vector<Prefix> cuts;make_cuts(cuts,Prefix{},1,o.cut);
    if(o.hi==inf)o.hi=cuts.size();
    check(o.lo<=o.hi && o.hi<=cuts.size(),"interval outside cut table; use --plan for its size");
    Bound bound(o.cut);
    Word sel=0,upper=0;
    for(Word id=o.lo;id<o.hi;++id) if(id%o.shards==o.shard) {
        Word b=bound.get(o,cuts[id]);++sel;upper+=b;
        if(o.mode==Mode::list) std::cout<<id<<' '<<cuts[id].bits<<' '<<b<<'\n';
    }
    std::cerr<<"cut_depth "<<o.cut<<" total_cuts "<<cuts.size()<<" selected_cuts "<<sel
             <<" centered_prefix_upper_bound "<<upper<<'\n';
    if(o.mode==Mode::plan || o.mode==Mode::list)return 0;
    Word next=o.lo;
    Checkpoint record(o);Suffixes suffix;Search search(o,suffix);
    record.load(next,search.total);
    check(next>=o.lo && next<=o.hi,"invalid checkpoint position");
    auto start=std::chrono::steady_clock::now();
    for(Word id=next;id<o.hi;++id) if(id%o.shards==o.shard) {
        auto old=search.total.reps;
        search.prefix(cuts[id],o.cut);++search.total.cuts;
        record.save(id+1,search.total);
        if(o.detail) std::cerr<<"completed_cut "<<id<<" representatives "<<search.total.reps-old
                              <<" total "<<search.total.reps<<'\n';
    }
    record.save(o.hi,search.total);
    const auto& t=search.total;
    check(t.cuts==sel && (o.mode!=Mode::solve || t.st.inputs==t.reps),"cut coverage mismatch");
    std::cerr<<"complete cuts "<<t.cuts<<" joined "<<t.joined<<" representatives "<<t.reps
             <<" centered "<<t.centered<<" sumhash "<<t.sumhash<<" xorhash "<<t.xorhash
             <<" consistent "<<t.st.consistent<<" linear "<<t.st.linear<<" odd "<<t.st.odd
             <<" balanced "<<t.st.weight<<" real "<<t.st.real<<" affine "<<t.st.affine
             <<" first_E "<<t.first_e<<" first_F "<<t.first_f
             <<" seconds_this_process "<<std::chrono::duration<double>(std::chrono::steady_clock::now()-start).count()<<'\n';
    return 0;
}
}
#ifndef AFFINE53_ORBITS_LIBRARY
int main(int argc,char** argv) {
    try{return orbits::run(argc,argv);}
    catch(const std::exception& x){std::cerr<<"error: "<<x.what()<<'\n';return 2;}
}
#endif
