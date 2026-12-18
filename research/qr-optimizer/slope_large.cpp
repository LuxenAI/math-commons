// All comparisons use the same payload and narrow price. See SLOPE_LARGE.md.
#include <bits/stdc++.h>
using namespace std;
using Mask=uint32_t;
struct Edge {string x,y; Mask mask; bool dot;};
struct State {
    string q;
    Mask m;
    bool operator==(const State&) const = default;
};
struct Hash {
    size_t operator()(const State& s) const {
        return hash<string>{}(s.q) ^ (s.m*11400714819323198485ull);
    }
};
using Map=unordered_map<State,int,Hash>;
struct Page {
    unordered_map<string,vector<Edge>> full,over;
    void add(Edge e) {
        for(size_t j=1;j<e.x.size();j++)over[e.x.substr(0,j)].push_back(e);
        full[e.x].push_back(e);
    }
    template<class F> void each(const string& q,F visit) const {
        for(size_t i=1;i<=min(q.size(),size_t(3));i++){
            auto it=full.find(q.substr(0,i));
            if(it!=full.end())for(auto& e:it->second)visit(e);
        }
        if(q.size()<3)if(auto it=over.find(q);it!=over.end())for(auto& e:it->second)visit(e);
    }
};
static string decode(const string& s){
    string x;
    for(size_t i=0;i<s.size();i+=2)x+=char(stoi(s.substr(i,2),nullptr,16));
    return x;
}
static bool utf8(string v,int dir){
    if(dir<0)reverse(v.begin(),v.end());
    unsigned char a=v[0];
    return ((v.size()==2&&194<=a&&a<=223)||(v.size()==3&&224<=a&&a<=239)||
            (v.size()==4&&240<=a&&a<=244)) &&
            all_of(v.begin()+1,v.end(),[](unsigned char b){return (b&192)==128;});
}
// The replay driver extracts the same circular grammar used for the
// version 10 endpoint proof and adapts only its catalogue field names.
#include "slope_ring.inc"

struct Search {
    array<Ring,25> ring;
    int dir,lo,hi; // inclusive retained t range
    Mask singles[256]{},pairOK[2][256][256]{},C=0;
    Page page[31];
    // The final page has no further count changes. For an absence
    // check its mask and residual suffice at fixed remaining allowance.
    Map done[25],prefix[15];
    long long U=0,H=0,T=0,B=0;
    set<tuple<int,int,int>> hits;

    int bound[15]{};
    Search(int d,int l,int h):dir(d),lo(l),hi(h){
        for(int k=l;k<=h;k++)bound[k]=((23*(115-76)+85*(k-1)-1)/23-6*k)/3;
    }
    void add(int p,int m,Edge e){
        if(!p)return;
        if(dir<0){reverse(e.x.begin(),e.x.end()); reverse(e.y.begin(),e.y.end());}
        if(p==26||p==28||p==29){
            if(m!=4)return;
            assert(e.y.size()>1);
        }else if(p==30)assert(m==13);
        else if(p==20)return;
        else {
            assert(m==4 && e.y.size()==1);
            C |= Mask(1)<<p;
        }
        page[p].add(e);
    }
    void pairs(string name){
        ifstream f(name);
        int d,i,j,k; Mask b;
        while(f>>d>>i>>j>>k>>b)if(d==dir){
            if(i<0)singles[j]=b;
            else pairOK[k][i][j]=b;
        }
        assert(f.eof());
    }
    Mask viable(const string& q) const {
        if(q.size()==1)return singles[(unsigned char)q[0]];
        Mask bits=pairOK[1][(unsigned char)q.back()][(unsigned char)q.front()];
        for(size_t i=1;bits && i<q.size();i++)bits &= pairOK[0][(unsigned char)q[i-1]][(unsigned char)q[i]];
        return bits;
    }
    void finish(State s,int p,int room,int k){
        if(!ring[p].allows(s.q))return;
        Map& cache=done[p];
        if(cache.size()>300000)cache.clear();
        vector<pair<State,int>> todo;
        auto put=[&](State v,int r){
            if(!(viable(v.q)&(Mask(1)<<p)))return;
            auto [it,yes]=cache.try_emplace(v,r);
            if(!yes && r<=it->second)return;
            it->second=r;
            todo.emplace_back(move(v),r);
        };
        put(s,room);
        while(!todo.empty()){
            auto [v,r]=move(todo.back());
            todo.pop_back();
            ++T;
            auto& q=v.q;
            if((unsigned char)q[0]<128)put({q.substr(1)+q[0],v.m},r);
            page[p].each(q,[&](const Edge& e){
                Mask common=e.mask&v.m;
                int left=r-2*bool(common);
                if(left<0)return;
                string z=q+e.y;
                if(z.size()<=e.x.size()){
                    if(e.x==z && hits.emplace(k,p,left).second)
                        cerr<<"end "<<k<<" "<<p<<" "<<left<<" "<<B<<endl;
                }else if(z.starts_with(e.x))
                    put({z.substr(e.x.size()),common?common:e.mask},left);
            });
        }
    }
    void shared(const State& s,int k,int r,bool dot){
        if(r<0)return;
        H++;
        auto& q=s.q;
        for(size_t i=0;i<q.size();i++){
            string x=q.substr(i)+q.substr(0,i);
            if(dot){
                ++B;
                for(Mask b=viable(x)&C;b;b&=b-1)finish({x,s.m},countr_zero(b),r,k);
            }
            if(r>0)page[30].each(x,[&](const Edge& e){
                Mask common=e.mask&s.m;
                int left=r-1-2*bool(common);
                if(left<0 || (!dot && !e.dot && left<1))return;
                string z=x+e.y;
                if(z.size()>e.x.size() && z.starts_with(e.x))
                    shared({z.substr(e.x.size()),common?common:e.mask},k,left,dot||e.dot);
            });
            if((unsigned char)q[i]>=128)break;
        }
    }
    int initial;
    // A real continuation must consume the pending bytes in order.
    // Project away appended bytes until the mark or exhaustion.
    bool possible(const string& q,int k,int fee,Mask mask,bool inS,int& fuel)const{
        int limit=bound[max(lo,k)];
        if(fee>=limit)return false;  // reserve at least the dot
        if(q.empty() || --fuel<0)return true;
        if(initial==26){
            int last=-1;
            for(int j=max(k,lo);j<=(inS?k:hi);j++){
                int h=bound[j]-fee;
                if(h>0)last=max(last,(inS?0:2*(j-k))+3*(h-1));
            }
            // A dot must consume a strict B7, or C2 B7.
            if(int(q.size())>last+1 && q.find(char(0xb7))>size_t(last+1))return false;
        }
        if((unsigned char)q[0]<128 && possible(q.substr(1),k,fee,mask,inS,fuel))return true;
        if(k>=lo){
            bool ok=false;
            page[30].each(q,[&](const Edge& e){
                if(ok)return;
                Mask common=mask&e.mask;
                int cost=fee+1+2*bool(common);
                if(cost>limit)return;
                if(e.dot || e.x.size()>=q.size() ||
                   possible(q.substr(e.x.size()),k,cost,common?common:e.mask,true,fuel))ok=true;
            });
            if(ok)return true;
        }
        if(inS || k==hi)return false;
        bool ok=false;
        auto step=[&](size_t n,int j,Mask m){
            if(ok || k+j>hi)return;
            Mask common=mask&m;
            int cost=fee+2*bool(common);
            if(cost>=bound[max(k+j,lo)])return;
            if(n>=q.size() || possible(q.substr(n),k+j,cost,common?common:m,false,fuel))ok=true;
        };
        page[initial].each(q,[&](const Edge& e){step(e.x.size(),int(e.y.size())-1,e.mask);});
        if(initial==26)for(size_t n=2;n<=4;n++)
            if(n>q.size() || utf8(q.substr(0,n),dir))step(n,int(n)-1,1u<<26);
        return ok;
    }
    void grow(const State& s,int k,int fee){
        if(k>hi || fee>=bound[max(k,lo)])return;
        int fuel=60;
        if(!possible(s.q,k,fee,s.m,false,fuel))return;
        ++U;
        auto& cache=prefix[k];
        if(cache.size()>350000)cache.clear();
        auto [it,fresh]=cache.try_emplace(s,fee);
        if(!fresh && fee>=it->second)return;
        it->second=fee;
        if(k>=lo)shared(s,k,bound[k]-fee,false);
        if(k==hi)return;
        auto& q=s.q;
        for(size_t i=0;i<q.size();i++){
            string x=q.substr(i)+q.substr(0,i);
            auto step=[&](const Edge& e){
                int l=k+int(e.y.size())-1;
                if(l>hi)return;
                Mask common=s.m&e.mask;
                int n=fee+2*bool(common);
                if(n>=bound[max(l,lo)])return;
                string z=x+e.y;
                if(z.size()>e.x.size() && z.starts_with(e.x))
                    grow({z.substr(e.x.size()),common?common:e.mask},l,n);
            };
            page[initial].each(x,step);
            if(initial==26)for(size_t n=2;n<=min(x.size(),size_t(4));n++){
                string u=x.substr(0,n);
                if(utf8(u,dir))step({u,u,1u<<26,false});
            }
            if((unsigned char)q[i]>=128)break;
        }
    }
    void controls(){
        assert(dir==1 && lo==9 && hi==14);
        // A known direct suffix needs the pending A7 A7 A1 A4.
        // Exercise both projections and the unbounded work queue.
        ring[22].build(page[22]);
        string q=decode("a7a7a1a4");
        assert(ring[22].allows(q) && (viable(q)&(Mask(1)<<22)));
        finish({q,0},22,40,0);
        assert(!hits.empty());
        // The adjacent U and S words for U+0637, U+00B7, U+00C2,
        // U+00B7 lead to C3 82 A1 A4. Permit three extra bytes.
        initial=26;
        lo=hi=3;
        bound[3]=12;
        int fuel=60;
        assert(possible(decode("b7"),1,0,Mask(1)<<24,false,fuel));
        // A high pending string with no strict dot in reach must fail.
        fuel=60;
        assert(!possible(decode("a7a7"),3,11,0,false,fuel));
        cout<<"Direct completion and both prefix controls passed"<<endl;
    }
    void run(){
        for(int p=0;p<25;p++)if(C&(1u<<p))ring[p].build(page[p]);
        for(int a:{29,28,26}){
            initial=a;
            map<pair<string,int>,Mask> roots;
            for(auto& [x,list]:page[a].full)for(auto& e:list){
                auto& y=e.y;
                if(y.size()<=x.size())continue;
                if(!y.starts_with(x))continue;
                auto q=y.substr(x.size());
                int k=int(y.size())-1;
                if(dir>0)grow({q,e.mask},k,0);
                else {
                    // Intersecting first-word masks can only reduce the
                    // number of forced strict joins. An empty mask simply
                    // forbids sharing with the first word.
                    auto [it,inserted]=roots.try_emplace(make_pair(q,k),e.mask);
                    if(!inserted)it->second &= e.mask;
                }
            }
            if(dir<0 && a==26)assert(roots.size()==8);
            for(auto& [key,mask]:roots){
                grow({key.first,mask},key.second,0);
            }
            cout<<dir<<" "<<a<<" "<<U<<" "<<H<<" "<<B<<" "<<T<<" "<<hits.size()<<endl;
            for(auto& m:prefix)m.clear();
        }
    }
};
int main(int argc,char** argv){
    assert(argc==4 || (argc==5 && string(argv[4])=="--controls"));
    assert(stoi(argv[2])>=9 && stoi(argv[2])<=stoi(argv[3]) && stoi(argv[3])<=14);
    vector<tuple<int,int,Edge>> all;
    string x,y;int p,m;bool dot;Mask mask;
    while(cin>>x>>y>>p>>m>>mask>>dot)all.emplace_back(p,m,Edge{decode(x),decode(y),mask,dot});
    assert(cin.eof() && all.size()==182170);
    for(int d:{1,-1}){
        Search s(d,stoi(argv[2]),stoi(argv[3]));
        s.pairs(argv[1]);
        for(auto& [a,b,e]:all)s.add(a,b,e);
        if(argc==5){s.controls();return 0;}
        s.run();
    }
}
