// Constant periodic agreement for p=11,23,47,59, with two reciprocal factors.
#define main hopping_constant_cli_main
#include "hopping_constant.cpp"
#undef main

template<int n,int A,U T> int split_search(unsigned threads){
    using R=Ring<n>;using Table=typename R::Table;
    constexpr int f=(n-1)/2, bs=32768;
    U g=1;for(int h=0;h<f;h++)g*=3;--g;
    require(g==2*n*U(A)*T && prime(T) && (A==1||prime(A)) && A!=T,"factor size");
    std::vector<U> fs;U left=g;
    for(U d=2;d<=left/d;d++)if(left%d==0){
        fs.push_back(d);do{left/=d;}while(left%d==0);
    }
    if(left>1)fs.push_back(left);
    auto order3=[](U t){U v=1;int k=0;do{v=v*3%t;k++;}while(v!=1&&k<=n);return k;};
    require(order3(n)==f && order3(T)==f && f%2==1,"Frobenius group");
    const W e{R::mask^U{1},1};W chi{};
    for(int j=1;j<n;j++)chi.a|=U{1}<<(j*j%n);
    chi.b=(R::mask^U{1})^chi.a;
    require(R::star(chi)==flip(chi) && R::mul(chi,chi)==e,"character product");
    W eq=flip(plusw(e,chi)),en=flip(plusw(e,flip(chi)));
    require(R::mul(eq,eq)==eq && R::star(eq)==en && plusw(eq,en)==e && R::mul(eq,en)==W{},
            "reciprocal projections");
    W v{};bool found=false;
    // Both primitive components lie in F_(3^f). Their nonzero values
    // have exponent g and the augmentation here is 1 or 2.
    for(U r=2;r<5000&&!found;r++){
        U k=r;W h{};int sum=0;
        for(int j=0;j<n&&k;j++,k/=3){
            if(k%3==1)h.a|=U{1}<<j;
            if(k%3==2)h.b|=U{1}<<j;
            sum+=k%3;
        }
        if(sum%3==0 || !(R::poww(h,g)==unit))continue;
        W candidate=R::mul(h,R::poww(R::star(h),g-1));
        if(!(R::mul(candidate,R::star(candidate))==unit))continue;
        found=true;for(U q:fs)if(R::poww(candidate,g/q)==unit){found=false;break;}
        if(found)v=candidate;
    }
    require(found&&R::poww(v,g)==unit,"no full generator");
    W seeds[4]={e,chi,eq,en};const int signs[4]={1,2,0,0};
    std::array<std::array<int,n+1>,n+1> law{};
    for(auto& s:law)s.fill(-1);
    for(int i=0;i<=n;i++)for(int j=0;i+j<=n;j++){
        int k=n-i-j,ss=i*(i-1)+j*(j-1)+k*(k-1);
        if(ss%(n-1)==0 && ss/(n-1)<n)law[i][j]=ss/(n-1);
    }
    W bi=R::poww(v,T),bj=R::poww(v,A);
    using Count=std::array<U,f+3>;Count res{};U outer=0;
    auto test=[&](W x,int mode,U i,U j,Count& c,std::mutex& io){
        ++c[0];int l=law[__builtin_popcountll(x.a)][__builtin_popcountll(x.b)];
        if(l<0)return;
        ++c[1];if((2*(n-l))%3!=signs[mode])return;
        ++c[2];for(int s=1;s<=f;s++){
            U delta=(x.a^R::rot(x.a,s))|(x.b^R::rot(x.b,s));
            if(n-__builtin_popcountll(delta)!=l)return;
            ++c[s+2];
        }
        std::lock_guard<std::mutex> lock(io);
        std::cout<<"hit "<<mode<<" "<<i<<" "<<j<<" "<<l<<" ";
        for(int s=0;s<n;s++)std::cout<<R::digit(x,s);
        std::cout<<std::endl;
    };
    std::mutex io;std::atomic<U> next{0};
    if constexpr (A==1){
        U lim=T/4+1,nb=(lim+bs-1)/bs;int size=std::min(U(bs),lim);
        Table step(bj);std::vector<W> baby[4];
        for(int s=0;s<4;s++){W x=seeds[s];for(int j=0;j<size;j++){baby[s].push_back(x);x=step(x);}
            require(x==R::mul(seeds[s],R::poww(bj,size)),"small-step coverage");}
        auto work=[&]{Count c{};U nr=0;
            for(;;){U k=next++;if(k>=nb)break;U start=k*bs,stop=std::min(lim,start+bs);
                Table tab(R::poww(bj,start));
                for(U j=start;j<stop;j++)if(minimum(j,T,f)){
                    nr++;for(int s=0;s<4;s++)test(tab(baby[s][j-start]),s,0,j,c,io);
                }
            }
            std::lock_guard<std::mutex> lock(io);outer+=nr;for(unsigned k=0;k<c.size();k++)res[k]+=c[k];
        };
        std::vector<std::thread> workers;for(unsigned j=0;j<threads;j++)workers.emplace_back(work);
        for(auto& t:workers)t.join();
    }else{
        std::vector<U> js;for(U j=0;j<=T/4;j++)if(minimum(j,T,f))js.push_back(j);
        outer=js.size();
        std::vector<W> powers(A);Table step(bi);W w=unit;
        for(int i=0;i<A;i++){powers[i]=w; w=step(w);}
        require(w==R::poww(bi,A),"inner power coverage");
        auto work=[&]{Count c{};
            for(;;){U z=next++;if(z>=4*js.size())break;int s=z%4;U j=js[z/4];
                Table tab(R::mul(seeds[s],R::poww(bj,j)));
                for(int i=0;i<A;i++)test(tab(powers[i]),s,i,j,c,io);
            }
            std::lock_guard<std::mutex> lock(io);for(unsigned k=0;k<c.size();k++)res[k]+=c[k];
        };
        std::vector<std::thread> workers;for(unsigned j=0;j<threads;j++)workers.emplace_back(work);
        for(auto& t:workers)t.join();
    }
    require(outer==(T-1)/(2*f)+1 && res[0]==4*U(A)*outer,"all seed coverage");
    std::cout<<"length "<<n<<" outer "<<outer<<" generator "<<v.a<<" "<<v.b<<"\ncounts";
    for(auto x:res)std::cout<<" "<<x;std::cout<<std::endl;return 0;
}
int main(int argc,char** argv){
    try{
        require(argc==2||argc==3,"expected a period and optional worker count");
        unsigned k=argc==3?std::stoul(argv[2]):1;require(k>=1&&k<=32,"threads");
        switch(std::stoi(argv[1])){
        case 11:return split_search<11,1,11>(k);
        case 23:return split_search<23,1,3851>(k);
        case 47:return split_search<47,1,1001523179ULL>(k);
        case 59:return split_search<59,20381027,28537>(k);
        default:throw std::runtime_error("use 11,23,47 or 59");}
    }catch(const std::exception& e){std::cerr<<e.what()<<'\n';return 1;}
}
