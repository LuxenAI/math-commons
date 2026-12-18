// Weighted exact windows. See NATIVE_WINDOWS.md, NATIVE_FOUR.md and NATIVE_CAPS.md.
#ifndef QUEUE_LIMIT
#define QUEUE_LIMIT 3
#endif
static_assert(QUEUE_LIMIT==3 || QUEUE_LIMIT==4);
constexpr bool four=QUEUE_LIMIT==4;
#include <tuple>
#include <cstdint>
#include <set>
#include <string>
#include <algorithm>
#include <iostream>
#include <unordered_map>
#include <unordered_set>
#include <cassert>
#include <vector>
#include <deque>
using namespace std;
using U=uint64_t;
// W = beta * Y - alpha * X. Subtract 2 from wide headers for middle widths.
int alphaX, betaY, shrink, opener, aligned_shrink=0;

// Four 14-bit symbols, or three such symbols and a pending UTF-8 prefix.
// Pending flag at bit 56, page and aligned label in bits 57..63.
const U QSIZE=(1ULL<<57)-1, LOW=(1ULL<<42)-1, ID=16383;
U words(U key){return key & ((key>>56)&1 ? LOW : QSIZE);}
U pre(U key){return key&QSIZE&~words(key);}
U pending(U p){return p? (U(1)<<56)|(p<<42) : 0;}
int fc[65536],pp[512],dense[65536];
int count_ids=0;
U code(int c){
    if(c && !dense[c]) dense[c]=++count_ids;
    return dense[c];
}
U project(U key){
    U ret=(key&~QSIZE)|pending(pp[(pre(key)>>42)&511]);
    U q=words(key);
    for(int pos=0;pos<56;pos+=14)ret|=U(fc[(q>>pos)&ID])<<pos;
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
 int x=mode&&(a==b||a==3||b==3)?(a?32:28)-aligned_shrink:0;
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
   assert(!r || t<65536);
   assert(!p || t<65536);
   assert(p || c);
   U src=code(c), first=code(t&65535), second=code(t>>16);
   U u=pending(p)|src,v=pending(r)|first|(second<<14);
   F[u].push_back({v,e,a});
   R[v].push_back({u,e,a});
 }
 assert(count_ids==10404 && count_ids<ID);
 for(int i=0;i<65536;i++){int x;cin>>x;if(dense[i])fc[dense[i]]=x;}
 for(auto&x:pp)cin>>x;
 assert(cin && !fc[0] && !pp[0]);
 for(auto &[key,row]:F)for(auto z:row)abstract_rules.emplace(project(key),project(z.out),z.e,z.a);
 assert(abstract_rules.size()==(four?1635:1514));
 for(auto [u,v,e,a]:abstract_rules)G[u].push_back({v,e,a});
}
int len(U q){return q>>42?4:q>>28?3:q>>14?2:q?1:0;}
template<class Fun> void visit(const T& rules,U u,bool rev,Fun fn){
 U q=words(u),p=pre(u);int e=E(u),a=A(u);
 auto go=[&](U tail,Rule z){
  int next=z.a;
  if(e&&next==3&&a)next=a;
  int isolated=z.a?45:41;
  int cost=betaY*(isolated-shrink)-alphaX*(isolated-aligned_shrink)-merge(a,e,z.a,z.e);
#ifdef LENGTH_CUT
  // B = 25n + Ymid - Xmid. The isolated length term has no join rebate.
  cost+=25;
#endif
  U v0=words(z.out);
  U v=rev?tail<<14|v0:tail|(v0<<(14*len(tail)));
  // A full queue with a pending prefix is impossible. Starting one
  // consumes a cell with no output and continuing gives at most one.
  if(pre(z.out) && (v>>42))return;
  fn(v|pre(z.out)|tags(next,z.e),cost);
 };
 if(!rev){
  U tail=q>>14;
  auto it=rules.find(p|(q&ID));
  if(it!=rules.end())for(auto z:it->second)if(len(tail)+len(words(z.out))<=QUEUE_LIMIT)go(tail,z);
 }else{
  // Strip a possible output suffix, restoring the consumed head.
  // An empty-queue rule demands that the whole old queue was empty.
  for(int rem=0;rem<=min(QUEUE_LIMIT-1,len(q));rem++){
   U key=p|(q>>(14*rem));
   auto it=rules.find(key);
   if(it==rules.end())continue;
   for(auto z:it->second){
    if(!(words(z.out))&&rem)continue;
    go(q&((1ULL<<(14*rem))-1),z);
   }
  }
 }
}
using D=unordered_map<U,int>;
const int inf=100000000;
U start; const U initial_tags=(U(15)<<57)|(U(3)<<62);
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
#ifdef LENGTH_CUT
 assert(low==101 && h.at(root)==opener && h.size()==33117);
#else
 assert(low==(aligned_shrink?3775:(shrink?441:2512)) && h.at(root)==opener && h.size()==(four?718503:33117));
#endif
}

// Exact frontier. Hash collisions are resolved by full-key comparison.
// Recheck every relaxation once the queue has emptied.
struct Prices {
    vector<U> keys;
    vector<int> weights;
    size_t count=0, mask;
    const bool group;
    explicit Prices(int lg,bool by_residual=false):keys(1U<<lg),weights(keys.size(),inf),
        mask(keys.size()-1),group(by_residual){}
    size_t first(U u) const {
        U k=group ? (u&QSIZE) : u;
        k^=k>>30;
        k*=0xbf58476d1ce4e5b9ULL;
        k^=k>>27;
        k*=0x94d049bb133111ebULL;
        k^=k>>31;
        return k&mask;
    }
    size_t slot(U u) const {
        size_t j=first(u);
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
};

void run(int l,int r,bool large=false){
    bool disjoint=four&&!large;
    Prices cut(large?27:(four?24:22),!disjoint);
    size_t pairs=0;
    int best=inf;
    for(int reverse=0;reverse<2;++reverse){
        U root=reverse?0:start;
        int initial=reverse?0:opener;
        Prices d(large?(reverse?28:27):(four?(reverse?25:24):23));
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
                        cut.relax(disjoint?(v&QSIZE):v,y,checking);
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
        if(!reverse) continue;
        for(size_t i=0;i<d.keys.size();++i) if(d.weights[i]!=inf){
            U v=d.keys[i];
            if(disjoint){
                assert(cut.weights[cut.slot(v&QSIZE)]==inf);
                continue;
            }
            // Equal residuals start at the same hash position. Linear probing
            // with no deletions puts every possible join before the first hole.
            for(size_t j=cut.first(v);cut.weights[j]!=inf;j=(j+1)&cut.mask){
                U u=cut.keys[j];
                if((u&QSIZE)!=(v&QSIZE))continue;
                ++pairs;
                best=min(best,cut.weights[j]+d.weights[i]-merge(A(u),E(u),A(v),E(v)));
            }
        }
    }
    cout<<"Forward cut labels "<<cut.count<<endl;
    if(disjoint){
        cout<<"Disjoint exact cuts, 5Y - 2X >= "<<l+r<<endl;
        return;
    }
    if(large){
        cout<<"Matched label pairs "<<pairs;
        if(pairs)cout<<" minimum score "<<best;
        cout<<endl;
    }
    assert(best>=l+r);
    cout<<"No cheaper terminal or join, "<<betaY<<"Y - "<<alphaX<<"X >= "<<l+r<<endl;
}

#ifndef OMIT_WINDOWS_MAIN
int main(int argc,char**argv){
    // No argument replays the earlier small tables at the selected lead.
    string band=argc==2?argv[1]:"";
    assert(argc==1||(four&&argc==2&&(band=="1"||band=="2")));
    read();
    start=initial_tags|code(177);
    for(bool wide:{false,true}){
        if(four && wide!=(band=="2")) continue;
        alphaX=wide?11:2;
        betaY=wide?27:5;
        shrink=wide?0:2;
        opener=betaY*(45-shrink)-alphaX*45;
        h.clear();
        cache.clear();
        at.clear();
        potential();
        if(band=="1") run(2695,4360,true);
        else if(band=="2") run(15100,24090,true);
        else if(four) run(2210,3840);
        else if(wide) run(15300,23900);
        else run(2720,4340);
    }
}
#endif
