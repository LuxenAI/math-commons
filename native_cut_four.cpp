#ifdef NDEBUG
#error Assertions are part of this proof
#endif
#define QUEUE_LIMIT 4
#define OMIT_WINDOWS_MAIN
#include "native_windows.cpp"
#include <climits>

// Dense lookup of projected prefix potential and suffix allowance.
const int nd=17;
const int nc=nd*nd*nd*nd+3*nd*nd*nd;
const int mm=nc*128;
int HH[mm],hp[mm],qidx[4][16384],pidx[512];

int indexof(U u){
 U q=words(u);
 return int(u>>57)*nc+qidx[0][q&ID]+qidx[1][(q>>14)&ID]+qidx[2][(q>>28)&ID]+qidx[3][(q>>42)&ID]+pidx[(pre(u)>>42)&511];
}
void setproj(){
 for(int c=1;c<=count_ids;c++)assert(fc[c]>0&&fc[c]<nd);
 for(int p=1;p<512;p++)assert(pp[p]>0&&pp[p]<=2);
 for(int i=0,f=1;i<4;i++,f*=nd)for(int j=0;j<16384;j++)qidx[i][j]=f*fc[j];
 for(int j=1;j<512;j++)pidx[j]=(nd+pp[j]-1)*(nd*nd*nd);
 auto abstr=[](U u){
  U q=words(u);
  return int(u>>57)*nc+(q&ID)+nd*((q>>14)&ID)+nd*nd*((q>>28)&ID)+nd*nd*nd*(pre(u)?(nd+int((pre(u)>>42)&511)-1):((q>>42)&ID));
 };
 fill(hp,hp+mm,inf);fill(HH,HH+mm,inf);
 for(auto [k,v]:h){
  auto j=abstr(k);
  assert(j<mm&&hp[j]==inf);
  hp[j]=v;
  int base=j%nc;
  for(int t=0;t<128;t++){
   int c=v-merge(A(k),E(k),t>>5,t&31);
   HH[base+t*nc]=min(HH[base+t*nc],c);
  }
 }
 h.clear();at.clear();cache.clear();G.clear();
}
// A permutation of 57-bit residuals. All labels at a given residual
// have the same home slot. Right xor by 27 is inverted by two shifts.
const U mul=0x9e3779b97f4a7c15ULL;
constexpr U invert(U u){
 U v=1;for(int i=0;i<6;i++)v*=2-u*v;
 return v;
}
U twist(U q){
 q=(q^(q>>27))*mul&QSIZE;
 q=(q^(q>>27))*mul&QSIZE;return q^(q>>27);
}
U untwist(U q){
 q=(q^(q>>27)^(q>>54))*invert(mul)&QSIZE;
 q=(q^(q>>27)^(q>>54))*invert(mul)&QSIZE;return q^(q>>27)^(q>>54);
}
static_assert(mul*invert(mul)==1);
// 2^L home groups. Remove L implicit bits from each 64-bit key,
// leaving L-8 bits for cost, seven for displacement and one active flag.
// Recover the home group by subtracting displacement modulo 2^L.
#ifdef MIDDLE_FOUR
constexpr int L=24, bias=16384;
#else
constexpr int L=23, bias=2048;
#endif
constexpr int shift=64-L, price_limit=1<<(L-8);
const unsigned mask=(1u<<L)-1;
const U qmask=(1ull<<shift)-1;
const U on=1ull<<63;
struct Compact{
 const unsigned width;
 vector<U> vals;
 size_t count=0;
 explicit Compact(unsigned w):width(w),vals((1u<<L)*w){assert(0<w&&w<256);}
 unsigned origin(U hash)const{return hash&mask;}
 U orig(unsigned j)const{
  U k=vals[j];int disp=(k>>56)&127;
  U x=(k&qmask)<<L|((j/width-disp)&mask);
  return (x&~QSIZE)|untwist(x&QSIZE);
 }
 int cost(unsigned j)const{return (int((vals[j]>>shift)&(price_limit-1))-bias)*(shrink?1:2);}

 unsigned offset(U hash)const{return unsigned((hash>>L)*width>>(57-L));}
 // A match cannot have been placed beyond the displacement bound.
 // There are no deletions, so the first empty slot closes the scan.
 template<class Fn>
 void match(U v,int price,int limit,Fn fn)const{
  U hash=twist(v&QSIZE);
  auto start=origin(hash);
  for(unsigned d=0;d<128;d++){
   unsigned idx=((start+d)&mask)*width;
   U kid=(hash>>L)|(U(d)<<56);
   for(unsigned i=(d?0:offset(hash));i<width;i++){
    U k=vals[idx+i];
    if(!k)return;
    if(((k^kid)&((QSIZE>>L)|(U(127)<<56)))!=0)continue;
    U u=orig(idx+i);
    assert((u&QSIZE)==(v&QSIZE));
    int val=cost(idx+i);
    int y=price+val-merge(A(u),E(u),A(v),E(v));
    if(y<limit)fn(u,val,y);
   }
  }
 }
 unsigned relax(U u,int price,bool checking=false){
  U hash=(u&~QSIZE)|twist(u&QSIZE);
  auto start=origin(hash);
  int val=(shrink?price:price/2)+bias;
  // Both prices have the same parity, so wide scores are even.
  assert(val>0&&val<price_limit&&(shrink||price%2==0));
  for(unsigned d=0;d<128;d++){
   unsigned idx=((start+d)&mask)*width;
   U kid=(hash>>L)|(U(d)<<56);
   for(unsigned i=(d?0:offset(hash&QSIZE));i<width;i++){
    U k=vals[idx+i];
    if(k&&((k^kid)&(qmask|(U(127)<<56)))!=0)continue;
    if(k&&int((k>>shift)&(price_limit-1))<=val)return UINT_MAX;
    assert(!checking);
    if(!k){
     ++count;
    }
    vals[idx+i]=kid|(U(val)<<shift)|on;
    return (k&on)?UINT_MAX:idx+i;
   }
  }
  abort();
 }
};

D df,db;int low=inf;
// Build the suffix window first. A prefix exit is tested against the
// completed suffix window when rechecking the final prefix prices.
void window(bool rev,int lim,int limit,Compact& d,const Compact& other){
 U root=rev?0:start;
 deque<unsigned> todo{d.relax(root,rev?0:opener)};
 auto step=[&](unsigned j,bool checking){
  U u=d.orig(j);int y=d.cost(j);
  visit(rev?R:F,u,rev,[&](U v,int delta){
   int z=y+delta;
   assert(rev||hp[indexof(v)]!=inf);
   if(rev) {
     if(z+HH[indexof(v)]>=lim)return;
   } else if(!(v&QSIZE)||z-hp[indexof(v)]>=lim){
     if(checking)other.match(v,z,limit,[&](U t,int cost,int score){
       auto [it,flag]=df.emplace(v,z);it->second=min(it->second,z);
       db[t]=cost;low=min(low,score);
     });
     return;
   }
   unsigned k=d.relax(v,z,checking);
   if(k!=UINT_MAX)todo.push_back(k);
  });
 };
 while(!todo.empty()){
  unsigned j=todo.front();todo.pop_front();d.vals[j]&=~on;step(j,false);
 }
 cout<<(rev?"Suffix ":"Interior prefix ")<<d.count<<endl;
 assert(d.relax(root,rev?0:opener,true)==UINT_MAX);
 for(unsigned j=0;j<d.vals.size();j++)if(d.vals[j]){
  assert(!(d.vals[j]&on));step(j,true);
 }
}
int inv[65536];
set<U> viable;
void take(U v){viable.insert(v&QSIZE);}
// Extend past the cut against the opposite window.
// It suffices to keep a price no larger than the one on the original path.
void extend(const Compact& other,bool reverse,int limit,D& d) {
    deque<U> todo;
    for(auto [u,p]:d)todo.push_back(u);
    auto relax=[&](U v,bool checking){
        int cost=d.at(v);
        visit(reverse?R:F,v,reverse,[&](U u,int delta){
            int y=cost+delta;
            auto it=d.find(u);
            if(it!=d.end()&&it->second<=y)return;
            bool ok=false;
            other.match(u,y,limit,[&](U,int,int){ok=true;});
            if(ok){
                assert(!checking);
                d[u]=y;
                todo.push_back(u);
            }
        });
    };
    while(!todo.empty()){
        U v=todo.front();
        todo.pop_front();
        relax(v,false);
    }
    for(auto [v,z]:d){
        take(v);
        relax(v,true);
    }
    cout<<(reverse?"Backward":"Forward")<<" closure "<<d.size()
        <<" cumulative queues "<<viable.size()<<endl;
}

int main(int argc,char**argv){

 read();
 start=initial_tags|code(177);
 for(int i=1;i<65536;i++)if(dense[i])inv[dense[i]]=i;
#ifdef MIDDLE_FOUR
 assert(argc==1);
 alphaX=18;
 betaY=43;
 aligned_shrink=shrink=2;
 opener=(betaY-alphaX)*(45-shrink);
 int l=25460,r=38203;
#else
 assert(argc==2&&(string(argv[1])=="1"||string(argv[1])=="2"));
 bool wide=string(argv[1])=="2";
 alphaX=wide?11:2;
 betaY=wide?27:5;
 shrink=wide?0:2;
 opener=betaY*(45-shrink)-alphaX*45;
 int l=wide?16770:2990,r=wide?25660:4500;
#endif
 potential();
 setproj();
 int limit=l+r;
#ifdef MIDDLE_FOUR
 int lo=inf,hi=-inf,bot=inf,top=-inf;
 for(int i=0;i<mm;i++){
  if(hp[i]!=inf){lo=min(lo,hp[i]);hi=max(hi,hp[i]);}
  if(HH[i]!=inf){bot=min(bot,HH[i]);top=max(top,HH[i]);}
 }
 cout<<"Projected h "<<lo<<' '<<hi<<" H "<<bot<<' '<<top<<endl;
 assert(lo+bias>0 && hi+l+bias<=price_limit);
 assert(3775-top+bias>0 && r-bot+bias<=price_limit);
 Compact f(18),b(22);
#else
 Compact f(33),b(40);
#endif
 window(true,r,limit,b,f);
 window(false,l,limit,f,b);
 cout<<"Cut labels "<<df.size()<<" "<<db.size()<<" minimum "<<low<<endl;
 extend(b,false,limit,df);
 extend(f,true,limit,db);
 cout<<"States"<<endl;
 for(U u:viable){
  U q=words(u);
  cout<<(pre(u)>>42&511);
  for(int i=0;i<4;i++){cout<<' '<<inv[q&ID];q>>=14;}
  cout<<'\n';
 }
 return 0;
}
