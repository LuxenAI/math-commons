// Constant cyclic Hamming agreement at the optimum for n=17 or 53.
#include <algorithm>
#include <array>
#include <atomic>
#include <cstdint>
#include <iostream>
#include <memory>
#include <mutex>
#include <stdexcept>
#include <string>
#include <thread>
#include <vector>

using U = std::uint64_t;
static void require(bool x,const char *s){if(!x)throw std::runtime_error(s);}
static bool prime(U p){for(U a=2;a<=p/a;a++)if(p%a==0)return false;return p>1;}
struct W{U a=0,b=0;};
static bool operator==(W a,W b){return a.a==b.a && a.b==b.b;}
static W flip(W a){return {a.b,a.a};}
static W plusw(W x,W y){return {((x.a^y.a)&~(x.b|y.b))|(x.b&y.b),((x.b^y.b)&~(x.a|y.a))|(x.a&y.a)};}
constexpr W unit{1,0};

template<int n> struct Ring {
    static constexpr U mask=(U{1}<<n)-1;
    static U rot(U x,int d){return ((x<<d)&mask)|(x>>(n-d));}
    static W trans(W x,int j){return {rot(x.a,j),rot(x.b,j)};}
    static W star(W x){W z{};for(int j=0;j<n;j++){
        z.a|=((x.a>>j)&1)<<((n-j)%n);z.b|=((x.b>>j)&1)<<((n-j)%n);}return z;}
    static W mul(W x,W y){W z{};for(int j=0;j<n;j++){
        if((y.a>>j)&1)z=plusw(z,trans(x,j));
        if((y.b>>j)&1)z=plusw(z,flip(trans(x,j)));}return z;}
    static W poww(W x,U e){W z=unit;while(e){if(e&1)z=mul(z,x);x=mul(x,x);e>>=1;}return z;}
    static int digit(W x,int j){return ((x.a>>j)&1)+2*((x.b>>j)&1);}
    struct Table {
        std::array<std::array<W,1024>,(n+4)/5> t{};
        explicit Table(W x){int base=0;for(auto& block:t){
            W s[5]{};for(int i=0;i<5 && base+i<n;i++)s[i]=trans(x,base+i);
            for(unsigned v=1;v<1024;v++)if(!(v&(v>>5)&31)){
                int i=__builtin_ctz(v);
                block[v]=plusw(block[v&(v-1)],i<5?s[i]:flip(s[i-5]));}
            base+=5;}}
        W operator()(W x)const{W z{};for(const auto& block:t){
            z=plusw(z,block[(x.a&31)|((x.b&31)<<5)]);x.a>>=5;x.b>>=5;}return z;}
    };
};

// Representatives for a prime factor B, under multiplication by 3. Fold
// j and -j, since 3^{(n-1)/2}=-1 both mod n and mod B. The remaining
// action on 1..(B-1)/2 has order m. A minimum cannot exceed B/4, since
// min(|3j-B|,3j) < j throughout (B/4,B/2).
static bool minimum(U j,U B,int m){
    if(!j)return true;
    U x=j;
    for(int k=1;k<m;k++){
        x*=3;if(x>=B)x-=B;if(x>B/2)x=B-x;
        if(x<j)return false;
    }
    return true;
}
template<int n,int A,U B> int search(unsigned jobs,int zero,int lo,int hi,bool census){
    using R=Ring<n>;using Table=typename R::Table;
    constexpr int m=(n-1)/2,block=65536,h=(n+1)/3;
    U g=1;for(int i=0;i<m;i++)g*=3;
    U order=g+1;
    require(order==2*n*U(A)*B && prime(B) && (A==1||prime(A)),"order");
    auto ord3=[](U q){U v=1;int k=0;do{v=3*v%q;++k;}while(v!=1&&k<=2*n);return k;};
    require(ord3(n)==n-1 && ord3(B)==n-1,"Frobenius order");
    W a{},b{};bool found=false;
    for(int j=2;j<n&&!found;j++){
        W x{3,U{1}<<j};
        W v=R::poww(x,g-1);
        require(R::mul(v,R::star(v))==unit,"unit norm");
        a=R::poww(v,order/A);b=R::poww(v,order/B);
        found=(A==1||!(a==unit))&&!(b==unit);
    }
    require(found && R::poww(a,A)==unit && R::poww(b,B)==unit,"generators");
    const W e{R::mask^U{1},1}; // 1+J, augmentation 0 and primitive value 1.
    require(R::mul(e,R::star(e))==e,"seed");
    U limit=B/4+1, nb=(limit+block-1)/block;
    int baby_size=int(std::min(U(block),limit));
    W chi{};
    for(int j=1;j<n;j++)chi.a |= U{1}<<(j*j%n);
    chi.b=(R::mask^1)^chi.a;
    require(R::mul(chi,R::star(chi))==flip(e),"quadratic seed");
    std::array<std::array<int,n+1>,n+1> law{};
    for(auto &row:law)row.fill(-1);
    for(int i=0;i<=n;i++)for(int j=0;i+j<=n;j++){
        int k=n-i-j,s=i*(i-1)+j*(j-1)+k*(k-1);
        if(s%(n-1)==0 && s/(n-1)<n)law[i][j]=s/(n-1);
    }
    const int modes=census?2:1;
    std::vector<std::vector<W>> baby(modes*A,std::vector<W>(baby_size));
    Table step(b);
    for(int i=0;i<modes*A;i++){
        W raw=R::mul(i<A?e:chi,R::poww(a,i%A));
        for(int j=0;j<baby_size;j++){
            baby[i][j]=raw;raw=step(raw);
        }
        require(raw==R::mul(baby[i][0],R::poww(b,baby_size)),"baby endpoint");
    }
    const W giant=R::poww(b,block);
    using Count=std::array<U,m+3>;
    Count totals{};U reps=0;
    std::atomic<U> next{0};std::mutex io;
    auto work=[&]{
        Count c{};U nr=0;
        while(true){
            U k=next++;if(k>=nb)break;
            U start=k*block,stop=std::min(limit,start+block);
            W giant_power=R::poww(giant,k);Table tab(giant_power);
            for(U j=start;j<stop;j++)if(minimum(j,B,m)){
                ++nr;
                for(int i=0;i<modes*A;i++){
                    W seed=i<A?e:chi;
                    W w=tab(baby[i][j-start]);++c[0];
                    if(j==0||j==1||j%8191==1){
                        require(!(w.a&w.b)&&w==R::mul(R::mul(seed,R::poww(a,i%A)),R::poww(b,j))
                                && R::mul(w,R::star(w))==(i<A?e:flip(e)),"word cross-check");
                    }
                    int n1=__builtin_popcountll(w.a),n2=__builtin_popcountll(w.b);
                    int goal=h;
                    if(census){
                        goal=law[n1][n2];
                        if(goal<0)continue;
                        ++c[1];
                        if((2*(n-goal))%3!=(i<A?1:2))continue;
                    }else{
                        if(n-n1-n2!=zero)continue;
                        ++c[1];if(std::min(n1,n2)!=lo||std::max(n1,n2)!=hi)continue;
                    }
                    ++c[2];bool ok=true;
                    for(int s=1;s<=m;s++){
                        U mism=(w.a^R::rot(w.a,s))|(w.b^R::rot(w.b,s));
                        if(n-__builtin_popcountll(mism)!=goal){ok=false;break;}++c[2+s];
                    }
                    if(ok){
                        std::lock_guard<std::mutex> lock(io);
                        std::cout<<"witness "<<i<<" "<<j<<" "<<goal<<" ";for(int t=0;t<n;t++)std::cout<<R::digit(w,t);
                        std::cout<<std::endl;
                    }
                }
            }
        }
        std::lock_guard<std::mutex> lock(io);
        reps+=nr;for(unsigned k=0;k<c.size();k++)totals[k]+=c[k];
    };
    std::vector<std::thread> workers;for(unsigned j=0;j<jobs;j++)workers.emplace_back(work);
    for(auto& t:workers)t.join();
    require(reps==(B-1)/(n-1)+1 && totals[0]==reps*A*modes,"orbit coverage");
    std::cout<<"length "<<n<<" prime-orbits "<<reps<<" generators "<<a.a<<" "<<a.b<<" "<<b.a<<" "<<b.b<<"\ncounts";
    for(auto v:totals)std::cout<<" "<<v;
    std::cout<<std::endl;return 0;
}
int main(int argc,char **argv){
    try{
        require(argc>=2&&argc<=4,"use hopping_constant 17|53 [threads] [--census]");
        bool census=argc==4;
        require(!census||std::string(argv[3])=="--census","unknown option");
        unsigned k=argc>=3?std::stoul(argv[2]):1;require(k>0&&k<=32,"threads out of bounds");
        auto p=std::stoi(argv[1]);if(p==17)return search<17,1,193>(k,9,4,4,census);
        if(p==53)return search<53,5,4795973261ULL>(k,12,19,22,census);
        throw std::runtime_error("unsupported length");
    }catch(const std::exception& e){std::cerr<<e.what()<<'\n';return 1;}
}
