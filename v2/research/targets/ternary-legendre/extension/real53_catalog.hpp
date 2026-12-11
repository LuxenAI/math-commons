// Shard traversal and a checksummed, per-cut journal for real word catalogs.
// On a resumed invocation stdout replays every committed word before adding new
// rows. Redirect to a fresh/overwritten output file to recover the full shard.
#ifndef REAL53_CATALOG_HPP
#define REAL53_CATALOG_HPP
#ifndef AFFINE53_ORBITS_LIBRARY
#define AFFINE53_ORBITS_LIBRARY
#include "affine53_orbits.cpp"
#endif

namespace real53_catalog {
using orbits::Total;
inline void write_all(int fd,const std::string& s) {
    std::size_t at=0;
    while(at<s.size()) {
        auto wrote=::write(fd,s.data()+at,s.size()-at);
        if(wrote<0 && errno==EINTR)continue;
        check(wrote>0,"cannot append catalog journal");at+=std::size_t(wrote);
    }
}
inline void replay(const std::string& s) {
    std::cout<<s;std::cout.flush();check(bool(std::cout),"catalog output failed");
}
inline Word selected(Word at,const orbits::Options& o) {
    while(at<o.hi && at%o.shards!=o.shard)++at;
    return at;
}
class Journal {
    std::string file,signature;
    int lock_fd=-1,fd=-1;
public:
    Journal(const orbits::Options& o,const std::string& tag):file(o.checkpoint) {
        if(file.empty())return;
        std::ostringstream key;key<<"real53-catalog-v1 "<<tag<<' '<<o.cut<<' '<<o.weight
            <<' '<<o.lo<<' '<<o.hi<<' '<<o.shard<<' '<<o.shards<<'\n';
        signature=key.str();
        lock_fd=::open((file+".lock").c_str(),O_CREAT|O_RDWR,0600);
        check(lock_fd>=0 && ::flock(lock_fd,LOCK_EX|LOCK_NB)==0,"catalog checkpoint locked or unavailable");
        fd=::open(file.c_str(),O_RDWR|O_APPEND);
        if(fd<0) {
            check(errno==ENOENT,"cannot open catalog journal");
            // Write the initial header to a temporary inode just as for a cut.
            std::string tmp=file+".new";
            int initial=::open(tmp.c_str(),O_CREAT|O_TRUNC|O_WRONLY,0600);
            check(initial>=0,"cannot create catalog journal");
            write_all(initial,signature);
            check(::fsync(initial)==0 && ::close(initial)==0 &&
                  std::rename(tmp.c_str(),file.c_str())==0,"cannot initialize catalog journal");
            fd=::open(file.c_str(),O_RDWR|O_APPEND);
            check(fd>=0,"cannot reopen catalog journal");
        }
    }
    ~Journal(){if(fd>=0)::close(fd);if(lock_fd>=0)::close(lock_fd);}
    template<std::size_t N>
    Word load(const orbits::Options& o,Total& total,std::array<Word,N>& counters) {
        Word next=selected(o.lo,o);
        if(file.empty())return next;
        std::ifstream in(file,std::ios::binary);
        std::string line,words;
        check(bool(std::getline(in,line)) && !in.eof() && line+'\n'==signature,
              "wrong catalog journal or incomplete header");
        off_t good=off_t(signature.size());
        while(std::getline(in,line)) {
            // All legitimate records end in a newline. Only unfinished suffixes
            // are recoverable; complete frames with invalid checksums are errors.
            if(in.eof())break;
            if(line.rfind("word ",0)==0){words+=line+'\n';continue;}
            auto pos=line.rfind(' ');
            check(pos!=std::string::npos,"malformed catalog commit");
            auto row=line.substr(0,pos);
            check(orbits::checksum(words+row)==number(line.substr(pos+1)),"catalog checksum mismatch");
            std::istringstream fields(row);std::string cut,extra;Word id;
            check(bool(fields>>cut>>id) && cut=="cut" && next<o.hi && id==next,"catalog cut out of order");
            Word prior_cuts=total.cuts;
            check(orbits::read_total(fields,total) && total.cuts==prior_cuts+1,"catalog totals missing");
            for(auto& c:counters)check(bool(fields>>c),"catalog counters missing");
            check(!(fields>>extra),"unexpected catalog fields");
            replay(words);
            good+=off_t(words.size()+line.size()+1);words.clear();
            next=selected(id+1,o);
        }
        check(in.eof() && !in.bad(),"catalog journal read failed");
        auto size=::lseek(fd,0,SEEK_END);
        check(size>=good,"invalid catalog length");
        if(size>good)check(::ftruncate(fd,good)==0 && ::fsync(fd)==0,"cannot discard incomplete catalog cut");
        return next;
    }
    template<std::size_t N>
    void commit(Word id,const Total& total,const std::array<Word,N>& counters,const std::string& words) {
        if(fd>=0) {
            std::ostringstream meta;meta<<"cut "<<id<<' ';orbits::write_total(meta,total);
            for(auto c:counters) meta<<' '<<c;
            std::string frame=words+meta.str();
            write_all(fd,frame+' '+std::to_string(orbits::checksum(frame))+'\n');
            check(::fsync(fd)==0,"catalog checkpoint flush failed");
        }
        replay(words);
    }
};
// The observer gets all centered representatives and their stabilizer sizes.
// An E contains a reflection exactly when this stabilizer size is even.
// Caller owns the counter schema and signature; update its tag on semantic changes.
template<std::size_t N,class Observer>
int scan(int argc,char** argv,const std::string& tag,const std::array<const char*,N>& names,Observer observe) {
    check(argc>=2 && std::string(argv[1])=="--scan","expected --scan");
    std::vector<char*> args(argv,argv+argc);char count[]="--count";args[1]=count;
    auto o=orbits::options(argc,args.data());
    check(o.weight==-1 || o.weight==16 || o.weight==17,"catalog requires a 17-element input");
    orbits::powers[0]=1;
    for(int j=1;j<orbits::n;++j)orbits::powers[j]=2*orbits::powers[j-1]%p;
    std::vector<orbits::Prefix> cuts;orbits::make_cuts(cuts,orbits::Prefix{},1,o.cut);
    if(o.hi==orbits::inf)o.hi=cuts.size();
    check(o.lo<=o.hi && o.hi<=cuts.size(),"range exceeds orbit cut table");
    std::array<Word,N> counters{};
    std::ostringstream words;
    Journal journal(o,tag);
    orbits::Suffixes suffix;
    orbits::Search search(o,suffix,[&](Word e,int stab){observe(e,stab,counters,words);});
    Word next=journal.load(o,search.total,counters);
    for(Word id=next;id<o.hi;id=selected(id+1,o)){
        words.str("");words.clear();search.prefix(cuts[id],o.cut);++search.total.cuts;
        journal.commit(id,search.total,counters,words.str());
        if(o.detail)std::cerr<<"completed_cut "<<id<<" representatives "<<search.total.reps<<'\n';
    }
    Word expected=0;
    for(Word id=selected(o.lo,o);id<o.hi;id=selected(id+1,o))++expected;
    const auto& t=search.total;check(t.cuts==expected,"catalog coverage mismatch");
    std::cerr<<"complete cuts "<<t.cuts<<" joined "<<t.joined<<" representatives "<<t.reps
             <<" centered "<<t.centered<<" sumhash "<<t.sumhash<<" xorhash "<<t.xorhash;
    for(std::size_t i=0;i<N;++i)std::cerr<<' '<<names[i]<<' '<<counters[i];
    std::cerr<<'\n';
    return 0;
}
}
#endif
