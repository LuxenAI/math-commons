// Search both directions with the completed-lead flag.
// See MULTI_LEAD.md, FIRST_VERSION.md for potentials and SHORTEST.md for lengths.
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
// The high bit of m records reaching flagLead on this side.
struct Label{ U next; W d; B e,m; };
struct Event{ U id,record; };
static constexpr U NIL=~U(0);
static int potential[65536+1131]{};
static bool pressure=false,nonpackedQ=false,packedQ=false;
static int pairBudget=970,packedCap=3; // PREFIX_Q_PACKED.md
static bool openings=false,overhead=false,spread=false,deficit=false,joint=false;
// The body values 3, 5 and 8 permit a one-byte spelling.
// Otherwise charge two bytes, even for longer Byte words.
// For the native and weighted counts a native body is exactly 13.
// Synthetic copies are packed or Byte. See PAYLOAD_FLOOR.md.
enum Metric { Price, Scalars, Bytes, Native, Nonpacked, Weighted, Difference };
static Metric metric=Price;
B lengthUnit(int body){
 if(metric==Weighted)return body==13?1:body>=8?5:0;
 if(metric==Difference)return body>8;
 if(metric==Native)return body==13;
 if(metric==Nonpacked)return body>=8;
 return 1+(metric==Bytes && body>8);
}
// Optional shortest-lead certificate. Either export bounded state
// distances, or reweight input lengths to exclude a fourth lead.
static int capLead=0,flagLead=2,scale=1;
static int weight[65536+1131]{};
static string folder=".tmp";
struct Search {
 const Search* bridge=nullptr;
 L extra=0;
 int peak=0;
 Table edges;
 vector<Node> nodes;
 vector<W> chars;
 deque<Label> labels;
 vector<U> hashTable;
 vector<deque<Event>> buckets;
 B copy[65536];
 bool rev;
 int limit,band,headers[16]{},fee;
 U visits=0;
 Search(bool reverse,int cap,int j):hashTable(1<<18,NIL),buckets((packedQ?pairBudget:cap)+1),rev(reverse),limit(cap),band(j){
  headers[4]=band?20:12;
  headers[2]=13+2*band;
  headers[13]=16+2*band;
  headers[8]=12+2*band;
  fee=openings?band:12;
  if(openings) fill_n(headers,16,1);
  if(spread||joint){
   int factor=joint?9:3;
   fee*=factor;
   for(int &h:headers) h*=factor;
  }
  ifstream file(folder+"/lead-actions.bin",ios::binary);
  ifstream cost(folder+"/lead-copy.bin",ios::binary);
  cost.read((char*)copy,sizeof(copy));assert(cost);
  if(pressure){
   // PREFIX_PRESSURE.md. Discount 5/2 times each widened header bit.
   // Allocate the Byte discount to every word in a run as a relaxation.
   headers[2]=8;headers[4]=0;headers[8]=7;headers[13]=11;
   for(auto& b:copy)b=b>=16?8:0;
  }
  if(nonpackedQ){
   // PREFIX_Q_MULTI.md. Pay half a Byte header at each change to
   // or from Byte and a surcharge on continued native segments.
   fee=24;
   for(auto& b:copy)b=max(B(8),b);
  }
  // Include synthetic copies. The potential change of a rotation is zero.
  peak=12+max(headers[2]+1+6,headers[4]+32);
  for(B value:copy)assert(value<=16);
  if(openings||overhead)fill_n(copy,65536,B(0));
  // SPREAD.md. Each synthetic rotation covers a single BMP scalar.
  if(spread)fill_n(copy,65536,B(8));
  // 9 * body - 86 * (bytes - 1) - 30. Packed copies are free.
  if(joint)for(B& b:copy)b=b<8 ? 0 : 14;
  if(deficit){
   fee=0;
   fill_n(headers,16,0);
   fill_n(copy,65536,B(1));
  }
  if(metric!=Price){
   fee=0;
   fill_n(headers,16,0);
   for(B& value:copy)value=B(scale*lengthUnit(value));
  }
  Edge a;U count=0;
  while(file.read((char*)&a,sizeof a)){
   ++count;
   int change=potential[a.s]+potential[a.t]-potential[a.c];
   if(pressure){
    assert(a.p<=1130&&a.r<=1130);
    change+=potential[65536+a.r]-potential[65536+a.p];
    if(a.m==4){
     assert(a.cost==8||a.cost==16);
     a.cost-=8;
    }
   }
   if(nonpackedQ){
    if(a.m==2)continue;
    a.cost=a.m==8?3:a.m==13?11:2*a.cost;
   }
   if(packedQ){
    if((a.c && a.c<64)||(!a.c && a.m==2))continue;
    assert((!a.s||a.s>=64)&&(!a.t||a.t>=64));
    a.cost=a.m==2||a.m==8?0:a.m==13?4:a.cost-3;
   }
   int price=int(a.cost)+change;
   assert(price>=0 && price<=255);
   a.cost=(openings||overhead)?B(0):B(price);
   if(spread||deficit||joint){
    // 3 * body bits - 32 * (bytes - 1), rounding packed data down.
    if(a.m==4)assert(a.e==20 && (price==8 || price==16));
    if(joint)a.cost=a.m==4 ? (price==8?42:28) : a.m==2 ? 0 : 1;
    else if(deficit)a.cost=a.m==4 ? (price==8?3:2) : a.m==2 ? 3 : 2;
    else a.cost=a.m==4 ? (price==8?24:16) : a.m==2 ? 9 : 7;
   }
   if(metric!=Price)a.cost=lengthUnit(a.cost);
   if(flagLead==4){
    assert(a.p<=1130 && a.r<=1130);
    int d=scale*a.cost+weight[a.s]+weight[a.t]-weight[a.c]+weight[65536+a.r]-weight[65536+a.p];
    assert(d>=1 && d<=255);
    a.cost=B(d);
    peak=max(peak,d);
   }
   // Numeric has one additional header bit. A packed payload adds at
   // most six bits per character, a Byte spelling at most four bytes.
   int body=(a.m==2?6:a.m==4?32:13);
   peak=max(peak,12+headers[a.m]+int(a.m==2)+body+change);
   L key=rev?code(a.r,a.s,a.t):code(a.p,a.c);
   edges[key].push_back(a);
  }
  assert(count==1203932);
  if(nonpackedQ)peak=32+24+20;
  if(metric==Difference)peak=1;
  if(deficit)peak=3;
  if(spread||joint)peak=fee+*max_element(headers,headers+16)+(joint?42:24);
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
  if(packedQ){
   int credit=12*(u.e!=e)+20*(mode!=m)+3*(m==2 && (mode!=m||u.e!=e));
   return u.d+credit<=d;
  }
  if(nonpackedQ)return u.d+24*(u.e!=e)+43*(mode!=m)<=d;
  return u.d+fee*(u.e!=e)+headers[m]*(u.e!=e||mode!=m)<=d;
 }
 void push(int d,int e,int m,W p,int n,const W *q,bool multi){
  assert(d>=0);
  if(!n&&!p)return;
  if(capLead && n>capLead)return;
#ifdef QR_PULSE_HEAD
  // Detect any unfinished C++ prefix in the setup to ·⊥.
  multi|=p!=0;
#else
  multi|=packedQ ? m==2 : n>=flagLead;
#endif
  if(packedQ){
   if((packedCap&&n>packedCap)||d>pairBudget)return;
   if(d>limit){
    if(!bridge)return;
    U k=bridge->hashTable[bridge->slot(p,n,q)];
    if(k==NIL)return;
    bool ok=false;
    for(U j=bridge->nodes[k].chain;j!=NIL;j=bridge->labels[j].next){
     Label a=bridge->labels[j];
     if((multi||(a.m&128)) && d+a.d<=pairBudget){ok=true;break;}
    }
    if(!ok)return;
   }
  }else if(d>limit){
   // One extra successor at every forward node covers the entire
   // crossing word, even when its adjusted charge equals the peak.
   if(bridge){
    assert(d-limit<=peak);
    U k=bridge->hashTable[bridge->slot(p,n,q)];
    if(k!=NIL){
     for(U j=bridge->nodes[k].chain;j!=NIL;j=bridge->labels[j].next){
      if(multi||(bridge->labels[j].m&128)){++extra; break;}
     }
    }
   }
   return;
  }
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
#ifdef QR_PULSE_HEAD
  if(rev){
   q[0]=u'·';q[1]=u'⊥';push(0,0,0,0,2,q,false);
  }else{
   q[0]=u'±';push(metric==Price?41+2*band:lengthUnit(13),15,13,0,1,q,false);
  }
#else
  if(metric!=Price){
   int amount=scale*lengthUnit(13);
   if(rev){
    q[0]=u'豈';push(3*amount-weight[q[0]],26,8,0,1,q,false);
    q[0]=u'姣';push(3*amount-weight[q[0]],26,13,0,1,q,false);
   }else{q[0]=u'±';push(amount+weight[q[0]],15,13,0,1,q,false);}
  }else if(spread||deficit||joint){
   int body=joint?1:deficit?2:7;
   if(rev){
    q[0]=u'豈';push(fee+headers[8]+headers[13]+3*body,26,8,0,1,q,false);
    q[0]=u'姣';push(fee+headers[8]+2*headers[13]+3*body,26,13,0,1,q,false);
   }else{q[0]=u'±';push(fee+headers[13]+body,15,13,0,1,q,false);}
  }else if(packedQ){
   if(rev){
    q[0]=u'豈';push(35,26,8,0,1,q,false);
    q[0]=u'姣';push(29,26,13,0,1,q,false);
   }else{q[0]=u'±';push(19,15,13,0,1,q,false);}
  }else if(nonpackedQ){
   if(rev){
    q[0]=u'豈';push(64,26,8,0,1,q,false);
    q[0]=u'姣';push(49,26,13,0,1,q,false);
   }else{q[0]=u'±';push(35,15,13,0,1,q,false);}
  }else if(pressure){
   if(rev){
    q[0]=u'豈';push(69-potential[q[0]],26,8,0,1,q,false);
    q[0]=u'姣';push(80-potential[q[0]],26,13,0,1,q,false);
   }else{q[0]=u'±';push(36+potential[q[0]],15,13,0,1,q,false);}
  }else if(rev) {
   q[0]=u'豈';push((openings||overhead)?fee+headers[8]+headers[13]:79+4*band-potential[q[0]],26,8,0,1,q,false);
   q[0]=u'姣';push((openings||overhead)?fee+headers[8]+2*headers[13]:95+6*band-potential[q[0]],26,13,0,1,q,false);
  }else{q[0]=u'±';push((openings||overhead)?fee+headers[13]:41+2*band+potential[q[0]],15,13,0,1,q,false);}
#endif
  for(int d=0;d<=(packedQ?pairBudget:limit);++d){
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

    W n=z.n,p=z.p;
    assert(n+2<128);
    if(n)memcpy(q,chars.data()+z.begin,2*n);
    // A copying Byte or packed move rotates once. The assignment of
    // the preceding retained edge carries across all such moves.
    if(!p && n && packedQ){
     int k=rev?n-1:0;
     if(rev){memcpy(t+1,q,2*(n-1));t[0]=q[k];}
     else{memcpy(t,q+1,2*(n-1));t[n-1]=q[0];}
     push(d+max(8,int(copy[q[k]]))-3*(m==2)+10*(m!=4),e,4,0,n,t,multi);
     if(copy[q[k]]<8){
      // Either keep the last retained assignment or pay a declaration
      // at this copy and forget it. 0 denotes the latter case.
      push(d+(m==2?5:0)+10*(m==4),e,2,0,n,t,multi);
      push(d+(m==2?9:12)+10*(m==4),0,2,0,n,t,multi);
     }
    }else if(!p && (n>=2 || (nonpackedQ && n && m!=4))){
     int k=rev?n-1:0;
     int header=m==4?0:min(headers[2],headers[4]);
     if(nonpackedQ)header=copy[q[k]]+20*(m!=4);
     if(bridge||d+header+copy[q[k]]<=limit){
      if(rev){memcpy(t+1,q,2*(n-1));t[0]=q[k];}
      else{memcpy(t,q+1,2*(n-1));t[n-1]=q[0];}
      push(d+header+copy[q[k]],e,4,0,n,t,multi);
     }
    }
    auto step=[&](L k,int r){
     auto it=edges.find(k);if(it==edges.end())return;
     for(const auto& a:it->second){
      if(rev && !a.c && n!=r)continue;
      int inc=a.cost+fee*(e!=a.e)+headers[a.m]*((e!=a.e||m!=a.m)&&!(m==4&&a.m==4));
      if(nonpackedQ){
       int again=m!=a.m?0:m==8?23:m==13?15:0;
       inc=a.cost+(e!=a.e?24:again)+20*((m==4)!=(a.m==4));
      }
      if(packedQ){
       int again=m!=a.m?0:m==8?10:m==13?6:m==2?8:0;
       inc=a.cost+3*(a.m!=2)-3*(m==2);
       inc+=(e && e!=a.e)?12:again;
       inc+=10*((m==4)!=(a.m==4));
       assert(inc>=0);
      }
      if(!bridge&&d+inc>limit)continue;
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
  if(capLead){
   // Prefix, minimum distance with either flag, minimum with flag
   // set, then the exact queue padded with zeroes.
   ofstream out(folder+(rev?"/reverse.bin":"/forward.bin"),ios::binary);
   assert(out && limit<999);
   for(auto z:nodes){
    W data[6]{z.p,999,999};
    for(U i=z.chain;i!=NIL;i=labels[i].next){
     data[1]=min(data[1],labels[i].d);
     if(labels[i].m&128)data[2]=min(data[2],labels[i].d);
    }
    assert(z.n<=capLead && data[1]<=limit);
    for(int k=0;k<z.n;k++)data[3+k]=chars[z.begin+k];
    out.write((const char*)data,2*(3+capLead));
   }
   out.close();
   assert(out);
  }
 }
};
// Recover every possible key under pairBudget. Keep the first forward
// pass only until the reverse extension is complete.
void packedKeys(int left,int right){
 assert(left+right+1==pairBudget);
 Search r(true,right,0);
 {
  Search start(false,left,0);
  start.run();
  r.bridge=&start;
  r.run();
  r.bridge=nullptr;
 }
 Search f(false,0,0);
 f.bridge=&r;
 f.run();
 ofstream out(folder+"/packed-keys.txt");
 for(auto z:f.nodes){
  out<<z.p;
  for(int k=0;k<z.n;++k)out<<" "<<f.chars[z.begin+k];
  out<<"\n";
 }
 out.close();
 assert(out);
}
int main(int argc,char** argv){
 if(argc==6 && string(argv[4])=="packed-q"){
  packedQ=true;
  packedCap=stoi(argv[3]);
  assert(packedCap==0||packedCap==3);
  if(!packedCap)pairBudget=706;
  folder=argv[5];
  packedKeys(stoi(argv[1]),stoi(argv[2]));
  return 0;
 }
 assert(argc==4||argc==5||argc==6||argc==7);
 if(argc==7){
  string unit=argv[3];
  assert(unit=="lead" || unit=="lead-bytes");
  metric=unit=="lead" ? Scalars : Bytes;
  folder=argv[4];
  if(string(argv[5])=="cap"){
   capLead=stoi(argv[6]);
   assert(capLead==2||capLead==3);
  }else{
   assert(string(argv[5])=="exclude");
   flagLead=4;
   scale=metric==Scalars ? 24 : 16;
   ifstream in(argv[6]);assert(in);
   int i,d,count=0;
   while(in>>i>>d){
    assert(0<i && i<65536+1131 && i!=65536 && !weight[i] && d && abs(d)<=44);
    weight[i]=d;
    ++count;
   }
   assert(in.eof() && count==(metric==Scalars ? 3845 : 3822));
   int seed=scale*lengthUnit(13);
   assert(seed+weight[u'±']>=1 && seed+weight[u'±']<=stoi(argv[1]));
   assert(3*seed-weight[u'姣']<=stoi(argv[2]) && 3*seed-weight[u'豈']<=stoi(argv[2]));
  }
 }
 openings=argc==5 && string(argv[4])=="openings";
 overhead=argc==5 && string(argv[4])=="overhead";
 spread=argc==6 && string(argv[4])=="spread";
 joint=argc==6 && string(argv[4])=="joint";
 deficit=argc==6 && string(argv[4])=="deficit";
 if(spread||deficit||joint)folder=argv[5];
 if(argc==5 && !openings && !overhead){
  string unit=argv[3];
  if(unit=="scalars")metric=Scalars;
  else if(unit=="bytes")metric=Bytes;
  else if(unit=="native-byte"||unit=="weighted-cut")metric=Weighted;
  else if(unit=="difference")metric=Difference;
  else if(unit=="native")metric=Native;
  else if(unit=="nonpacked")metric=Nonpacked;
  else assert(false);
  folder=argv[4];
 }
 nonpackedQ=argc==6 && string(argv[4])=="nonpacked-q";
 if(nonpackedQ)folder=argv[5];
 bool weighted=argc==6 && !spread && !deficit && !joint && !nonpackedQ;
 pressure=weighted && string(argv[3])=="pressure";
 if(weighted){
  ifstream in(argv[4]);
  assert(in);
  int index,value,count=0;
  while(in>>index>>value){
   assert(0<index && index<(pressure?65536+1131:65536) && index!=65536);
   assert(!potential[index] && value && abs(value)<=(pressure?64:32));
   potential[index]=value;
   ++count;
  }
  assert(in.eof() && count==(pressure?6100:1728));
  if(pressure){
   assert(36+potential[u'±']>=0 && 36+potential[u'±']<=stoi(argv[1]));
   assert(69-potential[u'豈']<=stoi(argv[2]) && 80-potential[u'姣']<=stoi(argv[2]));
  }
  folder=argv[5];
 }
 int b=metric==Price && !pressure ? stoi(argv[3]) : 0;
 assert(0<=b&&b<=2);
 Search r(true,stoi(argv[2]),b);
 r.run();
 Search f(false,stoi(argv[1]),b);
 if(metric==Difference||nonpackedQ||weighted||spread||deficit||joint||flagLead==4||string(argv[3])=="weighted-cut"){
  assert(r.peak==f.peak);
  f.bridge=&r;
  cout<<"Upper charge for an isolated word "<<f.peak<<endl;
 }
 f.run();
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
#ifdef QR_PULSE_HEAD
 cout<<"Common keys, no incomplete prefix "<<single<<" with prefix "<<multi<<endl;
#else
 cout<<"Common keys, single "<<single<<" multiple "<<multi<<endl;
#endif
 if(capLead)return 0;
 if(metric==Difference||nonpackedQ||weighted||spread||deficit||joint||flagLead==4||string(argv[3])=="weighted-cut")cout<<"Multiple-lead contacts across an extra edge "<<f.extra<<endl;
 return multi!=0||f.extra!=0;
}
