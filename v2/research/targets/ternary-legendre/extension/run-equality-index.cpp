// Indexed enumeration of the zero-slack anchor systems. See run-equality.md.
#define main run_equality_unindexed_main
#include "run-equality.cpp"
#undef main
#include <numeric>

namespace indexed {
using equality::Anchor;
struct Index {
    Search &s;
    const std::vector<Anchor>& anchors;
    const int half, blocks,cap;
    static constexpr int bins=32;
    std::vector<Mask> table;
    std::array<std::array<int,bins>,30> amount{};
    Index(Search& base,const std::vector<Anchor>& a) : s(base),anchors(a),half(s.half),
       blocks(int((a.size()+63)/64)),cap(8*(s.p+1)*scale/9),table(size_t(half)*bins*blocks) {
        for(size_t i=0;i<a.size();++i)for(int k=0;k<half;++k) {
            int b=bin(a[i].power[k]);++amount[k][b];slot(k,b)[i/64]|=Mask(1)<<(i%64);
        }
        for(int k=0;k<half;++k)for(int b=1;b<bins;++b) {
            amount[k][b]+=amount[k][b-1];auto x=slot(k,b),y=slot(k,b-1);
            for(int j=0;j<blocks;++j)x[j]|=y[j];
        }
    }
    int bin(int z) const {return std::min(bins-1,std::max(0,z)*bins/(cap+1));}
    Mask* slot(int k,int b) {return table.data()+(k*bins+b)*blocks;}
    template<class Callback> void matches(const Anchor& a,int lower,Callback fn) {
        std::array<int,30> upper{},order{};std::array<Mask*,30> sets{};
        for(int k=0;k<half;++k) {upper[k]=cap-a.power[k];order[k]=k;}
        std::sort(order.begin(),order.begin()+half,[&](int x,int y){
            return amount[x][bin(upper[x])]<amount[y][bin(upper[y])];
        });
        for(int k=0;k<half;++k)sets[k]=slot(order[k],bin(upper[order[k]]));
        for(int j=lower/64;j<blocks;++j) {
            Mask bits=sets[0][j]&sets[1][j];
            if(j==lower/64)bits&=~Mask(0)<<(lower%64);
            for(int k=2;k<half&&bits;++k)bits&=sets[k][j];
            while(bits) {
                int ix=64*j+low(bits);bits&=bits-1;bool ok=true;const auto& c=anchors[ix];
                for(int k=0;k<half&&ok;++k)ok=c.power[order[k]]<=upper[order[k]];
                if(ok)fn(c);
            }
        }
    }
};
}
int main(int argc,char**argv) {
    using namespace equality;
    using namespace indexed;
    if(argc!=8)throw std::invalid_argument("usage: run-equality-index prime size r z residue modulus count|solve");
    int p=std::stoi(argv[1]),size=std::stoi(argv[2]),r=std::stoi(argv[3]),z=std::stoi(argv[4]);
    int ix=std::stoi(argv[5]),stride=std::stoi(argv[6]);std::string mode=argv[7];
    if(ix<0||ix>=stride||(mode!="count"&&mode!="solve"))throw std::invalid_argument("invalid slice/mode");
    Search s(p,p/2);int h=s.h;
    if((size!=h&&size!=h-1)||6*(r+z)!=4*size+4||r<1||z<r||size<2*z)
        throw std::invalid_argument("need ordered zero-slack split");
    auto collect=[&](int k){Geometry g(s,size,k,true);g.compose(0,size,false);return std::move(g.anchors);};
    auto x=collect(r);std::vector<Anchor> yStore;if(r!=z)yStore=collect(z);
    const auto& y=r==z?x:yStore;
    Index tree(s,y);Counts totals;Count processed=0;
    for(int i=ix;i<int(x.size());i+=stride){
        ++processed;tree.matches(x[i],r==z?i:0,[&](const Anchor& c){
            ++totals.joint;if(mode=="count")return;
            for(int out=0;out<(size==h?2:1);++out){
                ++totals.systems;
                Matrix m(s,x[i].bits,c.bits,size==h?h-1:h,size==h?h-1+out:h,totals);m.solve();
            }
        });
    }
    std::cout<<"indexed "<<p<<" size "<<size<<" runs "<<r<<" "<<z<<" residue "<<ix<<"/"<<stride
             <<" first "<<x.size()<<" second "<<y.size()<<" processed "<<processed<<" joint "<<totals.joint
             <<" systems "<<totals.systems<<" maxfree "<<totals.maxfree<<" binary "<<totals.binary
             <<" physical "<<totals.physical<<" pairs "<<totals.solutions<<"\n";
}
