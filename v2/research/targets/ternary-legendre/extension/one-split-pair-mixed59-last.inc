// At k=-1, j=3 and A=(Z^2+Z^-2)C0-R0 with R0 the shared full sites.
// Select C0 first and force all sites where the two translates both occur.
template<int p> struct Last : Search<p> {
 using S=Search<p>;
 using S::all;using S::at;using S::pair;using S::rot;using S::m;using S::n;
 static constexpr W positive=(W(1)<<(m+1))-2;
 template<class Emit> void choose(W available,int required,W current,const Emit& emit){
  if(!required){emit(current);return;}
  for(int count=__builtin_popcountll(available);count>=required;--count){
   int d=__builtin_ctzll(available);available&=available-1;
   choose(available,required-1,current|pair(d),emit);
  }
 }
 static W ways(int items,int count){
  if(count<0 || count>items)return 0;
  W value=1;for(int i=1;i<=count;++i)value=value*(items-i+1)/i;
  return value;
 }
 int symmetric_sum(W x,int f){
  return this->cos_sum(x&positive,f)+(x&1?4096:0);
 }
 bool possible_c(W c,W covered,W twice){
  for(int f=1;f<=m;++f){
   int scaled=this->cos_sum(c&positive,f)+this->fixedc[f];
   int z=std::max(0,abs(scaled)-S::h/2);
   if(9LL*z*z>8LL*(p+1)*4096*4096)return false;
   // Roundgrid(A-B) equals the sum on covered, twice, C0 and the four
   // holes minus the j=3 singleton and J; the J grid sum can be nonzero.
   int diff=symmetric_sum(covered,f)+symmetric_sum(twice,f)+symmetric_sum(c,f)
     +symmetric_sum(pair(1)|pair(3),f)-this->fixedb[f]-symmetric_sum(all,f);
   int gap=std::max(0,abs(diff)-S::h);
   if(9LL*gap*gap>16LL*(p+1)*4096*4096)return false;
  }
  return true;
 }
 void run(){
  this->init(p-1);
  W holes=pair(1)|pair(3),must_zero=pair(1)|1;
  W first=positive&~(holes|pair(2));
  W candidates=0;
  choose(first,n,1,[&](W c){
   ++candidates;
   W a=rot(c,2),b=rot(c,-2),twice=a&b,once=a^b;
   if(((twice|once)&must_zero) || (twice&(c|holes)))return;
   int need_more=n-__builtin_popcountll(twice&positive);
   if(need_more<0)return;
   W free=positive&once&~(c|holes);
   W fills=ways(__builtin_popcountll(free),need_more);
   if(!fills)return;
   if(!possible_c(c,twice|once,twice)){this->anch+=fills;return;}
   choose(free,need_more,twice,[&](W r){
    W anchor=twice|(once&~r), deficient=all&~(holes|r|c);
    need(!(anchor&must_zero)&&__builtin_popcountll(anchor)==S::h,"direct last anchor");
    this->solve(anchor,deficient|at(3),c|at(-1));
   });
  });
  std::cout<<"last "<<p<<" "<<candidates<<" "<<this->anch<<" "<<this->arch<<" "
   <<this->soluble<<" "<<this->bin<<" "<<this->bal<<" "<<this->hits<<std::endl;
 }
};
