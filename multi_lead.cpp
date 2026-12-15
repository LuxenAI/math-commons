// Search both directions with the completed-lead flag. See MULTI_LEAD.md.
#include <algorithm>
#include <bit>
#include <array>
#include <cassert>
#include <cstdint>
#include <cstring>
#include <deque>
#include <fstream>
#include <iostream>
#include <string>
#include <unordered_map>
#include <vector>
using namespace std;
static_assert(endian::native==endian::little);
#ifdef NDEBUG
#error This certificate requires assertions
#endif
using U = uint32_t;
using W = uint16_t;
using B = uint8_t;
using L = uint64_t;
// p and r encode the assignment together with an unfinished prefix.
// c is consumed, and s,t (zero to two output letters) are appended.
struct Edge { W p,r,c,s,t; B e,m,cost,pad; };
static_assert(sizeof(Edge)==14);
using Table=unordered_map<L,vector<Edge>>;
inline L code(W p,W s,W t=0){return ((L(p)<<16)|s)<<16|t;}
struct Node{ U begin,chain; W n,p; };
// The high bit of m records a queue of length at least two on this side.
struct Label{ U next; W d; B e,m; };
struct Event{ U id,record; };
static constexpr U NIL=~U(0);
struct Search {
 Table edges;
 vector<Node> nodes;
 vector<W> chars;
 deque<Label> labels;
 vector<U> hashTable;
 vector<deque<Event>> buckets;
 B copy[65536];
 bool rev;
 int limit,band,headers[16]{};
 U visits=0;
 Search(bool reverse,int cap,int j):hashTable(1<<18,NIL),buckets(cap+1),rev(reverse),limit(cap),band(j){
  headers[4]=band?20:12;
  headers[2]=13+2*band;
  headers[13]=16+2*band;
  headers[8]=12+2*band;
  ifstream file(".tmp/lead-actions.bin",ios::binary);
  ifstream cost(".tmp/lead-copy.bin",ios::binary);
  cost.read((char*)copy,sizeof(copy));assert(cost);
  Edge a;U count=0;
  while(file.read((char*)&a,sizeof a)){
   L key=rev?code(a.r,a.s,a.t):code(a.p,a.c);
   edges[key].push_back(a);
   ++count;
  }
  assert(count==1203932);
 }
 // Hash collisions are followed by exact comparison of the raw queue.
 U hash(W p,W n,const W *q)const{
  L h=(n<<16)|p;
  for(int i=0;i<n;++i) h=h*0x9e3779b185ebca87ULL+q[i];
  h=(h^(h>>30))*0xbf58476d1ce4e5b9ULL;
  h=(h^(h>>27))*0x94d049bb133111ebULL;
  return U(h^(h>>31));
 }
 U slot(W p,W n,const W *q)const{
  U mask=U(hashTable.size()-1),k=hash(p,n,q)&mask;
  while(hashTable[k]!=NIL){
   auto& z=nodes[hashTable[k]];
   if(z.p==p && z.n==n && (!n || memcmp(chars.data()+z.begin,q,n*sizeof(W))==0))break;
   k=(k+1)&mask;
  }
  return k;
 }
 U node(W p,W n,const W *q){
  if(nodes.size()*3>2*hashTable.size()){
   hashTable.assign(hashTable.size()*2,NIL);
   for(U i=0;i<nodes.size();++i){
    auto& z=nodes[i];
    hashTable[slot(z.p,z.n,chars.data()+z.begin)]=i;
   }
  }
  U k=slot(p,n,q);
  if(hashTable[k]!=NIL)return hashTable[k];
  assert(nodes.size()<NIL && chars.size()+n<NIL);
  U at=U(nodes.size());
  nodes.push_back({U(chars.size()),NIL,n,p});
  chars.insert(chars.end(),q,q+n);
  return hashTable[k]=at;
 }
 // Credit a replacement with the full cost of opening the discarded label.
 inline bool beats(Label u,int d,int e,int m,bool multi)const{
  if(multi && !(u.m&128))return false;
  int mode=u.m&127;
  return u.d+12*(u.e!=e)+headers[m]*(u.e!=e||mode!=m)<=d;
 }
 void push(int d,int e,int m,W p,int n,const W *q,bool multi){
  if(d>limit||(!n&&!p))return;
  multi|=n>=2;
  U i=node(p,n,q);
  auto& z=nodes[i];
  for(U j=z.chain;j!=NIL;j=labels[j].next)
   if(beats(labels[j],d,e,m,multi))return;
  assert(labels.size()<NIL);
  U k=U(labels.size());
  labels.push_back({z.chain,W(d),B(e),B(m+128*multi)});
  z.chain=k;
  buckets[d].push_back({i,k});
 }
 void run(){
  W q[128]{},t[128]{};
  if(rev) {
   q[0]=u'豈';push(79+4*band,26,8,0,1,q,false);
   q[0]=u'姣';push(95+6*band,26,13,0,1,q,false);
  }else{q[0]=u'±';push(41+2*band,15,13,0,1,q,false);}
  for(int d=0;d<=limit;++d){
   auto& todo=buckets[d];
   while(!todo.empty()){
    auto [id,h]=todo.front();todo.pop_front();
    Node z=nodes[id];
    Label label=labels[h];
    int m=label.m&127,e=label.e;
    bool multi=label.m>=128,skip=false;
    for(U j=z.chain;j!=h;j=labels[j].next){
     assert(j!=NIL);
     if(beats(labels[j],d,e,m,multi)){skip=true;break;}
    }
    if(skip)continue;
    ++visits;
    if(d+(m==8||m==13?13:3)>limit)continue;
    W n=z.n,p=z.p;
    assert(n+2<128);
    if(n)memcpy(q,chars.data()+z.begin,2*n);
    // A copying Byte or packed move rotates once. The assignment of
    // the preceding retained edge carries across all such moves.
    if(!p&&n>=2){
     int k=rev?n-1:0;
     int fee=m==4?0:min(headers[2],headers[4]);
     if(d+fee+copy[q[k]]<=limit){
      if(rev){memcpy(t+1,q,2*(n-1));t[0]=q[k];}
      else{memcpy(t,q+1,2*(n-1));t[n-1]=q[0];}
      push(d+fee+copy[q[k]],e,4,0,n,t,multi);
     }
    }
    auto step=[&](L k,int r){
     auto it=edges.find(k);if(it==edges.end())return;
     for(const auto& a:it->second){
      if(rev && !a.c && n!=r)continue;
      int inc=a.cost+12*(e!=a.e)+headers[a.m]*((e!=a.e||m!=a.m)&&!(m==4&&a.m==4));
      if(d+inc>limit)continue;
      if(rev){
       int count=n-r;
       if(a.c){t[0]=a.c;memcpy(t+1,q,2*count);++count;}
       push(d+inc,a.e,a.m,a.p,count,t,multi);
      }else{
       int count=n-r;
       if(count)memcpy(t,q+r,2*count);
       if(a.s)t[count++]=a.s;
       if(a.t)t[count++]=a.t;
       push(d+inc,a.e,a.m,a.r,count,t,multi);
      }
     }
    };
    if(rev){
     // With no output the new prefix must be nonempty.
     if(p)step(code(p,0),0);
     if(n)step(code(p,q[n-1]),1);
     if(n>=2)step(code(p,q[n-2],q[n-1]),2);
    }else step(code(p,n?q[0]:0),n?1:0);
   }
  }
  cout<<(rev?"Reverse":"Forward")<<" budget "<<limit<<" keys "<<nodes.size()<<" labels "<<labels.size()<<" visits "<<visits<<endl;
  edges.clear();
 }
};
int main(int argc,char** argv){
 assert(argc==4);
 int b=stoi(argv[3]);
 assert(0<=b&&b<=2);
 Search f(false,stoi(argv[1]),b);
 f.run();
 Search r(true,stoi(argv[2]),b);
 r.run();
 U single=0,multi=0;
 int best=1000000;
 for(const auto& z:f.nodes){
  W *q=f.chars.data()+z.begin;
  U hit=r.hashTable[r.slot(z.p,z.n,q)];
  if(hit==NIL)continue;
  bool flag=false;int left=100000,right=100000;
  for(U i=z.chain;i!=NIL;i=f.labels[i].next){
   Label a=f.labels[i];
   for(U j=r.nodes[hit].chain;j!=NIL;j=r.labels[j].next){
    Label h=r.labels[j];
    if(!(128&(a.m|h.m)))continue;
    flag=true;
    if(a.d+h.d<left+right){left=a.d;right=h.d;}
   }
  }
  if(flag){
   if(left+right<best||multi<4){
    best=min(best,left+right);
    cout<<"hit at "<<left<<" "<<right<<" prefix "<<z.p<<" q";
    for(int k=0;k<z.n;++k)cout<<" "<<hex<<q[k]<<dec;
    cout<<endl;
   }
   ++multi;
  }else ++single;
 }
 cout<<"Common keys, single "<<single<<" multiple "<<multi<<endl;
 return multi!=0;
}
