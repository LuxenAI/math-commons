// Appended after the common Search definition by one-split-pair-mixed59.py.
template<int p> struct Fast : Search<p> {
 using Base=Search<p>; using Base::m;using Base::n;using Base::sites;using Base::sep;
 using Base::coeff;using Base::cols;using Base::constant;using Base::zero;
 using Base::pos;using Base::pair;using Base::get;using Base::keys;using Base::heads;
 using Base::j;using Base::k;using Base::at;using Base::h;using Base::blocks;
 static constexpr int folded=4,last=3,tabs=2+folded+last,groups=1<<folded;
 static_assert(tabs*6+8<=64);
 struct Part{V val{}; W b=0,c=0;int nb=0,nc=0,nd=0;};
 struct Id{uint16_t a,b;};
 struct Right{Part part;int slot=0;};
 struct Bucket{W key;int head,count;};
 int coord[m+1]{};
 static constexpr int screened=(m+1-tabs<8)?m+1-tabs:8;
 struct Screen {int c,low,high;size_t start;};
 struct Big {int start,count,words;std::array<Screen,screened> screen{};};
 std::vector<Big> large;
 std::vector<W> bitsets;
 std::array<std::vector<Id>,groups> queries;
 std::vector<Part> L1,L2;
 std::vector<Right> R;
 std::vector<int> grouped;
 std::vector<Bucket> map;
 size_t hm=0;
 W shifts[1<<last]{};
 // Coordinate order changes candidate inspection counts, not the exact mask constraints.
 void pick(){
  std::array<std::array<double,2*sites>,m+1> v{};bool used[m+1]{};
  for(int a=0;a<=m;++a)for(int color=0;color<2;++color){
   double base=0;for(int i=0;i<sites;++i)base+=coeff[i][color][a];base/=sites;
   for(int i=0;i<sites;++i)v[a][i+color*sites]=coeff[i][color][a]-base;
  }
  for(int d=0;d<m+1;++d){
   int best=d<2?d:-1;double score=-1;
   if(best<0)for(int a=0;a<=m;++a)if(!used[a]){double s=0;for(double u:v[a])s+=u*u;if(s>score){best=a;score=s;}}
   coord[d]=best;used[best]=true;double den=0;for(double x:v[best])den+=x*x;
   if(den>1e-8)for(int a=0;a<=m;++a)if(!used[a]){
    double dot=0;for(int i=0;i<2*sites;++i)dot+=v[a][i]*v[best][i];dot/=den;
    for(int i=0;i<2*sites;++i)v[a][i]-=dot*v[best][i];
   }
  }
  for(int a=0;a<1<<last;++a)for(int d=0;d<last;++d)if(a>>d&1)shifts[a]|=W(1)<<(8+12+5*folded+6*d);
 }
 static Part sum(const Part&a,const Part&b){
  Part c{};for(int i=0;i<blocks;++i)c.val[i]=a.val[i]+b.val[i];
  c.b=a.b|b.b;c.c=a.c|b.c;c.nb=a.nb+b.nb;c.nc=a.nc+b.nc;c.nd=a.nd+b.nd;return c;
 }
 std::vector<Part> piece(int lo,int hi,V initial){
  Part base;base.val=initial;std::vector<Part> v{base};
  for(int i=lo;i<hi;++i){std::vector<Part> next;next.reserve(3*v.size());
   for(const Part&a:v)for(int d=0;d<3;++d){
    Part b=a;if(d<2)for(int z=0;z<blocks;++z)b.val[z]+=cols[i][d][z];
    if(d==0){++b.nb;b.b|=pair(pos[i]);}else if(d==1){++b.nc;b.c|=pair(pos[i]);}else ++b.nd;
    if(b.nb<=n&&b.nc<=n&&b.nd<=n)next.push_back(b);
   }
   v.swap(next);
  }
  return v;
 }
 bool bounded(const Part& a)const{return a.nb<=n&&a.nc<=n&&a.nd<=n;}
 inline int category(const V&v)const{int g=0;for(int i=0;i<folded;++i)g|=(get(v,coord[2+i])&1)<<i;return g;}
 W pack(const Part&a,int group,bool left,bool& ok)const {
  W key=left? W(n-a.nb)|W(n-a.nc)<<4 : W(a.nb)|W(a.nc)<<4; int off=8;
  for(int d=0;d<tabs;++d){
   int v=get(a.val,coord[d]);if(left)v=128-v;
   // A right coordinate is between 64-2*sep and 64+2*sep.
   if(left && (v<32 || v>=95)){ok=false;return 0;}
   int code=v-32;
   if(d>=2 && d<2+folded){code=(code-((group>>(d-2))&1))/2;key|=W(code)<<off;off+=5;}
   else{key|=W(code)<<off;off+=6;}
  }
  return key;
 }
 // For fixed left parity, floor((right-offset)/2) indexes an entire adjacent
 // two-value interval in one scalar key. Dense buckets also index exact
 // two-value intervals on up to eight additional coordinates as bit sets.
 void build(int group){
  Bucket blank{~W(0),0,0};std::fill(map.begin(),map.end(),blank);
  for(auto& row:R){
   bool ok=true;W key=pack(row.part,group,false,ok);size_t slot=hash64(key)&hm;
   while(map[slot].key!=~W(0) && map[slot].key!=key)slot=(slot+1)&hm;
   map[slot].key=key;++map[slot].count;row.slot=slot;
  }
  int end=0;for(auto& b:map){end+=b.count;b.head=end;}
  for(int id=0;id<int(R.size());++id)grouped[--map[R[id].slot].head]=id;
  large.clear();bitsets.clear();
  if constexpr(screened>0)for(auto& bucket:map)if(bucket.count>=96){
   Big block{bucket.head,bucket.count,(bucket.count+63)/64,{}};
   for(int d=0;d<screened;++d){
    int c=coord[tabs+d],lo=255,hi=0;
    for(int i=0;i<block.count;++i){
     int v=get(R[grouped[block.start+i]].part.val,c);lo=std::min(lo,v);hi=std::max(hi,v);
    }
    auto& plane=block.screen[d];plane={c,lo-1,hi,bitsets.size()};
    bitsets.resize(plane.start+size_t(hi-lo+2)*block.words);
    for(int i=0;i<block.count;++i){
     int v=get(R[grouped[block.start+i]].part.val,c);
     // Target v and target v-1 both admit this right coordinate.
     size_t off=plane.start+size_t(v-lo)*block.words+i/64;
     W bit=W(1)<<(i%64);bitsets[off]|=bit;bitsets[off+block.words]|=bit;
    }
   }
   bucket.head=-1-int(large.size());large.push_back(block);
  }
 }
 void find(const Part& left,int group){
  bool bounded=true;W z=pack(left,group,true,bounded);if(!bounded)return;
  for(int off=0;off<1<<last;++off){
   W key=z+shifts[off];size_t slot=hash64(key)&hm;
   while(map[slot].key!=~W(0)&&map[slot].key!=key)slot=(slot+1)&hm;
   if(map[slot].key!=key)continue;
   auto b=map[slot];this->checked+=b.count;
   auto visit=[&](int col){
    const Part&r=R[grouped[col]].part;V combined;
    for(int i=0;i<blocks;++i){combined[i]=left.val[i]+r.val[i];if((combined[i]&low)!=high)return;}
    W A=0;for(int i=0;i<=m;++i)if(get(combined,i)&1)A|=pair(i);
    need(!(A&(at(0)|pair(1)))&&__builtin_popcountll(A)==h,"anchor");
    this->solve(A,left.b|r.b|at(j),left.c|r.c|at(k)|1);
   };
   if(b.head>=0){for(int col=b.head;col<b.head+b.count;++col)visit(col);continue;}
   const auto& block=large[-1-b.head];std::array<size_t,screened> offsets{};bool live=true;
   for(int d=0;d<screened;++d){
    const auto& plane=block.screen[d];int v=128-get(left.val,plane.c);
    if(v<plane.low||v>plane.high){live=false;break;}
    offsets[d]=plane.start+size_t(v-plane.low)*block.words;
   }
   if(!live)continue;
   for(int ix=0;ix<block.words;++ix){
    W word=~W(0);
    for(int d=0;d<screened;++d)word&=bitsets[offsets[d]+ix];
    while(word){int c=__builtin_ctzll(word);word&=word-1;visit(block.start+ix*64+c);}
   }
  }
 }
 void run(int stride){
  if(!mod(1-2*stride,p)||mod(1-2*stride,p)==stride||mod(1-2*stride,p)==p-stride)return;
  this->init(stride);std::vector<W>().swap(keys);std::vector<int>().swap(heads);
  std::vector<int>().swap(this->slots);std::vector<typename Base::Entry>().swap(this->entries);
  pick();
  // The quarter lists reconstruct each packed half and its actual color masks.
  V blank{};auto a=piece(0,sep/2,zero),b=piece(sep/2,sep,blank);
  for(const auto&i:a)for(const auto&v:b){Part c=sum(i,v);if(bounded(c))R.push_back({c,0});}
  int mid=(sites+sep)/2;L1=piece(sep,mid,constant);L2=piece(mid,sites,blank);
  for(int i=0;i<int(L1.size());++i)for(int v=0;v<int(L2.size());++v){
   Part t=sum(L1[i],L2[v]);if(!bounded(t))continue;
   ++this->lnodes;queries[category(t.val)].push_back({uint16_t(i),uint16_t(v)});
  }
  size_t cap=16;while(cap<R.size()*2)cap*=2;map.resize(cap);hm=cap-1;grouped.resize(R.size());
  for(int g=0;g<groups;++g)if(!queries[g].empty()){build(g);for(auto ids:queries[g])find(sum(L1[ids.a],L2[ids.b]),g);}
  std::cout<<p<<" "<<stride<<" "<<R.size()<<" "<<this->lnodes<<" "<<this->checked<<" "<<this->anch<<" "<<this->arch<<" "
     <<this->soluble<<" "<<this->bin<<" "<<this->bal<<" "<<this->hits<<std::endl;
 }
};
template<int p>void bat(int a,int b){for(int i=a;i<=b;++i){Fast<p> x;x.run(i);}}
int main(int argc,char**argv){
 if(argc>=3 && std::string(argv[argc-1])=="--words"){emit_words=true;--argc;}
 if(argc==3 && std::string(argv[2])=="--last-direct"){
  int p=std::stoi(argv[1]);
  if(p==17)Last<17>().run();else if(p==53)Last<53>().run();else if(p==59)Last<59>().run();
  else throw std::invalid_argument("supported periods: 17, 53, 59");
  return 0;
 }
 if(argc!=4)throw std::invalid_argument("period first_k last_k, or period --last-direct");
 int p=std::stoi(argv[1]),a=std::stoi(argv[2]),b=std::stoi(argv[3]);
 if(a<1 || b<a || b>=p)throw std::invalid_argument("inclusive k bounds");
 if(p==17)bat<17>(a,b);else if(p==53)bat<53>(a,b);else if(p==59)bat<59>(a,b);
 else throw std::invalid_argument("supported periods: 17, 53, 59");
}
