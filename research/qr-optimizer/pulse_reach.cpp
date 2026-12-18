// Entry and exit lengths for the two-scalar pulse.
// See PULSE_REACH.md. All queue and prefix comparisons are exact.
#include <algorithm>
#include <bit>
#include <cassert>
#include <cstdint>
#include <deque>
#include <fstream>
#include <iostream>
#include <string>
#include <set>
#include <unordered_map>
#include <vector>
using namespace std;
static_assert(endian::native==endian::little);
#ifdef NDEBUG
#error This certificate requires assertions
#endif
using W=uint16_t;
using B=uint8_t;
using U=uint32_t;
using L=uint64_t;
struct Edge { W p,r,c,s,t; B e,m,cost,pad; };
static_assert(sizeof(Edge)==14);

int scale,threshold,slack;
bool collect;
using State=vector<W>;
set<State> rights,lefts,retained;
bool entry;
int weight[65536+1131]{};
B copies[65536];
int charge(int bits){return 1+(scale==16 && bits>8);}
int adjustment(const Edge& a){
 return weight[a.s]+weight[a.t]-weight[a.c]+weight[65536+a.r]-weight[65536+a.p];
}
L indexKey(W p,W c=0,W d=0){return L(p)<<32|U(c)<<16|d;}

struct Search {
 static constexpr U nil=~U(0);
 bool reverse;
 int limit;
 vector<U> slots;
 deque<W> data;
 size_t nodes=0,matches=0,extra=0;
 unordered_map<L,vector<Edge>> index;
 struct Item { U key; int adjusted; };
 vector<vector<Item>> levels;
 const Search* other;

 Search(bool rev,int budget,const string& path,const Search* against=nullptr):
   reverse(rev),limit(budget),slots(1<<18,nil),levels(threshold+1),other(against){
  ifstream in(path,ios::binary);
  Edge a{};
  int count=0;
  while(in.read((char*)&a,sizeof a)){
   assert(a.p<=1130 && a.r<=1130);
   a.cost=charge(a.cost);
   assert(scale*a.cost+adjustment(a)>0);
   L key=reverse?indexKey(a.r,a.s,a.t):indexKey(a.p,a.c);
   index[key].push_back(a);
   ++count;
  }
  assert(in.eof() && count==1203932);
 }
 template<typename V> U slot(W p,int n,const V& q)const{
  U mask=slots.size()-1;
  L h=U(n)<<16|p;
  for(int i=0;i<n;i++)h=h*0x9e3779b185ebca87ULL+q[i];
  h=(h^(h>>30))*0xbf58476d1ce4e5b9ULL;
  h=(h^(h>>27))*0x94d049bb133111ebULL;
  U k=U(h^(h>>31))&mask;
  while(slots[k]!=nil){
   U id=slots[k];
   if(data[id]==p && data[id+1]==n && equal(q,q+n,data.begin()+id+3))break;
   k=(k+1)&mask;
  }
  return k;
 }
 U previous=nil;
 void insert(int d,int adj,W p,int n,const W* q){
  if(d>threshold || (!p&&!n))return;
  if(other){
   U id=other->slots[other->slot(p,n,q)];
   if(id!=nil && d+other->data[id+2]<=threshold){
    assert(collect && previous!=nil && d+other->data[id+2]>=threshold-slack);
    lefts.insert(state(previous));
    rights.insert(other->state(id));
    if(adj>limit)++extra;else ++matches;
   }
  }
  if(adj>limit)return;
  if(3*nodes>2*slots.size()){
   slots.assign(slots.size()*2,nil);
   for(U i=0;i<data.size();i+=3+data[i+1])
    slots[slot(data[i],data[i+1],data.begin()+i+3)]=i;
  }
  U s=slot(p,n,q),i=slots[s];
  if(i==nil){
   assert(data.size()+n+3<nil);
   i=slots[s]=data.size();
   data.push_back(p); data.push_back(W(n)); data.push_back(W(d));
   for(int j=0;j<n;j++)data.push_back(q[j]);
   ++nodes;
  }else if(data[i+2]<=d)return;
  else data[i+2]=W(d);
  levels[d].push_back({i,adj});
 }
 State state(U i)const{
  State s={data[i]};
  copy_n(data.begin()+i+3,data[i+1],back_inserter(s));
  return s;
 }
 int distance(const State& s)const{
  U i=slots[slot(s[0],s.size()-1,s.data()+1)];
  return i==nil?threshold+1:int(data[i+2]);
 }
 // A path with up to slack extra units has at most that much slack on every edge.
 void recover(set<State> seeds,const Search& inverse)const{
  deque<State> todo(seeds.begin(),seeds.end());
  while(!todo.empty()){
   State s=todo.front();todo.pop_front();
   retained.insert(s);
   int d=distance(s);
   assert(d<=threshold);
   W p=s[0];int n=s.size()-1;
   auto add=[&](State a,int w){
    if(distance(a)+w<=d+slack && seeds.insert(a).second)todo.push_back(a);
   };
   if(!p && n>1){
    State a=s;
    if(reverse)rotate(a.begin()+1,a.begin()+2,a.end());
    else rotate(a.begin()+1,a.end()-1,a.end());
    add(a,copies[reverse?s[1]:s[n]]);
   }
   auto step=[&](L key,int drop){
    auto it=inverse.index.find(key);
    if(it==inverse.index.end())return;
    for(auto a:it->second){
     if(!reverse && !a.c && n!=drop)continue;
     State t;
     if(reverse){
      t.push_back(a.r);t.insert(t.end(),s.begin()+1+drop,s.end());
      if(a.s)t.push_back(a.s);
      if(a.t)t.push_back(a.t);
     }else{
      t.push_back(a.p);
      if(a.c)t.push_back(a.c);
      t.insert(t.end(),s.begin()+1,s.end()-drop);
     }
     add(t,a.cost);
    }
   };
   if(reverse)step(indexKey(p,n?s[1]:0),n?1:0);
   else{
    if(p)step(indexKey(p),0);
    if(n)step(indexKey(p,s[n]),1);
    if(n>=2)step(indexKey(p,s[n-1],s[n]),2);
   }
  }
 }
 void search(){
  W seed[]={u'·',u'⊥'};
  if(entry){
   W target[]={u'＄',u'·'},start[]={u'±'};
   if(reverse)insert(0,0,0,2,target);
   else insert(charge(13),scale*charge(13),0,1,start);
  }else if(reverse){
   int d=3*charge(13);
   for(W c:{u'豈',u'姣'}){
    assert(scale*d-weight[c]<=limit);
    insert(d,scale*d-weight[c],0,1,&c);
   }
  }else{
   for(W glyph:{u'⊥',u'←'}){
    seed[1]=glyph;
    int start=weight[seed[0]]+weight[seed[1]];
    assert(start<=limit);
    insert(0,start,0,2,seed);
   }
  }
  vector<W> words(threshold+5),next(threshold+5);
  auto q=words.data(),t=next.data();
  for(int d=0;d<threshold;d++){
   for(auto [id,adj]:levels[d]){
    if(data[id+2]!=d)continue;
    previous=id;
    int n=data[id+1];W p=data[id];
    assert(n+2<=int(words.size()));
    copy_n(data.begin()+id+3,n,q);
    if(!p && n>1){
     int w=copies[q[reverse?n-1:0]];
     if(reverse){copy_n(q,n-1,t+1);t[0]=q[n-1];}
     else {copy_n(q+1,n-1,t);t[n-1]=q[0];}
     insert(d+w,adj+scale*w,0,n,t);
    }
    auto step=[&](L key,int drop){
     auto it=index.find(key);
     if(it==index.end())return;
     for(auto a:it->second){
      if(reverse&&!a.c&&n!=drop)continue;
      int k=n-drop;
      int cost=d+a.cost,price=adj+scale*a.cost+adjustment(a);
      if(cost>threshold || (reverse && price>limit))continue;
      if(reverse){
       copy_n(q,k,t+(a.c!=0));
       if(a.c){t[0]=a.c;++k;}
       insert(cost,price,a.p,k,t);
      }else{
       copy_n(q+drop,k,t);
       if(a.s)t[k++]=a.s;
       if(a.t)t[k++]=a.t;
       insert(cost,price,a.r,k,t);
      }
     }
    };
    if(reverse){
     if(p)step(indexKey(p),0);
     if(n)step(indexKey(p,q[n-1]),1);
     if(n>=2)step(indexKey(p,q[n-2],q[n-1]),2);
    }else step(indexKey(p,n?q[0]:0),n?1:0);
   }
   vector<Item>().swap(levels[d]);
  }
  if(!collect)index.clear();
  cout<<(reverse?"Reverse":"Forward")<<" budget "<<limit<<" keys "<<nodes<<endl;
 }
};
int main(int argc,char**argv){
 assert(argc==7 || argc==8 || argc==9);
 collect=argc>=8;
 slack=argc==9?stoi(argv[8]):0;
 assert(slack==0 || slack==1);
 scale=stoi(argv[1]);
 threshold=stoi(argv[2]);
 int f=stoi(argv[3]),b=scale*threshold-1-f;
 assert((scale==24 || scale==16) && threshold>0 && threshold<500);
 entry=string(argv[4])=="entry";
 if(!entry){
  ifstream file(argv[4]);
  int i,v;
  while(file>>i>>v){
   assert(i>0 && i<65536+1131 && i!=65536 && !weight[i] && abs(v)<=44);
   weight[i]=v;
  }
  assert(file.eof());
 }
 ifstream raw(argv[6],ios::binary);
 raw.read((char*)copies,sizeof copies);assert(raw);
 for(auto& x:copies)x=charge(x);
 Search rear(true,b,argv[5]);rear.search();
 Search front(false,f,argv[5],&rear);front.search();
 cout<<"Contacts in budget "<<front.matches<<" at first excess "<<front.extra<<endl;
 if(collect){
  assert(!entry && !lefts.empty());
  front.recover(lefts,rear);
  rear.recover(rights,front);
  ofstream out(argv[7]);
  for(auto& s:retained){
   for(W x:s)out<<x<<" ";
   out<<"\n";
  }
  out.close();assert(out);
  cout<<"Retained "<<retained.size()<<" keys"<<endl;
 }else assert(!front.matches && !front.extra);
 return 0;
}
