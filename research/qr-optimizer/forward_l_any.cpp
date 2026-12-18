// All U endings before one shared dot. See FORWARD_L_ANY.md.
#include "forward_l_base.inc"

constexpr int V=32,T=16,L=36,D=220,H=33,M=44,missing=30000;
int bmin,bmax,part,parts;
int page,wordLimit=M;
bool unrestricted;
bool fastChart(){return true;}
using Table=array<array<int,D>,L>;
Table needG[H],entry[H],tail[H];
int last[H],extraHeader;
struct Profile{int g,m,budget,gap;};
vector<Profile> counts[V+1][T+1];
long long states,parses,accepted;


#include "forward_l_tools.inc"

// U can leave older UTF-8 bytes before A1 A4. In that case admit
// all high leaves but use only pages allowing the unwrapped pair.
int upper[2][M+1][L];
void makeCaps(const string& path){
    for(int pass:{0,1}){
        unrestricted=pass;
        for(page=3;page<=24;page++){
            if(pass && pairs.value[page][1][161][164][0]==INF)continue;
            lang=Language{};
            lang.build();
            if(lang.roots.empty())continue;
            for(auto &layer:steps)for(auto &matrix:layer)for(auto &row:matrix)row.clear();
            ceilings();
            for(int m=1;m<=M;m++)for(int e=1;e<L;e++){
                int &v=upper[pass][m][e];
                v=max(v,cap[m][e]);
            }
        }
    }
    ofstream out(path);
    for(auto& a:upper)for(auto& b:a)for(int c:b)out<<c<<' ';
    assert(out);
}

void profiles(){
    int total=0;
    for(int b=4;b<=V;b++)for(int s=(b+2)/3;s<=b/2;s++)
    for(int g=1;g<=31;g++)for(int m=1;104+8*(b+m)+13*(1+g)<=680;m++){
        int a=680-104-8*(b+m)-13*(1+g);
        int w=a>=8?a+12*(b>2*s):0;
        int n=b+2+2*g+m,t=s+1+g+m,budget=8*n+24*t-X+w;
        if(budget<0 || w+8*n+15*(n-t-1)<4*X-3*Z)continue;
        assert(g>=2 && budget<D && b-s+1+g<L && m<=44);
        counts[b][s].push_back({g,m,budget,X-Z+8*t});
        total++;
    }
    assert(total==2173);
}

// At a G cut after i cells, lower-bound the necessary accumulated
// middle credit for each (lead, narrow discount). i=0 is the dot cut.
short needS[H][L][L][D];
int alone[256],joint[256][256];
void complete(Table &dest,Profile p,int i,int maxq,bool all=false){
    auto [g,m,budget,gap]=p;
    int r=g-i;
    for(int q=i?1:3;q<=maxq;q++)
    for(int e=max(1,q-r);e<=min(q+r,2*m-1);e++){
        int u=r-abs(q-e);
        int w=min(upper[e>2*g+2][m][e],e-(e>=2*g+2?3:1));
        for(int d=0;d<=budget;d++)for(int j=0;24*j+d<=budget;j++){
            int k=min(w+u,(budget-d-24*j)/3);
            int h=min({w+u-k,(r+m+j)/2,(r+j+1)/2+w});
            int z=gap+d-8*j-6*k-5*h;
            dest[q][d]=min(dest[q][d],z);
            if(all){
                auto &a=needS[i][q][max(0,e-2*r)][d];
                a=min<int>(a,z);
            }
        }
    }
}

Table after[V+1][T+1];
using Line=array<short,D>;
vector<Line> prior[V+1][T+1][L];
void prepareU(){
    Line sentinel;sentinel.fill(missing);
    for(int b=bmin;b<=bmax;b++)for(int s=(b+2)/3;s<=b/2;s++){
        auto& cut=after[b][s];
        for(auto &row:cut)row.fill(missing);
        if(counts[b][s].empty())continue;
        for(auto p:counts[b][s])complete(cut,p,0,b-s+1);
        for(int front=3;front<=b-s+1;front++){
            int need[T+1][D];
            for(int w=0;w<=T;w++)for(int d=0;d<D;d++){
                int least=missing;
                for(int j=0;d+24*j<D;j++)for(int k=0;k<=w && d+24*j+3*k<D;k++){
                    int f=cut[front][d+24*j+3*k];
                    if(f<missing)least=min(least,f-32*j-5*w-4*k);
                }
                need[w][d]=least;
            }
            for(int t=1;t<=s;t++)for(int v=2*t;v<=min(3*t,b-2*(s-t));v++){
                if(b-v>3*(s-t))continue;
                for(int q=1;q<=min(v-t,front);q++){
                    int w=min(s-t,b-v-(s-t)+1-(front-q));
                    if(w<0)continue;
                    auto& a=prior[v][t][q];
                    if(a.empty())a.resize(bmax-v+2,sentinel);
                    // The final B7 consumed by the dot must be at this offset.
                    auto& row=a.at(b-v+1+q-front);
                    for(int d=0;d<D;d++)row[d]=min<int>(row[d],need[w][d]);
                }
            }
        }
    }
    for(int v=2;v<=bmax;v++)for(int t=(v+2)/3;t<=v/2;t++)
    for(int q=1;q<=v-t;q++){
        auto& a=prior[v][t][q];
        // A lower bound on the offset leaves every larger index available.
        for(int i=int(a.size())-2;i>=0;i--)for(int d=0;d<D;d++)
            a[i][d]=min(a[i][d],a[i+1][d]);
    }
}
void pairSet(){
    for(int p=3;p<=24;p++)for(int c=128;c<=255;c++){
        if(pairs.value[p][1][c][0][0]<INF)alone[c]|=1<<p;
        for(int d=128;d<=255;d++)if(pairs.value[p][1][c][d][0]<INF)joint[c][d]|=1<<p;
    }
}

void prepareG(int b,int s){
    memset(needS,0x3f,sizeof(needS));
    extraHeader=12*(b>2*s);
    for(auto p:{needG,entry,tail})for(int i=0;i<H;i++)for(auto&row:p[i])row.fill(missing);
    fill(begin(last),end(last),0);
    for(auto p:counts[b][s]){
        auto [g,m,budget,gap]=p;
        last[g]=max(last[g],m);
        for(int d=0;d<=budget;d++)for(int w=0;w<L;w++){
            int j=(budget-d)/24,k=min(w,(budget-d)%24/3);
            tail[g][w][d]=min(tail[g][w][d],gap+d-8*j-5*w-k);
        }
        for(int i=1;i<=g;i++)complete(needG[i],p,i,b-s+1+i,true);
        complete(entry[g],p,g,b-s+1+g);
    }
    for(int i=1;i<H;i++)for(int q=1;q<L;q++)for(int t=1;t<=q;t++)
      for(int d=0;d<D;d++){
        auto& a=needS[i][q][t][d];
        a=min(a,needS[i][q][t-1][d]);
      }
}

// Only a prefix of the last base word is required if known bytes run out.
struct FirstG{
    struct Node{int next[128]{};bool terminal=false;};
    vector<Node> tree{Node()};
    void build(){
        for(auto& row:G)for(auto&e:row){
            int i=0;
            for(Byte c:e.x){
                auto& child=tree[i].next[c-128];
                if(!child)child=tree.size();
                i=child;
                if(i==int(tree.size()))tree.emplace_back();
            }
            tree[i].terminal=true;
        }
    }
    bool can(const string &q,int i,int n)const{
        if(!n || i==int(q.size()))return true;
        int node=0;
        for(int j=i;j<int(q.size());j++){
            node=tree[node].next[Byte(q[j])-128];
            if(!node)return false;
            if(tree[node].terminal && can(q,j+1,n-1))return true;
        }
        return true;
    }
} firstG;

// Minimize the byte offset of a B7 with a possible G continuation.
// At the right boundary the last U base word may overhang the input.
struct Emit{
    struct Node{int next[128]{};int emit=99,cost=99,end=99;};
    vector<Node> tree{Node()};
    size_t locate(const string &q)const{
        for(auto p=q.find(char(183));p!=string::npos;p=q.find(char(183),p+1))
            if(firstG.can(q,p+1,2))return p;
        return string::npos;
    }
    void build(){
        for(auto &row:U)for(auto &e:row){
            int i=0,n=e.y.size();
            auto p=locate(e.y);
            int pos=p==string::npos?99:int(p);
            for(Byte c:e.x){
                auto& child=tree[i].next[c-128];
                if(!child)child=tree.size();
                i=child;
                if(i==int(tree.size()))tree.emplace_back();
                tree[i].end=min({tree[i].end,pos,n+1});
            }
            tree[i].cost=min(tree[i].cost,n);
            tree[i].emit=min(tree[i].emit,pos);
        }
    }
    int first(const string&q)const{
        auto p=locate(q);
        if(p!=string::npos)return int(p);
        int n=q.size(),d[L];
        d[n]=1;
        for(int i=n-1;i>=0;i--){
            int best=99,node=0;
            for(int j=i;j<n;j++){
                node=tree[node].next[Byte(q[j])-128];
                if(!node)break;
                auto &a=tree[node];
                best=min({best,a.emit,a.cost+d[j+1]});
                if(j==n-1)best=min(best,a.end);
            }
            d[i]=best;
        }
        return n+d[0];
    }
} emit;

bool allowed(const State& k,int f,int v,int t){
    int q=k.q.size(),d=k.dx;
    assert(q>0 && q<L);
    if(k.phase==3){
        if(k.mask==SJ)d+=closed(k.run,k.mask);
        if(d>=D || f<needG[v][q][d])return false;
        int mask=alone[Byte(k.q.back())],stop=q;
        while(mask && stop){
            stop--;
            if(stop)mask&=joint[Byte(k.q[stop-1])][Byte(k.q[stop])];
        }
        return f>=needS[v][q][q-stop][d];
    }
    if(d>=D)return false;
    auto& a=prior[v][t][q];
    size_t minbytes=emit.first(k.q);
    return minbytes<a.size() && f>=a[minbytes][d];
}

bool possible(const State &k,int f,int g,int p){
    int n=k.q.size(),d=k.dx+(k.mask==SJ?closed(k.run,k.mask):0);
    if(d>=D || f<entry[g][n][d] || f<tail[g][n-1][d])return false;
    int w=n-pairs.price(p,1,k.q);
    if(w<0 || f<tail[g][w][d] || pairs.price(p,0,k.q)>last[g])return false;
    int need=X-Z+d-f+8*((X+104-Y-3*(g+1)+d+23-extraHeader)/24);
    if(need>0 && need>credit(p,k.q))return false;
    if(p==22 && all_of(k.q.begin(),k.q.end(),high)){
       if(!eligible(k.q,g,d,f,last[g],0))return false;
       parses++;
       int loss=0;
       while(loss<n && f>=tail[g][n-1-loss][d])loss++;
       w=schedule.maximum(k.q,last[g],loss-1);
       return w>=0 && f>=tail[g][w][d];
    }
    parses++;
    w=n-parsers[p].minimum(k.q,last[g]);
    return w>=0 && f>=tail[g][w][d];
}
void searchG(Layer &cur,int b,int s){
    prepareG(b,s);
    for(int i=1;i<H && !cur.empty();i++){
        Layer next;
        next.reserve(cur.size());
        while(!cur.empty()){
            auto node=cur.extract(cur.begin());
            gIndex.visit(node.key().q,[&](const Edge&e){
                put(next,node.key(),node.mapped(),e,3,false,i,0);
            });
        }
        states+=next.size();
        if(last[i])for(auto& [k,f]:next)for(int p=3;p<=24;p++)
            if(!C[p][Byte(k.q.front())].empty() && possible(k,f,i,p))accepted++;
        cur.swap(next);
    }
}

Layer work[V+1][T+1];
void search(){
    work[0][0][{"",0,0,0,0}]=0;
    long long visited=0,arrivals=0,kept=0;
    for(int v=0;v<=bmax;v++)for(int t=(v+2)/3;t<=v/2;t++){
        auto &cur=work[v][t];
        visited+=cur.size();
        Layer done;
        while(!cur.empty()){
            auto node=cur.extract(cur.begin());
            auto& k=node.key();
            int f=node.mapped();
            if(v>=bmin && !counts[v][t].empty())for(auto&e:S[Byte(k.q.front())])if(e.dot)
                put(done,k,f,e,2,false);
            auto take=[&](const Edge&e){
                int r=v+e.y.size();
                if(parts>1&&r>=15&&v<15){
                  string z=k.q+e.y;
                  if(!z.starts_with(e.x))return;
                  unsigned hash=0;
                  for(size_t i=e.x.size();i<z.size();i++)hash=hash*257u+Byte(z[i]);
                  if(int(hash%unsigned(parts))!=part)return;
                }
                if(r<=bmax)put(work[r][t+1],k,f,e,0,false,r,t+1);
            };
            if(!v)for(auto &row:U)for(auto&e:row)take(e);
            else uIndex.visit(k.q,take);
        }
        Layer().swap(cur);
        arrivals+=done.size();
        erase_if(done,[&](auto &item){
            auto& k=item.first;
            return k.q.size()<3 || k.dx>=D || item.second<after[v][t][k.q.size()][k.dx];
        });
        kept+=done.size();
        if(!done.empty())searchG(done,v,t);
    }
    cout<<visited<<" "<<arrivals<<" "<<kept<<" "<<states<<" "<<parses<<" "<<accepted<<endl;
    assert(!accepted);
}

void controls(const string& file){
    ifstream in(file);
    Layer cur;
    auto start=[&](){cur.clear();cur[{"",0,0,0,0}]=0;};
    auto step=[&](Group &words,int phase,int i=0,int t=0){
        string a,b;
        in>>a>>b;
        assert(in);
        auto x=decode(a),y=decode(b);
        Layer next;
        for(auto &e:words[Byte(x[0])])if(e.x==x && e.y==y)
            for(auto& [k,f]:cur)put(next,k,f,e,phase,false,i,t);
        assert(next.size()==1);
        cur.swap(next);
    };
    // A different U ending. This one survives every U threshold.
    start();
    for(int i=1;i<=3;i++)step(U,0,2*i,i);
    step(S,2);
    {
        auto& [k,f]=*cur.begin();
        assert(k.q==decode("d0a2a1a4") && k.dx==24 && f==32);
        assert(f>=after[6][3][4][k.dx]);
    }
    // 681-bit positive control for the G and C tests.
    Y=681;
    counts[2][1]={{28,23,79,X-Z+8*53}};
    prepareG(2,1);
    start();
    step(U,1);step(S,2);
    for(int i=1;i<=28;i++)step(G,3,i);
    auto& [k,f]=*cur.begin();
    assert(k.q==decode("a1d3a1aea1c0a1eca1c2"));
    assert(possible(k,f,28,22) && parses==1);
    parses=0;
    Y=680;
}

int main(int argc,char**argv){
    assert(argc==3 || argc==9);
    Y=680;
    read();
    pairs.load(argv[1]);
    for(int p=3;p<=24;p++)assert(pairs.value[p][1][161][164][0]>=3);
    if(argc==3){
        makeCaps(argv[2]);
        return 0;
    }
    ifstream in(argv[2]);
    for(auto& a:upper)for(auto& b:a)for(int &c:b){
        in>>c;
        assert(in && c>=0 && c<L);
    }
    readpot(argv[3]);
    bmin=stoi(argv[5]);bmax=stoi(argv[6]);part=stoi(argv[7]);parts=stoi(argv[8]);
    assert(6<=bmin && bmin<=bmax && bmax<=V && 0<=part && part<parts);
    assert(parts==1 || bmin>=15);
    page=22;
    lang.build();schedule.build();checkPrices();
    for(int p=3;p<=24;p++)parsers[p].build(C[p]);
    uIndex.index();gIndex.index();
    profiles();pairSet();firstG.build();emit.build();prepareU();
    if(bmin==6)controls(argv[4]);
    search();
}
