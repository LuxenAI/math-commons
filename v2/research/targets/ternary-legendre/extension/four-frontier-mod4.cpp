// Exact additive modulo-four joins on four prescribed changes.
#define FOUR_PROGRESSIONS_LIBRARY
#include "four-progressions.cpp"
#include <cmath>
#include <tuple>
namespace mod4 {
using Bits=__uint128_t;
constexpr int capacity=120;
Bits flag(int i){return Bits(1)<<i;}
int first(Bits x){return U(x)?__builtin_ctzll(U(x)):64+__builtin_ctzll(U(x>>64));}
int count(Bits x){return wt(U(x))+wt(U(x>>64));}
struct Vec{
    Bits lo=0,hi=0;
    Vec operator+(Vec b)const{return {lo^b.lo,hi^b.hi^(lo&b.lo)};}
    Vec operator-()const{return {lo,hi^lo};}
    bool operator==(Vec b)const{return lo==b.lo && hi==b.hi;}
    int dot(Vec b)const{return (count(lo&b.lo)+2*count((hi&b.lo)^(lo&b.hi)))&3;}
    void set(int i,int d){if(d&1)lo|=flag(i);if(d&2)hi|=flag(i);}
};
struct Basis4{
    std::array<Vec,capacity> odd{};
    std::array<Bits,capacity> even{};
    int rank=0;
    void insert(Vec v){
        while(v.lo){
            int i=first(v.lo);
            if(!odd[i].lo){odd[i]=v;++rank;v.hi=v.lo;break;}
            v=v+odd[i];
        }
        for(Bits y=v.hi;y;){
            int i=first(y);
            if(!even[i]){even[i]=y;++rank;break;}
            y^=even[i];
        }
    }
    bool contains(Vec v)const{
        while(v.lo){int i=first(v.lo);if(!odd[i].lo)return false;v=v+odd[i];}
        while(v.hi){int i=first(v.hi);if(!even[i])return false;v.hi^=even[i];}
        return true;
    }
    template<class Visit> void dual(int size,Visit visit)const{
        for(int j=0;j<size;j++)if(!odd[j].lo){
            Bits b=flag(j);
            for(int i=size-1;i>=0;--i)if(count(odd[i].lo&b)&1)b|=flag(i);
            visit(Vec{0,b});
        }
        for(int j=0;j<size;j++)if(!even[j]){
            Vec v{flag(j),0};
            for(int i=size-1;i>=0;--i)if(count(even[i]&v.lo)&1)v.lo|=flag(i);
            for(int i=size-1;i>=0;--i)if(odd[i].lo){
                int value=v.dot(odd[i]);
                if(value&1)throw std::logic_error("invalid dual parity");
                if(value&2)v.hi|=flag(i);
            }
            visit(v);
        }
    }
};
struct Digit{
    int x=0,y=0;
    Digit operator+(Digit b)const{return {(x+b.x)&3,(y+b.y)&3};}
    Digit operator-()const{return {(-x)&3,(-y)&3};}
    Digit operator*(Digit b)const{return {(x*b.x-y*b.y)&3,(x*b.y+y*b.x-y*b.y)&3};}
    Digit bar()const{return {(x-y)&3,(-y)&3};}
};
using Poly=std::array<Digit,60>;
struct System{
    Solver& original;
    int p;
    U free=0,fix0=0,fix1=0;
    Vec target;
    std::array<std::array<Vec,3>,60> col{};
    Poly product(const Poly& a,const Poly& b)const{
        Poly c{};
        for(int i=0;i<p;i++)if(a[i].x||a[i].y)
            for(int j=0;j<p;j++)if(b[j].x||b[j].y)c[(i+j)%p]=c[(i+j)%p]+a[i]*b[j];
        return c;
    }
    Poly star(const Poly& a)const{
        Poly b{};for(int i=0;i<p;i++)b[(p-i)%p]=a[i].bar();return b;
    }
    Vec pack(const Poly& q)const{
        Vec v;for(int i=0;i<p;i++){v.set(2*i,q[i].x);v.set(2*i+1,q[i].y);}return v;
    }
    explicit System(Solver& s):original(s),p(s.p){
        const std::array<Digit,3> roots={Digit{1,0},Digit{0,1},Digit{3,3}};
        Poly delta{};
        for(int i:s.sites)delta[i]=roots[s.xfixed[i]]+-roots[s.yfixed[i]];
        auto dual=star(delta),t=product(delta,dual),ts=product(t,t);
        Digit jt;for(int i=0;i<p;i++)jt=jt+t[i];
        Poly rhs{};
        for(int i=0;i<p;i++)rhs[i]=Digit{2*(p+1),0}*t[i]+Digit{-2,0}*jt+-ts[i];
        target=pack(rhs);
        for(int i=0;i<p;i++){
            for(int d=0;d<3;d++){
                Poly a{};for(int j=0;j<p;j++)a[(j+i)%p]=dual[j]*roots[d];
                auto diff=star(a);
                for(int j=0;j<p;j++)diff[j]=diff[j]+-a[j];
                auto v=product(t,diff);
                for(int j=0;j<p;j++)v[2*j%p]=v[2*j%p]+Digit{2,0}*a[j]*a[j];
                col[i][d]=pack(v);
            }
            if(!(col[i][0]+col[i][1]+col[i][2]==Vec{}))throw std::logic_error("nonadditive columns");
            if(s.yfixed[i]<0)free|=bit(i);
            else{
                target=target+-col[i][s.yfixed[i]];
                if(s.xfixed[i]==0)fix0|=bit(i);
                if(s.xfixed[i]==1)fix1|=bit(i);
            }
        }
    }
    void insert(Basis4& span,int i)const{span.insert(col[i][0]);span.insert(col[i][1]);}
    Basis4 basis(U sites)const{
        Basis4 span;for(;sites;sites&=sites-1)insert(span,__builtin_ctzll(sites));return span;
    }
};
struct Arm{
    std::vector<int> site;
    std::array<std::array<Vec,3>,60> residue{};
    std::array<Bits,60> cutoff{};
    Vec initial;U leaves=0,nodes=0;double price=0;
};
struct Search{
    System &s;int full;
    struct Layout{U mask;double cost,left,right;};
    Layout layout(U a)const{
        int ar=s.basis(a).rank,br=s.basis(s.free^a).rank;
        double l=std::ldexp(std::pow(3.,wt(a)),br-full),r=std::ldexp(std::pow(3.,wt(s.free^a)),ar-full);
        return {a,1.8*l+r+15*std::max(0.,l-3000000.),l,r};
    }
    Layout improve(U mask)const{
        Layout best=layout(mask);
        for(int it=0;it<8;it++){
            Layout cur=best;
            for(U x=s.free;x;x&=x-1){
                U i=x&-x;
                auto single=layout(cur.mask^i);if(single.cost<best.cost)best=single;
                U opp=(i&cur.mask)?(s.free^cur.mask):cur.mask;
                for(U y=opp;y;y&=y-1){auto swap=layout(cur.mask^i^(y&-y));if(swap.cost<best.cost)best=swap;}
            }
            if(cur.cost==best.cost)break;
        }
        return best;
    }
    Arm arms[2];
    explicit Search(System& sys):s(sys),full(s.basis(s.free).rank){}
    Arm prepare(U mask){
        Arm out;
        U other=s.free^mask;
        auto base=s.basis(other);
        double best=1e250;
        for(int step=1;step<=s.p/2;step++)for(int center=0;center<s.p;center++){
            std::vector<int> order;
            for(int r=0;r<=s.p/2;r++)for(int sign:{1,-1}){
                if(!r && sign<0)continue;
                int i=(center+sign*r*step+s.p*s.p)%s.p;
                if(mask&bit(i))order.push_back(i);
            }
            for(int reverse=0;reverse<=1;reverse++){
                auto b=base;double price=0,ways=std::pow(3.,order.size());
                for(size_t k=order.size();k-- >0;){
                    price+=std::ldexp(ways,b.rank-full);ways/=3;s.insert(b,order[k]);
                }
                if(price<best){best=price;out.site=order;}
                std::reverse(order.begin(),order.end());
            }
        }
        out.price=best;
        auto span=base;
        std::vector<std::vector<Vec>> chunks(out.site.size());
        for(size_t k=out.site.size();k-- >0;){
            int i=out.site[k],before=span.rank;auto next=span;s.insert(next,i);
            if(before!=next.rank){
                std::array<bool,16> known{};known[0]=true;
                span.dual(2*s.p,[&](Vec dual){
                    int a=dual.dot(s.col[i][0]),b=dual.dot(s.col[i][1]);
                    if(known[a+4*b])return;
                    chunks[k].push_back(dual);
                    auto old=known;
                    for(int u=0;u<16;u++)if(old[u])
                        for(int t=1;t<=3;t++)known[((u%4+t*a)&3)+4*((u/4+t*b)&3)]=true;
                });
                if(std::count(known.begin(),known.end(),true)!=(1<<(next.rank-before)))
                    throw std::logic_error("incomplete quotient characters");
            }
            span=next;
        }
        int count_checks=0;
        for(size_t k=0;k<out.site.size();k++){
            for(auto ch:chunks[k]){
                if(count_checks>=capacity)throw std::length_error("too many characters");
                int j=count_checks++;
                out.initial.set(j,ch.dot(s.target));
                for(int i:out.site)for(int d=0;d<3;d++)out.residue[i][d].set(j,(-ch.dot(s.col[i][d]))&3);
            }
            out.cutoff[k]=flag(count_checks)-1;
        }
        return out;
    }
    struct Entry{U zero,one,hash;unsigned next;};
    std::vector<unsigned> heads;
    std::vector<Entry> entries;
    U cap=8000000,joins=0,balanced=0,hits=0,mask=0;
    static U hash(Vec v){
        auto mix=[](U x){x=(x^(x>>30))*0xbf58476d1ce4e5b9ULL;return (x^(x>>27))*0x94d049bb133111ebULL;};
        return mix(U(v.lo))^mix(U(v.lo>>64)+13)^mix(U(v.hi)+17)^mix(U(v.hi>>64)+29);
    }
    Vec sum(U sites,U zero,U one)const{
        Vec v;for(;sites;sites&=sites-1){int i=__builtin_ctzll(sites);v=v+s.col[i][zero&bit(i)?0:one&bit(i)?1:2];}return v;
    }
    template<int Side>void walk(unsigned k,Vec wanted,Vec total,U zero,U one){
        auto& arm=arms[Side];arm.nodes++;
        if(k==arm.site.size()){
            arm.leaves++;
            if constexpr(Side==0){
                U h=hash(total),idx=h&(heads.size()-1);
                if(entries.size()>=cap)throw std::length_error("left cap exceeded");
                entries.push_back({zero,one,h,heads[idx]});heads[idx]=unsigned(entries.size());
            }else{
                Vec aim=s.target+-total;U h=hash(aim);
                for(unsigned j=heads[h&(heads.size()-1)];j;j=entries[j-1].next){
                    auto& e=entries[j-1];
                    if(e.hash!=h || !(sum(mask,e.zero,e.one)==aim))continue;
                    joins++;
                    U z=zero|e.zero|s.fix0,o=one|e.one|s.fix1,t=s.original.ring^z^o;
                    bool good=false;
                    for(int u:s.original.deficits)if(wt(z)==s.original.h-(u==0) && wt(o)==s.original.h-(u==1))good=true;
                    if(!good)continue;
                    balanced++;
                    if(s.original.verify({z,o,t})){
                        hits++;std::cout<<"pair "<<s.p<<" "<<s.original.pattern<<" "<<s.original.phases<<" "<<z<<" "<<o<<"\n";
                    }
                }
            }
            return;
        }
        int i=arm.site[k];
        for(int d=0;d<3;d++){
            Vec v=wanted+arm.residue[i][d];
            if((v.lo|v.hi)&arm.cutoff[k])continue;
            walk<Side>(k+1,v,total+s.col[i][d],zero|(d==0?bit(i):0),one|(d==1?bit(i):0));
        }
    }
    void run(U a){
        mask=a;
        if(s.basis(s.free).contains(s.target)){
            arms[0]=prepare(a);arms[1]=prepare(s.free^a);
            size_t length=1;double size=std::min(double(cap),std::max(1024.,1.5*layout(a).left));
            while(length<size)length*=2;
            heads.resize(length);entries.reserve(size_t(size));
            walk<0>(0,arms[0].initial,{},0,0);
            walk<1>(0,arms[1].initial,{},0,0);
        }
        std::cout<<"complete "<<s.p<<" "<<s.original.pattern<<" "<<s.original.phases<<" "<<mask<<" "<<full
                 <<" "<<arms[0].nodes<<" "<<arms[1].nodes<<" "<<arms[0].leaves<<" "<<arms[1].leaves
                 <<" "<<joins<<" "<<balanced<<" "<<hits<<"\n";
    }
};
}
int main(int argc,char**argv){
    try{
        if(argc<5)throw std::invalid_argument("length shape phases MASK [plan|improve|profile] [site=digit ...]");
        int p=number(argv[1]);Solver solver(p,argv[2],argv[3],p/4,true);
        U mask;std::string arg=argv[4];auto r=std::from_chars(arg.data(),arg.data()+arg.size(),mask);
        if(r.ec!=std::errc() || r.ptr!=arg.data()+arg.size())throw std::invalid_argument("invalid mask");
        int i=5;std::string mode;
        if(i<argc && std::string(argv[i]).find('=')==std::string::npos)mode=argv[i++];
        for(;i<argc;i++){
            std::string pin=argv[i];auto split=pin.find('=');
            if(split==std::string::npos)throw std::invalid_argument("missing pin value");
            int j=number(pin.substr(0,split).c_str()),d=number(pin.substr(split+1).c_str());
            if(j<0 || j>=p || d<0 || d>2 || solver.xfixed[j]>=0)throw std::invalid_argument("invalid pin");
            solver.xfixed[j]=solver.yfixed[j]=d;
        }
        mod4::System s(solver);mod4::Search engine(s);
        if(mask&~s.free)throw std::invalid_argument("mask contains an edit");
        if(!mode.empty()){
            if(mode!="plan" && mode!="improve" && mode!="profile")throw std::invalid_argument("unknown mode");
            auto l=mode=="improve"?engine.improve(mask):engine.layout(mask);
            std::cout<<"plan "<<l.mask<<" "<<l.left<<" "<<l.right;
            if(mode=="profile")std::cout<<" "<<engine.prepare(mask).price<<" "<<engine.prepare(s.free^mask).price;
            std::cout<<"\n";
        }else engine.run(mask);
    }catch(const std::exception& e){std::cerr<<e.what()<<"\n";return 1;}
    return 0;
}
