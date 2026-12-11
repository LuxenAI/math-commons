// Independent integer-error controls at production lengths.
#ifdef FOUR_FRONTIER_MOD4_TEST_BLOCKS
#define FOUR_FRONTIER_MOD4_FAST_LIBRARY
#include "four-frontier-mod4-fast.cpp"
#else
#define main published_mod4_main
#include "four-frontier-mod4.cpp"
#undef main
#endif
#include <random>
namespace {
using mod4::Vec;
using D = std::array<int,2>;
const D roots[3]={{1,0},{0,1},{-1,-1}};
int norm_digit(int a){return (a%3+3)%3;}
Vec error_product(const Solver& solver,const std::array<int,60>& x,const std::array<int,60>& y){
    std::array<D,60> e{},k{};
    for(int l=0;l<solver.p;l++){
        for(int i=0;i<solver.p;i++){
            int j=(i+l)%solver.p;
            for(const auto* w:{&x,&y}){
                auto t=roots[norm_digit((*w)[j]-(*w)[i])];
                e[l][0]+=t[0];e[l][1]+=t[1];
            }
        }
        e[l][0]-=l? -2:2*solver.p;
        for(int i:solver.sites){
            int j=(i+l)%solver.p;
            for(int a:{x[j],y[j]})for(int c=0;c<2;c++){
                auto d=roots[norm_digit(a-(c?y[i]:x[i]))];
                k[l][0]+=c?-d[0]:d[0];k[l][1]+=c?-d[1]:d[1];
            }
        }
    }
    Vec v;
    for(int i=0;i<solver.p;i++){
        int u=0,w=0;
        for(int j=0;j<solver.p;j++){
            const auto& a=k[j];const auto& b=e[(i+solver.p-j)%solver.p];
            u+=a[0]*b[0]-a[1]*b[1];w+=a[0]*b[1]+a[1]*b[0]-a[1]*b[1];
        }
        v.set(2*i,unsigned(u)%4);v.set(2*i+1,unsigned(w)%4);
    }
    return v;
}
#ifdef FOUR_FRONTIER_MOD4_TEST_BLOCKS
void check_blocks(const mod4::System& sys,const mod4::Arm& arm,const std::vector<mod4::Block>& blocks,
                  const std::array<int,60>& y){
    size_t j=0;
    auto wanted=arm.initial;
    for(const auto& block:blocks){
        size_t begin=j;
        int offset=begin?mod4::count(arm.cutoff[begin-1]):0;
        U zero=0,one=0;
        Vec value,delta;
        while(j<arm.site.size() && j<begin+8 && mod4::count(arm.cutoff[j])-offset<=7){
            int i=arm.site[j++];
            zero|=y[i]==0?bit(i):0;
            one|=y[i]==1?bit(i):0;
            value=value+sys.col[i][y[i]];
            delta=delta+arm.residue[i][y[i]];
        }
        const auto& row=block.buckets.at(block.key(wanted));
        unsigned matches=0;
        for(unsigned i=row.begin;i<row.end;i++){
            const auto& a=block.entries.at(i);
            if(a.zero==zero && a.one==one && a.value==value && a.remainder==delta)++matches;
        }
        if(matches!=1 || j==begin)throw std::logic_error("plant absent or duplicated in block");
        wanted=wanted+delta;
    }
    if(j!=arm.site.size())throw std::logic_error("incomplete block path");
}
#endif
void plant(int p,std::string shape,std::string phase,int seed){
    Solver core(p,shape,phase,p/4,true);mod4::System sys(core);mod4::Search engine(sys);
    U m=0;for(int i=0;i<p;i++)if((sys.free&bit(i)) && i%2==0)m|=bit(i);
#ifdef FOUR_FRONTIER_MOD4_TEST_BLOCKS
    mod4::BlockSearch blocked(sys);
    blocked.arms[0]=engine.prepare(m);
    blocked.arms[1]=engine.prepare(sys.free^m);
    blocked.pack(0);blocked.pack(1);
#endif
    auto full=sys.basis(sys.free);
    int dx=0,dy=0;
    for(int i:core.sites){
        dx+=roots[core.xfixed[i]][0]-roots[core.yfixed[i]][0];
        dy+=roots[core.xfixed[i]][1]-roots[core.yfixed[i]][1];
    }
    int rank=sys.basis(core.ring).rank;
    if(rank!=2*p-2+2*((dx|dy)&1))throw std::logic_error("incorrect full-ring module size");
    std::mt19937 rng(seed);
    for(int control=0;control<24;control++){
        std::array<int,60> x{},y{};
        for(int i=0;i<p;i++){
            int t=int(rng()%3);
            x[i]=core.xfixed[i]<0?t:core.xfixed[i];y[i]=core.yfixed[i]<0?t:core.yfixed[i];
        }
        Vec wanted=sys.target+error_product(core,x,y);
        Vec sum;
        for(int i=0;i<p;i++)if(sys.free&bit(i))sum=sum+sys.col[i][y[i]];
        if(!(sum==wanted) || !full.contains(wanted))throw std::logic_error("direct production target mismatch");
        Vec old=sys.target;sys.target=wanted;
        auto L=engine.prepare(m);auto R=engine.prepare(sys.free^m);
#ifdef FOUR_FRONTIER_MOD4_TEST_BLOCKS
        check_blocks(sys,L,blocked.blocks[0],y);
        check_blocks(sys,R,blocked.blocks[1],y);
#endif
        for(const auto* arm:{&L,&R}){
            auto v=arm->initial;
            for(size_t j=0;j<arm->site.size();j++){
                int i=arm->site[j];v=v+arm->residue[i][y[i]];
                if((v.lo|v.hi)&arm->cutoff[j])throw std::logic_error("plant pruned by prefix");
            }
        }
        sys.target=old;
    }
    std::cout<<p<<" "<<shape<<" "<<phase<<" rank "<<rank<<", 24 direct products, 48 full-width planted paths\n";
}
}
int main(){
 try{
  plant(53,"0.1.10.16","0325",56001);
  plant(53,"0123","0330",56002);
  plant(59,"0.4.5.13","0204",56003);
  plant(59,"0.4.7.12","0315",56004);
 }catch(const std::exception& e){std::cerr<<e.what()<<"\n";return 1;}
}
