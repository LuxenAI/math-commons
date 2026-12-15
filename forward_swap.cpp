// UTF-8, declared Hanzi and a single byte page at the transition to 10-Q.
// See FORWARD_SWAP.md for the completion inequality and the circular parser.
#ifdef NDEBUG
#error Enable assertions
#endif
#include <bits/stdc++.h>
using namespace std;
constexpr int INF=1<<25,GB=1<<29,SJ=1<<20;
constexpr int X=1057,Z=1232;
int Y,B;
enum Order {USGC, MORE, UGSC};
int order;
using Byte=unsigned char;
struct Edge{string x,y;int pages;bool hanzi,dot;};
using Group=array<vector<Edge>,256>;
Group U,G,S,C[25];
// Only the first two pending bytes matter for this lookup.
// put() still checks the complete concatenation against every returned edge.
struct Branch{
    const Group& all;
    vector<const Edge*> single[256],pair[256][256];
    explicit Branch(const Group& g):all(g){}
    void index(){
        for(auto &row:all)for(auto &e:row){
            Byte first=e.x.front();
            if(e.x.size()==1)single[first].push_back(&e);
            else pair[first][Byte(e.x[1])].push_back(&e);
        }
    }
    template<class Callback> void visit(const string &q,Callback use)const{
        assert(!q.empty());
        Byte first=q[0];
        if(q.size()==1){
            for(auto &e:all[first])use(e);
        }else{
            for(auto *e:single[first])use(*e);
            for(auto *e:pair[first][Byte(q[1])])use(*e);
        }
    }
} uIndex(U),gIndex(G),sIndex(S);
string decode(string hex){
    string q;
    for(size_t i=0;i<hex.size();i+=2) q.push_back(stoi(hex.substr(i,2),nullptr,16));
    return q;
}
void read(){
    string a,b;int page,mode,p,hit;
    while(cin>>a>>b>>page>>mode>>p>>hit){
        string x=decode(a),y=decode(b);
        Group *grp=nullptr;
        if(page==26)grp=&U;
        if(mode==13)grp=page==30?&S:&G;
        if(mode==4 && page>=3 && page<=24 && page!=20)grp=&C[page];
        if(!grp)continue;
        assert(all_of(y.begin(),y.end(),[](Byte c){return c>=128;}));
        if(any_of(x.begin(),x.end(),[](Byte c){return c<128;}))continue;
        assert((!(p&SJ) || (p==SJ && x.size()<=2)) && (!(p&GB) || (p==GB && x.size()==2)));
        Byte hi=x.front();
        bool hanzi=p==GB && ((hi>=161&&hi<=164)||(hi>=176&&hi<=250));
        (*grp)[Byte(x.front())].push_back({x,y,p,hanzi,bool(hit)});
    }
    assert(cin.eof());
}
// Base words that can consume the known lead before the dot.
struct Prefix {
    struct Node {int next[128]{};bool final=false,native=false;};
    vector<Node> nodes{Node()};
    void add(const Group& g){
        for(auto &row:g)for(auto &e:row){
            int p=0;
            if(e.dot)assert(Byte(e.x.front())==183 || Byte(e.x.front())==194);
            for(Byte c:e.x){
                int t=nodes[p].next[c-128];
                if(!t){
                    t=nodes.size();
                    nodes[p].next[c-128]=t;
                    nodes.emplace_back();
                }
                p=t;
            }
            nodes[p].final=true;
            nodes[p].native|=e.hanzi||(e.pages==SJ&&e.x.size()==2);
        }
    }
    // Least number of definitely non-native words before the mark.
    // Ignore the final word even if the known remainder matches it exactly.
    int skipped(const string &q,int i,const int *cost)const{
        int v=99,p=0;
        for(int j=i;j<int(q.size());j++){
            p=nodes[p].next[Byte(q[j])-128];
            if(!p)break;
            if(j+1==int(q.size()))v=0;
            else if(nodes[p].final)v=min(v,!nodes[p].native+cost[j+1]);
        }
        return v;
    }
    int extend(const string &q,int i,const int *cost)const{
        int v=99,p=0;
        for(int j=i;j<int(q.size());j++){
            p=nodes[p].next[Byte(q[j])-128];
            if(!p)break;
            if(nodes[p].final || j+1==int(q.size()))v=min(v,cost[j+1]);
        }
        return v;
    }
} gu,gs;
int beforeDot(const string &q){
    int n=q.size(),cell[48]={},byte[48]={};
    assert(n<48);
    for(int i=n-1;i>=0;i--){
        // Stop at a possible mark or a partially consumed word.
        bool dot=Byte(q[i])==183 ||
                 (Byte(q[i])==194 && (i+1==n || Byte(q[i+1])==183));
        cell[i]=dot?0:gs.extend(q,i,cell);
        if(!cell[i])continue;
        int u=gu.extend(q,i,byte);
        Byte base=Byte(q[i]);
        if(base>=194 && base<=244){
            int width=2+(base>=224)+(base>=240);
            int stop=min(n,i+width);
            if(all_of(q.begin()+i+1,q.begin()+stop,[](Byte c){return c<192;}))
                u=min(u,byte[stop]);
        }
        byte[i]=1+u;
    }
    return byte[0];
}
// In U G S C, how many Hanzi cells, including the dot, are still needed?
// Allow both types at each step and let the last word consume a partial match.
int distDot(const string &q){
    int n=q.size(),cell[48]={};
    assert(n<48);
    for(int i=n-1;i>=0;i--){
        bool dot=Byte(q[i])==183 ||
                 (Byte(q[i])==194 && (i+1==n || Byte(q[i+1])==183));
        cell[i]=dot?0:1+gs.extend(q,i,cell);
    }
    return cell[0]+1;
}
int skippedToDot(const string&q){
    int n=q.size(),cell[48]={},u[48]={};
    assert(n<48);
    for(int i=n-1;i>=0;i--){
        bool dot=Byte(q[i])==183||
                 (Byte(q[i])==194 && (i+1==n || Byte(q[i+1])==183));
        cell[i]=dot?0:gs.skipped(q,i,cell);
        int t=gu.skipped(q,i,u);
        Byte base=Byte(q[i]);
        if(base>=194 && base<=244){
            int stop=min(n,i+2+(base>=224)+(base>=240));
            if(all_of(q.begin()+i+1,q.begin()+stop,[](Byte c){return c<192;}))
                t=min(t,1+u[stop]);
        }
        u[i]=min(cell[i],t);
    }
    return u[0];
}
struct State{
    string q;
    int mask,dx,run,phase;
    bool operator==(const State&)const=default;
};
struct Hash{
    size_t operator()(State const& v)const{
        return hash<string>{}(v.q)^(v.mask*0x23498147u)^((v.dx*128+v.run*4+v.phase)*0x9e3779b9u);
    }
};
using Layer=unordered_map<State,int,Hash>;
int closed(int run,int mask){return max(0,3*run-4*int(mask==GB));}
bool allowed(const State &k,int z,int b,int s);
void put(Layer &out,State const &u,int paid,Edge const &e,int phase,bool terminal,int b=0,int s=0){
    if(u.q.size()>=2 && e.x.size()>=2 && u.q[1]!=e.x[1])return;
    const string z=u.q+e.y;
    if(!z.starts_with(e.x) || (z.size()==e.x.size())!=terminal)return;
    int both=u.mask&e.pages;
    int dx=u.dx+24*bool(both),dz=paid+32*bool(both);
    if(!both)dx+=closed(u.run,u.mask);
    int run=0;
    if(e.hanzi || (e.pages==SJ && e.x.size()==2)){
        dz+=(both && u.run>0)?3:e.hanzi?5:9;
        run=!both?1:u.run>0?u.run+1:-1;
    }else if(e.pages==GB || e.pages==SJ)run=-1;
    State v{z.substr(e.x.size()),both?both:e.pages,dx,run,phase};
    if(b && !allowed(v,dz,b,s))return;
    auto [it,inserted]=out.try_emplace(move(v),dz);
    if(!inserted)it->second=max(it->second,dz);
}
// The future includes at least the final, non-native UTF-8 word in C.
struct Budget {
    int dx0,dz0,extra;
    Budget(int u,int n,int count):
        dx0(40*n+32*count+8*B+24*u-X),dz0(48*n+40*count+8*B+32*u-Z){
        int q=Y-104-13*n-8*(count+B);
        assert(q>=0);
        // Only the U end may need a new Byte header on the core page.
        extra=q<8?0:q+12*(B>2*u||!B);
    }
    int need(int dx,int excess)const{
        // Maximize 8j+k subject to 24j+3k <= L and k <= excess.
        int a=dx0-dx,L=a+extra;
        if(L<0)return INF;
        return dz0-5*excess-a-min(L/3,8*(L/24)+excess);
    }
};
constexpr int H=30,R=48,D=400;
int need[H][R][D],tail[H][R][D],last[H];
long long visited=0,contacts=0;
int maxn;
// Maximum eligible C count by C-word allowance. Partial U states
// can add at most one eligible cell per remaining U word.
int emax[26],eplus[26],extraU[14][R][D],countU[14][D];
void prepare(int s){
    maxn=0;
    for(auto &t:countU)fill(begin(t),end(t),INF);
    if(order==UGSC)for(auto &t:extraU)for(auto &a:t)fill(begin(a),end(a),INF);
    for(auto &table:need)for(auto &row:table)fill(begin(row),end(row),INF);
    for(auto &table:tail)for(auto &row:table)fill(begin(row),end(row),INF);
    fill(begin(last),end(last),0);
    for(int n=2;13*n+104+8*B+8<=Y;n++){
        assert(n<H);
        for(int m=(order==UGSC?9:1);13*n+104+8*B+8*m<=Y;m++){
            // At 463 the known witness has n=19, active m=12.
            // At the exclusion ceiling every feasible count is kept.
            if(Y==463 && (n!=19 || m!=12))continue;
            Budget b(s,n,m);
            if(b.dx0+b.extra<0)continue;
            assert(b.dx0+b.extra<D);
            last[n]=m;
            maxn=n;
            for(int i=0;i<=n;i++)for(int q=0;q<=B-s+i;q++){
                assert(q<R);
                // At i=0 a partial U can overestimate the future queue.
                // Only charge mandatory length-three spellings after U.
                int left=q+n-i-1-(i?2*max(0,q-(n-i)-m):0);
                for(int x=0;x<=b.dx0+b.extra;x++){
                    int v=left>=0?b.need(x,left):INF;
                    if(i==n)tail[n][q][x]=min(tail[n][q][x],v);
                    // Before C, reserve the entire direct-exit loss.
                    // Once C starts only the ordinary tail bound applies.
                    if(order==UGSC){
                        int r=min(left,q+n-i-(m<=9?5:m<=14?4:3));
                        int bound=n-i+(m<=25?emax[m]:m);
                        // A count-only test, independent of pending length.
                        if(!i && !q)for(int u=0;u<=s;u++)
                            countU[u][x]=min(countU[u][x],b.need(x,bound+u-1));
                        int sum=n-i-q+(m<=25?eplus[m]:2*m-1);
                        v=r>=0 && sum>=0?b.need(x,min({r,bound,sum})):INF;
                        // At least one of the future Hanzi cells is the dot.
                        if(!i && r>=0)for(int u=0;u<=s;u++){
                            int &price=extraU[u][q][x];
                            int allowance=min({r,bound+u-1,sum+2*u-1});
                            if(allowance>=0)price=min(price,b.need(x,allowance));
                        }
                    }
                    need[i][q][x]=min(need[i][q][x],v);
                }
            }
        }
    }
}
bool possible(const State &k,int z,int n,bool final){
    assert(k.q.size()<R);
    return k.dx<D && z>=(final?tail:need)[n][k.q.size()][k.dx];
}
struct PairPrices{
    int value[25][2][256][256][2];
    void load(const string &path){
        for(auto &a:value)for(auto &b:a)for(auto &c:b)for(auto &d:c)d[0]=d[1]=INF;
        ifstream in(path);
        int p,w,i,j,r,t;
        while(in>>p>>w>>i>>j>>r>>t)value[p][w][i][j][r]=t;
        assert(in.eof());
    }
    int price(int p,int w,const string &q)const{
        auto &cost=value[p][w];
        int v=0;
        for(Byte a:q)v=max(v,cost[a][0][0]);
        for(size_t j=1;j<q.size();j++)v=max(v,cost[Byte(q[j-1])][Byte(q[j])][0]);
        if(q.size()>1)v=max(v,cost[Byte(q.back())][Byte(q.front())][1]);
        return v;
    }
} pairs;
int pot[25][2][256];
// Width bonuses in twelfths of one bit. Validate every local inequality.
void readpot(const string& file){
    ifstream f(file);
    int page,m;
    while(f>>page>>m){
        assert(3<=page && page<=24 && 0<=m && m<=1);
        for(int c=128;c<256;c++){
            f>>pot[page][m][c];
            assert(f && pot[page][m][c]>=0 && pot[page][m][c]<=1200);
        }
    }
    assert(f.eof());
    for(int i=3;i<=24;i++)for(auto &row:C[i])for(auto &e:row)for(auto &p:pot[i]){
        int s=-p[Byte(e.y[0])];
        for(Byte c:e.x)s+=p[c];
        assert(s>=(e.hanzi?60:e.pages==SJ && e.x.size()==2?72:0));
    }
}
int credit(int page,const string&q){
    int top=INF;
    for(auto &price:pot[page]){
        int s=0;
        for(Byte x:q)s+=price[x];
        top=min(top,s/12);
    }
    return top;
}
// For one subinterval: output byte, pass height, steps minus height,
// and total non-native excess. Dominance is componentwise per output.
struct Label{int out,h,d,loss;};
struct Rule{int b,c,out,loss;};
struct Parse{
    using Set=vector<Label>;
    vector<int> one[256];
    vector<Rule> two[256],three[256];
    bool roots[256]{};
    Set chart[2*R][R];
    int limit;
    void build(Group&g){
        for(auto &row:g)for(auto&e:row){
            int a=Byte(e.x.front()),y=Byte(e.y[0]);
            if(e.x.size()==1){
                if(a!=y)one[a].push_back(y);
            }else if(e.x.size()==2){
                int b=Byte(e.x[1]);
                if(b==y){
                    assert(e.pages==(1<<26));
                    roots[a]=true;
                }
                two[a].push_back({b,0,y,!(e.hanzi||e.pages==SJ)});
            }else{
                assert(e.x.size()==3 && Byte(e.x[2])!=y);
                three[a].push_back({Byte(e.x[1]),Byte(e.x[2]),y,2});
            }
        }
    }
    void put(Set& out,int b,int h,int d,int loss){
        if(h+d>=limit)return;
        for(auto &a:out)if(a.out==b&&a.h<=h&&a.d<=d&&a.loss<=loss)return;
        erase_if(out,[&](const Label&a){return a.out==b&&a.h>=h&&a.d>=d&&a.loss>=loss;});
        out.push_back({b,h,d,loss});
        for(int y:one[b])put(out,y,h+1,d,loss);
    }
    int minimum(const string &q,int m){
        int n=q.size(),best=INF;
        assert(n>0 && n<R);
        if(n>2*m-1)return INF;
        // Use all rotations of q. The second copy starts one pass lower.
        // A w-leaf subtree leaves n-w other leaves to merge, plus a terminal.
        for(int w=1;w<=n;w++){
            limit=m-(n-w+1)/2;
            for(int i=0;i+w<=2*n-1;i++){
                auto &result=chart[i][w];
                result.clear();
                if(w==1)put(result,Byte(q[i%n]),-(i>=n),i>=n,0);
                for(int p=1;p<w;p++){
                    auto &left=chart[i][p];
                    auto &right=chart[i+p][w-p];
                    for(auto &a:left){
                        int u=a.out;
                        if(!two[u].empty())for(auto &b:right)for(auto &r:two[u])if(b.out==r.b){
                            int h=max(a.h,b.h);
                            put(result,r.out,h+1,a.d+b.d+h,a.loss+b.loss+r.loss);
                        }
                        if(!three[u].empty())for(int j=p+1;j<w;j++){
                            for(auto &b:chart[i+p][j-p])for(auto &r:three[u])if(b.out==r.b){
                                for(auto &c:chart[i+j][w-j])if(c.out==r.c){
                                    int h=max({a.h,b.h,c.h});
                                    put(result,r.out,h+1,a.d+b.d+c.d+2*h,a.loss+b.loss+c.loss+r.loss);
                                }
                            }
                        }
                    }
                }
                if(w==n)for(auto &item:result)if(roots[item.out])
                    best=min(best,item.loss+1);
            }
        }
        return best;
    }
} parsers[25];
// Validate contractions across the circular cut. Every inverse history
// here gives an actual closing path, hence an upper bound on the minimum.
void controls(){
    int tested=0;
    for(int p=3;p<=24;p++){
        auto check=[&](auto& self,const string& q,int depth,int cost)->void{
            assert(parsers[p].minimum(q,depth)<=cost);
            tested++;
            if(depth==4)return;
            for(auto &row:C[p])for(auto&e:row)if(e.y[0]==q.back()){
                int loss=int(e.x.size())-1-int(e.hanzi||(e.pages==SJ&&e.x.size()==2));
                self(self,e.x+q.substr(0,q.size()-1),depth+1,cost+loss);
            }
        };
        for(int c=128;c<256;c++)if(parsers[p].roots[c])check(check,string(1,char(c)),1,1);
    }
    int loss=parsers[22].minimum(decode("a1a5a1e3"),12);
    assert(loss<=3);
    cout<<"Reverse controls "<<tested<<" witness loss "<<loss<<endl;
}
long long passed=0,started=0;
void finish(const Layer &seeds,int s,int n,int page){
    auto keep=[&](const State& k,int z,int done){
        if(!possible(k,z,n,true))return false;
        int demand=X-Z+k.dx-z+8*((X+104-Y-3*n+k.dx-12*(B>2*s||!B)+23)/24);
        if(demand>0 && demand>credit(page,k.q))return false;
        int r=int(k.q.size())-pairs.price(page,1,k.q);
        return r>=0 && z>=tail[n][r+1][k.dx] && done+pairs.price(page,0,k.q)<=last[n];
    };
    Layer cur;
    unordered_map<string,int> memo;
    for(auto &[k,z]:seeds)if(k.phase==2 && !k.q.empty() && keep(k,z,0)){
        started++;
        auto [it,initial]=memo.try_emplace(k.q,INF);
        if(initial)it->second=parsers[page].minimum(k.q,last[n]);
        int r=int(k.q.size())-it->second;
        if(r>=0 && z>=tail[n][r+1][k.dx]){cur.emplace(k,z);passed++;}
    }
    for(int m=1;!cur.empty() && m<=last[n];m++){
        visited+=cur.size();
        Layer next,done;
        for(auto &[k,z]:cur)for(auto &e:C[page][Byte(k.q.front())]){
            bool end=k.q.size()+1==e.x.size();
            put(end?done:next,k,z,e,2,end);
        }
        for(auto &[k,z]:done){
            contacts++;
            int dx=k.dx+closed(k.run,k.mask);
            cout<<"Contact "<<B<<" "<<s<<" "<<n<<" "<<page<<" "<<m<<" "<<dx<<" "<<z<<endl;
        }
        erase_if(next,[&](auto &p){
            auto &k=p.first;
            if(!keep(k,p.second,m))return true;
            int r=int(k.q.size())-parsers[page].minimum(k.q,last[n]-m);
            return r<0 || p.second<tail[n][r+1][k.dx];
        });
        cur.swap(next);
    }
}
void check(const Layer &roots,int s){
    prepare(s);
    Layer cur;
    for(auto &[k,v]:roots)if(!beforeDot(k.q) && possible(k,v,0,false))cur.emplace(k,v);
    int peak=0;
    for(int n=1;!cur.empty() && n<H;n++){
        Layer next;
        for(auto &[k,z]:cur){
            if(order==UGSC){
                // Phase 0 is G, phase 1 is unmarked S, phase 2 is marked S.
                auto take=[&](const Edge &e){
                    bool end=k.q.size()+2==e.x.size();
                    put(next,k,z,e,0,end);
                };
                if(k.q.empty()){
                    if(!k.phase)for(auto &row:G)for(auto &e:row)take(e);
                }else{
                    if(n>=2)sIndex.visit(k.q,[&](auto&e){put(next,k,z,e,k.phase==2||e.dot?2:1,false);});
                    if(!k.phase)gIndex.visit(k.q,take);
                }
                continue;
            }
            if(order==MORE){
                // Permit arbitrary G and S switches, including aligned cells.
                auto take=[&](const Edge &e){
                    bool end=k.q.size()+2==e.x.size();
                    put(next,k,z,e,(k.phase||e.dot)?2:0,end);
                };
                for(auto *g:{&G,&S}){
                    if(k.q.empty()){
                        for(auto &row:*g)for(auto &e:row)take(e);
                    }else for(auto &e:(*g)[Byte(k.q.front())])take(e);
                }
                continue;
            }
            if(k.phase!=2)sIndex.visit(k.q,[&](auto&e){put(next,k,z,e,k.phase||e.dot,false);});
            if(k.phase)gIndex.visit(k.q,[&](auto&e){put(next,k,z,e,2,false);});
        }
        erase_if(next,[&](auto &p){
            if(!possible(p.first,p.second,n,false))return true;
            return order==UGSC && p.first.phase!=2 && distDot(p.first.q)+n>maxn;
        });
        peak=max(peak,int(next.size()));
        if(last[n])for(int a=3;a<=24;a++)
            if(a!=14 && a!=19 && a!=20 && (order!=UGSC || a==7 || a==21 || a==22 || a==23))
                finish(next,s,n,a);
        cur.swap(next);
    }
    assert(cur.empty());
    cout<<"UTF-8 "<<B<<" "<<s<<" peak "<<peak<<" visited "<<visited<<" terminals "<<contacts<<" passed "<<passed<<" of "<<started<<endl;
}
constexpr int bmax=26;
constexpr int limit=14;
short countPending[bmax+1][limit][D][limit];
short pending[bmax+1][limit][22][D][limit];
bool allowed(const State &k,int z,int b,int s){
    if(k.dx>=D)return false;
    assert(int(k.q.size())<=b-s && k.q.size()<22);
    auto &entry=pending[b][s][k.q.size()][k.dx];
    if(z<entry[0])return false;
    int u=beforeDot(k.q);
    if(u>=limit || z<entry[u])return false;
    return order!=UGSC || z>=countPending[b][s][k.dx][u]+5*skippedToDot(k.q);
}
void plan(int biggest){
    memset(pending,0x3f,sizeof(pending));
    memset(countPending,0x3f,sizeof(countPending));
    for(B=2;B<=biggest;B++)for(int s=(B+3)/4;s<=B/2;s++){
        prepare(s);
        for(int b=2;b<=B;b++)for(int t=(b+3)/4;t<=b/2;t++){
            if(2*(s-t)>B-b || 4*(s-t)<B-b)continue;
            int growth=B-b-(s-t);
            for(int r=1;r<=b-t;r++)for(int dx=0;dx<D;dx++){
                int price=(order==UGSC?extraU[s-t]:need[0])[r+growth][dx];
                if(price==INF)continue;
                assert(price>=-3000 && price<3000 && r<22);
                for(int a=0;a<=s-t;a++){
                    auto &v=pending[b][t][r][dx][a];
                    v=min(v,short(price));
                    if(order==UGSC){
                        auto &w=countPending[b][t][dx][a];
                        int cost=countU[s-t][dx];
                        assert(cost>-3000 && cost<3000);
                        w=min(w,short(cost));
                    }
                }
            }
        }
    }
}
int main(int argc,char**argv){
    assert(argc==8);
    Y=stoi(argv[1]);
    int biggest=stoi(argv[2]);
    assert((Y==462 || Y==463) && biggest>=2 && biggest<=bmax);
    order=stoi(argv[5]);
    assert(USGC<=order && order<=UGSC);
    string ceilings=argv[6];
    istringstream combined(argv[7]);
    assert(ceilings.size()==17);
    for(int m=9;m<=25;m++){
        int eligible=ceilings[m-9]-'0';
        assert(0<=eligible && eligible<=9);
        emax[m]=eligible;
        combined>>eplus[m];
        assert(combined && eplus[m]>=eligible && eplus[m]<2*m);
    }
    if(order==MORE){
        assert(Y==462);
        Y-=28; // Reserve one extra declared Hanzi opening.
    }
    pairs.load(argv[3]);
    read();
    uIndex.index();gIndex.index();sIndex.index();
    readpot(argv[4]);
    for(int p=3;p<=24;p++)parsers[p].build(C[p]);
    controls();
    gu.add(U);gs.add(S);
    if(order!=USGC)gs.add(G);
    plan(biggest);
    Layer work[bmax+1][bmax/2+1];
    work[0][0][{"",0,0,0,0}]=0;
    for(int b=0;b<=biggest;b++)for(int s=(b+3)/4;s<=b/2;s++){
        Layer &cur=work[b][s];
        if(cur.empty())continue;
        if(!b && order!=USGC){B=0;check(cur,s);}
        if(b){
            erase_if(cur,[&](auto &p){
                auto &k=p.first;
                assert(!k.q.empty() && int(k.q.size())<=b-s);
                return !allowed(k,p.second,b,s);
            });
            if(cur.empty())continue;
            B=b;
            check(cur,s);
        }
        if(b+2<=biggest)while(!cur.empty()){
            auto node=cur.extract(cur.begin());
            const auto&k=node.key();
            int z=node.mapped();
            auto take=[&](const Edge &e){
                int u=b+e.y.size();
                // The first active U word is listed and no listed word
                // emits a four-byte UTF-8 lead. It cannot start a rotation.
                assert(e.x.size()<=3 && e.y.size()<=3);
                if(u<=biggest)put(work[u][s+1],k,z,e,0,false,u,s+1);
            };
            if(!b){
                for(auto &row:U)for(auto &e:row)take(e);
            }else{
                uIndex.visit(k.q,take);
                // An unlisted identity has no nonempty proper self-overlap.
                for(size_t n=2;n<=min(k.q.size(),size_t(4));n++){
                    Byte d=k.q[0];
                    if(!((n==2 && 194<=d && d<=223)||
                         (n==3 && 224<=d && d<=239)||
                         (n==4 && 240<=d && d<=244)))continue;
                    string w=k.q.substr(0,n);
                    if(all_of(w.begin()+1,w.end(),[](Byte c){return (c&192)==128;}))
                        take({w,w,1<<26,false,false});
                }
            }
        }
        Layer().swap(cur);
    }
}