// Exact peak-four shift search in products of sets of Unicode scalars.
// See NATIVE_FOUR_SHORT.md for the transition and coverage arguments.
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
using Q=array<int,6>; // queue[0..3], prefix, ever reached four
using X=array<int,3>;
struct H {template<class T>size_t operator()(const T&x)const{size_t y=0;for(int c:x)y=y*1000000007+c;return y;}};
unordered_map<L,int,H>ids;vector<L> vl;
// Zero represents a missing coordinate. Other IDs denote nonempty sets.
int bin(L a){
 sort(a.begin(),a.end());
 a.erase(unique(a.begin(),a.end()),a.end());
 auto [it,f]=ids.emplace(a,ids.size());
 if(f)vl.push_back(move(a));
 return it->second;
}
using K=uint64_t;
K key(int p,int a,int b){return K(p)<<32|K(a)<<16|b;}
using Edge=pair<int,int>;
unordered_map<K,vector<Edge>> rev;
unordered_map<X,vector<Edge>,H> memo;
// Reverse a rule by stripping the indicated suffix product (i,j).
// Group compatible consumed heads by their incoming prefix.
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
int length(const Q&q){int n=0;while(n<4&&q[n])n++;return n;}
using S=unordered_map<Q,int,H>;
struct Rule{int r,a,b;};unordered_map<K,vector<Rule>> fw;
unordered_map<X,vector<Rule>,H> fmemo;
// Enumerate outputs on any symbol in bin a. A two-symbol output
// keeps its dependency by fixing the first scalar before binning.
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
// Exact union when only one coordinate differs.
void reduce(S& layer,int pos){
 unordered_map<Q,L,H> gs;
 for(auto [q0,z]:layer)if(q0[pos]){Q q=q0;int a=q[pos];q[pos]=0;gs[q].push_back(a);}
 for(auto &[q0,B]:gs)if(B.size()>1){
   Q q=q0;L u;
   for(int b:B){q[pos]=b;layer.erase(q);u.insert(u.end(),vl[b].begin(),vl[b].end());}
   q[pos]=bin(move(u));layer[q]=1;
 }
}
S bfs(int limit,int peak,bool forward){
 S seen,layer;
 Q init{};if(forward)init[0]=bin({177});layer[init]=seen[init]=0;
 for(int dep=1;dep<=limit;dep++){
  S nx;
  for(auto &[q,z]:layer){
   int n=length(q);
   if(forward){
    for(auto [p,x,y]:fmove(q[4],q[0])){
     int m=max(0,n-1);
     if(m+(x>0)+(y>0)>peak)continue;
     Q t{};t[4]=p;
     for(int i=0;i<m;i++)t[i]=q[i+1];
     if(x)t[m]=x;
     if(y)t[m+1]=y;
     t[5]=q[5]||t[3];
     if(!seen.count(t))nx.emplace(t,1);
    }
    continue;
   }
   for(int k=0;k<=min(2,n);k++){
    int m=n-k;
    if(m==peak)continue;
    int a=k?q[m]:0,b=k==2?q[m+1]:0;
    for(auto [p,c]:transform(q[4],a,b)){
     if(!c&&m)continue;
     if(p&&m==peak-1)continue; // No first partial at maximum lead.
     Q t{};t[0]=c;t[4]=p;
     for(int j=0;j<m;j++)t[j+1]=q[j];
     t[5]=q[5]||t[3];
     if(!seen.count(t))nx.emplace(t,1);
    }
   }
  }

  for(int j=0;j<4;j++)reduce(nx,j);
  layer.clear();
  for(auto &[q,z]:nx)if(seen.emplace(q,dep).second)layer.emplace(q,dep);
 }
 cout<<(forward?"Forward":"Reverse")<<" depth "<<limit<<" boxes "<<seen.size()<<endl;
 return seen;
}

#if defined(STRICT_TO_86)
constexpr int pcut=40,rcut=45;
#elif defined(EXTEND_TO_83)
constexpr int pcut=36,rcut=46;
#else
constexpr int pcut=35,rcut=45;
#endif
constexpr int slack=pcut+rcut-80;
vector<K> sig;
set<Q> joinpoints;
void points(Q a,Q b,int i,Q v){
 if(i==length(a)){v[4]=a[4];joinpoints.insert(v);return;}
 for(int c:vl[a[i]])if(binary_search(vl[b[i]].begin(),vl[b[i]].end(),c)){
  v[i]=c;points(a,b,i+1,v);
 }
}
// Concrete neighbors, used only for tracing the shortest paths.
set<Q> neighbors(const set<Q>& layer,bool inverse){
 set<Q> result;
 for(auto q:layer){
  int n=length(q);
  if(inverse){
   for(int k=0;k<=min(2,n);k++){
    int m=n-k;if(m==4)continue;
    int i=k?q[m]:0,j=k==2?q[m+1]:0;
    for(auto [p,c]:rev[key(q[4],i,j)]){
     if(!c&&m)continue;
     Q t{};t[4]=p;t[0]=c;for(int u=0;u<m;u++)t[u+1]=q[u];
     result.insert(t);
    }
   }
  }else{
   for(auto [p,x,y]:fw[key(q[4],q[0],0)]){
    int m=max(0,n-1);
    if(m+(x>0)+(y>0)>4)continue;
    Q t{};t[4]=p;for(int j=0;j<m;j++)t[j]=q[j+1];
    if(x)t[m++]=x;if(y)t[m]=y;
    result.insert(t);
   }
  }
 }
 return result;
}
// Filter concrete candidate queues against all products whose depth
// could support this path. The 81-cell minimum determines the slack.
template<class T> void trace(const T&groups,int limit,bool inverse,int cut){
 vector<vector<const Q*>> layers(limit+1);
 for(auto &[k,L]:groups)for(auto &[q,d]:L)layers[d].push_back(&q);
 auto curr=joinpoints;
 for(int d=limit;d>=0;--d){
  for(auto q:curr){
   cout<<"state "<<(inverse?d:cut+limit-d);
   for(int j=0;j<5;j++)cout<<" "<<q[j];
   cout<<"\n";
  }
  if(!d)break;
  auto maybe=neighbors(curr,inverse);curr.clear();
  if(maybe.empty())break;
  unordered_map<int,vector<Q>> lookup;
  for(Q q:maybe)lookup[q[0]].push_back(q);
  for(int h=max(0,d-1-slack);h<=d-1;++h)for(const Q* ptr:layers[h]){
   const Q& box=*ptr;
   for(int c:vl[box[0]]){
    auto it=lookup.find(c);
    if(it==lookup.end())continue;
    for(const Q&q:it->second){
     if(q[4]!=box[4]||length(q)!=length(box))continue;
     bool hit=true;
     for(int j=1;j<length(q);j++){
      int s=q[j],t=box[j];
      if(!(sig[t]&(K(1)<<(s%64)))||!binary_search(vl[t].begin(),vl[t].end(),s)){
       hit=false;
       break;
      }
     }
     if(hit)curr.insert(q);
    }
   }
  }
 }
}
// Residue masks only reject disjoint sets. Confirm matches exactly.
bool overlap(int a,int b){
 if(!(sig[a]&sig[b]))return false;
 if(vl[a].size()>vl[b].size())swap(a,b);
 for(int x:vl[a])if(binary_search(vl[b].begin(),vl[b].end(),x))return true;
 return false;
}
long long tests;

using Box=pair<Q,int>;
void cross(vector<Box>&l,vector<Box>&r,int n){
 if(l.empty()||r.empty())return;
 vector<unordered_map<int,L>> id(n);
 for(int i=0;i<int(r.size());i++)for(int j=0;j<n;j++)for(int c:vl[r[i].first[j]])id[j][c].push_back(i);
 for(auto &[q,a]:l){
  if(!n){
   for(auto &[t,b]:r)if(q[5]||t[5]){assert(a+b>=80);points(q,t,0,Q{});}
   continue;
  }
  // Select the position producing the shortest candidate list.
  int m=-1,minc=0x7fffffff;
  for(int j=0;j<n;j++){
   int cnt=0;for(int c:vl[q[j]]){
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
    auto &[t,b]=r[i];
    if(!q[5]&&!t[5])continue;
    bool ok=true;
    for(int j=0;j<n;j++)if(m!=j&&!overlap(q[j],t[j])){ok=false;break;}
    if(ok){
     assert(a+b>=80);
     points(q,t,0,Q{});
    }
   }
  }
 }
}
void Join(S&f,S&b){
 sig.assign(vl.size(),0);
 for(int i=0;i<vl.size();i++)for(int c:vl[i])sig[i]|=K(1)<<(c%64);
 map<int,vector<Box>>F,B;
 while(!f.empty()){auto [q,d]=*f.begin();F[q[4]*5+length(q)].push_back({q,d});f.erase(f.begin());}
 while(!b.empty()){auto [q,d]=*b.begin();B[q[4]*5+length(q)].push_back({q,d});b.erase(b.begin());}
 f.clear();b.clear();
 for(auto &[k,v]:F)cross(v,B[k],k%5);
#ifdef STRICT_TO_86
 assert(joinpoints.size()==36);
#else
 assert(joinpoints.size()==(slack ? 13 : 2));
#endif
 cout<<"Exact meetings "<<joinpoints.size()<<" after "<<pcut<<" + "<<rcut
     <<" steps, indexed candidates "<<tests<<endl;
 trace(F,pcut,true,pcut);
 trace(B,rcut,false,pcut);
}

int main(){
 bin({0});
 int p,c,r;
 unsigned t;
 while(cin>>p>>c>>r>>t){
  rev[key(r,t&65535,t>>16)].push_back({p,c});
  fw[key(p,c,0)].push_back({r,int(t&65535),int(t>>16)});
  assert(!(t>>16)||(!p&&!r));
 }
 assert(cin.eof());
 auto f=bfs(pcut,4,true);
 auto b=bfs(rcut,4,false);
 Join(f,b);
}
