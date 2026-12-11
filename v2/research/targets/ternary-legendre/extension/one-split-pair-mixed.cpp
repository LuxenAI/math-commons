// Mixed color edges in the double-split row. See one-split-pair-mixed.md.
#include <algorithm>
#include <array>
#include <cassert>
#include <cmath>
#include <cstdint>
#include <cstdlib>
#include <iostream>
#include <stdexcept>
#include <string>
#include <vector>
using W=std::uint64_t;
bool emit_words=false,planted=false;
void need(bool ok,const char* message){if(!ok)throw std::logic_error(message);}
using V=std::array<W,4>;
constexpr W bias=0x4040404040404040ULL,high=0x8080808080808080ULL,low=0xfefefefefefefefeULL;
int mod(int x,int p){return (x%p+p)%p;}
W hash64(W a){a^=a>>30;a*=0xbf58476d1ce4e5b9ULL;a^=a>>27;a*=0x94d049bb133111ebULL;return a^(a>>31);}
template<int p> struct Search {
 static constexpr int m=p/2,h=(p+1)/3,n=(h-2)/2,sites=m-2,blocks=(m+8)/8,sep=sites/2;
 static constexpr W all=(W(1)<<p)-1;
 static W at(int j){return W(1)<<mod(j,p);}
 static W pair(int j){return at(j)|at(-j);}
 static W rot(W a,int j){j=mod(j,p);return (a<<j&all)|(a>>(p-j));}
 static int rep(int j){j=mod(j,p);return j>m?j-p:j;}
 // Coefficient of Z^z in (Z^d-Z^(-d))/(Z-Z^(-1)), using signed representatives.
 static int us(int d,int z){if(d<0)return -us(-d,z);z=rep(z);return abs(z)<d && (z+d)%2!=0;}
 int j,k,l,fix[32]{},pos[32]{},coeff[32][2][32]{},pivot[6]{},extras=0;
 W delta[16]{},anch=0,checked=0,soluble=0,bin=0,bal=0,hits=0,rnodes=0,lnodes=0;
 V cols[32][2]{},zero{},constant{};
 int trig[p]{},cc[m+1][4][256]{},fixedb[m+1]{},fixedc[m+1]{};
 int cos_sum(W b,int f){int total=0;for(int i=0;i<(m+8)/8;++i){total+=cc[f][i][b&255];b>>=8;}return total;}
 // Both tests use verified rounding errors and integer comparisons.
 bool ceiling(W A,W b,W c){
  W lb=(b&((W(1)<<(m+1))-1))&~(pair(j)|pair(k)|1);
  W lc=(c&((W(1)<<(m+1))-1))&~(pair(j)|pair(k)|1);
  W la=A&((W(1)<<(m+1))-1);
  for(int f=1;f<=m;++f){
   int B=cos_sum(lb,f)+fixedb[f], C=cos_sum(lc,f)+fixedc[f], a=cos_sum(la,f);
   int v=std::max(0,abs(2*B+C)-(3*h+1)/2), z=std::max(0,abs(C)-h/2);
   if(3LL*(1LL*v*v+3LL*z*z)>8LL*(p+1)*4096*4096)return false;
   int ab=std::max(0,abs(B)-(h/2)),aa=std::max(0,abs(a)-h/2);
   if(9LL*(1LL*ab*ab+1LL*aa*aa)>8LL*(p+1)*4096*4096)return false;
  }
  return true;
 }
 uint64_t arch=0;
 struct Entry {V val;W b,c;};
 std::vector<Entry> entries;
 std::vector<W> keys;std::vector<int> heads,offsets,slots;size_t mask=0;
 static int get(const V& a,int i){return (a[i/8]>>(8*(i%8)))&255;}
 void solve(W a,W b,W c){
  ++anch;if(!ceiling(a,b,c))return;++arch;
  if(emit_words)std::cout<<"candidate "<<p<<" "<<mod(k,p)<<" "<<a<<" "<<b<<" "<<c<<"\n";
  W P=pair(1),T[32]{},U[32]{},nulls[32]{},vsite[32]{};
  int ncol=0,nnull=0;
  for(int g=1;g<=m;++g)if(!(pair(g)&(a|P))){
   vsite[ncol]=pair(g);W v=((pair(2*g)^rot(a^P,g)^rot(a^P,-g))>>1)&((W(1)<<m)-1);
   // Track the input bit combination giving each pivot or null vector.
   W w=W(1)<<ncol++;
   while(v){int s=__builtin_ctzll(v);if(!T[s]){T[s]=v;U[s]=w;break;}v^=T[s];w^=U[s];}
   if(!v)nulls[nnull++]=w;
  }
  auto agree=[&](W a,W b,int s){W c=all^a^b;return __builtin_popcountll(a&rot(a,s))
   +__builtin_popcountll(b&rot(b,s))+__builtin_popcountll(c&rot(c,s));};
  for(int center=0;center<2;++center){
   W base=at(1)|W(center),rhs=0,planted_mask=base;
   int target[m+1]{};
   if(planted)for(int t=0;t<((center?h:h-1)-center-1)/2;++t)planted_mask|=vsite[t];
   bool recovered=false;

   for(int s=1;s<=m;++s){int e=agree(a,base,s)+agree(b,c,s);need(!(e&1),"uncancelled winding");target[s]=planted?agree(a,planted_mask,s)+agree(b,c,s):2*h-2;if(((e-target[s])/2)%2)rhs|=W(1)<<(s-1);}
   W z=0;while(rhs){int s=__builtin_ctzll(rhs);if(!T[s])break;rhs^=T[s];z^=U[s];}
   if(rhs){need(!planted,"lost planted center");continue;}++soluble;bin+=W(1)<<nnull;
   for(W i=0;i<(W(1)<<nnull);++i){
    if(i)z^=nulls[__builtin_ctzll(i)];
    if(2*__builtin_popcountll(z)+1+center!=(center?h:h-1))continue;
    ++bal;W d=base;
    for(W a=z;a;a&=a-1)d|=vsite[__builtin_ctzll(a)];
    bool ok=true;for(int s=1;s<=m && ok;++s)ok=agree(a,d,s)+agree(b,c,s)==target[s];
    if(ok){++hits;recovered|=d==planted_mask;if(!planted)std::cout<<"hit "<<p<<" "<<a<<" "<<d<<" "<<b<<" "<<c<<"\n";}
   }
   need(!planted || recovered,"planted exact completion");
  }
 }
 void init(int stride){
  k=rep(stride);j=rep(1-2*k);l=rep(k-j);
    if constexpr(p==11){int tab[]={4096,3446,1702,-583,-2682,-3930,-3930,-2682,-583,1702,3446};std::copy(tab,tab+p,trig);}
  if constexpr(p==17){int tab[]={4096,3819,3027,1826,378,-1121,-2468,-3482,-4026,-4026,-3482,-2468,-1121,378,1826,3027,3819};std::copy(tab,tab+p,trig);}
  if constexpr(p==53){int tab[]={4096,4067,3981,3840,3644,3397,3103,2765,2388,1978,1539,1080,605,121,-364,-844,-1312,-1762,-2187,-2581,-2939,-3256,-3527,-3748,-3917,-4031,-4089,-4089,-4031,-3917,-3748,-3527,-3256,-2939,-2581,-2187,-1762,-1312,-844,-364,121,605,1080,1539,1978,2388,2765,3103,3397,3644,3840,3981,4067};std::copy(tab,tab+p,trig);}
  if constexpr(p==59){int tab[]={4096,4073,4003,3889,3730,3529,3288,3010,2697,2354,1985,1593,1182,759,327,-109,-544,-972,-1390,-1791,-2173,-2529,-2857,-3153,-3413,-3635,-3815,-3952,-4044,-4090,-4090,-4044,-3952,-3815,-3635,-3413,-3153,-2857,-2529,-2173,-1791,-1390,-972,-544,-109,327,759,1182,1593,1985,2354,2697,3010,3288,3529,3730,3889,4003,4073};std::copy(tab,tab+p,trig);}
  for(int f=1;f<=m;++f){
   fixedb[f]=trig[mod(f*j,p)];fixedc[f]=4096+trig[mod(f*k,p)];
   for(int pos=1;pos<=m;++pos)cc[f][pos/8][1<<(pos%8)]=2*trig[mod(f*pos,p)];
   for(auto& a:cc[f])for(int b=1;b<256;++b)if(b&(b-1))a[b]=a[b&(b-1)]+a[b&-b];
  }
  int shift=h+(h-2)*k-(h-1)*j+l;need(shift%p==0,"augmentation shift");
  for(int i=0;i<=m;++i)fix[i]=shift/p+us(j,i)-us(l,i);
  int ix=0;for(int d=1;d<=m;++d)if(!(pair(d)&(pair(j)|pair(k))))pos[ix++]=d;need(ix==sites,"number of symmetric sites");
  // Deterministic interleaving of the two halves.
  for(int i=1;i<sites;++i)std::swap(pos[i],pos[(7*i+3)%(i+1)]);
  for(int i=0;i<sites;++i)for(int g=0;g<=m;++g){
   coeff[i][0][g]=-us(k,g-pos[i])-us(k,g+pos[i]);
   coeff[i][1][g]=us(j,g-pos[i])+us(j,g+pos[i]);
  }
  // A floating-point order ranks redundant hash coordinates only. Every coordinate is
  // checked against its exact integer range before a row is accepted.
  std::array<std::array<double,2*sites>,m+1> vec{};
  for(int g=0;g<=m;++g)for(int c=0;c<2;++c){
   double avg=0;for(int i=0;i<sites;++i)avg+=coeff[i][c][g];avg/=sites;
   for(int i=0;i<sites;++i)vec[g][c*sites+i]=coeff[i][c][g]-avg;
  }
  bool used[32]{};
  for(int b=0;b<std::min(m+1,6);++b){
   int best=b<2?b:-1;double score=-1;
   if(best<0)for(int g=0;g<=m;++g)if(!used[g]){double ss=0;for(double t:vec[g])ss+=t*t;if(ss>score){score=ss;best=g;}}
   used[best]=true;pivot[b]=best;double den=0;for(double t:vec[best])den+=t*t;
   if(den>1e-8)for(int g=0;g<=m;++g)if(!used[g]){
    double dot=0;for(int i=0;i<2*sites;++i)dot+=vec[g][i]*vec[best][i];dot/=den;
    for(int i=0;i<2*sites;++i)vec[g][i]-=dot*vec[best][i];
   }
  }
  extras=std::min(m+1,6)-2;
  for(int x=0;x<(1<<extras);++x){W a=0;for(int i=0;i<extras;++i)if(x>>i&1)a|=W(1)<<(8*(i+3));delta[x]=a;}
  zero.fill(bias);constant=zero;
  for(int g=0;g<=m;++g) {
   // Add signed deltas as ordinary word arithmetic; the bias keeps actual fields in bounds.
   W unit=W(1)<<(8*(g%8));constant[g/8]+=unit*W(fix[g]);
   for(int i=0;i<sites;++i)for(int c=0;c<2;++c)cols[i][c][g/8]+=unit*W(coeff[i][c][g]);
  }
  size_t limit=1;for(int i=0;i<sep;++i)limit*=3;
  size_t cap=16;while(cap<limit*2)cap*=2;mask=cap-1;
  keys.assign(cap,~W(0));heads.assign(cap,0);entries.reserve(limit);slots.reserve(limit);
 }
 // Four optional byte positions admit two target values each. The first two are fixed.
 W key(const V&v,int b,int c,bool left){
  W out=b|(c<<4);
  for(int i=0;i<extras+2;++i) {
   int a=get(v,pivot[i]);if(left)a=128-a;
   out|=W(a)<<(8*(i+1));
  }
  return out;
 }
 void record(const V&v,W b,W c,int nb,int nc,bool left){
  if(!left){
   ++rnodes;W a=key(v,nb,nc,false);size_t k=hash64(a)&mask;
   while(keys[k]!=~W(0)&&keys[k]!=a)k=(k+1)&mask;
   keys[k]=a;entries.push_back({v,b,c});slots.push_back(int(k));++heads[k];return;
  }
  ++lnodes;W z=key(v,n-nb,n-nc,true);
  for(int off=0;off<(1<<extras);++off){
   W q=z+delta[off];size_t k=hash64(q)&mask;
   while(keys[k]!=~W(0)&&keys[k]!=q)k=(k+1)&mask;
   if(keys[k]!=q)continue;
   for(int e=offsets[k];e<offsets[k]+heads[k];++e){
    ++checked;const auto& E=entries[e];V combined;
    bool ok=true;for(int a=0;a<blocks;++a){
     combined[a]=v[a]+E.val[a];if((combined[a]&low)!=high){ok=false;break;}
    }
    if(!ok)continue;
    W A=0;for(int j=0;j<=m;++j)if(get(combined,j)&1)A|=pair(j);
    need(!(A&(at(0)|pair(1)))&&__builtin_popcountll(A)==h,"anchor or mass");
    solve(A,b|E.b|at(j),c|E.c|at(this->k)|1);
   }
  }
 }

 void tree(int i,int end,const V&v,W b,W c,int nb,int nc,int nd,bool left){
  if(nb>n||nc>n||nd>n)return;
  if(i==end){record(v,b,c,nb,nc,left);return;}
  tree(i+1,end,v,b,c,nb,nc,nd+1,left);
  for(int color=0;color<2;++color){
   V next=v;for(int h=0;h<blocks;++h)next[h]+=cols[i][color][h];
   W bit=pair(pos[i]);
   tree(i+1,end,next,b|(color==0?bit:0),c|(color==1?bit:0),nb+(color==0),nc+(color==1),nd,left);
  }
 }
 void run(int i){
  if(!mod(1-2*i,p)||mod(1-2*i,p)==i||mod(1-2*i,p)==p-i)return;
  init(i);tree(0,sep,zero,0,0,0,0,0,false);
  offsets.resize(heads.size());int sum=0;
  for(size_t k=0;k<heads.size();++k){offsets[k]=sum;sum+=heads[k];}
  std::vector<int> cursor=offsets;std::vector<Entry> ordered(entries.size());
  for(size_t q=0;q<entries.size();++q)ordered[cursor[slots[q]]++]=entries[q];
  ordered.swap(entries);std::vector<Entry>().swap(ordered);std::vector<int>().swap(slots);
  tree(sep,sites,constant,0,0,0,0,0,true);
  std::cout<<p<<" "<<i<<" "<<rnodes<<" "<<lnodes<<" "<<checked<<" "<<anch<<" "<<arch<<" "<<soluble<<" "<<bin<<" "<<bal<<" "<<hits<<std::endl;
 }
};
template<int p>void run(int a,int b){for(int i=a;i<=b;++i){Search<p> x;x.run(i);}}
int main(int argc,char**argv) {
    if(argc<2)throw std::invalid_argument("period [first_k last_k] [--words]");
    int p=std::stoi(argv[1]);
    if(p!=11 && p!=17 && p!=53 && p!=59)throw std::invalid_argument("period");
    if(argc>2 && std::string(argv[argc-1])=="--words"){emit_words=true;--argc;}
    if(argc>2 && std::string(argv[argc-1])=="--planted"){
        if(p>17)throw std::invalid_argument("planted is a small control");
        planted=true;--argc;
    }
    if(argc!=2 && argc!=4)throw std::invalid_argument("period [first_k last_k] [--words]");
    int a=argc==4?std::stoi(argv[2]):1,b=argc==4?std::stoi(argv[3]):p-1;
    if(a<1 || a>b || b>=p)throw std::invalid_argument("inclusive k bounds");
    if(p==11)run<11>(a,b);
    if(p==17)run<17>(a,b);
    if(p==53)run<53>(a,b);
    if(p==59)run<59>(a,b);
}
