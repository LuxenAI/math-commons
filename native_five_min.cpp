// Exclude native shifts with peak at least five through 74 cells, with no assumed lead cap.
// See NATIVE_FIVE_MIN.md. All nonempty coordinates are exact symbol sets.
#include <bitset>
#include <algorithm>
#include <array>
#include <vector>
#include <set>
#include <unordered_map>
#include <map>
#include <iostream>
#include <cassert>
#include <cstdint>
using namespace std;
using L=vector<int>;
constexpr int W=18;
int cost[65536],shift[512],budget;
// First W entries are symbol set IDs, then prefix and a history flag.
// Both searches remember if a lead of five has been reached.
// A qualifying meeting must have at least one of the flags set.
using Q=array<uint16_t,W+2>;
using X=array<int,3>;
struct H {template<class T>size_t operator()(const T&x)const{size_t y=0;for(int c:x)y=y*1000000007+c;return y;}};
unordered_map<L,int,H>ids;vector<L> vl;
vector<int> val;
int bin(L a){
 sort(a.begin(),a.end());
 a.erase(unique(a.begin(),a.end()),a.end());
 auto [it,f]=ids.emplace(a,ids.size());
 if(f){
  int low=10000;
  for(int c:a)low=min(low,cost[c]);
  val.push_back(low);
  vl.push_back(move(a));
 }
 assert(it->second<65536);
 return it->second;
}
using K=uint64_t;
K key(int p,int a,int b){return K(p)<<32|K(a)<<16|b;}
using Edge=pair<int,int>;
unordered_map<K,vector<Edge>> rev;
unordered_map<X,vector<Edge>,H> memo;
// Strip two, one or zero output characters, restoring a head.
const vector<Edge>& transform(int r,int i,int j){
 auto [it,f]=memo.emplace(X{r,i,j},vector<Edge>{});
 if(f){
  map<int,L> groups;
  if(!i){for(auto [p,c]:rev[key(r,0,0)])groups[p].push_back(c);}
  else for(int a:vl[i])for(int b:vl[j]){
   auto z=rev.find(key(r,a,b));
   if(z!=rev.end())for(auto [p,c]:z->second)groups[p].push_back(c);
  }
  for(auto &[p,S]:groups){
   if(find(S.begin(),S.end(),0)!=S.end()){assert(S.size()==1&&i==0);it->second.push_back({p,0});}
   else it->second.push_back({p,bin(move(S))});
  }
 }
 return it->second;
}
int length(const Q&q){int n=0;while(n<W&&q[n])n++;return n;}
using S=vector<Q>;
struct Rule{int r,a,b;};unordered_map<K,vector<Rule>> fw;
unordered_map<X,vector<Rule>,H> fmemo;
// Split two-character outputs by first scalar to keep the exact relation.
const vector<Rule>& fmove(int p,int a){
 auto [it,f]=fmemo.emplace(X{p,a,0},vector<Rule>{});
 if(f){
  map<int,L> singles;
  map<int,L> pairs;
  set<int> empties;
  for(int c:vl[a])for(auto z:fw[key(p,c,0)]){
   if(z.b)pairs[z.a].push_back(z.b);
   else if(z.a)singles[z.r].push_back(z.a);
   else empties.insert(z.r);
  }
  for(auto &[r,v]:singles)it->second.push_back({r,bin(move(v)),0});
  for(auto &[x,v]:pairs)it->second.push_back({0,bin({x}),bin(move(v))});
  for(int r:empties)it->second.push_back({r,0,0});
 }
 return it->second;
}
using Sorted=unordered_map<Q,uint8_t,H>;
// Merge Cartesian products that differ in just one coordinate.
void reduce(S& layer,int pos){
 unordered_map<Q,int,H> gs;gs.reserve(layer.size());
 int n=0;
 for(Q q:layer){
  int a=q[pos];
  if(!a){layer[n++]=q;continue;}
  q[pos]=0;auto [it,newrow]=gs.emplace(q,n);
  if(newrow){q[pos]=a;layer[n++]=q;}
  else{
   auto& old=layer[it->second][pos];
   L u=vl[old];u.insert(u.end(),vl[a].begin(),vl[a].end());old=bin(move(u));
  }
 }
 layer.resize(n);
}
// Relaxed reverse support by position and type of pending prefix.
constexpr int ROUNDS=17;
struct Support{
 bool live=false;
 bitset<65536> terms[W];
};
Support mask[ROUNDS+1][W+1][3];
void prepare(const S&right){
 for(const Q&q:right){
  int n=length(q);auto&m=mask[0][n][shift[q[W]]];
  m.live=true;
  for(int j=0;j<n;j++)for(int c:vl[q[j]])m.terms[j].set(c);
 }
 for(int d=1;d<=ROUNDS;d++){
  for(int n=0;n<=W;n++)for(int rightp=0;rightp<=2;rightp++)mask[d][n][rightp]=mask[d-1][n][rightp];
  for(int n=0;n<=W;n++){
   // For a fixed length and two prefix classes the old tail is
   // unchanged, so copy its positional supports only once.
   bool tails[3][3][3]={};
   for(auto &[key,L]:fw){
    int leftp=shift[key>>32],c=(key>>16)&65535;
    for(auto [r,a,b]:L){
     int rightp=shift[r];
     const auto&from=mask[d-1][n][rightp];
     if(!from.live)continue;
     if(!c){
      assert(!a&&!b);
      if(!n)mask[d][0][leftp].live=true;
      continue;
     }
     int k=(a>0)+(b>0),m=n-k;
     if(m<0||m>=W)continue;
     if(a&&!from.terms[m][a])continue;
     if(b&&!from.terms[m+1][b])continue;
     auto&to=mask[d][m+1][leftp];
     to.live=true;
     to.terms[0].set(c);
     if(!tails[k][rightp][leftp]){
      tails[k][rightp][leftp]=true;
      for(int j=0;j<m;j++)to.terms[j+1]|=from.terms[j];
     }
    }
   }
  }
 }
}
bool possible(const Q&q,int d){
 if(d>ROUNDS)return true;
 int n=length(q);
 const auto&m=mask[d][n][shift[q[W]]];
 if(!m.live)return false;
 for(int j=n-1;j>=0;j--){
  bool good=false;
  for(int c:vl[q[j]])if(m.terms[j][c]){good=true;break;}
  if(!good)return false;
 }
 return true;
}

S bfs(int limit,int peak,bool forward){
 Sorted seen;S layer;seen.reserve(4000000);
 Q init{};if(forward){init[0]=bin({177});}layer.push_back(init);seen[init]=0;
 for(int dep=1;dep<=limit;dep++){
  S nx;
  for(auto &q:layer){
   int n=length(q);
   if(forward){
    for(auto [p,x,y]:fmove(q[W],q[0])){
     int m=max(0,n-1);
     if(m+(x>0)+(y>0)>peak)continue;
     Q t{};t[W]=p;
     for(int i=0;i<m;i++)t[i]=q[i+1];
     if(x)t[m]=x;
     if(y)t[m+1]=y;
     t[W+1]=q[W+1]||t[4];
     int low=dep+shift[p];for(int k=0;k<W&&t[k];k++)low+=val[t[k]];
     if(low<=budget&&possible(t,limit-dep)&&!seen.count(t))nx.push_back(t);
    }
    continue;
   }
   for(int k=0;k<=min(2,n);k++){
    int m=n-k;
    if(m==peak)continue;
    int a=k?q[m]:0,b=k==2?q[m+1]:0;
    for(auto [p,c]:transform(q[W],a,b)){
     if(!c&&m)continue;
     if(p&&m==peak-1)continue;
     Q t{};t[0]=c;t[W]=p;
     for(int j=0;j<m;j++)t[j+1]=q[j];
     t[W+1]=q[W+1]||t[4];if(!seen.count(t))nx.push_back(t);
    }
   }
  }
  size_t sz=nx.size();
  // Merging only selected coordinates is sufficient and costs less.
  if(forward)for(int j=1;j<=min(W-1,7);j++)reduce(nx,j);
  else reduce(nx,1);
  layer.clear();

  for(auto&q:nx)if(seen.emplace(q,dep).second)layer.push_back(q);
  if(dep==limit)cout<<(forward?"Forward":"Reverse")<<" depth "<<dep<<" products "<<seen.size()<<" added "<<layer.size()<<" raw "<<sz<<" sets "<<ids.size()<<endl;
  if(seen.size()>20500000||nx.size()>6700000)abort();
 }
 S ret;ret.reserve(seen.size());for(auto &[q,v]:seen)if(!forward||possible(q,0))ret.push_back(q);cout<<"passed "<<ret.size()<<endl;return ret;
}
vector<K> sig;
bool overlap(int a,int b){
 if(!(sig[a]&sig[b]))return false;
 if(vl[a].size()>vl[b].size())swap(a,b);
 for(int x:vl[a])if(binary_search(vl[b].begin(),vl[b].end(),x))return true;
 return false;
}
long long tests;
long long matches=0;
using Box=Q;
void cross(vector<Box>&l,vector<Box>&r,int n){
 if(l.empty()||r.empty())return;
 vector<unordered_map<int,L>> id(n);
 for(int i=0;i<int(r.size());i++)for(int j=0;j<n;j++)for(int c:vl[r[i][j]])id[j][c].push_back(i);
 for(auto &q:l){
  if(!n){for(auto &t:r)if(q[W+1]||t[W+1])++matches;continue;}
  // Pick the smallest posting list among the available coordinates.
  int m=-1;size_t minc=SIZE_MAX;
  for(int j=0;j<n;j++){
   size_t cnt=0;for(int c:vl[q[j]]){
    auto it=id[j].find(c);if(it!=id[j].end())cnt+=it->second.size();
    if(cnt>=minc)break;
   }
   if(cnt<minc){m=j;minc=cnt;}
   if(!cnt)break;
  }
  if(minc==0)continue;
  for(int c:vl[q[m]]){
   auto it=id[m].find(c);if(it==id[m].end())continue;
   for(int i:it->second){
    tests++;
    auto &t=r[i];if((!q[W+1]&&!t[W+1]))continue;
    bool ok=true;
    for(int j=0;j<n;j++)if(m!=j&&!overlap(q[j],t[j])){ok=false;break;}
    if(ok){
     ++matches;
    }
   }
  }
 }
}
void Join(S&f,S&b){
 sig.assign(vl.size(),0);
 for(int i=0;i<vl.size();i++)for(int c:vl[i])sig[i]|=K(1)<<(c%64);
 map<int,vector<Box>>F,B;
 for(auto&q:f)F[q[W]*(W+1)+length(q)].push_back(q);S{}.swap(f);
 for(auto&q:b)B[q[W]*(W+1)+length(q)].push_back(q);S{}.swap(b);
 f.clear();b.clear();
 for(auto &[k,v]:F)cross(v,B[k],k%(W+1));
 cout<<"Indexed candidates "<<tests<<" matches "<<matches<<endl;
 assert(matches==0);
}
int main(){
 int p,c,r;unsigned t;
 while(cin>>p>>c>>r>>t){
  assert(p>=0&&p<512&&r>=0&&r<512&&c>=0&&c<65536);
  rev[key(r,t&65535,t>>16)].push_back({p,c});
  fw[key(p,c,0)].push_back({r,int(t&65535),int(t>>16)});
  assert(!(t>>16)||(!p&&!r));
  assert(p||!r||!t); // Starting a prefix emits nothing.
 }
 assert(cin.eof());
 // Character costs are found by relaxation then checked independently.
 fill(cost,cost+65536,1000);cost[0]=0;
 fill(shift,shift+512,2);shift[0]=0;
 for(auto &[k,A]:fw)for(auto z:A)if((k>>32)&&!z.r)shift[k>>32]=1;
 for(int step=0;step<100;step++){
  bool changed=false;
  for(auto &[k,A]:fw)for(auto z:A){
    int c=(k>>16)&65535;
    int w=1+shift[z.r]-shift[k>>32]+cost[z.a]+cost[z.b];
    if(cost[c]>w){cost[c]=w;changed=true;}
  }
  if(!changed)break;
 }
 for(auto &[k,A]:fw)for(auto z:A)assert(cost[(k>>16)&65535]+shift[k>>32]<=1+shift[z.r]+cost[z.a]+cost[z.b]);
 for(int i=1;i<65536;i++)assert(cost[i]>=3);
 assert(cost[0]==0);
 constexpr int left=34,right=39;
 budget=left+right;
 assert(1+budget<4*(W+1));
 bin({0});
 auto rgt=bfs(right,W,false);
 prepare(rgt);auto l=bfs(left,W,true);
 Join(l,rgt);
}
