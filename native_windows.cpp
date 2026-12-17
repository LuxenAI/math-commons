// Weighted exact windows for lead-three native shifts. See NATIVE_WINDOWS.md.
#include <tuple>
#include <cstdint>
#include <set>
#include <algorithm>
#include <iostream>
#include <unordered_map>
#include <unordered_set>
#include <cassert>
#include <vector>
#include <deque>
using namespace std;
using U=uint64_t;
// W = beta * Y - alpha * X. X is always priced at wide widths.
int alphaX, betaY, shrink, opener;

// Queue bits 0..47, UTF-8 prefix ID 48..56, shifted page 57..61,
// aligned class 62..63. The first queued character occupies bits 0..15.
const U HALF=(1ULL<<48)-1, QSIZE=(1ULL<<57)-1;
int fc[65536],pp[512];
U project(U key){
 U ret=(key&~QSIZE)|(U(pp[(key>>48)&511])<<48);
 for(int pos=0;pos<48;pos+=16)ret|=U(fc[(key>>pos)&65535])<<pos;
 return ret;
}
// A: 0 K, 1 H29, 2 H30, 3 undecided
int A(U key){return key>>62;}
int E(U key){return (key>>57)&31;}
U tags(int a,int e){return U(a)<<62|U(e)<<57;}
// Rebate when joining two independently priced intervals.
int merge(int a,int e,int b,int g){
 if(!e||!g)return 0;
 bool mode=(a!=0)==(b!=0);
 int x=mode&&(a==b||a==3||b==3)?(a?32:28):0;
 int y=e==g?12+mode*((a?20:16)-shrink):0;
 return betaY*y-alphaX*x;
}
struct Rule{U out;int e,a;};
using T=unordered_map<U,vector<Rule>>;
T F,R,G;set<tuple<U,U,int,int>>abstract_rules;
void read(){
 int n;cin>>n;
 for(int i=0;i<n;i++){
   U p,c,r,t;int e,a;cin>>p>>c>>r>>t>>e>>a;
   assert(cin && p<512 && r<512 && c<65536 && t<(1ULL<<32));
   assert(e>0 && e<32 && (a==20 || a==29 || a==30 || a==31));
   a=a==20?0:a-28;
   U u=p<<48|c,v=r<<48|t;
   F[u].push_back({v,e,a});
   R[v].push_back({u,e,a});
 }
 for(auto&x:fc)cin>>x;
 for(auto&x:pp)cin>>x;
 assert(cin && !fc[0] && !pp[0]);
 for(auto &[key,row]:F)for(auto z:row)abstract_rules.emplace(project(key),project(z.out),z.e,z.a);
 assert(abstract_rules.size()==1514);
 for(auto [u,v,e,a]:abstract_rules)G[u].push_back({v,e,a});
}
int len(U q){return q>>32?3:q>>16?2:q?1:0;}
template<class Fun> void visit(const T& rules,U u,bool rev,Fun fn){
 U q=u&HALF,p=u&QSIZE&~HALF;int e=E(u),a=A(u);
 auto go=[&](U tail,Rule z){
  int next=z.a;
  if(e&&next==3&&a)next=a;
  int isolated=z.a?45:41;
  int cost=betaY*(isolated-shrink)-alphaX*isolated-merge(a,e,z.a,z.e);
  U v0=z.out&HALF;
  U v=rev?tail<<16|v0:tail|(v0<<(16*len(tail)));
  fn(v|(z.out&~HALF)|tags(next,z.e),cost);
 };
 if(!rev){
  U tail=q>>16;
  auto it=rules.find(p|(q&65535));
  if(it!=rules.end())for(auto z:it->second)if(len(tail)+len(z.out&HALF)<=3)go(tail,z);
 }else{
  // Strip a possible output suffix, restoring the consumed head.
  // An empty-queue rule demands that the whole old queue was empty.
  for(int rem=0;rem<=min(2,len(q));rem++){
   U key=p|(q>>(16*rem));
   auto it=rules.find(key);
   if(it==rules.end())continue;
   for(auto z:it->second){
    if(!(z.out&HALF)&&rem)continue;
    go(q&((1ULL<<(16*rem))-1),z);
   }
  }
 }
}
using D=unordered_map<U,int>;
const int inf=100000000;
const U start=0xb1|(U(15)<<57)|(U(3)<<62);
using Joins=unordered_map<U,vector<pair<U,int>>>;
D h,cache;
Joins at;
// Least possible prefix potential, net of the join to this suffix.
int H(U v){
 auto [it,added]=cache.emplace(v,inf);
 if(added)for(auto [t,y]:at[v&QSIZE])it->second=min(it->second,y-merge(A(v),E(v),A(t),E(t)));
 return it->second;
}
void potential(){
 U root=project(start);h[root]=opener;
 deque<U> q{root};unordered_set<U>active{root};
 while(!q.empty()){
  U u=q.front();q.pop_front();active.erase(u);int z=h.at(u);
  visit(G,u,false,[&](U v,int w){
   auto [it,f]=h.emplace(v,z+w);
   if(!f&&it->second<=z+w)return;
   it->second=z+w;
   if(active.insert(v).second)q.push_back(v);
  });
 }
 int low=inf;
 for(auto [u,z]:h){
  at[u&QSIZE].push_back({u,z});
  if(!(u&QSIZE))low=min(low,z);
  visit(G,u,false,[&](U v,int w){assert(h.at(v)<=z+w);});
 }
 cout<<"potential "<<low<<" "<<h.size()<<endl;
 assert(low==(shrink?441:2512) && h.size()==33117 && h.at(root)==opener);
}

// Exact frontier. Hash collisions are resolved by full-key comparison.
// Recheck every relaxation once the queue has emptied.
struct Prices {
    vector<U> keys;
    vector<int> weights;
    size_t count=0, mask;
    explicit Prices(int lg):keys(1U<<lg),weights(keys.size(),inf),mask(keys.size()-1){}
    size_t slot(U u) const {
        U k=u;
        k^=k>>30;
        k*=0xbf58476d1ce4e5b9ULL;
        k^=k>>27;
        k*=0x94d049bb133111ebULL;
        k^=k>>31;
        size_t j=k&mask;
        while(weights[j]!=inf && keys[j]!=u) j=(j+1)&mask;
        return j;
    }
    size_t relax(U u,int w,bool checking){
        size_t j=slot(u);
        if(weights[j]<=w) return SIZE_MAX;
        assert(!checking && -inf<w && w<inf);
        if(weights[j]==inf){
            keys[j]=u;
            ++count;
            assert(count*10<keys.size()*8);
        }
        weights[j]=w;
        return j;
    }
    vector<pair<U,int>> ordered() const {
        vector<pair<U,int>> result;
        result.reserve(count);
        for(size_t j=0;j<keys.size();++j)
            if(weights[j]!=inf) result.emplace_back(keys[j],weights[j]);
        sort(result.begin(),result.end(),[](auto a,auto b){
            return (a.first&QSIZE)<(b.first&QSIZE);
        });
        return result;
    }
};

void run(int l,int r){
    Prices cut(22);
    vector<pair<U,int>> suffix;
    for(int reverse=0;reverse<2;++reverse){
        U root=reverse?0:start;
        int initial=reverse?0:opener;
        Prices d(23);
        deque<size_t> todo{d.relax(root,initial,false)};
        vector<bool> active(d.keys.size());
        auto process=[&](size_t i,bool checking){
            visit(reverse?R:F,d.keys[i],reverse,[&](U v,int w){
                int y=d.weights[i]+w;
                if(!reverse){
                    if(!(v&QSIZE)){
                        assert(y>=l+r);
                        return;
                    }
                    if(y-h.at(project(v))>=l){
                        cut.relax(v,y,checking);
                        return;
                    }
                }else if(y+H(project(v))>=r) return;
                size_t j=d.relax(v,y,checking);
                if(j!=SIZE_MAX && !active[j]){
                    todo.push_back(j);
                    active[j]=true;
                }
            });
        };
        while(!todo.empty()){
            size_t i=todo.front();
            todo.pop_front();
            active[i]=false;
            process(i,false);
        }
        assert(d.weights[d.slot(root)]<=initial);
        for(size_t i=0;i<d.keys.size();++i) if(d.weights[i]!=inf) process(i,true);
        cout<<(reverse?"Suffix":"Prefix")<<" labels "<<d.count<<endl;
        if(reverse) suffix=d.ordered();
    }
    cout<<"Forward cut labels "<<cut.count<<endl;
    // Merge sorted lists on the exact prefix and the entire waiting queue.
    size_t i=0;
    int best=inf;
    for(auto [u,x]:cut.ordered()){
        U state=u&QSIZE;
        while(i<suffix.size() && (suffix[i].first&QSIZE)<state) ++i;
        for(size_t j=i;j<suffix.size() && (suffix[j].first&QSIZE)==state;++j){
            auto [v,y]=suffix[j];
            best=min(best,x+y-merge(A(u),E(u),A(v),E(v)));
        }
    }
    assert(best>=l+r);
    cout<<"No cheaper terminal or join, "<<betaY<<"Y - "<<alphaX<<"X >= "<<l+r<<endl;
}

int main(){
    read();
    for(bool wide:{false,true}){
        alphaX=wide?11:2;
        betaY=wide?27:5;
        shrink=wide?0:2;
        opener=betaY*(45-shrink)-alphaX*45;
        h.clear();
        cache.clear();
        at.clear();
        potential();
        if(wide) run(15300,23900);
        else run(2720,4340);
    }
}
