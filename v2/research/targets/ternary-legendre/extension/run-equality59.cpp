// Sharded two-mass winding search. Rows are emitted until each cut's end frame.
#define main run_equality_unindexed_main
#include "run-equality.cpp"
#undef main
#include <limits>
namespace eq59 {
using namespace equality;
constexpr int bands=8, subdivisions=4;
struct Both {
    Matrix m;
    std::vector<int> second;
    int targets;
    Both(Search& s, Mask a,Mask c,int size,Counts& count)
        : m(s,a,c,size==s.h?s.h-1:s.h,size==s.h?s.h-1:s.h,count),second(m.m),targets(size==s.h?2:1) {
        for(int i=0;i<m.m;++i)second[i]=m.v[i][m.n];
        if(targets==2)second.back()=mod(second.back()+1);
    }
    bool reduce(std::array<bool,2>& legal) {
        int row=0;
        for(int col=0;col<m.n;++col) {
            int t=row;while(t<m.m&&!m.v[t][col])++t;
            if(t==m.m){m.free.push_back(col);continue;}
            std::swap(m.v[t],m.v[row]);std::swap(second[t],second[row]);
            int inv=inverse(m.v[row][col]);
            for(int j=0;j<=m.n;++j)m.v[row][j]=mod(m.v[row][j]*inv);
            second[row]=mod(second[row]*inv);
            for(int i=0;i<m.m;++i)if(i!=row&&m.v[i][col]){
                int u=m.v[i][col];
                for(int j=0;j<=m.n;++j)m.v[i][j]=mod(m.v[i][j]-u*m.v[row][j]);
                second[i]=mod(second[i]-u*second[row]);
            }
            m.piv.push_back(col);++row;
        }
        for(int i=row;i<m.m;++i){if(m.v[i][m.n])legal[0]=false;if(second[i])legal[1]=false;}
        return legal[0]||legal[1];
    }
    void solve() {
        std::array<bool,2> legal{true,targets==2};
        if(!reduce(legal))return;
        int dim=int(m.free.size()),left=dim/2,right=dim-left;
        m.tally.maxfree=std::max(m.tally.maxfree,dim);
        if(dim>36||m.piv.size()<2)throw std::runtime_error("unsupported matrix shape");
        std::vector<std::pair<int,int>> rank;
        for(int i=0;i<int(m.piv.size());++i){
            int a=0,b=0;for(int j=0;j<dim;++j)if(m.v[i][m.free[j]])(j<left?a:b)++;
            rank.emplace_back(-a*b,i);
        }
        std::sort(rank.begin(),rank.end());int pi=rank[0].second,pj=rank[1].second;
        auto sums=[&](int start,int n,int row){
            std::vector<int> result(1<<n);
            for(int x=1;x<(1<<n);++x){
                int v=result[x&(x-1)]+m.v[row][m.free[start+low(x)]];
                result[x]=v>=prime?v-prime:v;
            }
            return result;
        };
        auto li=sums(0,left,pi),lj=sums(0,left,pj),ri=sums(left,right,pi),rj=sums(left,right,pj);
        int nleft=1<<left;
        std::vector<int> next(nleft),heads(4*nleft,-1);
        auto bucket=[&](int x,int y){return int(((uint32_t(x)*2654435761u)^(uint32_t(y)*2246822519u))&(4*nleft-1));};
        for(int i=0;i<nleft;++i){int b=bucket(li[i],lj[i]);next[i]=heads[b];heads[b]=i;}
        // Project left pairs to a power-of-two grid. Adjacent pivot targets occupy
        // neighboring grid cells, except for a finite-field wrap handled explicitly.
        constexpr int side=512;
        std::array<std::array<Mask,side/64>,side> occupied{};
        for(int i=0;i<nleft;++i)occupied[lj[i]&(side-1)][(li[i]&(side-1))/64]|=Mask(1)<<(li[i]%64);
        for(int rhs=0;rhs<targets;++rhs)if(legal[rhs]){
            if(rhs){for(int i=0;i<m.m;++i)m.v[i][m.n]=second[i];++m.wy;}
            for(int j=0;j<(1<<right);++j){
                int x=m.v[pi][m.n]-ri[j];if(x<0)x+=prime;
                int y=m.v[pj][m.n]-rj[j];if(y<0)y+=prime;
                int xp=x?x-1:prime-1,yp=y?y-1:prime-1;
                int b0=(x&(side-1))/64,b1=(xp&(side-1))/64;
                Mask flag=Mask(1)<<(x%64),flag1=Mask(1)<<(xp%64);
                Mask w=occupied[y&(side-1)][b0]|occupied[yp&(side-1)][b0];
                if(!(w&flag)&&!(((b0==b1?w:occupied[y&(side-1)][b1]|occupied[yp&(side-1)][b1]))&flag1))continue;
                for(auto u:{x,xp})for(auto v:{y,yp})
                    for(int i=heads[bucket(u,v)];i!=-1;i=next[i])
                        if(li[i]==u&&lj[i]==v)m.physical((Mask(j)<<left)|i);
            }
        }
    }
};
struct Query {
    Search& s;
    const std::vector<Anchor>& y;
    const std::vector<int>& ids;
    int cap,blocks;
    std::vector<Mask> data;
    std::array<std::array<int,32>,30> amount{};
    Query(Search& base,const std::vector<Anchor>& a,const std::vector<int>& positions):
        s(base),y(a),ids(positions),cap(8*(s.p+1)*scale/9),blocks(int((ids.size()+63)/64)),data(size_t(s.half)*32*blocks) {
        for(int i=0;i<int(ids.size());++i)for(int k=0;k<s.half;++k){
            int b=bin(y[ids[i]].power[k]);++amount[k][b];at(k,b)[i/64]|=Mask(1)<<(i%64);
        }
        for(int k=0;k<s.half;++k)for(int b=1;b<32;++b){amount[k][b]+=amount[k][b-1];
            for(int j=0;j<blocks;++j)at(k,b)[j]|=at(k,b-1)[j];}
    }
    int bin(int z)const{return std::min(31,std::max(0,z)*32/(cap+1));}
    Mask* at(int k,int b){return data.data()+size_t(32*k+b)*blocks;}
    template<class Fn>void visit(const Anchor& a,int lower,Fn fn) {
        if(ids.empty())return;
        int start=int(std::lower_bound(ids.begin(),ids.end(),lower)-ids.begin());
        std::array<int,30> upper{},order{};std::array<Mask*,30> sets{};
        for(int k=0;k<s.half;++k){upper[k]=cap-a.power[k];order[k]=k;}
        std::sort(order.begin(),order.begin()+s.half,[&](int u,int v){return amount[u][bin(upper[u])]<amount[v][bin(upper[v])];});
        for(int k=0;k<s.half;++k)sets[k]=at(order[k],bin(upper[order[k]]));
        for(int j=start/64;j<blocks;++j){
            Mask bits=sets[0][j]&sets[1][j];if(j==start/64)bits&=~Mask(0)<<(start%64);
            for(int k=2;k<s.half&&bits;++k)bits&=sets[k][j];
            while(bits){int i=64*j+low(bits);bits&=bits-1;const auto& c=y[ids[i]];bool ok=true;
                for(int k=0;k<s.half&&ok;++k)ok=c.power[order[k]]<=upper[order[k]];
                if(ok)fn(c);}
        }
    }
};
Mask hash(Mask h,Mask v){for(int j=0;j<8;++j){h^=v&255;h*=1099511628211ULL;v>>=8;}return h;}
}
int main(int argc,char**argv){
    using namespace eq59;
    if(argc!=7)throw std::invalid_argument("usage: run-equality59 p size r z solve|count pass|both [cut IDs on stdin]");
    int p=std::stoi(argv[1]),sz=std::stoi(argv[2]),r=std::stoi(argv[3]),z=std::stoi(argv[4]);
    std::string mode=argv[5],solver=argv[6];Search s(p,p/2);
    if((mode!="solve"&&mode!="count")||(solver!="pass"&&solver!="both")||(sz!=s.h&&sz!=s.h-1)
       ||6*(r+z)!=4*sz+4||r<1||z<r||sz<2*z)throw std::invalid_argument("invalid task");
    int total=s.half*bands*subdivisions;std::vector<bool> wanted(total);
    int cut;while(std::cin>>cut){if(cut<0||cut>=total||wanted[cut])throw std::invalid_argument("invalid cut");wanted[cut]=true;}
    auto collect=[&](int q){Geometry g(s,sz,q,true);g.compose(0,sz,false);return std::move(g.anchors);};
    auto x=collect(r);std::vector<Anchor> ys;if(r!=z)ys=collect(z);const auto& y=r==z?x:ys;
    int cap=8*(p+1)*scale/9;
    std::array<int,bands> threshold{};
    for(int b=0;b<bands-1;++b)threshold[b]=cap*(1<<b)/64;
    threshold.back()=cap+4096;
    std::array<std::array<int,bands>,30> amount{};
    for(const auto& c:y)for(int k=0;k<s.half;++k){
        int b=std::lower_bound(threshold.begin(),threshold.end(),c.power[k])-threshold.begin();
        if(b==bands)throw std::logic_error("large spectrum");++amount[k][b];
    }
    for(int k=0;k<s.half;++k)for(int b=1;b<bands;++b)amount[k][b]+=amount[k][b-1];
    std::vector<std::vector<int>> assigned(total);Mask hx=14695981039346656037ULL,hy=hx;
    for(int i=0;i<int(x.size());++i){
        const auto& a=x[i];int best=-1,bound=std::numeric_limits<int>::max();
        for(int k=0;k<s.half;++k){
            int b=std::lower_bound(threshold.begin(),threshold.end(),cap-a.power[k])-threshold.begin();
            if(b==bands)throw std::logic_error("uncapped query");
            if(amount[k][b]<bound){bound=amount[k][b];best=k*bands+b;}
        }
        assigned[best*subdivisions+i%subdivisions].push_back(i);hx=hash(hx,a.bits);
    }
    for(const auto& a:y)hy=hash(hy,a.bits);
    std::cout<<"meta "<<p<<" "<<sz<<" "<<r<<" "<<z<<" "<<total<<" "<<x.size()<<" "<<y.size()<<" "<<hx<<" "<<hy<<"\n";
    std::cout<<"sizes";for(const auto& v:assigned)std::cout<<" "<<v.size();std::cout<<"\n"<<std::flush;
    for(int g=0;g<total/subdivisions;++g){
        int first=g*subdivisions,k=g/bands,b=g%bands;bool needed=false;
        for(int c=first;c<first+subdivisions;++c)needed|=wanted[c]&&!assigned[c].empty();
        std::vector<int> ids;
        if(needed)for(int j=0;j<int(y.size());++j)if(y[j].power[k]<=threshold[b])ids.push_back(j);
        Query index(s,y,ids);
        for(int c=first;c<first+subdivisions;++c)if(wanted[c]){
            std::cout<<"begin "<<c<<" "<<assigned[c].size()<<"\n";Counts stats;Mask h=14695981039346656037ULL;
            for(int i:assigned[c]){
                h=hash(h,x[i].bits);
                index.visit(x[i],r==z?i:0,[&](const Anchor& a){
                    ++stats.joint;if(mode=="count")return;
                    stats.systems+=sz==s.h?2:1;
                    if(solver=="both"){Both m(s,x[i].bits,a.bits,sz,stats);m.solve();}
                    else for(int t=0;t<(sz==s.h?2:1);++t){
                        Matrix m(s,x[i].bits,a.bits,sz==s.h?s.h-1:s.h,sz==s.h?s.h-1+t:s.h,stats);m.solve();
                    }
                });
            }
            std::cout<<"end "<<c<<" "<<assigned[c].size()<<" "<<h<<" "<<stats.joint<<" "<<stats.systems<<" "<<stats.maxfree<<" "<<stats.binary<<" "<<stats.physical<<" "<<stats.solutions<<"\n"<<std::flush;
        }
    }
}
