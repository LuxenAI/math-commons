// Exact search within the two six-term ternary filter families at length 53.
// c++ -O3 -std=c++17 sparse53-search.cpp -o /tmp/sparse53
// /tmp/sparse53                  prints both attaining pairs and histograms
// /tmp/sparse53 exact 1 6 9      all signed seeds, weights 6 through 9, row 1
// /tmp/sparse53 exact 2 6 9      repeat for row 2
// /tmp/sparse53 eigen 1 plus    seeds within two edits of an order-four eigenvector
#include <algorithm>
#include <array>
#include <cstdint>
#include <iostream>
#include <limits>
#include <map>
#include <stdexcept>
#include <string>
#include <vector>

namespace {
using U=std::uint64_t;
constexpr int p=53;
constexpr U mask=(U{1}<<p)-1;
constexpr int pos[2][6]={{0,1,2,3,19,20},{0,1,2,7,16,39}};
constexpr int sign[2][6]={{1,-1,1,1,-1,-1},{1,-1,1,-1,-1,1}};
constexpr int none=std::numeric_limits<int>::max();
void need(bool test,const char* why){if(!test) throw std::runtime_error(why);}
struct Word{U plus=0,minus=0;};
struct Pair{Word x,y;};
Word negative(Word x){return {x.minus,x.plus};}
Word add(Word x,Word y){
    return {((x.plus^y.plus)&~(x.minus|y.minus))|(x.minus&y.minus),
            ((x.minus^y.minus)&~(x.plus|y.plus))|(x.plus&y.plus)};
}
Pair add(Pair x,Pair y){return {add(x.x,y.x),add(x.y,y.y)};}
U rotate(U w,int s){return ((w<<s)&mask)|(w>>(p-s));}
Word rotate(Word w,int s){return {rotate(w.plus,s),rotate(w.minus,s)};}
int pop(U w){return __builtin_popcountll(w);}
bool balanced(Word x){return pop(x.plus)==18 && pop(x.minus)==18;}
int digit(Word w,int i){return ((w.plus>>i)&1)+2*((w.minus>>i)&1);}
std::string digits(Word w){
    std::string s;
    for(int i=0;i<p;++i) s+=char('0'+digit(w,i));
    return s;
}
struct Model{
    int row;
    Pair updates[106]{};
    explicit Model(int r):row(r){
        Word a{},b{};
        for(int i=0;i<6;++i){
            int j=pos[r][i];
            (sign[r][i]>0?a.plus:a.minus)|=U{1}<<j;
            (sign[r][i]>0?b.plus:b.minus)|=U{1}<<(23*j%p);
        }
        for(int i=0;i<p;++i){
            updates[i]={rotate(b,i),rotate(a,i)};
            updates[i+p]={negative(updates[i].x),negative(updates[i].y)};
        }
    }
};
// Return zero-difference and +1-difference counts between two shifted lists.
std::array<int,2> counts(Word x,Word shifted){
    U unequal=(x.plus^shifted.plus)|(x.minus^shifted.minus);
    U forward=(shifted.plus&~(x.plus|x.minus))|(shifted.minus&x.plus)|
              (~(shifted.plus|shifted.minus)&x.minus);
    return {p-pop(unequal),pop(forward)};
}
struct Error{int total=none;bool conjugate=false;};
Error error(Pair v){
    int common=0,plain=0,flipped=0;
    Word x=v.x,y=v.y;
    for(int j=1;j<=26;++j){
        x=rotate(x,1);y=rotate(y,1);
        auto a=counts(v.x,x),b=counts(v.y,y);
        int u=a[0]+b[0]-34;
        int h=a[1]+b[1]-36, k=a[1]+p-b[0]-b[1]-36;
        common+=u*u;plain+=h*(u+h);flipped+=k*(u+k);
    }
    // With deviations u,h,-u-h the squared Eisenstein norm is
    // 3*(u^2+u*h+h^2). The negative lags double the sum.
    return {6*(common+std::min(plain,flipped)),flipped<plain};
}
int literal(int row,const std::string& w,bool flip,bool verbose,bool check_nonaffine=false){
    need(w.size()==p && w.find_first_not_of("012")==std::string::npos,"invalid seed");
    int x[p]{},y[p]{};
    for(int i=0;i<p;++i){
        for(int k=0;k<6;++k){
            int j=pos[row][k],s=sign[row][k];
            x[i]+=s*(w[(i-23*j%p+p)%p]-'0');y[i]+=s*(w[(i-j+p)%p]-'0');
        }
        x[i]=(x[i]%3+3)%3;y[i]=((flip?-y[i]:y[i])%3+3)%3;
    }
    for(const int* a:{x,y}) for(int color=0;color<3;++color)
        need(std::count(a,a+p,color)==(color?18:17),"wrong composition");
    if(check_nonaffine) for(int u=1;u<p;++u) for(int offset=0;offset<p;++offset)
        for(int sign:{1,-1}){
            int translation=y[0]-sign*x[offset];
            bool equal=true;
            for(int j=1;j<p && equal;++j)
                equal=(12+sign*x[(u*j+offset)%p]+translation-y[j])%3==0;
            need(!equal,"the proposed nonaffine example is an affine copy");
        }
    std::map<std::array<int,3>,int> hist;
    std::map<int,int> norms;
    int sum=0;
    for(int s=1;s<p;++s){
        std::array<int,3> tally{};
        for(const int* a:{x,y}) for(int i=0;i<p;++i)
            ++tally[(a[(i+s)%p]-a[i]+3)%3];
        ++hist[tally];
        int a=tally[0]-34,b=tally[1]-36,c=tally[2]-36;
        int e=a*a+b*b+c*c-a*b-b*c-c*a;sum+=e;++norms[e];
    }
    if(verbose){
        std::cout<<"seed "<<w<<" conjugate "<<flip<<"\nX ";
        for(int a:x) std::cout<<a;
        std::cout<<"\nY ";for(int a:y) std::cout<<a;
        std::cout<<"\nordered differences\n";
        for(auto [t,n]:hist) std::cout<<t[0]<<' '<<t[1]<<' '<<t[2]<<" x "<<n<<'\n';
        std::cout<<"squared Eisenstein errors";
        for(auto [e,n]:norms) std::cout<<' '<<e<<':'<<n;
        std::cout<<" total "<<sum<<'\n';
    }
    return sum;
}
void check_integer_filters(){
    for(int row=0;row<2;++row){
        std::array<int,p> h{},expected{};
        for(int i=0;i<6;++i) for(int j=0;j<6;++j){
            int lag=(pos[row][i]-pos[row][j]+p)%p, product=sign[row][i]*sign[row][j];
            h[lag]+=product;h[(23*lag)%p]+=product;
        }
        expected[0]=12;
        int a=row?1:17,b=row?23:20;
        for(int j:{a,p-a,b,p-b}) expected[j]=-3;
        need(h==expected,"integer filter correlations");
    }
}
struct Receipt{U cover,balanced;int minimum;};
constexpr Receipt receipts[2][4]={
    {{0,0,none},{9005,1352,2916},{1892330,317443,1944},{37493943,13533794,1512}},
    {{0,0,none},{5238,1278,3078},{1581187,266472,1944},{42479009,11618157,1404}}};
constexpr U supports[4]={433160,2908360,16723070,83615350};
struct Search{
    const Model model;
    int wt,at[9]{};
    U sets=0,covered=0,balanced_pairs=0;
    Error best;Word best_seed{};
    void signs(){
        Pair pair{};
        for(int i=0;i<wt;++i) pair=add(pair,model.updates[at[i]]);
        unsigned previous=0;
        for(unsigned it=0;it<(1u<<(wt-1));++it){
            unsigned gray=it^(it>>1);
            if(it){
                unsigned bit=__builtin_ctz(it);
                // +1 -> -1 adds +1 in F3, and -1 -> +1 adds -1.
                pair=add(pair,model.updates[at[bit+1]+p*((previous>>bit)&1)]);
            }
            previous=gray;
            if(!balanced(pair.x)||!balanced(pair.y)) continue;
            ++balanced_pairs;
            Error v=error(pair);
            if(v.total<best.total){
                best=v;best_seed={U{1}<<at[0],0};
                for(int j=1;j<wt;++j)
                    ((gray>>(j-1))&1?best_seed.minus:best_seed.plus)|=U{1}<<at[j];
            }
        }
    }
    void visit(int depth,int low,int residue,U xs,U ys){
        if(depth+1==wt){
            int j=(p-residue)%p;
            if(j<low) return;
            ++sets;
            const Pair& z=model.updates[j];
            if(pop(xs|z.x.plus|z.x.minus)<36 || pop(ys|z.y.plus|z.y.minus)<36) return;
            ++covered;at[depth]=j;signs();
            return;
        }
        for(int j=low;j<=p-(wt-depth);++j){
            int r=residue+j;
            at[depth]=j;
            const Pair& z=model.updates[j];
            visit(depth+1,j+1,r>=p?r-p:r,xs|z.x.plus|z.x.minus,ys|z.y.plus|z.y.minus);
        }
    }
    void run(){
        visit(0,0,0,0,0);
        auto target=receipts[model.row][wt-6];
        need(sets==supports[wt-6] && covered==target.cover && balanced_pairs==target.balanced
             && best.total==target.minimum,"exhaustive receipt differs");
        if(best.total!=none)
            need(literal(model.row,digits(best_seed),best.conjugate,false)==best.total,
                 "literal minimum differs");
        std::cout<<"row "<<model.row+1<<" weight "<<wt<<" supports "<<sets<<" covered "<<covered
                 <<" balanced "<<balanced_pairs<<" minimum ";
        if(best.total==none) std::cout<<"absent";else std::cout<<best.total;
        std::cout<<std::endl;
    }
};
struct EigenSearch{
    struct Change{Pair rows;Word seed;unsigned weight;};
    const Model model;
    int eigenvalue;
    std::array<Change,13> basis{};
    std::vector<Change> changes;
    U balanced_by_weight[3]{};
    Error best;Word witness{};
    EigenSearch(int row,int eig):model(row),eigenvalue(eig){
        int first=1;
        for(auto& v:basis){
            int j=first,sign=1;
            for(int i=0;i<4;++i){
                const bool minus=sign<0;
                (minus?v.seed.minus:v.seed.plus)|=U{1}<<j;
                v.rows=add(v.rows,model.updates[j+(minus?p:0)]);
                j=j*23%p;sign*=eig;
            }
            first=2*first%p;
        }
        changes.push_back({{},{},0});
        for(int j=0;j<p;++j){
            Word one{U{1}<<j,0};
            changes.push_back({model.updates[j],one,1});
            for(int k=j+1;k<p;++k) for(int minus:{0,1}){
                Word v=one;(minus?v.minus:v.plus)|=U{1}<<k;
                changes.push_back({add(model.updates[j],model.updates[k+minus*p]),v,2});
            }
        }
    }
    void visit(int index,Pair rows,Word seed){
        if(index==13){
            for(const Change& change:changes){
                Pair v=add(rows,change.rows);
                if(!balanced(v.x) || !balanced(v.y)) continue;
                ++balanced_by_weight[change.weight];
                Error e=error(v);
                if(e.total<best.total){best=e;witness=add(seed,change.seed);}
            }
            return;
        }
        const Change& a=basis[index];
        visit(index+1,rows,seed);
        visit(index+1,add(rows,a.rows),add(seed,a.seed));
        visit(index+1,add(rows,{negative(a.rows.x),negative(a.rows.y)}),add(seed,negative(a.seed)));
    }
    void run(){
        visit(0,{},{});
        const U two[2][2]={{37499614,37276250},{36665741,36392654}};
        need(changes.size()==2810 && balanced_by_weight[2]==two[model.row][eigenvalue<0] &&
             best.total==(model.row?1404:1350),"order-four seed receipt differs");
        need(literal(model.row,digits(witness),best.conjugate,false)==best.total,"order-four witness");
        std::cout<<"row "<<model.row+1<<" eigenvalue "<<eigenvalue<<" balanced descriptions "
                 <<balanced_by_weight[0]<<' '<<balanced_by_weight[1]<<' '<<balanced_by_weight[2]
                 <<" minimum "<<best.total<<'\n';
    }
};
int number(const std::string& s){need(s.size()==1 && s[0]>='0' && s[0]<='9',"expected a digit");return s[0]-'0';}
}
int main(int argc,char** argv){
    try{
        if(argc==1){
            check_integer_filters();
            need(literal(0,"00100010000010000000000000100000000200000200200001100",true,true)==1512,
                 "first witness");
            need(literal(1,"00001000000010200000000000000200002001000020002100000",false,true)==1404,
                 "second witness");
            need(literal(0,"00110001020221021001000000220010001001201220201020110",true,true,true)==1350,
                 "order-four witness");
        }else if(argc==4 && std::string(argv[1])=="eigen"){
            int row=number(argv[2]);std::string kind=argv[3];
            need(row>=1 && row<=2 && (kind=="plus" || kind=="minus"),"use eigen ROW plus|minus");
            EigenSearch(row-1,kind=="plus"?1:-1).run();
        }else{
            need(argc==5 && std::string(argv[1])=="exact","use exact ROW FIRST LAST");
            int row=number(argv[2]),lo=number(argv[3]),hi=number(argv[4]);
            need(1<=row && row<=2 && 6<=lo && lo<=hi && hi<=9,"row or weight out of range");
            for(int k=lo;k<=hi;++k){Search s{Model(row-1),k,{},0,0,0,{},{}};s.run();}
        }
        return 0;
    }catch(const std::exception& ex){std::cerr<<ex.what()<<'\n';return 1;}
}
