// Independent replay of constant Hamming agreement at lengths 17 and 53.
// Build: c++ -O3 -std=c++17 hopping_constant_review.cpp -o /tmp/hopping-review
// Run: /tmp/hopping-review 17, 53, census17, or census53
// One thread. Period 17 is direct. At 53 all selected orbit indices are tested.
// Two late candidates are printed with their literal integer agreement vectors.
#include <algorithm>
#include <array>
#include <cstdint>
#include <iostream>
#include <stdexcept>
#include <string>
#include <vector>

namespace {
using U = std::uint64_t;
constexpr int n=53;
constexpr U mask=(U{1}<<n)-1, B=4795973261ULL, A=5;
using Digits=std::array<int,n>;
void check(bool test,const char* reason){if(!test) throw std::runtime_error(reason);}
int bits(U w){return __builtin_popcountll(w);}

void composition(int p,int h,std::array<int,3> expected){
    int found=0;
    for(int a=0;a<=p;++a) for(int b=a;b<=p-a;++b){
        int c=p-a-b;
        if(c<b || a*(a-1)+b*(b-1)+c*(c-1)!=(p-1)*h) continue;
        check(std::array<int,3>{a,b,c}==expected,"unexpected composition");
        ++found;
    }
    check(found==1,"composition not unique");
}

void direct17(){
    composition(17,6,{4,4,9});
    std::array<U,9> hist{};
    for(unsigned zero=0;zero<(1u<<17);++zero){
        if(bits(zero)!=9) continue;
        unsigned rest=((1u<<17)-1)^zero;
        for(unsigned ones=rest;ones;ones=(ones-1)&rest){
            if(bits(ones)!=4) continue;
            int d[34];
            for(int i=0;i<17;++i) d[17+i]=d[i]=(zero>>i&1)?0:1+int(!(ones>>i&1));
            ++hist[0];
            for(int s=1;s<=8;++s){
                int matches=0;
                for(int j=0;j<17;++j) matches+=d[j]==d[j+s];
                if(matches!=6) break;
                ++hist[s];
            }
        }
    }
    check(hist==std::array<U,9>{1701700,383656,83436,19040,3672,680,204,0,0},"period 17");
    std::cout<<"17 literal counts";
    for(U h:hist) std::cout<<' '<<h;
    std::cout<<'\n';
}

void census17(){
    constexpr int p=17;
    constexpr unsigned all=(1u<<p)-1;
    std::array<U,p+1> laws{};
    // Color zero contains position zero; the first remaining position takes
    // color one. This represents each distinct partition into <=3 blocks once.
    for(unsigned zero=1;zero<=all;zero+=2){
        unsigned other=all^zero;
        if(!other){++laws[p];continue;}
        unsigned first=other&-other, free=other^first;
        for(unsigned bits1=free;;bits1=(bits1-1)&free){
            unsigned one=bits1|first;
            int a=bits(zero),b=bits(one),c=p-a-b;
            int moment=a*(a-1)+b*(b-1)+c*(c-1);
            if(moment%(p-1)==0){
                int goal=moment/(p-1);bool ok=true;
                for(int s=1;s<=p/2 && ok;++s){
                    unsigned zr=(zero<<s&all)|(zero>>(p-s));
                    unsigned orot=(one<<s&all)|(one>>(p-s));
                    ok=p-bits((zero^zr)|(one^orot))==goal;
                }
                if(ok){
                    std::array<int,3> sorted{a,b,c};std::sort(sorted.begin(),sorted.end());
                    check((goal==15 && sorted==std::array<int,3>{0,1,16}) ||
                          (goal==7 && sorted==std::array<int,3>{1,8,8}),"period-17 census composition");
                    ++laws[goal];
                }
            }
            if(!bits1) break;
        }
    }
    check(laws[7]==17 && laws[15]==17 && laws[17]==1,"period-17 partition count");
    std::cout<<"17 unlabeled partitions by agreement";
    for(unsigned i=0;i<laws.size();++i) if(laws[i]) std::cout<<' '<<i<<'='<<laws[i];
    std::cout<<'\n';
}

// Independent reference arithmetic on 53 coefficients modulo 3.
Digits mul(const Digits& a,const Digits& b){
    Digits w{};
    for(int i=0;i<n;++i) for(int j=0;j<n;++j) w[(i+j)%n]+=a[i]*b[j];
    for(int& x:w) x%=3;
    return w;
}
Digits power(Digits a,U h){
    Digits v{};v[0]=1;
    while(h){
        if(h&1) v=mul(v,a);
        a=mul(a,a);h/=2;
    }
    return v;
}
Digits reverse(const Digits& a){
    Digits w{};for(int i=0;i<n;++i) w[(n-i)%n]=a[i];return w;
}
Digits from_signed_masks(U pos,U neg){
    check(!(pos&neg) && !((pos|neg)&~mask),"generator bits");
    Digits w{};
    for(int i=0;i<n;++i) w[i]=((pos>>i)&1)+2*((neg>>i)&1);
    return w;
}
U pow_small(U a,unsigned e,U q){
    // e<=52, a<=27, so the unreduced product in this loop fits in 64 bits.
    U r=1;for(unsigned j=0;j<e;++j) r=r*a%q;
    return r;
}

// Word encoded by nonzero positions and the subset having digit 2.
struct State{U nz=0,neg=0;};
State state(const Digits& d){
    State s;
    for(int i=0;i<n;++i){
        if(d[i]) s.nz|=U{1}<<i;
        if(d[i]==2) s.neg|=U{1}<<i;
    }
    return s;
}
State add(State x,State y){
    U both=x.nz&y.nz;
    return {(x.nz|y.nz)&~(both&(x.neg^y.neg)),
            (x.neg&~y.nz)|(y.neg&~x.nz)|(both&~(x.neg|y.neg))};
}
U rot(U x,int i){return ((x<<i)&mask)|(x>>(n-i));}
State translated(State x,int i){return {rot(x.nz,i),rot(x.neg,i)};}
State negate(State x){return {x.nz,x.nz^x.neg};}

// Precompute all products of a multiplier with one four-position block.
struct Product{
    static constexpr int width=4, nb=(n+width-1)/width;
    std::array<std::array<State,256>,nb> tab{};
    explicit Product(State multiplier){
        for(int k=0;k<nb;++k){
            for(unsigned occupied=1;occupied<16;++occupied){
                int i=__builtin_ctz(occupied), index=k*width+i;
                State col=index<n?translated(multiplier,index):State{};
                for(unsigned negative=occupied;;negative=(negative-1)&occupied){
                    unsigned sel=1u<<i, prev=(occupied^sel)|((negative&~sel)<<4);
                    tab[k][occupied|(negative<<4)]=add(tab[k][prev],negative&sel?negate(col):col);
                    if(!negative) break;
                }
            }
        }
    }
    State apply(State a) const{
        State v;
        for(const auto& t:tab){
            v=add(v,t[(a.nz&15)|((a.neg&15)<<4)]);
            a.nz>>=4;a.neg>>=4;
        }
        return v;
    }
};

bool orbit_minimum(U j){
    // Test the closest representative to zero using unfurled residues and
    // multiplier 27, another generator of the order-52 rotation subgroup.
    U x=j;
    for(int k=1;k<=25;++k){
        x=(27*x)%B;
        if(x<j || x>B-j) return false;
    }
    return true;
}

void full53(bool census){
    composition(53,18,{12,19,22});
    U q=1;
    for(int i=0;i<26;++i) q*=3;
    check(q+1==2*n*A*B && B%2==1,"norm-one group order");
    for(U a=2;a<=B/a;++a) check(B%a!=0,"B composite");
    for(U mod:{U(n),B}){
        check(pow_small(3,26,mod)==mod-1 && pow_small(3,4,mod)!=1,"3 order");
        check(pow_small(27,26,mod)==mod-1 && pow_small(27,4,mod)!=1,"27 order");
    }
    const Digits a=from_signed_masks(796115423306754,8211083831434236);
    const Digits b=from_signed_masks(3248372383482901,5701058143369320);
    Digits one{},e;one[0]=1;e.fill(1);e[0]=2;
    check(mul(a,reverse(a))==one && mul(b,reverse(b))==one,"generator norm");
    check(a!=one && b!=one && power(a,A)==one && power(b,B)==one,"generator order");
    check(mul(e,e)==e && mul(e,reverse(e))==e,"idempotent");
    Digits chi{};chi.fill(2);chi[0]=0;
    for(int i=1;i<n;++i) chi[i*i%n]=1;
    Digits minus_e=e;for(int& t:minus_e) t=(3-t)%3;
    check(mul(chi,reverse(chi))==minus_e,"quadratic seed norm");
    int cosets=census?2*A:A;
    constexpr int block=32768;
    Product baby_step(state(b));
    std::vector<std::vector<State>> baby(cosets);
    for(int i=0;i<cosets;++i){
        const Digits base=mul(i<int(A)?e:chi,power(a,i%A));
        State w=state(base);
        baby[i].reserve(block);
        for(int d=0;d<block;++d){baby[i].push_back(w);w=baby_step.apply(w);}
        State end=state(mul(base,power(b,block)));
        check(w.nz==end.nz && w.neg==end.neg,"baby table");
    }
    // Update giant powers in 53 literal digits, independently of the fast
    // multiplication table used on individual exponent pairs.
    const Digits giant=power(b,block);
    Digits g=one;
    U classes=0;
    std::array<U,29> hist{};
    std::array<int,n> laws{};
    for(U start=0;start<=B/4;start+=block){
        Product step(state(g));
        U end=std::min(B/4+1,start+block);
        for(U j=start;j<end;++j){
            if(!orbit_minimum(j)) continue;
            ++classes;
            for(int i=0;i<cosets;++i){
                State w=step.apply(baby[i][j-start]);
                ++hist[0];
                int goal=18;
                if(census){
                    int k=n-bits(w.nz), l=bits(w.neg), h=n-k-l;
                    int agrees=h*(h-1)+k*(k-1)+l*(l-1);
                    if(agrees%(n-1) || agrees==n*(n-1)) continue;
                    ++hist[1];
                    goal=agrees/(n-1);
                    if((2*(n-goal))%3!=(i<int(A)?1:2)) continue;
                }else{
                    if(bits(w.nz)!=41) continue;
                    ++hist[1];
                    int n2=bits(w.neg);
                    if(n2!=19 && n2!=22) continue;
                }
                ++hist[2];
                int s=1;
                for(;s<=16;++s){
                    U diff=(w.nz^rot(w.nz,s))|(w.neg^rot(w.neg,s));
                    if(n-bits(diff)!=goal) break;
                    ++hist[2+s];
                }
                if(s<=16) continue;
                const Digits d=mul(mul(i<int(A)?e:chi,power(a,i%A)),power(b,j));
                State exact=state(d);
                check(exact.nz==w.nz && exact.neg==w.neg,"late literal word");
                std::array<int,26> scores{};
                bool passes=true;
                for(s=1;s<n;++s){
                    int agreement=0;
                    for(int t=0;t<n;++t) agreement+=(d[t]==d[(t+s)%n]);
                    if(s<=16) check(agreement==goal,"early lags of late word");
                    passes=passes && agreement==goal;
                    if(s<=26){
                        if(s>16 && passes) ++hist[2+s];
                        scores[s-1]=agreement;
                    }else check(agreement==scores[n-s-1],"opposite lag disagrees");
                }
                if(passes){
                    ++laws[goal];
                    std::array<int,3> counts{};
                    for(int color:d) ++counts[color];
                    std::sort(counts.begin(),counts.end());
                    check(!j && ((i==0 && goal==51 && counts==std::array<int,3>{0,1,52}) ||
                                 (i==5 && goal==25 && counts==std::array<int,3>{1,26,26}) ||
                                 (i>5 && goal==19 && counts==std::array<int,3>{13,14,26})),
                          "unexpected constant word");
                }
                if(passes || !census){
                    std::cout<<(passes?"constant ":"late ")<<i<<' '<<j<<' '<<goal<<"  ";
                    for(int x:d) std::cout<<x;
                    std::cout<<"  ";for(int x:scores) std::cout<<' '<<x;std::cout<<'\n';
                }
            }
        }
        g=mul(g,giant);
    }
    check((classes-1)*52==B-1 && hist[0]==classes*unsigned(cosets),"orbit mass");
    if(census) check(hist.back()==6 && laws[19]==4 && laws[25]==1 && laws[51]==1,"census 53");
    else check(hist[18]==2 && hist[19]==1 && hist[20]==0 && hist.back()==0,"late counts");
    std::cout<<"53 counts";
    for(U h:hist) std::cout<<' '<<h;
    std::cout<<'\n';
}
}

int main(int argc,char** argv){
    try{
        check(argc==2,"use hopping_constant_review 17|53|census17|census53");
        if(std::string(argv[1])=="17") direct17();
        else if(std::string(argv[1])=="53") full53(false);
        else if(std::string(argv[1])=="census53") full53(true);
        else if(std::string(argv[1])=="census17") census17();
        else throw std::runtime_error("unsupported length");
        return 0;
    }catch(const std::exception& ex){std::cerr<<ex.what()<<'\n';return 1;}
}
