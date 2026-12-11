#define main run_main
#include "run-equality.cpp"
#undef main
#include <iostream>
#include <cmath>
using namespace equality;
void visit(int p,int s){
 Search base(p,p/2);Geometry g(base,s,4,true);
 std::array<int,4> x{},y{};
 for(x[0]=1;x[0]<=s-3;x[0]++)for(x[1]=1;x[1]<=s-x[0]-2;x[1]++)for(x[2]=1;x[2]<=s-x[0]-x[1]-1;x[2]++){
  x[3]=s-x[0]-x[1]-x[2];
  if(*std::min_element(x.begin(),x.end())<x[0])continue;
  for(y[0]=1;y[0]<=p-s-3;y[0]++)for(y[1]=1;y[1]<=p-s-y[0]-2;y[1]++)for(y[2]=1;y[2]<=p-s-y[0]-y[1]-1;y[2]++){
   y[3]=p-s-y[0]-y[1]-y[2];
   for(int i=0;i<4;++i){g.on[i]=x[i];g.off[i]=y[i];}g.visit();
  }
 }
 std::cerr<<p<<" "<<s<<" "<<g.raw<<" "<<g.anchors.size()<<"\n";
 for(auto &a:g.anchors) {
  std::cout<<p<<" "<<s<<" "<<a.bits;for(int k=0;k<base.half;++k)std::cout<<" "<<a.power[k];std::cout<<"\n";
 }
}
int main(){for(int p:{59,53})for(int s:{p/3,(p+1)/3})visit(p,s);}
