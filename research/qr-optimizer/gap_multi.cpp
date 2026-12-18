// Ordered queues at small excess length. See GAP_MULTI.md.
#include <algorithm>
#include <array>
#include <bit>
#include <cassert>
#include <cstdint>
#include <cstring>
#include <deque>
#include <fstream>
#include <iostream>
#include <map>
#include <memory>
#include <set>
#include <string>
#include <vector>
using namespace std;
#ifdef NDEBUG
#error This check requires assertions
#endif
static_assert(endian::native==endian::little);
using B=uint8_t;
using W=uint16_t;
using U=uint32_t;
using L=uint64_t;
constexpr U NIL=~U(0),FLAG=U(1)<<31;
constexpr int SCALE=3,MAXQ=31,INF=255;
struct Edge { W p,r,c,s,t; B e,m,cost,pad; };
static_assert(sizeof(Edge)==14);
using Arc=array<W,3>;
using State=vector<W>;
using Moves=set<pair<pair<State,State>,Arc>>;
inline U mix(L h){
 h=(h^(h>>30))*0xbf58476d1ce4e5b9ULL;
 h=(h^(h>>27))*0x94d049bb133111ebULL;
 return U(h^(h>>31));
}
inline L code(W p,W s,W t=0){return ((L(p)<<16)|s)<<16|t;}

struct Rules {
 static constexpr U SIZE=1u<<21;
 vector<Edge> edges;
 vector<U> head[2],link[2];
 int weight[65536+1131]{};
 B rotation[65536];
 L key(const Edge& a,bool rev)const{
  return rev?code(a.r,a.s,a.t):code(a.p,a.c);
 }
 Rules(string folder,string weights){
  for(int rev=0;rev<2;rev++){
   head[rev].assign(SIZE,NIL);
   link[rev].reserve(1203932);
  }
  ifstream in(weights);assert(in);
  int i,d,count=0;
  while(in>>i>>d){
   assert(0<i&&i<66667&&i!=65536&&!weight[i]&&d&&abs(d)<=4);
   weight[i]=d;++count;
  }
  assert(in.eof()&&count==3951);
  ifstream copies(folder+"/lead-copy.bin",ios::binary);
  copies.read((char*)rotation,sizeof(rotation));assert(copies);
  for(B& b:rotation)b=SCALE*(b>8);
  ifstream file(folder+"/lead-actions.bin",ios::binary);
  edges.reserve(1203932);
  Edge a;int peak=0;
  while(file.read((char*)&a,sizeof(a))){
   assert(a.p<=1130&&a.r<=1130);
   int price=SCALE*(a.cost>8)+weight[a.s]+weight[a.t]-weight[a.c]
            +weight[65536+a.r]-weight[65536+a.p];
   assert(0<=price&&price<INF);
   a.cost=B(price);peak=max(peak,price);
   for(int rev=0;rev<2;++rev){
    U &slot=head[rev][mix(key(a,rev))&(SIZE-1)];
    link[rev].push_back(slot);
    slot=U(edges.size());
   }
   edges.push_back(a);
  }
  assert(file.eof()&&edges.size()==1203932);
  cout<<"Audited edges "<<edges.size()<<" peak adjusted charge "<<peak<<endl;
 }

 // Traverse the same edges in either direction. The callback consumes its
 // queue immediately. A rotation carries a synthetic zero mode label.
 template<class Visit>
 void follow(bool rev,W p,int n,const W* q,Visit visit)const{
  W out[MAXQ+2];
  if(!p&&n>=2){
   W c=rev?q[n-1]:q[0];
   if(rev){memcpy(out+1,q,2*(n-1));out[0]=c;}
   else{memcpy(out,q+1,2*(n-1));out[n-1]=c;}
   visit(0,n,out,rotation[c],Arc{c,0,0});
  }
  auto step=[&](L k,int r){
   for(U i=head[rev][mix(k)&(SIZE-1)];i!=NIL;i=link[rev][i]){
    const Edge& a=edges[i];
    if(k!=key(a,rev))continue;
    int size=n-r;
    if(rev){
     if(!a.c&&size)continue;
     if(a.c){out[0]=a.c;memcpy(out+1,q,2*size);++size;}
    }else{
     if(size)memcpy(out,q+r,2*size);
     if(a.s)out[size++]=a.s;
     if(a.t)out[size++]=a.t;
    }
    visit(rev?a.p:a.r,size,out,a.cost,Arc{a.c,a.e,a.m});
   }
  };
  if(rev){
   if(p)step(code(p,0),0);
   if(n)step(code(p,q[n-1]),1);
   if(n>=2)step(code(p,q[n-2],q[n-1]),2);
  }else step(code(p,n?q[0]:0),n?1:0);
 }
};

// Keys are variable-size lists of 16-bit integers. Each stores its exact
// prefix, queue and two distances. The hash is only an index.
struct Search {
 static constexpr U BLOCK=1u<<19;
 const Rules& rules;
 const Search* right;
 int limit;
 bool rev;
 vector<U> table;
 vector<unique_ptr<W[]>> blocks;
 U end=0,keys=0;
 vector<deque<U>> todo;
 map<State,pair<int,int>> contacts;
 Search(const Rules& r,const Search* suffix,int bound,int power):
  rules(r),right(suffix),limit(bound),rev(!suffix),table(1u<<power,NIL),todo(bound+1){
  assert(0<=limit&&limit<INF);
 }
 W *at(U i)const{return blocks[i/BLOCK].get()+i%BLOCK;}
 U slot(W p,int n,const W* q)const{
  L h=(n<<16)|p;
  for(int i=0;i<n;++i)h=h*0x9e3779b185ebca87ULL+q[i];
  U mask=U(table.size()-1),j=mix(h)&mask;
  while(table[j]!=NIL){
   W* row=at(table[j]);
   if(row[0]==((n<<11)|p)&&(!n||memcmp(row+2,q,2*n)==0))break;
   j=(j+1)&mask;
  }
  return j;
 }
 int distance(W p,int n,const W* q,bool flagged=false)const{
  U i=table[slot(p,n,q)];
  if(i==NIL)return INF;
  W a=at(i)[1];
  return flagged?a>>8:min(a>>8,a&255);
 }
 void put(int d,W p,int n,const W* q,bool flag){
  if(!p&&!n)return;
  assert(d>=0&&p<=1130);
  flag|=n>=2;
  if(right){
   int total=limit+right->limit+1;
   int suffix=right->distance(p,n,q,!flag);
   if(d+suffix<=total){
    State key{p};key.insert(key.end(),q,q+n);
    auto &b=contacts[key];
    b.first=max(b.first,total-suffix);
    b.second=max(b.second,total-d);
   }
  }
  if(d>limit)return;
  assert(0<=n&&n<=MAXQ);
  U &i=table[slot(p,n,q)];
  if(i==NIL){
   if(end%BLOCK+2+n>BLOCK)end+=BLOCK-end%BLOCK;
   if(end/BLOCK==blocks.size())blocks.push_back(make_unique<W[]>(BLOCK));
   i=end;end+=2+n;
   assert(end<FLAG&&++keys*10<9*table.size());
   W* row=at(i);
   row[0]=W((n<<11)|p);row[1]=65535;
   if(n)memcpy(row+2,q,2*n);
  }
  W &a=at(i)[1];
  if((a>>8)<=d||(!flag&&(a&255)<=d))return;
  a=flag?W((a&255)|(d<<8)):W((a&65280)|d);
  todo[d].push_back(i|(flag?FLAG:0));
 }
 void run(){
  auto seed=[&](W c,int d){
   assert(0<=d&&d<=limit);
   put(d,0,1,&c,false);
  };
  if(rev){
   for(W c:{u'豈',u'姣'})seed(c,3*SCALE-rules.weight[c]);
  }else seed(u'±',SCALE+rules.weight[u'±']);
  U visits=0;
  for(int d=0;d<=limit;++d){
   auto &row=todo[d];
   while(!row.empty()){
    U event=row.front();row.pop_front();
    bool flag=event&FLAG;
    const W *v=at(event&~FLAG);
    if(flag?(v[1]>>8)!=d:((v[1]&255)!=d||(v[1]>>8)<=d))continue;
    ++visits;
    rules.follow(rev,v[0]&2047,v[0]>>11,v+2,
      [&](W p,int n,const W* q,int cost,Arc){put(d+cost,p,n,q,flag);});
   }
  }
  cout<<(rev?"Reverse":"Forward")<<" budget "<<limit<<" keys "<<keys<<" visits "<<visits<<endl;
 }
};

// Recover all possible edges on either side of each meeting. Costs may
// vanish. At equal keys only the largest remaining allowance matters.
void recover(const Search& dist,const map<State,pair<int,int>>& contacts,Moves& moves){
 bool rev=!dist.rev;
 map<State,int> budget;
 deque<State> todo;
 for(auto& [v,cost]:contacts){
  budget[v]=rev?cost.first:cost.second;
  todo.push_back(v);
 }
 while(!todo.empty()){
  auto v=todo.front();todo.pop_front();
  int limit=budget.at(v);
  dist.rules.follow(rev,v[0],int(v.size())-1,v.data()+1,
   [&](W p,int n,const W* q,int cost,Arc arc){
    int left=limit-cost;
    if(dist.distance(p,n,q)>left)return;
    State u{p};u.insert(u.end(),q,q+n);
    moves.insert({rev?make_pair(u,v):make_pair(v,u),arc});
    if(!budget.count(u)||budget.at(u)<left){
     budget[u]=left;todo.push_back(u);
    }
   });
 }
}
int main(int argc,char** argv){
 assert(argc==7);
 int total=SCALE*stoi(argv[1]),cut=stoi(argv[2]),power=stoi(argv[3]);
 assert(total<INF&&power>=18&&power<=24);
 Rules rules(argv[4],argv[5]);
 Search r(rules,nullptr,total-1-cut,power);
 r.run();
 Search f(rules,&r,cut,power);
 f.run();
 Moves all;
 recover(f,f.contacts,all);
 recover(r,f.contacts,all);
 ofstream file(argv[6]);
 auto write=[&](const State& v){
  file<<v.size()<<" ";
  for(W x:v)file<<x<<" ";
 };
 for(auto& [ends,a]:all){
  write(ends.first);write(ends.second);
  file<<a[0]<<" "<<a[1]<<" "<<a[2]<<"\n";
 }
 file.close();assert(file);
 cout<<"Flagged contacts "<<f.contacts.size()<<" transitions "<<all.size()<<endl;
}
