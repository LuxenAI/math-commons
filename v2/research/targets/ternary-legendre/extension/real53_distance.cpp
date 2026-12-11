// Exact nearest complementary profiles on the supplied asymmetric real-word catalog.
#include <algorithm>
#include <array>
#include <cstdint>
#include <cstdlib>
#include <fstream>
#include <iostream>
#include <limits>
#include <map>
#include <numeric>
#include <set>
#include <sstream>
#include <stdexcept>
#include <string>
#include <utility>
#include <vector>

namespace search53 {
using Mask=std::uint64_t;
constexpr int p=53,n=26;
constexpr Mask ring=(Mask(1)<<p)-1;
using Profile=std::array<int8_t,n>;
using Projection=std::array<int16_t,n>;
struct Word {Mask e,f;};
struct Group {Profile d{};Projection w{};Word first{},second{};};
void need(bool ok,const std::string& why){if(!ok)throw std::runtime_error(why);}
int pop(Mask x){return __builtin_popcountll(x);}
Mask rotate(Mask x,int k){return ((x<<k)&ring)|(x>>(p-k));}
int power(int k){int a=1;for(int i=0;i<k;++i)a=2*a%p;return a;}
template<class V> V shift(V v,int k){std::rotate(v.begin(),v.begin()+k,v.end());return v;}
Mask integer(const std::string& x){
    need(!x.empty() && x.find_first_not_of("0123456789")==x.npos,"invalid decimal mask");
    return std::stoull(x);
}
Profile profile(const Word& x){
    need(x.e<=ring && x.f<=ring && !(x.e&x.f) && pop(x.e)==17 && pop(x.f)==18,"invalid digit masks");
    Mask rev=0,necklace=0;int sum=0,k=1;
    for(int i=0;i<p;++i)if((x.e>>i)&1){sum+=i;rev|=Mask(1)<<((p-i)%p);}
    need(sum%p==0 && rev!=x.e,"17-set is uncentered or reflected");
    for(int i=0;i<52;++i){necklace=(necklace<<1)|((x.e>>k)&1);k=2*k%p;}
    constexpr Mask m52=(Mask(1)<<52)-1;
    for(int i=1;i<52;++i)need(necklace>(((necklace<<i)&m52)|(necklace>>(52-i))),
                               "17-set is not the unique canonical dilation");
    Profile d{};Mask g=ring^x.e^x.f;
    k=1;
    for(int i=0;i<n;++i,k=2*k%p){
        Mask er=rotate(x.e,k),fr=rotate(x.f,k);
        need(pop(x.e&fr)==pop(x.f&er),"nonreal word");
        int m=pop(x.e&er)+pop(x.f&fr)+pop(g&rotate(g,k));
        need(m%2==1,"nonintegral lag coefficient");d[i]=int8_t((m-17)/2);
    }
    need(std::accumulate(d.begin(),d.end(),0)==0,"invalid agreement total");return d;
}
// An integer circulant projection chosen to approximate complementary Fourier
// energies. Correctness uses the exact integer Gram matrix alone.
constexpr std::array<int,n> weights={64,62,57,37,-20,-51,17,-55,31,-34,-28,-40,-13,
                                     -59,43,-6,-63,60,48,9,-61,53,24,-46,2,-64};
int gram_bound(){
    std::array<int,n> g{};
    for(int k=0;k<n;++k)for(int j=0;j<n;++j)g[k]+=weights[j]*weights[(j+k)%n];
    auto sorted=g;std::sort(sorted.begin(),sorted.end());int center=sorted[n/2];
    int bound=0;for(int a:g)bound+=std::abs(a-center);return bound;
}
const int gram=gram_bound();
Projection project(const Profile& d){
    Projection out{};
    for(int k=0;k<n;++k){
        int sum=0;for(int j=0;j<n;++j)sum+=weights[(k+j)%n]*d[j];
        need(sum>=-32767 && sum<=32767,"integer projection overflows");out[k]=int16_t(sum);
    }
    return out;
}
struct Catalog {
    std::vector<Group> groups;
    std::map<Profile,int> ids;
    std::set<std::pair<Mask,Mask>> seen;
    void add(Word x){
        auto d=profile(x);x.f=std::min(x.f,ring^x.e^x.f);
        need(seen.emplace(x.e,x.f).second,"duplicate word up to color exchange");
        auto key=d;for(int j=1;j<n;++j)key=std::min(key,shift(d,j));
        auto it=ids.find(key);
        if(it!=ids.end()){auto& g=groups[it->second];if(!g.second.e)g.second=x;return;}
        ids.emplace(key,int(groups.size()));
        auto w=project(d);
        int peak=int(std::max_element(w.begin(),w.end())-w.begin());
        groups.push_back({shift(d,(n-peak)%n),shift(w,peak),x,{}});
    }
    void read(const std::string& name){
        std::ifstream file(name);need(bool(file),"cannot open "+name);std::string line;
        unsigned at=0;
        while(std::getline(file,line)){
            ++at;
            try{
                std::istringstream in(line);std::string tag,e,f,meta,phase,label,value,extra;
                need(bool(in>>tag>>e>>f) && tag=="word","expected word E F");
                Word x{integer(e),integer(f)};
                if(in>>meta){
                    need(meta=="phase" && bool(in>>phase>>label>>value) && label=="Q" && !(in>>extra),
                         "invalid annotation");
                    Mask q=1;Profile d=profile(x);
                    // q_s = 1 + (M(s)-17)/2 mod 2 at every nonzero lag:
                    // M(s)=p-2(|E|+|F|)+2C_EE+2C_FF+2C_EF.
                    for(int j=0;j<n;++j){int s=power(j);
                        if((int(d[j])+1)%2)q|=(Mask(1)<<s)|(Mask(1)<<(p-s));}
                    bool sub=true;for(int s=1;s<p;++s)sub&=(((q>>s)^(q>>(23*s%p)))&1)==0;
                    need(sub && integer(value)==q &&
                         phase==(q==ring?"zero":(q==1?"one":"f8192")),"incorrect phase or energy");
                }
                add(x);
            }catch(const std::exception& e){throw std::runtime_error(name+":"+std::to_string(at)+": "+e.what());}
        }
        need(file.eof() && !file.bad(),"failed reading "+name);
    }
};
int raw_distance(const Profile& a,const Profile& b){
    int sum=0;for(int i=0;i<n;++i){int d=a[i]+b[i];sum+=d*d;}return sum;
}
struct Result {
    int bound=std::numeric_limits<int>::max();
    Word x{},y{};
    int multiplier=1;
    bool distinct,positive;
    explicit Result(bool unique=false,bool nonzero=false):distinct(unique),positive(nonzero){}
    bool improves(int value) const {return value<bound && (!positive || value>0);}
    bool permitted(const Group& a,const Group& b)const{return !distinct || &a!=&b || a.second.e;}
    void update(const Group& a,const Group& b,int value) {
        if(!improves(value) || !permitted(a,b))return;
        Word one=a.first,two=(&a==&b && distinct)?a.second:b.first;
        auto d=profile(one),e=profile(two);
        int best=std::numeric_limits<int>::max(),u=0;
        for(int k=0;k<n;++k){int v=raw_distance(d,shift(e,k));if(v<best && (!positive || v>0)){best=v;u=power(k);}}
        need(best<=value,"unrecoverable relative rotation");
        bound=best;x=one;y=two;multiplier=u;
    }
};
void brute(const std::vector<Group>& g,const std::vector<int>& selected,Result& result){
    for(std::size_t j=0;j<selected.size();++j){
        const auto& b=g[selected[j]];
        std::array<Profile,n> rotations{};
        for(int k=0;k<n;++k)rotations[k]=shift(b.d,k);
        for(std::size_t i=0;i<=j;++i){
            const auto& a=g[selected[i]];
            if(!result.permitted(a,b))continue;
            for(const auto& rotated:rotations){
                int score=raw_distance(a.d,rotated);
                if(result.improves(score))result.update(a,b,score);
            }
        }
    }
}
struct Node {
    Projection lo,hi;
    int left=-1,right=-1,start=0,end=0,max_id=0;
};
struct Tree {
    const std::vector<Group>& words;
    std::vector<int> ids;
    std::vector<Node> nodes;
    std::uint64_t queries=0,visited=0,leaves=0,tested=0;
    Tree(const std::vector<Group>& groups,std::vector<int> active):words(groups),ids(std::move(active)){
        nodes.reserve(2*ids.size());if(!ids.empty())build(0,int(ids.size()));
    }
    int build(int begin,int end){
        int ix=int(nodes.size());nodes.emplace_back();
        Node& z=nodes[ix];z.start=begin;z.end=end;z.lo.fill(32767);z.hi.fill(-32767);
        for(int k=begin;k<end;++k){int id=ids[k];z.max_id=std::max(z.max_id,id);
            for(int j=0;j<n;++j){z.lo[j]=std::min(z.lo[j],words[id].w[j]);z.hi[j]=std::max(z.hi[j],words[id].w[j]);}}
        if(end-begin<=12)return ix;
        int axis=0;for(int j=1;j<n;++j)if(z.hi[j]-z.lo[j]>z.hi[axis]-z.lo[axis])axis=j;
        int middle=(end+begin)/2;
        std::nth_element(ids.begin()+begin,ids.begin()+middle,ids.begin()+end,[&](int a,int b){
            auto x=words[a].w[axis],y=words[b].w[axis];return x==y?a<b:x<y;});
        z.left=build(begin,middle);z.right=build(middle,end);
        return ix;
    }
    void visit(int id,const Projection& want,const Profile& d,int node,Result& result){
        auto& z=nodes[node];
        if(z.max_id<id)return;
        ++visited;
        std::int64_t norm=0;
        for(int i=0;i<n;++i){
            int e=std::max({int(z.lo[i])-int(want[i]),int(want[i])-int(z.hi[i]),0});
            norm+=std::int64_t(e)*e;
        }
        if(norm>=std::int64_t(gram)*result.bound)return;
        if(z.left>=0){visit(id,want,d,z.left,result);visit(id,want,d,z.right,result);return;}
        ++leaves;
        for(int i=z.start;i<z.end;++i){
            int other=ids[i];if(other<id)continue;
            if(!result.permitted(words[id],words[other]))continue;
            ++tested;
            int score=raw_distance(d,words[other].d);
            if(result.improves(score))result.update(words[id],words[other],score);
        }
    }
    void run(Result& result){
        if(nodes.empty())return;
        for(int id:ids)for(int k=0;k<n;++k){
            auto want=shift(words[id].w,(n-k)%n);
            for(auto& x:want)x=-x;
            ++queries;visit(id,want,shift(words[id].d,k),0,result);
        }
    }
};
struct Summary {int active;std::uint64_t queries,visited,leaves,tested;};
Summary search(const std::vector<Group>& groups,Result& result){
    // A real self-alignment or a two-word control gives a finite upper bound.
    for(const auto& a:groups)if(result.permitted(a,a))
        for(int k=0;k<14;++k){int v=raw_distance(a.d,shift(a.d,k));if(result.improves(v))result.update(a,a,v);}
    if(groups.size()>1)
        for(int k=0;k<n;++k)
            result.update(groups[0],groups[1],raw_distance(groups[0].d,shift(groups[1].d,k)));
    need(result.x.e!=0,"no eligible pair");
    int low=32767;
    for(const auto& a:groups)for(auto x:a.w)low=std::min(low,int(x));
    std::vector<std::pair<std::int64_t,int>> ranked;ranked.reserve(groups.size());
    for(int i=0;i<int(groups.size());++i){
        std::int64_t excess=0;
        for(int v:groups[i].w){int x=std::max(v+low,0);excess+=std::int64_t(x)*x;}
        ranked.emplace_back(excess,i);
    }
    std::sort(ranked.begin(),ranked.end());
    std::vector<int> warm;
    for(int i=0;i<std::min(400,int(ranked.size()));++i)warm.push_back(ranked[i].second);
    brute(groups,warm,result);
    std::vector<int> active;for(auto [bound,id]:ranked)
        if(bound<std::int64_t(gram)*result.bound)active.push_back(id);
    int total=int(active.size());
    Tree tree(groups,std::move(active));tree.run(result);
    return {total,tree.queries,tree.visited,tree.leaves,tree.tested};
}
std::array<int,3> counts(const Word& x,const Word& y,int u,int s){
    std::array<int,3> out{};auto digit=[](const Word& t,int p){return (t.e>>p)&1?0:((t.f>>p)&1?1:2);};
    for(int j=0;j<p;++j) {
        ++out[(digit(x,(j+s)%p)-digit(x,j)+3)%3];
        ++out[(digit(y,u*(j+s)%p)-digit(y,u*j%p)+3)%3];
    }
    return out;
}
void witness(const Result& result){
    std::map<int,int> hist;int total=0;
    for(int s=1;s<p;++s){
        auto c=counts(result.x,result.y,result.multiplier,s);
        int u=c[0]+2-c[2],v=c[1]-c[2],sq=u*u-u*v+v*v;
        need(v==0,"witness not real at physical lag");++hist[sq];total+=sq;
    }
    need(total==18*result.bound,"all-lag residual mismatch");
    std::cout<<"squared_component_distance "<<result.bound<<" squared_complex_residual "<<total
             <<" multiplier "<<result.multiplier<<"\nword "<<result.x.e<<' '<<result.x.f
             <<"\nword "<<result.y.e<<' '<<result.y.f<<"\nall_52_squared_residuals";
    for(auto [sq,n]:hist)std::cout<<' '<<sq<<':'<<n;std::cout<<'\n';
}
void selftest(){
    // Each mask pair below is checked from its 53 positions before use.
    const Word affine{140812156060566,2383202481079400};
    const Word left{1134723388750615,2839834965098536},right{3448425036390678,286425634018913};
    const Word homometric_a{5651495158628702,2501443479550080},homometric_b{730095084149078,6827045745084072};
    Catalog c;
    for(auto w:{affine,left,right,homometric_a,homometric_b})c.add(w);
    need(c.groups.size()==4 && c.seen.size()==5,"profile orbit collapse control");
    for(auto w:{Word{3543749601003798,5067006537679081},
        Word{637307138941206,6808498323887712},
        Word{4926920270367510,1187921820423368},
        Word{6702627214330134,8343058028200},
        Word{7129668797214,7293072304379936},
        Word{2966624105935319,6021545269495304},
        Word{4593215546466582,4092840366343296},
        Word{8169375689346975,837286704918592},
        Word{4649286528768415,1778103891010112},
        Word{2270491897297175,5810021442781408},
        Word{4299281434934,4063806662145088},
        Word{283803428921630,709330247241888},
        Word{141976055470390,1145710747952841},
        Word{165226603610391,3669242148337856},
        Word{2401335610560886,5701188054033033},
        Word{858862531003670,2465474613156488}})c.add(w);
    std::vector<int> ids(c.groups.size());std::iota(ids.begin(),ids.end(),0);
    for(bool distinct:{false,true})for(bool positive:{false,true}){
        Result z(distinct,positive),reference(distinct,positive);
        search(c.groups,z);
        brute(c.groups,ids,reference);
        // Exercise internal tree splits with a strictly loose incumbent.
        Result tree_only(distinct,positive);
        tree_only.update(c.groups[1],c.groups[3],raw_distance(c.groups[1].d,c.groups[3].d));
        need(tree_only.bound>reference.bound,"tree control initialization");
        Tree tree(c.groups,ids);tree.run(tree_only);
        need(tree.nodes.size()>1 && tree_only.bound==reference.bound,"tree missed control optimum");
        need(z.bound==(distinct?28:20) && z.bound==reference.bound,"nearest-distance controls");
        witness(z);
    }
    Catalog homometric;
    homometric.add(homometric_a);homometric.add(homometric_b);
    Result two(true);
    search(homometric.groups,two);
    need(two.x.e!=two.y.e && two.bound>0,"distinct words in a single profile orbit");
    witness(two);
    for(Word bad:{Word{affine.e,affine.f|affine.e},Word{affine.e,0},
                  Word{rotate(affine.e,1),rotate(affine.f,1)},Word{ring+1,affine.f}}){
        bool failed=false;
        try{profile(bad);}catch(const std::runtime_error&){failed=true;}
        need(failed,"invalid mask accepted");
    }
    bool duplicate=false;
    try{c.add({affine.e,ring^affine.e^affine.f});}catch(const std::runtime_error&){duplicate=true;}
    need(duplicate,"duplicate inverse color orientation accepted");
    need(gram==55485,"projection Gram bound");
    std::cout<<"nearest-distance controls passed\n";
}
int run(int argc,char** argv){
    bool check=false,distinct=false,positive=false,controls=false;Catalog c;
    for(int i=1;i<argc;++i){
        std::string a=argv[i];
        if(a=="--brute-check")check=true;
        else if(a=="--distinct")distinct=true;
        else if(a=="--positive")positive=true;
        else if(a=="--selftest")controls=true;
        else if(a.rfind("--",0)==0)throw std::runtime_error("unknown option "+a);
        else c.read(a);
    }
    if(controls){selftest();if(c.groups.empty())return 0;}
    need(!c.groups.empty(),"supply nonempty word catalogs");
    Result best(distinct,positive);auto s=search(c.groups,best);
    if(check){
        need(c.groups.size()<=2048,"brute check limited to 2048 profile groups");
        std::vector<int> ids(c.groups.size());std::iota(ids.begin(),ids.end(),0);
        Result exact(distinct,positive);brute(c.groups,ids,exact);need(exact.bound==best.bound,"brute force differs");
    }
    std::cout<<"scope supplied_catalog_only words "<<c.seen.size()<<" profile_orbits "<<c.groups.size()
             <<" require_inequivalent_words "<<distinct<<" require_positive_error "<<positive<<" exact_gram_bound "<<gram
             <<" active_profiles "<<s.active<<" queries "<<s.queries<<" nodes "<<s.visited
             <<" leaves "<<s.leaves<<" leaf_candidate_pairs "<<s.tested<<'\n';
    witness(best);return 0;
}
}
int main(int argc,char** argv){
    try{return search53::run(argc,argv);}
    catch(const std::exception& e){std::cerr<<"error: "<<e.what()<<'\n';return 2;}
}
