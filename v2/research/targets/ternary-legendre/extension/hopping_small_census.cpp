// Companion constant-Hamming census at 5, 29 and 41. See hopping-constant.md.
#define main hopping_large_cli_main
#include "hopping_constant.cpp"
#undef main
template<int n,int factors> int product_census(){
    using R=Ring<n>;const W e{R::mask^U{1},1},zero{};
    W chi{};for(int j=1;j<n;j++)chi.a|=U{1}<<(j*j%n);
    chi.b=(R::mask^U{1})^chi.a;
    require(R::mul(chi,R::star(chi))==flip(e),"negative seed");
    std::vector<U> orbits{1};U seen=1;
    for(int j=1;j<n;j++)if(!(seen&(U{1}<<j))){
        U mask=0;int v=j;do{mask|=U{1}<<v;v=3*v%n;}while(v!=j);
        require(!(seen&mask) && __builtin_popcountll(mask)==(n-1)/factors,"cyclotomic orbit");
        orbits.push_back(mask);seen|=mask;
    }
    require(seen==R::mask && int(orbits.size())==factors+1,"factors");
    // The Frobenius-fixed subalgebra is tiny. Its primitive idempotents
    // can be recovered directly from its coefficient lists.
    unsigned lim=1;for(auto a:orbits){(void)a;lim*=3;}
    std::vector<W> idem,atoms;
    for(unsigned k=1;k<lim;k++){
        unsigned t=k;W x{};for(auto m:orbits){if(t%3==1)x.a|=m;if(t%3==2)x.b|=m;t/=3;}
        if((__builtin_popcountll(x.a)+2*__builtin_popcountll(x.b))%3==0 && R::mul(x,x)==x)idem.push_back(x);
    }
    require(idem.size()==(1u<<factors)-1,"idempotent count");
    W sum{};
    for(W x:idem){
        bool atom=true;for(W y:idem)if(!(x==y)&&R::mul(x,y)==y){atom=false;break;}
        if(atom){for(W y:atoms)require(R::mul(x,y)==zero,"orthogonality");
            require(R::star(x)==x,"real idempotent");atoms.push_back(x);sum=plusw(sum,x);}
    }
    require(int(atoms.size())==factors && sum==e,"primitive resolution");
    int law[n+1][n+1]={};
    for(int i=0;i<=n;i++)for(int j=0;i+j<=n;j++){
        int k=n-i-j,s=i*(i-1)+j*(j-1)+k*(k-1);
        law[i][j]=(s%(n-1)==0&&s/(n-1)<n)?s/(n-1):-1;
    }
    std::array<U,(n-1)/2+3> counts{}; U total=1;
    for(int i=1;i<factors;i++)total*=2*n;
    for(int mode=0;mode<2;mode++){
        W base=mode?chi:e;
        std::array<std::array<W,2*n>,factors> dirs{};
        for(int i=0;i<factors;i++)for(int j=0;j<n;j++){
            dirs[i][j]=R::trans(R::mul(atoms[i],base),j);dirs[i][j+n]=flip(dirs[i][j]);
        }
        // Translation and negation set the factor-zero phase to +1.
        auto enumerate=[&](auto&& self,int i,W x)->void{
            if(i<factors){for(auto w:dirs[i])self(self,i+1,plusw(x,w));return;}
            ++counts[0];int l=law[__builtin_popcountll(x.a)][__builtin_popcountll(x.b)];
            if(l<0)return;
            ++counts[1];if((2*(n-l))%3!=(mode?2:1))return;
            ++counts[2];
            for(int s=1;s<=n/2;s++){
                U d=(x.a^R::rot(x.a,s))|(x.b^R::rot(x.b,s));
                if(n-__builtin_popcountll(d)!=l)return;
                ++counts[s+2];
            }
            std::cout<<"word "<<mode<<" "<<l<<" ";for(int j=0;j<n;j++)std::cout<<R::digit(x,j);
            std::cout<<"\n";
        };
        enumerate(enumerate,1,dirs[0][0]);
    }
    require(counts[0]==2*total,"product coverage");
    std::cout<<"length "<<n<<" primitive factors "<<factors<<" per-seed "<<total<<"\ncounts";
    for(auto x:counts)std::cout<<" "<<x;std::cout<<"\n";
    return 0;
}
int main(int argc,char** argv){
    try{
        require(argc==2,"expected a length");
        switch(std::stoi(argv[1])){
            case 5:return product_census<5,1>();
            case 29:return search<29,5,16493>(1,0,0,0,true);
            case 41:return product_census<41,5>();
            default:throw std::runtime_error("use 5, 29, or 41");
        }
    }catch(const std::exception& e){std::cerr<<e.what()<<'\n';return 1;}
}
