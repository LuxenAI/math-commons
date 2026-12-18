// Minimum price obstruction at 10-L in U G S C. See FORWARD_L_UGSC.md.
#include "ugsc_base.inc"

namespace limited {
constexpr int states=7, bound=2*states;
// For fixed automaton endpoints and leaf count keep nondominated
// pairs (native count, word cost). Costs increase with native count.
struct Bucket{
    int end,e;
    uint64_t mask=0;
    uint8_t m[L]{};
    void add(int h,int cost){
        uint64_t less=(1ULL<<h)-1;
        uint64_t higher=mask&~less;
        if(higher && m[countr_zero(higher)]<=cost)return;
        for(uint64_t rest=mask&less;rest;){
            int i=63-countl_zero(rest);
            if(m[i]<cost)break;
            mask^=1ULL<<i;rest^=1ULL<<i;
        }
        mask|=1ULL<<h;m[h]=cost;
    }
};
struct Row{
    uint16_t slot[bound][L]{};
    vector<Bucket> data;
    void clear(){for(auto&b:data)slot[b.end][b.e]=0;data.clear();}
    void put(int end,int e,int h,int m){
        if(e>=L || m>=M)return;
        auto &i=slot[end][e];
        if(!i){data.push_back({end,e});i=data.size();}
        data[i-1].add(h,m);
    }
};
using Matrix=array<Row,bound>;
Matrix matrices[2][256],tmp[2];
int result[2][M+1][L];
bool shared[256][256];
int lead[3]{0xa1,0xa3,0xf5};
bool wrap;
int accept;
// Read either A4 followed by a nonempty S suffix with a constrained
// final trail, or a high prefix, A1 A4 and an arbitrary S suffix.
template<class F>
void each(Byte c,F f){
    if(!high(c))return;
    int rest=wrap?1:2;
    if(wrap){if(c==0xa4)f(0,1);}
    else{
        f(0,0);
        if(c==0xa1)f(0,1);
        if(c==0xa4)f(1,2);
    }
    for(int i=0;i<3;i++){
        if(c==lead[i])f(rest,i+3);
        if(shared[lead[i]][c]){
            f(i+3,rest);
            if(wrap && (c==0xa1||c==0xae||c==0xb1||c==0xc1))f(i+3,6);
        }
    }
}
void product(Matrix&a,Matrix&b,Matrix&out){
    for(int i=0;i<bound;i++){
        auto& d=out[i];d.clear();
        for(auto&u:a[i].data)for(auto&v:b[u.end].data){
            int e=u.e+v.e;
            if(e>=L)continue;
            for(auto x=u.mask;x;x&=x-1){
                int h=countr_zero(x);
                for(auto y=v.mask;y;y&=y-1){
                    int k=countr_zero(y),m=u.m[h]+v.m[k];
                    if(m>=M)break;
                    d.put(v.end,e,h+k,m);
                }
            }
        }
    }
}
// Compose two adjacent copies, with an optional jump from an
// accepting left leaf. The partial last pass is on the right.
void run(){
    for(auto &l:matrices)for(auto &m:l)for(auto &r:m)r.clear();
    accept=wrap?6:2;
    for(int c=128;c<256;c++)if(lang.ok[c])each(c,[&](int i,int j){
        auto &a=matrices[0][c][i];
        a.put(j,1,0,0);
        if(j==accept)a.put(states,1,0,0);
    });
    for(auto p:lang.rules){
        auto &x=p->x;
        auto step=[&](auto&self,int start,int last,int i)->void{
            if(i==int(x.size())){
                auto& row=matrices[0][Byte(p->y[0])][states+start];
                row.put(states+last,x.size(),p->hanzi||kanji(*p),1);
                return;
            }
            each(Byte(x[i]),[&](int a,int b){if(!i||a==last)self(self,i?start:a,b,i+1);});
        };step(step,0,0,0);
    }
    auto &best=result[unrestricted];
    for(int t=0;t<M;t++){
        auto &a=matrices[t%2],&b=matrices[1-t%2];
        for(auto& m:b)for(auto&r:m)r.clear();
        for(int r:lang.roots)for(int i=0;i<states;i++)
            for(auto &v:a[r][i].data)if(v.end==i+states)
                for(auto s=v.mask;s;s&=s-1){
                    int h=countr_zero(s);
                    auto&z=best[v.m[h]+1][v.e];
                    z=max(z,h);
                }
        for(auto p:lang.rules){
            auto &x=p->x;
            auto *src=&a[Byte(x[0])];
            for(int i=1;i<int(x.size());i++){
                product(*src,a[Byte(x[i])],tmp[i-1]);src=&tmp[i-1];
            }
            for(int i=0;i<bound;i++)for(auto&v:(*src)[i].data)for(auto s=v.mask;s;s&=s-1){
                int h=countr_zero(s);
                b[Byte(p->y[0])][i].put(v.end,v.e,h+(p->hanzi||kanji(*p)),v.m[h]+1);
            }
        }
    }
}
void solve(){
    for(auto&row:S)for(auto &e:row){
        assert(e.y.size()==2 && find(begin(lead),end(lead),Byte(e.y[0]))!=end(lead));
        shared[Byte(e.y[0])][Byte(e.y[1])]=true;
    }
    memset(result,-1,sizeof(result));
    for(int j=0;j<2;j++){
        unrestricted=j;
        for(int p:{7,21,22,23}){
            page=p;
            lang=Language{};lang.build();
            for(bool w:{false,true}){
                wrap=w;run();
            }
        }
        for(int m=1;m<=M;m++)for(int e=1;e<L;e++){
            auto&v=result[j][m][e];
            v=max(v,result[j][m-1][e]);
        }
    }
    for(auto&a:result)for(auto&b:a)for(int v:b)cout<<v<<' ';
    cout<<endl;
}
}

// Keep the largest affordable Hanzi length for each discount.
int limit[D];
void profiles(){
    int total=0;
    for(int b=0;b<=V;b++)for(int s=(b+2)/3;s<=b/2;s++)
    for(int g=1;g<=33;g++)for(int m=9;104+8*(b+m)+13*(1+g)<=Y;m++){
        int a=Y-104-8*(b+m)-13*(1+g);
        int pay=a<18?8*(a/8):a;
        int w=pay?pay+12*(b>2*s || !b):0;
        int n=b+2+2*g+m,t=s+1+g+m,budget=8*n+24*t-X+w;
        // The all-Byte copy needs no extra 12. If U was wholly
        // aligned and no ASCII fits, at least two virtual bytes
        // there must correspond to a single opening.
        if(8*n+24*t+pay-24*(!b&&!pay)<X)continue;
        if(budget<0 || w+8*n+15*(n-t-(m==9?5:m<=14?4:3))<4*X-3*Z)continue;
        assert(g>=1 && budget<D && b-s+1+g<L && m<=M && b<=32);
        counts[b][s].push_back({g,m,budget,X-Z+8*t});
        total++;
    }
    assert(total==1605);
}

// At this cut i+1 Hanzi words have been processed. Before the first
// dot require a remaining non-native cell and allow zero lead.
short needS[H][L][L][D],offset[H][L][2*H][D];
int alone[256],joint[256][256];
void complete(Table &dest,Profile p,int i,int maxq,bool all=false,bool pre=false){
    auto [g,m,budget,gap]=p;
    int r=g-i;
    for(int q=pre?0:1;q<=maxq;q++)
    for(int e=max(1,q-r);e<=min(q+r,2*m-1);e++){
        int u=r-abs(q-e);
        if(pre)u=min(u,r-1);  // A dot is still mandatory.
        int w=upper[e>2*g+2][m][e];if(w<0)continue;
        for(int d=0;d<=budget;d++)for(int j=0;24*j+d<=budget;j++){
            int k=min(w+u,(budget-d-24*j)/3);
            int h=min({w+u-k,(r+m+j)/2,(r+j+1)/2+w});
            // At U exit an inherited mixed page-20 block can continue.
            // Its mixed continuation cells force that many joins.
            if(pre)h=min(w+u-k,(r+j+1)/2+w);
            int z=gap+d-8*j-6*k-5*h;
            dest[q][d]=min(dest[q][d],z);
            if(pre && 2*r>e){auto&v=offset[i+1][q][2*r-e][d];v=min<int>(v,z);}
            if(all){
                auto &a=needS[i][q][max(0,e-2*r)][d];
                a=min<int>(a,z);
            }
        }
    }
}

Table before[H];
void pairSet(){
    for(int p=3;p<=24;p++)for(int c=128;c<=255;c++){
        if(pairs.value[p][1][c][0][0]<INF)alone[c]|=1<<p;
        for(int d=128;d<=255;d++)if(pairs.value[p][1][c][d][0]<INF)joint[c][d]|=1<<p;
    }
}

void prepareG(int b,int s){
    memset(needS,0x3f,sizeof(needS));memset(offset,0x3f,sizeof(offset));
    extraHeader=12*(b>2*s || !b);
    for(auto p:{needG,entry,tail,before})for(int i=0;i<H;i++)for(auto&row:p[i])row.fill(missing);
    fill(begin(last),end(last),0);
    fill(begin(limit),end(limit),0);
    for(auto p:counts[b][s]){
        auto [g,m,budget,gap]=p;
        last[g]=max(last[g],m);
        for(int d=0;d<=budget;d++)limit[d]=max(limit[d],g+1);
        for(int d=0;d<=budget;d++)for(int w=0;w<L;w++){
            int j=(budget-d)/24,k=min(w,(budget-d)%24/3);
            tail[g][w][d]=min(tail[g][w][d],gap+d-8*j-5*w-k);
        }
        for(int i=0;i<=g;i++){
            complete(needG[i],p,i,b-s+1+i,true);
            complete(before[i],p,i-1,b-s+i,false,true);
        }
        complete(entry[g],p,g,b-s+1+g);
    }
    for(int i=0;i<H;i++)for(int q=0;q<L;q++)for(int t=2*H-2;t>=1;t--){
        for(int d=0;d<D;d++){
            auto&v=offset[i][q][t][d];v=min(v,offset[i][q][t+1][d]);
        }
    }
    for(int i=0;i<H;i++)for(int q=1;q<L;q++)for(int t=1;t<=q;t++)
      for(int d=0;d<D;d++){
        auto& a=needS[i][q][t][d];
        a=min(a,needS[i][q][t-1][d]);
      }
}

// Ignore the bytes appended after this cut. Permit a partial G word
// at the end of the queue, followed immediately by a mark.
struct Distance{
    struct Node{int next[128]{};bool terminal=false;int direct=99,over=99,loss=99,some=99;};
    vector<Node> trie{Node()};
    void build(){
        for(auto& row:G)for(auto& e:row){
            int i=0;
            int position=e.y.front()==char(183)?0:e.y.back()==char(183)?1:99;
            for(Byte c:e.x){
                auto& child=trie[i].next[c-128];
                if(!child)child=trie.size();
                i=child;
                if(i==int(trie.size()))trie.emplace_back();
                trie[i].over=min({trie[i].over,position,2});
                trie[i].some=min(trie[i].some,int(!e.hanzi&&!kanji(e)));
            }
            trie[i].terminal=true;
            trie[i].loss=min(trie[i].loss,int(!e.hanzi&&!kanji(e)));
            trie[i].direct=min(trie[i].direct,position);
        }
    }
    // Return lower bounds on the first future B7 offset and
    // the G words to consume the old queue. These can differ in path.
    pair<int,int> horizon(const string&q)const{
        int n=q.size(),dist[L],first[L];
        first[n]=dist[n]=0;
        for(int i=n-1;i>=0;i--){
            int root=0;
            first[i]=dist[i]=99;
            for(int j=i;j<n;j++){
                root=trie[root].next[Byte(q[j])-128];
                if(!root)break;
                auto& a=trie[root];
                if(a.terminal){
                    first[i]=min({first[i],a.direct,2+first[j+1]});
                    dist[i]=min(dist[i],1+dist[j+1]);
                }
                if(j+1==n){first[i]=min(first[i],a.over);dist[i]=1;}
            }
        }
        return {first[0],dist[0]};
    }
    void lower(const string&q,int*loss,int*wide)const{
        // Lower-bound non-native cells after each possible G start.
        // loss must cover the entire residual here. wide may stop at
        // the first dot. future is free of any remaining requirement
        // to use a dot, and relaxes non-dot S cells to G.
        int n=q.size(),future[L],cost[L],any[L];
        loss[n]=wide[n]=cost[n]=any[n]=1;future[n]=0;
        for(int i=n-1;i>=0;i--){
            int root=0;
            loss[i]=wide[i]=future[i]=99;
            for(int j=i;j<n;j++){
                root=trie[root].next[Byte(q[j])-128];
                if(!root)break;
                auto &a=trie[root];int l=(j+1==n?a.some:a.loss);
                loss[i]=min(loss[i],l+cost[j+1]);
                wide[i]=min(wide[i],l+any[j+1]);
                future[i]=min(future[i],l+future[j+1]);
            }
            cost[i]=loss[i];any[i]=wide[i];
            if(Byte(q[i])==183 || (Byte(q[i])==194 && (i+1==n || Byte(q[i+1])==183))){
                int next=min(n,i+1+(Byte(q[i])==194));
                future[i]=min(future[i],1+future[next]);
                cost[i]=min(cost[i],1+future[next]);
                any[i]=1;
            }
        }
    }
    int mark(const string&q)const{
        int n=q.size(),cost[L];
        cost[n]=1;
        for(int i=n-1;i>=0;i--){
            bool dot=Byte(q[i])==183 ||
                (Byte(q[i])==194 && (i+1==n || Byte(q[i+1])==183));
            cost[i]=dot?1:99;
            int root=0;
            for(int j=i;j<n && !dot;j++){
                root=trie[root].next[Byte(q[j])-128];
                if(!root)break;
                if(trie[root].terminal || j+1==n)cost[i]=min(cost[i],1+cost[j+1]);
            }
        }
        return cost[0];
    }
} distanceTo;

using Line=array<short,D>;
constexpr int Loss=9; // Saturate a lower bound. Larger losses stay eligible.
using Cuts=array<Line,2*Loss>;
vector<Cuts> prior[V+1][T+1][L];
Line cheapest[V+1][T+1][L];
void prepareU(){
    memset(cheapest,0x3f,sizeof(cheapest));
    Cuts sentinel;
    memset(&sentinel,0x3f,sizeof(sentinel));
    for(int b=max(2,bmin);b<=bmax;b++)for(int s=(b+2)/3;s<=b/2;s++){
        if(counts[b][s].empty())continue;
        for(int h=1;h<=b-s;h++){
            Cuts cut=sentinel;
            for(auto p:counts[b][s]){
                auto[g,m,budget,gap]=p;
                int n=g+1;
                for(int e=max(1,h-n);e<=h+n;e++){
                    int c=upper[e>2*n][m][e];
                    if(c<0)continue;
                    for(int l=1;l<=min(n,Loss);l++){
                        int w=c+n-max(l,abs(h-e));
                        auto&line=cut[(e>2*n)*Loss+(l-1)];
                        for(int d=0;d<=budget;d++)for(int j=0;d+24*j<=budget;j++){
                            int k=min(w,(budget-d-24*j)/3);
                            int z=gap+d-8*j-6*k-5*min(w-k,(n+j+1)/2+c);
                            line[d]=min<int>(line[d],z);
                        }
                    }
                }
            }
            // Back up over any number of U joins, then allow
            // one more possible eligible U cell on each round.
            array<Cuts,T+1> need;
            need[0]=cut;
            for(auto&row:need[0])for(int d=D-25;d>=0;d--)row[d]=min<int>(row[d],row[d+24]-32);
            for(int i=1;i<=s;i++)for(int j=0;j<2*Loss;j++)for(int d=0;d<D;d++){
                auto&row=need[i-1][j];
                need[i][j][d]=min<int>(row[d]-5,d<D-3?row[d+3]-9:missing);
            }
            for(int t=1;t<=s;t++)for(int v=2*t;v<=min(3*t,b-2*(s-t));v++){
                int a=b-v,u=s-t;
                if(a>3*u)continue;
                for(int q=1;q<=min(v-t,h);q++){
                    // p strict U bytes before the first G.
                    int p=a+q-h;
                    if(p<u)continue;
                    auto&ls=prior[v][t][q];
                    if(ls.empty())ls.resize(min(q,bmax-v)+1,sentinel);
                    int w=min({u,p-u,3*u-p});
                    auto&out=ls[min(p,q)];
                    auto&row=cheapest[v][t][q];
                    for(int d=0;d<D;d++)row[d]=min({row[d],need[w][0][d],need[w][Loss][d]});
                    for(int j=0;j<2*Loss;j++)for(int d=0;d<D;d++)out[j][d]=min(out[j][d],need[w][j][d]);
                }
            }
        }
    }
}
bool fits(const State &k,int v,int t,int f){
    int q=k.q.size(),d=k.dx;
    auto &a=prior[v][t][q];
    if(d>=D || f<cheapest[v][t][q][d])return false;
    if(int(a.size())>q && f>=min(a[q][0][d],a[q][Loss][d]))return true;
    int loss[L],wide[L];
    distanceTo.lower(k.q,loss,wide);
    for(int i=0;i<min(q,int(a.size()));i++){
        if(loss[i]<99 && f>=a[i][min(loss[i],Loss)-1][d])return true;
        if(wide[i]<99 && f>=a[i][min(wide[i],Loss)+Loss-1][d])return true;
    }
    return false;
}
bool allowed(const State&k,int f,int i,int t){
    if(!k.phase)return fits(k,i,t,f);
    i--;
    assert(!t && i>=0 && i<H && k.q.size()<L);
    int d=k.dx+(k.mask==SJ?closed(k.run,k.mask):0);
    if(d>=D)return false;
    if(k.phase==1){
        if(f<before[i+1][k.q.size()][d])return false;
        if(k.q.empty()||k.q.find(char(183))!=string::npos || k.q.back()==char(194))
            return i+1+distanceTo.mark(k.q)<=limit[d];
        auto [off,dist]=distanceTo.horizon(k.q);
        if(off+1>=2*H || f<offset[i+1][k.q.size()][off+1][d])return false;
        return i+1+dist+1+max(0,(off-1)/3)<=limit[d];
    }
    int q=k.q.size();
    if(!q||f<needG[i][q][d])return false;
    int mask=alone[Byte(k.q.back())],stop=q;
    while(mask && stop){
        stop--;
        if(stop)mask&=joint[Byte(k.q[stop-1])][Byte(k.q[stop])];
    }
    return f>=needS[i][q][q-stop][d];
}

#include "ugsc_price.inc"

vector<Edge> zero;
long long ts[4]{};
// At alignment the queue, page and native flag determine the
// next state, so one representative per outcome suffices.
void prepareZero(){
    set<tuple<string,int,bool>> seen;
    for(auto& row:G)for(auto&e:row){
        if(!e.y.starts_with(e.x))continue;
        if(seen.emplace(e.y.substr(e.x.size()),e.pages,e.hanzi).second)zero.push_back(e);
    }
    assert(zero.size()==4);
}
void searchG(Layer &cur,int b,int s){
    if(counts[b][s].empty())return;
    prepareG(b,s);int n=0;
    for(auto&p:counts[b][s])n=max(n,p.g+1);
    erase_if(cur,[&](const auto&row){
        auto& k=row.first;
        int d=k.dx+(k.mask==SJ?closed(k.run,k.mask):0);
        return d>=D || row.second<before[0][k.q.size()][d];
    });
    for(int i=1;i<=n&&!cur.empty();i++){
       Layer next;
       while(!cur.empty()){
          auto node=cur.extract(cur.begin());
          auto&k=node.key();
          int f=node.mapped();
          if(!k.phase)k.phase=1;
          ts[k.phase]++;
          auto expand=[&](const Edge&e){
              int phase=e.dot?3:k.phase;
              bool aligned=k.q.size()+e.y.size()==e.x.size();
              if(phase==3&&aligned)return;
              put(next,k,f,e,phase,aligned,i);
          };
          if(k.q.empty()){
             for(auto&e:zero)expand(e);
          }else if(k.phase==1){
             gIndex.visit(k.q,expand);
             if(i>=2)sIndex.visit(k.q,[&](const Edge&e){if(e.dot)expand(e);});
          }else sIndex.visit(k.q,expand);
       }
       if(last[i-1])for(auto& [k,f]:next)if(k.phase==3)for(int p:{7,21,22,23})
           if(!C[p][Byte(k.q.front())].empty() && possible(k,f,i-1,p))accepted++;
       cur.swap(next);
    }
}
Layer work[V+1][T+1];
void search(){
    work[0][0][{"",0,0,0,0}]=0;
    for(int v=0;v<=bmax;v++)for(int t=(v+2)/3;t<=v/2;t++){
        auto &cur=work[v][t];
        ts[0]+=cur.size();
        if(v+2<=bmax)for(auto& [k,f]:cur){
            auto take=[&](const Edge&e){
                int r=v+e.y.size();
                if(r<=bmax){
                    if(parts>1 && v<14 && r>=14){
                        auto z=k.q+e.y;
                        if(!z.starts_with(e.x))return;
                        unsigned h=0;
                        for(size_t i=e.x.size();i<z.size();i++)h=h*257u+Byte(z[i]);
                        if(h%parts!=unsigned(part))return;
                    }
                    put(work[r][t+1],k,f,e,0,false,r,t+1);
                }
            };
            if(!v)for(auto &row:U)for(auto&e:row)take(e);
            else uIndex.visit(k.q,take);
        }
        if(v>=bmin)searchG(cur,v,t);
        Layer().swap(cur);
    }
    cout<<ts[0]<<" "<<ts[1]<<" "<<ts[3]<<" "<<parses<<" "<<accepted<<endl;
    assert(!accepted);
}

void controls(){
    assert(parsers[22].minimum(decode("a7a7a1a4"),10)==4);
    assert(parsers[22].minimum(decode("a7a1a4a1b1"),9)==5);
    int checked=0;
    for(auto&row:G)for(auto&e:row){
        auto pos=e.y.find(char(0xb7));
        if(pos==string::npos || e.x.find(char(0xb7))!=string::npos)continue;
        auto [off,dist]=distanceTo.horizon(e.x);
        assert(off<=int(pos) && dist==1);
        checked++;
    }
    assert(checked==294);
    int loss[L],wide[L];
    distanceTo.lower(decode("e9949dc2b7"),loss,wide);
    assert(loss[0]<=2 && wide[0]<=2);
    // A partial G word can overhang. A byte absent from all possible
    // G starts cannot be the first byte of a strict G word.
    distanceTo.lower(decode("80"),loss,wide);
    assert(loss[0]==99 && wide[0]==99);
    assert(distanceTo.mark(decode("c2"))==1);
}

int main(int argc,char**argv){
    read();
    if(argc==1){limited::solve();return 0;}
    assert(argc==8);
    Y=680;bmin=stoi(argv[4]);bmax=stoi(argv[5]);
    part=stoi(argv[6]);parts=stoi(argv[7]);
    assert(0<=part && part<parts && 0<=bmin && bmin<=bmax && bmax<=30);
    assert(parts==1 || bmin>=14);
    pairs.load(argv[1]);
    for(int p=3;p<=24;p++){
        assert(pairs.value[p][1][161][164][0]>=3);
        if(p==7||p==21||p==22||p==23)continue;
        assert(pairs.value[p][1][161][164][0]==INF);
        for(int c:{161,174,177,193})assert(pairs.value[p][1][c][164][1]==INF);
    }
    ifstream in(argv[2]);
    for(auto& a:upper)for(auto& b:a)for(int &c:b){
        in>>c;
        assert(in && c>=-1 && c<L);
    }
    readpot(argv[3]);
    page=22;
    lang.build();schedule.build();checkPrices();
    for(int p=3;p<=24;p++)parsers[p].build(C[p]);
    uIndex.index();gIndex.index();sIndex.index();
    profiles();pairSet();prepareZero();distanceTo.build();
    controls();
    prepareU();
    search();
}
