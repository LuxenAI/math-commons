#define main large_main
#include "native_cut_four.cpp"
#undef main
int main(){
 Compact d(1);
 shrink=2;
 U v=untwist(PTRDIFF_MAX&mask);
 U w=untwist((1ULL<<L)|mask);
 int seen=0;
 assert(v!=w && twist(v)==mask && twist(w)==(1ULL<<L|mask));
 for(int j=0;j<128;j++){
   U u=(j<127?v:w)|(U(j)<<57);
   int price=(j&1)?1-bias:price_limit-1-bias;
   auto idx=d.relax(u,price);
   assert(idx==((j+mask)&mask) && d.orig(idx)==u && d.cost(idx)==price);
   assert(d.relax(u,price)==UINT_MAX);
   d.vals[idx]&=~on;
   assert(d.relax(u,price,true)==UINT_MAX);
 }
 d.match(v,0,inf,[&](U u,int price,int score){
   int j=u>>57;
   assert((u&QSIZE)==v && price==((j&1)?1-bias:price_limit-1-bias));
   ++seen;
 });
 assert(seen==127);
 d.match(w,0,inf,[&](U u,int price,int score){assert((u&QSIZE)==w && (u>>57)==127);++seen;});
 assert(seen==128);
 cout<<"Checked "<<L<<"-bit groups, 127 displacements, wraparound, mixed tags, exact residual and extreme prices"<<endl;
}
