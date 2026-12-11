#define main run_main
#include "run-equality.cpp"
#undef main
#include <cmath>
using namespace equality;
using I=std::int64_t;
using U=std::uint64_t;
constexpr I T=1<<20,Q=I(1)<<30;
struct Z{I x=0,y=0;I norm()const{return x*x+y*y;}
 Z operator +(const Z&o) const{return {x+o.x,y+o.y};}
 Z operator -(const Z&o) const{return {x-o.x,y-o.y};}
 Z operator *(I q)const{return {x*q,y*q};}
 I dot(const Z&o)const{return x*o.x+y*o.y;}
};
I root(I a,I b){
 using W=__uint128_t;
 I l=0;I h=std::max(a,b)+1;
 while(h-l>1){I m=(l+h)/2; if(W(m)*m<=W(a)*b)l=m;else h=m;}return l;
}
struct F{Z s;std::array<Z,60> v{};I norm=0;};
constexpr int dims=4, channels=8;
using P=std::array<int,channels>;
struct Ent{Mask b; P q;int cost,next;};
constexpr int hashbits=20;
struct Task{
 Search base;
 int p,s,depth,target,n,control;
 Mask a,free;
 I H;
 std::vector<F> freqs;
 P lim{};
 std::array<P,60> delta{};
 std::vector<int> head;
 std::vector<Ent> list;
 std::vector<Z> grid;
 std::array<Count,12> cnt{};
 Task(int prime,int size,int budget,int ctl):base(prime,prime/2),p(prime),s(size),depth(budget),target(s==base.h?base.h-1:base.h),n(p-s),control(ctl),grid(3*p){
   for(auto& w:grid)if(!(std::cin>>w.x>>w.y))throw std::invalid_argument("grid");
   I r=root(8*(p+1),T*T)+1+2*(2*p+s);H=r*r;
 }
 bool prep(){
  freqs.clear();
  for(int k=1;k<=p/2;++k){
    F f{};
    for(int j=0;j<p;++j){
      int t=3*(k*j%p);
      if((a>>j)&1)f.s=f.s+grid[t]*3;
      else f.v[j]=grid[(t+p)%(3*p)]-grid[(t+2*p)%(3*p)];
    }
    f.norm=f.s.norm();if(f.norm>H)return false;
    freqs.push_back(f);
  }
  std::stable_sort(freqs.begin(),freqs.end(),[](const F&x,const F&y){return x.norm>y.norm;});
  for(int i=0;i<channels;++i){
     const auto &f=freqs[i%freqs.size()];
     lim[i]=int((root(f.norm,H)-f.norm)/Q)+n;
     for(int j=0;j<p;++j)delta[j][i]=int(f.s.dot(f.v[j])/Q);
  }
  return true;
 }
 Mask rot(Mask x,int k)const{return base.rotate(x,k);}
 int cost(Mask b,Mask c)const{
    Mask bb=rot(b,1),cc=rot(c,1),eq=(b&bb)|(c&cc);
    return pop(eq&rot(a,2))+pop(eq&rot(a,-1))+pop(a&((bb&rot(b,-1))|(cc&rot(c,-1))))+2*pop(eq&rot(eq,1));
 }
 void test(Mask b,int expected){
   int d=24+2*base.agreements(a,b,1)+base.agreements(a,b,2)-p-2*s;
   if(d<expected)throw std::logic_error("slack");
   int w=pop(b&rot(a,2))-pop(b&rot(a,-2));
   if(d+std::abs(w)>depth)return;
   ++cnt[5];
   for(auto& f:freqs){
      Z v{};
      for(Mask x=free;x;x&=x-1){int j=low(x);auto u=f.v[j];v=(b>>j)&1?v+u:v-u;}
      if((f.s+v).norm()>H||(f.s-v).norm()>H)return;
   }
   ++cnt[6];
   std::cout<<"row "<<a<<" "<<b<<" "<<d<<" "<<w<<" "<<base.digits(a,b)<<"\n";
 }
 static unsigned mix(U x){x*=0x9e3779b97f4a7c15ULL;return unsigned(x>>(64-hashbits));}
 void scan(Mask set, bool left,int budget){
  int len=pop(set);
  std::array<int,22> pos{};
  P q{};
  int ii=0;
  for(Mask x=set;x;x&=x-1){int j=low(x);pos[ii++]=j;for(int t=0;t<channels;++t)q[t]-=delta[j][t];}
  Mask b=0;
  std::array<U,dims> width{};
  for(int t=0;t<dims;++t)width[t]=2*lim[t]+1;
  for(int i=0;i<(1<<len);++i){
   if(i){
      int j=pos[low(i)];b^=Mask(1)<<j;
      int u=((b>>j)&1)?2:-2;
      for(int t=0;t<channels;++t)q[t]+=u*delta[j][t];
   }
   if(left&&s==base.h-1&&((b>>low(free))&1)==0)continue;
   int c=cost(b,set^b);if(c>budget)continue;
   ++cnt[left?0:1];
   int weight=pop(b);
   if(left){
     U key=weight;
     for(int t=0;t<dims;++t)key=key*0x100019+(q[t]+(1<<26))/width[t];
     auto& slot=head[mix(key)];
     list.push_back({b,q,c,slot});slot=int(list.size())-1;
   }else{
     U key=target-weight;
     std::array<U,1<<dims> keys{};
     keys[0]=key;int many=1;
     for(int t=0;t<dims;++t){
        U v=(1<<26)-q[t];
        U lo=(v-lim[t])/width[t],hi=(v+lim[t])/width[t];
        for(int k=0;k<many;++k){
           keys[k]=keys[k]*0x100019+lo;
           keys[k+many]=keys[k]+1;
        }
        if(lo!=hi)many*=2;
     }
     for(int k=0;k<many;++k){
        for(int f=head[mix(keys[k])];f!=-1;f=list[f].next){
          ++cnt[2];auto& l=list[f];if(c+l.cost>budget||weight+pop(l.b)!=target)continue;
          ++cnt[3];
          bool ok=true;
          for(int t=0;t<channels;++t)if(std::abs(q[t]+l.q[t])>lim[t]){ok=false;break;}
          if(ok){
           ++cnt[4];
           test(b|l.b,depth-budget+c+l.cost);
          }
        }
     }
   }
  }
 }
 void run(Mask anchor){
  a=anchor;free=base.full^a;
  cnt.fill(0);
  int u=pop(a&~rot(a,1)&~rot(a,-1)),v=pop(free&rot(a,1)&rot(a,-1));
  int budget=depth-u-2*v;
  if(budget<0||!prep())return;
  head.assign(1<<hashbits,-1);list.clear();
  Mask right=free;
  for(int i=0;i<(n+1)/2;++i)right&=right-1;
  scan(free^right,true,budget);
  scan(right,false,budget);
  std::cout<<"result "<<a<<" "<<budget;
  for(int i=0;i<7;++i)std::cout<<" "<<cnt[i];
  std::cout<<std::endl;
 }
};
int main(int argc,char**argv){
 if(argc<4)return 1;
 Task x(std::atoi(argv[1]),std::atoi(argv[2]),std::atoi(argv[3]),0);
 Mask mask;while(std::cin>>mask)x.run(mask);
}
