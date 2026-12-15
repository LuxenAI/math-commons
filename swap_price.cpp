// Exhaustive reverse test for the swapped Hanzi order.
// The two savings are measured against one declared Byte segment per scalar.
// See SWAP_PRICE.md for the state dominance rule and completion inequality.
#ifdef NDEBUG
#error Enable assertions
#endif
#include <bits/stdc++.h>
using namespace std;
constexpr int INF=1<<25,GB=1<<29,SJ=1<<20;
int X=1057,Z=1232;
int Y,B;
bool asciiEnds=false;
using Byte=unsigned char;
struct Edge{string x,y;int pages;bool hanzi,dot;};
using Group=array<vector<Edge>,256>;
Group U,G,S,C[25];
string decode(string hex){
    string q;
    for(size_t i=0;i<hex.size();i+=2) q.push_back(stoi(hex.substr(i,2),nullptr,16));
    reverse(q.begin(),q.end());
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
        Byte hi=x.back();
        bool hanzi=p==GB && ((hi>=161&&hi<=164)||(hi>=176&&hi<=250));
        (*grp)[Byte(x.front())].push_back({x,y,p,hanzi,bool(hit)});
    }
    assert(cin.eof());
}
// Base words that can consume the known lead before the dot.
struct Prefix {
    struct Node {int next[128]{};bool final=false;};
    vector<Node> nodes{Node()};
    void add(const Group& g){
        for(auto &row:g)for(auto &e:row){
            int p=0;
            if(e.dot)assert(Byte(e.x.front())==183);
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
        }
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
        cell[i]=Byte(q[i])==183?0:gs.extend(q,i,cell);
        if(!cell[i])continue;
        int u=gu.extend(q,i,byte);
        if(Byte(q[i])<192){
            for(int j=i+1;j<=min(n,i+3);j++){
                if(j==n){u=0;break;}
                int c=Byte(q[j]);
                if(c<192)continue;
                if((j==i+1 && c>=194 && c<=223) || (j==i+2 && c<=239 && c>=224) ||
                   (j==i+3 && c>=240 && c<=244))u=min(u,byte[j+1]);
                break;
            }
        }
        byte[i]=1+u;
    }
    return byte[0];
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
#ifdef QR_SWAP_L
// When a pure block becomes mixed, the Byte header is unavoidable.
// Charge its full native opening before allowing any middle credit.
int trim(const State &k) {
    assert(k.run>0 && (k.mask==GB || k.mask==SJ));
    int bonus=k.mask==GB?2:6;
    return bonus+(asciiEnds?3*k.run:min(3*k.run,20-bonus));
}
#endif
void put(Layer &out,State const &u,int paid,Edge const &e,int phase,bool terminal,int b=0,int s=0){
    const string z=u.q+e.y;
    if(!z.starts_with(e.x) || (z.size()==e.x.size())!=terminal)return;
    int both=u.mask&e.pages;
    int dx=u.dx+24*bool(both),dz=paid+32*bool(both);
    if(!both)dx+=closed(u.run,u.mask);
    int run=0;
    if(e.hanzi || (e.pages==SJ && e.x.size()==2)){
#ifdef QR_SWAP_L
        if(!both)dz+=e.hanzi?5:9;
        else if(u.run>0 || !asciiEnds)dz+=3;
        run=!both?1:u.run>0?u.run+1:-1;
    }else if(e.pages==GB || e.pages==SJ){
        if(both && u.run>0)dz-=trim(u);
        run=-1;
    }
#else
        dz+=(both && u.run>0)?3:e.hanzi?5:9;
        run=!both?1:u.run>0?u.run+1:-1;
    }else if(e.pages==GB || e.pages==SJ)run=-1;
#endif
    State v{z.substr(e.x.size()),both?both:e.pages,dx,run,phase};
    if(b && !allowed(v,dz,b,s))return;
    auto [it,inserted]=out.try_emplace(move(v),dz);
    if(!inserted)it->second=max(it->second,dz);
}
// Lower bound on the middle saving already required from a processed suffix.
struct Budget {
    int s,h,m,dx0,dz0,extra=0;
    Budget(int u,int n,int count):s(u),h(n),m(count),
        dx0(40*n+32*count+8*B+24*u-X),dz0(48*n+40*count+8*B+32*u-Z){
        if(asciiEnds){
            int q=Y-104-13*n-8*(count+B);
            assert(q>=8);
            // One extra Byte header can attach ASCII to a pure native
            // U edge. A two-byte UTF-8 terminal shortens to a singleton.
#ifdef QR_SWAP_L
            // At the U boundary a pure native block can only be
            // singleton Hanzi, which already chooses Byte. See SWAP_L.md.
            extra=q;
#else
            extra=q+12*(B>2*u);
#endif
        }
    }
    int need(int dx,int excess)const{
        if(asciiEnds){
            // Combine a narrow copy bound and a lower bound on Z-X.
            // Give future joins j and pure Kanji cells k the largest
            // possible 8j+k subject to 24j+3k <= L and k <= excess.
            int a=dx0-dx,L=a+extra;
            if(L<0)return INF;
            return dz0-5*excess-a-min(L/3,8*(L/24)+excess);
        }
        if(dx>dx0)return INF;
        int a=dx0-dx;
        int joins=a/24;
        int kanji=min(excess,(a%24)/3);
        return dz0-32*joins-5*excess-4*kanji;
    }
};
#ifdef QR_SWAP_L
constexpr int H=45,R=60,D=400;
#else
constexpr int H=36,R=60,D=400;
#endif
int need[H][R][D],tail[H][R][D],last[H];
long long visited=0,contacts=0;
void prepare(int s){
    for(auto &table:need)for(auto &row:table)fill(begin(row),end(row),INF);
    for(auto &table:tail)for(auto &row:table)fill(begin(row),end(row),INF);
    fill(begin(last),end(last),0);
    int limit=Y-8*asciiEnds;
    for(int n=2;13*n+104+8*B+8<=limit;n++){
        assert(n<H);
        for(int m=1;13*n+104+8*B+8*m<=limit;m++){
            Budget b(s,n,m);
            if(b.dx0+b.extra<0)continue;
            // The rounded width condition after reserving any implicit
            // first word. See SWAP_M.md for the adjusted byte count.
            if(Y>=546 && !asciiEnds){
                int size=2*n+m+B,extra=n+B-s;
                if(8*size+15*extra-4*(b.dx0%3)<4*X-3*Z)continue;
            }
            assert(b.dx0+b.extra<D);
            last[n]=m;
            for(int i=0;i<=n;i++)for(int q=0;q<=B-s+i;q++){
                assert(q<R);
                for(int x=0;x<=b.dx0+b.extra;x++){
                    int v=b.need(x,q+n-i);
                    need[i][q][x]=min(need[i][q][x],v);
                    if(i==n)tail[n][q][x]=min(tail[n][q][x],v);
                }
            }
        }
    }
}
// The open native block can stay pure or become mixed. A mixed
// continuation spends another join and loses the initial bonus.
// At L, test the same alternatives inside U as well.
bool possible(const State &k,int f,int n,bool final,int r){
    if(r<0)return false;
    assert(r<R);
    const auto& row=(final?tail:need)[n][r];
#ifdef QR_SWAP_L
    int pure=k.dx+closed(k.run,k.mask);
    if(pure<D && f>=row[pure])return true;
    if(k.run<=0 || k.dx+24>=D)return false;
    return f+32-trim(k)>=row[k.dx+24];
#else
    return k.dx<D && f>=row[k.dx];
#endif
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
#ifdef QR_SWAP_L
// Directly reuse the circular parser, with reversed words from read().
#include "swap_l.inc"
void controls(){
    long count=0;
    auto& parser=parsers[22];
    parser.build(C[22]);
    auto walk=[&](auto& self,const string& q,int depth,int loss)->void{
        assert(parser.minimum(q,depth)<=loss);
        ++count;
        if(depth==5)return;
        for(auto& row:C[22])for(auto& e:row)if(e.y[0]==q.back()){
            int d=int(e.x.size())-1-int(e.hanzi || (e.pages==SJ && e.x.size()==2));
            self(self,e.x+q.substr(0,q.size()-1),depth+1,loss+d);
        }
    };
    for(int i=128;i<256;i++)if(parser.roots[i])walk(walk,string(1,char(i)),1,1);
    assert(count>0);
    cerr<<"Control histories "<<count<<endl;
}
#endif
void finish(const Layer &seeds,int s,int n,int page){
    auto keep=[&](const State& k,int z,int done){
        if(!possible(k,z,n,true,k.q.size()))return false;
        int r=int(k.q.size())-pairs.price(page,1,k.q);
        return possible(k,z,n,true,r) && done+pairs.price(page,0,k.q)<=last[n];
    };
    Layer cur;
#ifdef QR_SWAP_L
    unordered_map<string,int> fits;
#endif
    for(auto &[k,z]:seeds){
        if(k.phase!=2 || !keep(k,z,0))continue;
#ifdef QR_SWAP_L
        if(page==22){
            auto [it,fresh]=fits.try_emplace(k.q,0);
            if(fresh)it->second=parsers[page].minimum(k.q,last[n]);
            if(!possible(k,z,n,true,int(k.q.size())-it->second))continue;
        }
#endif
        cur.emplace(k,z);
    }
    for(int m=1;!cur.empty() && m<=last[n];m++){
        visited+=cur.size();
        Layer next,done;
        for(auto &[k,z]:cur)for(auto &e:C[page][Byte(k.q.front())]){
            bool end=k.q.size()+1==e.x.size();
            put(end?done:next,k,z,e,2,end);
        }
        Budget b(s,n,m);
        for(auto &[k,z]:done){
            contacts++;
            // This test only identifies control paths. For every exclusion
            // the Python verifier requires zero raw contacts above.
            int suffix=asciiEnds?8:0;
            if(k.dx+closed(k.run,k.mask)<=b.dx0+suffix && z>=b.dz0+suffix){
                cout<<"Survivor "<<s<<" "<<n<<" "<<page<<" "<<m<<" "<<k.dx+closed(k.run,k.mask)<<" "<<z<<endl;
                if(Y<460)exit(3);
            }
        }
        erase_if(next,[&](auto &p){
            const auto& k=p.first;
            if(!keep(k,p.second,m))return true;
#ifdef QR_SWAP_L
            if(page==22){
                int r=int(k.q.size())-parsers[page].minimum(k.q,last[n]-m);
                if(!possible(k,p.second,n,true,r))return true;
            }
#endif
            return false;
        });
        cur.swap(next);
    }
}
void check(const Layer &roots,int s,int first,int stop){
    prepare(s);
    Layer cur;
    for(auto &[k,v]:roots)if(!beforeDot(k.q) && possible(k,v,0,false,k.q.size()))cur.emplace(k,v);
    int peak=0;
    for(int n=1;!cur.empty() && n<H;n++){
        Layer next;
        while(!cur.empty()){
            auto node=cur.extract(cur.begin());
            const auto& k=node.key();
            int z=node.mapped();
            Byte b=k.q.front();
            if(k.phase!=2)for(auto &e:S[b])put(next,k,z,e,k.phase||e.dot,false);
            if(k.phase)for(auto &e:G[b])put(next,k,z,e,2,false);
        }
        erase_if(next,[&](auto &p){return !possible(p.first,p.second,n,false,p.first.q.size());});
        peak=max(peak,int(next.size()));
        if(last[n])for(int a=first;a<=stop;a++)if(a!=14 && a!=19 && a!=20)finish(next,s,n,a);
        cur.swap(next);
    }
    assert(cur.empty());
    cout<<"UTF-8 "<<B<<" "<<s<<" peak "<<peak<<" visited "<<visited<<" terminals "<<contacts<<endl;
}
#ifdef QR_SWAP_L
constexpr int bmax=32;
#else
constexpr int bmax=26;
#endif
constexpr int limit=bmax/2+1,residuals=bmax-bmax/4+1;
short pending[bmax+1][limit][residuals][D][limit];
bool allowed(const State &k,int z,int b,int s){
    if(k.dx>=D)return false;
    assert(int(k.q.size())<=b-s && k.q.size()<residuals);
#ifdef QR_SWAP_L
    auto &entry=pending[b][s][k.q.size()];
    if(z<entry[k.dx][0])return false;
    int u=beforeDot(k.q);
    if(u>=limit)return false;
    int pure=k.dx+closed(k.run,k.mask);
    if(pure<D && z>=entry[pure][u])return true;
    return k.run>0 && k.dx+24<D && z+32-trim(k)>=entry[k.dx+24][u];
#else
    auto &entry=pending[b][s][k.q.size()][k.dx];
    if(z<entry[0])return false;
    int u=beforeDot(k.q);
    return u<limit && z>=entry[u];
#endif

}
void plan(int biggest){
    memset(pending,0x3f,sizeof(pending));
    for(B=2;B<=biggest;B++)for(int s=(B+3)/4;s<=B/2;s++){
        prepare(s);
        for(int b=2;b<=B;b++)for(int t=(b+3)/4;t<=b/2;t++){
            if(2*(s-t)>B-b || 4*(s-t)<B-b)continue;
            int growth=B-b-(s-t);
            for(int r=1;r<=b-t;r++)for(int dx=0;dx<D;dx++){
                int price=need[0][r+growth][dx];
                if(price==INF)continue;
                assert(price>=-3000 && price<3000 && r<residuals);
                for(int a=0;a<=s-t;a++){
                    auto &v=pending[b][t][r][dx][a];
                    v=min(v,short(price));
                }
            }
        }
    }
}
int main(int argc,char**argv){
    assert(argc==6 || argc==7);
    asciiEnds=argc==7 && string(argv[6])=="ascii";
    pairs.load(argv[5]);
    Y=stoi(argv[1]);
#ifdef QR_SWAP_L
    assert(Y==460 || (Y>=640 && Y<=681));
    if(Y!=460){X=1857;Z=2192;}
    if(argc==7 && !asciiEnds){
        assert(string(argv[6])=="latin");
        X-=20;Z-=28;
    }
#else
    assert(argc==6 || asciiEnds);
    // Reserve an aligned, undeclared Latin-1 initial word.
    if(Y==554 || Y==546){X=1457;Z=1728;}
    if(Y==451 || Y==546){X-=20;Z-=28;}
    // Positive control appends one lowercase z to the U segment.
    if(asciiEnds && Y==468){X=1070;Z=1238;}
#endif
    int biggest=stoi(argv[2]);
    assert(biggest<=bmax);
    read();
#ifdef QR_SWAP_L
    controls();
#endif
    gu.add(U);gs.add(S);
    plan(biggest);
    Layer work[bmax+1][bmax/2+1];
    work[0][0][{"",0,0,0,0}]=0;
    for(int b=0;b<=biggest;b++)for(int s=(b+3)/4;s<=b/2;s++){
        Layer &cur=work[b][s];
        if(cur.empty())continue;
        if(b){
            erase_if(cur,[&](auto &p){
                auto &k=p.first;
                assert(!k.q.empty() && int(k.q.size())<=b-s);
                return !allowed(k,p.second,b,s);
            });
            if(cur.empty())continue;
            B=b;
            cerr<<"Layer "<<b<<" "<<s<<" "<<cur.size()<<endl;
            check(cur,s,stoi(argv[3]),stoi(argv[4]));
        }
        if(b+2<=biggest)for(auto &[k,z]:cur){
            auto take=[&](const Edge &e){
                int u=b+e.y.size();
                if(u<=biggest)put(work[u][s+1],k,z,e,0,false,u,s+1);
            };
            if(!b){
                for(auto &row:U)for(auto &e:row)take(e);
            }else{
                for(auto &e:U[Byte(k.q.front())])take(e);
                // An unlisted identity has no nonempty proper self-overlap.
                for(size_t n=2;n<=min(k.q.size(),size_t(4));n++){
                    Byte d=k.q[n-1];
                    if(!((n==2 && 194<=d && d<=223)||
                         (n==3 && 224<=d && d<=239)||
                         (n==4 && 240<=d && d<=244)))continue;
                    string w=k.q.substr(0,n);
                    if(all_of(w.begin(),w.end()-1,[](Byte c){return (c&192)==128;}))
                        take({w,w,1<<26,false,false});
                }
            }
        }
        Layer().swap(cur);
    }
}