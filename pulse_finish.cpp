// Bidirectional reachability from ·⊥ to the final triple. See PULSE_FINISH.md.
#include <algorithm>
#include <bit>
#include <cassert>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <unordered_map>
#include <vector>
using namespace std;
static_assert(endian::native==endian::little);
#ifdef NDEBUG
#error This certificate requires assertions
#endif
using W=uint16_t;
using B=uint8_t;
using U=uint64_t;
struct Edge { W p,r,c,s,t; B e,m,cost,pad; };
static_assert(sizeof(Edge)==14);

struct Hash {
 size_t operator()(U x)const {
  x=(x^(x>>30))*0xbf58476d1ce4e5b9ULL;
  x=(x^(x>>27))*0x94d049bb133111ebULL;
  return x^(x>>31);
 }
};
using Dist=unordered_map<U,int,Hash>;
using Index=unordered_map<U,vector<Edge>,Hash>;
Index backward,forwardIndex;

U key(W p,W a=0,W b=0){return (U(p)<<48)|(U(b)<<16)|a;}
W letter(U q,int i){return W(q>>(16*i));}
int sizeOf(U q){return W(q>>32)?3:W(q>>16)?2:W(q)?1:0;}

template<class F> void moves(U v,bool reverse,F visit){
 W p=v>>48;
 U q=v&0xffffffffffffULL;
 int n=sizeOf(q);
 if(!p && n>=2){
  if(reverse)visit(((q<<16)&((U(1)<<(n*16))-1))|letter(q,n-1),Edge{});
  else visit((q>>16)|(U(W(q))<<(16*(n-1))),Edge{});
 }
 if(reverse){
  auto check=[&](U k,int count){
   auto it=backward.find(k);
   if(it==backward.end())return;
   int left=n-count;
   U rest=(q&((U(1)<<(16*left))-1))<<16;
   for(auto a:it->second){
    if(a.c?left>=3:left!=0)continue;
    U u=key(a.p,a.c)|rest;
    if(u)visit(u,a);
   }
  };
  if(p)check(key(p),0);
  if(n>=1)check(key(p,letter(q,n-1)),1);
  if(n>=2)check(key(p,letter(q,n-2),letter(q,n-1)),2);
 }else{
  auto it=forwardIndex.find(key(p,W(q)));
  if(it==forwardIndex.end())return;
  int left=max(0,n-1);
  for(auto a:it->second){
   if(left+int(a.s!=0)+int(a.t!=0)>3)continue;
   U u=(q>>16)|key(a.r)|(U(a.s)<<(16*left))|(U(a.t)<<(16*(left+1)));
   if(u)visit(u,a);
  }
 }
}

// Each level exhausts the actual set of reachable keys. No hashing shortcuts.
void reach(Dist& out,bool reverse,int limit){
 vector<U> current,next;
 auto add=[&](U v,int d){
  if(out.emplace(v,d).second)next.push_back(v);
 };
 int start=reverse?3:0;
 if(reverse){
  add(key(0,u'豈'),3);
  add(key(0,u'姣'),3);
 }else add(key(0,u'·',u'⊥'),0);
 for(int d=start;d<limit;d++){
  swap(current,next);next.clear();
  for(U v:current)moves(v,reverse,[&](U u,Edge){add(u,d+1);});
 }
}

// Starting at all meeting keys, trace paths within the side's budget.
void retain(Dist& keep,const Dist& side,const vector<U>& hits,bool reverse,int limit){
 vector<U> current,next;
 auto add=[&](U v,int used){
  auto i=side.find(v);
  if(i!=side.end() && used+i->second<=limit && keep.emplace(v,used).second)
   next.push_back(v);
 };
 for(U v:hits)add(v,0);
 for(int d=0;d<limit;d++){
  swap(current,next);next.clear();
  for(U v:current)moves(v,!reverse,[&](U u,Edge){add(u,d+1);});
 }
}

int main(int argc,char** argv){
 assert(argc==3);
 ifstream in(argv[1],ios::binary);
 Edge a;
 size_t total=0;
 while(in.read(reinterpret_cast<char*>(&a),sizeof a)){
  backward[key(a.r,a.s,a.t)].push_back(a);
  forwardIndex[key(a.p,a.c)].push_back(a);
  ++total;
 }
 assert(in.eof() && total);
 Dist front,rear,left,right;
 front.reserve(4700000);rear.reserve(3200000);
 reach(front,false,35);
 reach(rear,true,33);
 vector<U> hits;
 for(auto [v,d]:rear)if(front.contains(v))hits.push_back(v);
 cout<<"Reachable at 35 / 33 words "<<front.size()<<" "<<rear.size()
     <<" contacts "<<hits.size()<<endl;
 retain(left,front,hits,false,35);
 retain(right,rear,hits,true,33);
 left.insert(right.begin(),right.end());
 ofstream out(argv[2]);
 size_t count=0;
 for(auto [v,d]:left){
  moves(v,false,[&](U u,Edge edge){
   if(!left.contains(u))return;
   out<<v<<" "<<u<<" "<<int(edge.e)<<" "<<int(edge.m)<<" "<<int(edge.c)<<"\n";
   ++count;
  });
 }
 out.close();assert(out);
 cout<<"Retained keys "<<left.size()<<" moves "<<count<<endl;
}
