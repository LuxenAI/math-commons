#include <cstdint>
#include <array>
#include <vector>
#include <algorithm>
#include <stdexcept>
#include <iostream>
#include <cassert>
// Equal color edge at the two defects of the second row. The first row has one defect.
// All shift arithmetic is modulo the template period.
using W=std::uint64_t;
template<int p>struct Census {
 static constexpr W all=(W(1)<<p)-1;static constexpr int h=(p+1)/3,m=p/2;
 static W rot(W x,int j){j=(j%p+p)%p;return (x<<j&all)|(x>>(p-j));}
 static W at(int j){return W(1)<<((j%p+p)%p);}
 static W S(int j){return at(j)|at(-j);}
 static W F(W a,int j){return rot(a,j)^rot(a,-j);}
 // Solve x[i-j]+x[i+j]=y[i] over F2, then pick the even-weight lift.
 static W invF(W y,int j){W x=0;int idx=0;
  for(int i=1;i<p;++i){int v=(idx+2*j)%p;int e=((x>>idx)^(y>>((idx+j)%p)))&1;x|=W(e)<<v;idx=v;}
  if(__builtin_parityll(x))x^=all;
  if(F(x,j)!=y)throw std::logic_error("cyclic inverse");
  return x;
 }
 // t=j+k, u=t/2, v=(j-k)/2; sz is the second anchor size.
 int u,v,t,j,k,sz;
 uint64_t masks=0,weight=0,exact=0,systems=0,soluble=0,solutions=0,balanced=0,hits=0; int maxdim=0;
 std::vector<W> cpoints,apoints;
 W recover(W C){W H=invF(F(C,v),u);return sz==h?H:invF(H,t);}
 int agree(W a,W b,int stride)const{
  W c=all^a^b;
  return __builtin_popcountll(a&rot(a,stride))+__builtin_popcountll(b&rot(b,stride))
       +__builtin_popcountll(c&rot(c,stride));
 }
 void complete(W A,W C){
  W P=S(1),Q=S(j)|S(k),lagmask=(W(1)<<m)-1;
  std::array<W,60> pivot{},comb{},relations{};
  int n=0,n1=0,dim=0;
  // Adding a symmetric pair V to the secondary digit changes the binary power by
  // V^2+(anchor+ordinary reflection defect)*V. Store pivot preimages and null vectors.
  auto columns=[&](W anchor,W split){
   for(int d=1;d<=m;++d)if(!(S(d)&(anchor|split))){
    W col=((S(2*d)^F(anchor^split,d))>>1)&lagmask;
    W coef=W(1)<<n++;
    while(col){int i=__builtin_ctzll(col);if(!pivot[i]){pivot[i]=col;comb[i]=coef;break;}
     col^=pivot[i];coef^=comb[i];}
    if(!col)relations[dim++]=coef;
   }
  };
  columns(A,P);n1=n;columns(C,Q); maxdim=std::max(maxdim,dim);
  // Enumerate center colors. A has no center; C has one exactly when odd.
  for(int cx=0;cx<=1;++cx)for(int cy=0;cy<=int(!(C&1));++cy){
   ++systems;W b=at(1)|W(cx),d=at(-j)|at(-k)|W(cy);
   W rhs=0;
   for(int t=1;t<=m;++t){
    int val=agree(A,b,t)+agree(C,d,t);
    if(val&1)throw std::logic_error("winding mismatch");if((val/2-(h-1))%2)rhs|=W(1)<<(t-1);
   }
   W ans=0;while(rhs){int i=__builtin_ctzll(rhs);if(!pivot[i])break;
    rhs^=pivot[i];ans^=comb[i];}
   if(rhs)continue;
   ++soluble;solutions+=W(1)<<dim;
   int firstneed=(cx?h:h-1)-1-cx,secondneed=(cy?h-1:h)-2-cy;
   W firstmask=(W(1)<<n1)-1;
   for(W z=0;z<(W(1)<<dim);++z){
    if(z)ans^=relations[__builtin_ctzll(z)];
    if(2*__builtin_popcountll(ans&firstmask)!=firstneed
       ||2*__builtin_popcountll(ans&~firstmask)!=secondneed)continue;
    ++balanced;
    W B=b,D=d;int ix=0;
    for(int pos=1;pos<=m;++pos)if(!(S(pos)&(A|P))) {if((ans>>ix)&1)B|=S(pos);++ix;}
    for(int pos=1;pos<=m;++pos)if(!(S(pos)&(C|Q))) {if((ans>>ix)&1)D|=S(pos);++ix;}
    bool ok=true;
    for(int t=1;t<=m && ok;++t)ok=agree(A,B,t)+agree(C,D,t)==2*h-2;
    if(ok){++hits;std::cout<<"hit "<<p<<" "<<A<<" "<<B<<" "<<C<<" "<<D<<std::endl;}
   }
  }
 }
 // Cardinality and the full integer translate-sum condition, after the binary inverse.
 void test(W A,W C){++masks;if(A&(1|S(1)) || __builtin_popcountll(A)!=h)return;
  ++weight;
  if(sz==h){if((rot(A,u)&rot(A,-u))!=(rot(C,v)&rot(C,-v)))return;}
  else{W lo=0,hi=0;for(W b:{rot(A,t+u),rot(A,t-u),rot(A,-t+u),rot(A,-t-u),rot(C,v),rot(C,-v)}){if((lo&hi&b)!=0)return;hi^=lo&b;lo^=b;}if(lo||hi!=all)return;}
  ++exact;complete(A,C);
 }
 void subsets(int idx,int n,W C,W A){if(!n){test(A,C);return;}for(int i=idx;i<=int(cpoints.size())-n;++i)subsets(i+1,n-1,C^cpoints[i],A^apoints[i]);}
 void run(int size){sz=size;t=sz==h?1:m;u=(t*((p+1)/2))%p;int geos=0;
  for(j=1;j<p;++j){k=(t-j+p)%p;if(j>=k || j==(p-k))continue;
   ++geos;v=(int)((j-k+p)*((p+1)/2)%p);
   cpoints.clear();apoints.clear();
   for(int a=1;a<=m;++a)if(!(S(a)&(S(j)|S(k)))){cpoints.push_back(S(a));apoints.push_back(recover(S(a)));}
   W fixed=sz%2;subsets(0,sz/2,fixed,recover(fixed));
  }
  std::cout<<p<<" size "<<sz<<" geom "<<geos<<" masks "<<masks<<" weight "<<weight<<" exact "<<exact<<" systems "<<systems<<" soluble "<<soluble<<" solutions "<<solutions<<" balanced "<<balanced<<" hits "<<hits<<" maxnull "<<maxdim<<std::endl;
 }
};
template<int p>
void run() {
    constexpr int h=(p+1)/3;
    Census<p>().run(h);
    Census<p>().run(h-1);
}
int main() {
    run<11>();
    run<17>();
    run<53>();
    run<59>();
}
