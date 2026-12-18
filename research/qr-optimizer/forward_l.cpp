// See FORWARD_L.md. Reuse the word reader, discount updates and C checks.
#include "forward_l_base.inc"

constexpr int L=34,M=44,D=260;
int page,lo,hi,wordLimit;
bool exactPrice,asciiPrice;
bool fastChart(){return exactPrice || (asciiPrice && page==22);}
bool high(Byte c){return c>=161 && c<=254;}
bool kanji(const Edge &e){return e.pages==SJ && e.x.size()==2;}

// Derive the alphabet reachable from a high queue, then retain just
// the letters that can participate in a tree ending at a terminal.
struct Language{
    bool ok[256]{},hasK=false;
    vector<int> roots;
    vector<const Edge*> rules;
    void build(){
        bool seen[256]{};
        for(int c=128;c<256;c++)seen[c]=high(c);
        for(auto &row:C[page])for(auto &e:row){
            assert(!(e.pages&SJ) || kanji(e));
            if(e.x.size()>1 && e.x.back()==e.y[0]){
                assert(e.x.size()==2 && e.pages==(1<<26));
                ok[Byte(e.x[0])]=true;
            }
        }
        for(int pass=0;pass<2;pass++){
            bool changed;
            do{
                changed=false;
                for(auto &row:C[page])for(auto &e:row){
                    Byte y=e.y[0];
                    if(!all_of(e.x.begin(),e.x.end(),[&](Byte c){return seen[c];}))continue;
                    if(!pass && !seen[y])seen[y]=changed=true;
                    if(pass && ok[y])for(Byte c:e.x)if(!ok[c])ok[c]=changed=true;
                }
            }while(changed);
        }
        for(auto &row:C[page])for(auto &e:row){
            if(e.x.size()==2 && e.x[1]==e.y[0] && seen[Byte(e.x[0])])
                roots.push_back(Byte(e.x[0]));
            if(!ok[Byte(e.y[0])] || !all_of(e.x.begin(),e.x.end(),[&](Byte c){return seen[c];}))continue;
            rules.push_back(&e);
            hasK|=kanji(e);
        }
        sort(roots.begin(),roots.end());
        roots.erase(unique(roots.begin(),roots.end()),roots.end());
    }
} lang;

// Synchronized substitutions. For fixed output, height, endpoints,
// step count and high input length keep the largest native count.
struct Entry{int end,m,e,h;};
struct Row{
    int slot[2][M][L];
    vector<Entry> entries;
    void clear(){
        for(auto v:entries)slot[v.end][v.m][v.e]=0;
        entries.clear();
    }
    void put(int end,int m,int e,int h){
        if(m>=wordLimit || e>=L)return;
        auto &i=slot[end][m][e];
        if(!i){entries.push_back({end,m,e,h});i=entries.size();}
        else entries[i-1].h=max(entries[i-1].h,h);
    }
};
using Matrix=array<Row,2>;
Matrix steps[2][256],scratch[2];
int cap[M+1][L];
void product(const Matrix &a,const Matrix &b,Matrix &out){
    for(int i=0;i<2;i++){
        auto &dest=out[i];dest.clear();
        for(auto u:a[i].entries)for(auto v:b[u.end].entries)
            dest.put(v.end,u.m+v.m,u.e+v.e,u.h+v.h);
    }
}
void ceilings(){
    memset(cap,-1,sizeof(cap));
    for(int c=161;c<=254;c++)if(lang.ok[c]){
        steps[0][c][0].put(0,0,1,0);
        steps[0][c][0].put(1,0,1,0);
    }
    for(auto p:lang.rules)if(all_of(p->x.begin(),p->x.end(),high))
        steps[0][Byte(p->y[0])][1].put(1,1,p->x.size(),p->hanzi||kanji(*p));
    for(int height=0;height<wordLimit;height++){
        auto &a=steps[height%2],&b=steps[1-height%2];
        for(auto &mat:b)for(auto &row:mat)row.clear();
        for(int r:lang.roots)for(auto v:a[r][0].entries)if(v.end)
            cap[v.m+1][v.e]=max(cap[v.m+1][v.e],v.h);
        for(auto p:lang.rules){
            auto &x=p->x;
            Matrix *t=&a[Byte(x[0])];
            for(int j=1;j<int(x.size());j++){
                product(*t,a[Byte(x[j])],scratch[j-1]);
                t=&scratch[j-1];
            }
            for(int i=0;i<2;i++)for(auto v:(*t)[i].entries)
                b[Byte(p->y[0])][i].put(v.end,v.m+1,v.e,v.h+(p->hanzi||kanji(*p)));
        }
    }
    for(int m=1;m<=M;m++)for(int e=1;e<L;e++)
        cap[m][e]=max(cap[m][e],cap[m-1][e]);
}

// Tests on the number of still-unrestricted G outputs. A productive
// output consists of two letters in the alphabet just computed.
struct Future{
    Byte one[256],two[256][256],three[256][256][256];
    void build(){
        for(auto &row:G)for(auto &e:row){
            auto &x=e.x;
            assert(all_of(e.y.begin(),e.y.end(),high));
            if(!all_of(x.begin(),x.end(),high))continue;
            assert(!(e.pages&SJ) || kanji(e));
            assert(x.size()<=3 && (x.size()!=3 || (Byte(x[0])&240)==224));
            auto &v=x.size()==1?one[Byte(x[0])]:x.size()==2?two[Byte(x[0])][Byte(x[1])]:
                    three[Byte(x[0])][Byte(x[1])][Byte(x[2])];
            v=max<int>(v,(lang.ok[Byte(e.y[0])] && lang.ok[Byte(e.y[1])])?2:1);
        }
    }
    int required(const string &q,int stop){
        int n=q.size(),d[L]{};
        const Byte *x=(const Byte*)q.data();
        auto cost=[&](int p,int j){return !p?99:!d[j]&&p==2?0:1+d[j];};
        for(int i=stop-1;i>=0;i--){
            int a=x[i],v=cost(one[a],i+1);
            if(i+1<n)v=min(v,cost(two[a][x[i+1]],i+2));
            if(i+2<n)v=min(v,cost(three[a][x[i+1]][x[i+2]],i+3));
            else if((a&240)==224)v=0;
            if(i+1==n)v=0;
            d[i]=v;
        }
        return d[0];
    }
} futureG;

int maxD(int g,int m){return 80+40*g+32*m-X;}
int minF(int g,int m){return 96+48*g+40*m-Z;}
// Extra narrow cost for an aligned extension. With a high UTF-8
// prefix, count one virtual C word in m to pay its mandatory opening.
struct Ends{
    int lower,upper;
    bool feasible()const{return lower<=upper;}
};
Ends offsets(int g,int m){
    if(!asciiPrice)return {0,0};
    int n=4+2*g+m;
    return {max({8,24-maxD(g,m),4*X-3*Z-8*n-15*(g+1)}), Y-133-13*g-8*m};
}
int entry[L][L][D],suffix[L][L][L][D],prefix[L][L][L][D],tail[L][L][D],last[L];
void prepare(){
    memset(entry,0x3f,sizeof(entry));
    memset(suffix,0x3f,sizeof(suffix));memset(prefix,0x3f,sizeof(prefix));
    memset(tail,0x3f,sizeof(tail));
    for(int g=lo;g<=hi;g++)for(int m=1;133+13*g+8*m<=Y;m++){
        if(exactPrice && 133+13*g+8*m!=Y)continue;
        auto end=offsets(g,m);
        if(!end.feasible())continue;
        int a=maxD(g,m)+end.upper;
        if(a<24)continue;
        assert(a<D && m<=M);
        last[g]=m;
        for(int d=24;d<=a;d++)for(int w=0;w<L;w++){
            // At C the largest available join count maximizes credit
            // net of the least offset needed to support these savings.
            int j=(a-d)/24,k=min(w,(a-d-24*j)/3);
            int cost=max(end.lower,d+24*j+3*k-maxD(g,m));
            assert(cost<=end.upper);
            int v=minF(g,m)+cost-5*w-32*j-4*k;
            tail[g][w][d]=min(tail[g][w][d],v);
        }
        for(int i=1;i<=g;i++)for(int q=1;q<=i+2;q++){
            int r=g-i;
            for(int e=max(1,q-r);e<=q+r;e++){
                int w=cap[m][e];
                if(w<0)continue;
                int u=r-abs(e-q),t=max(0,e-2*r),p=r-e/2;
                for(int d=24;d<=a;d++)for(int j=0;j*24+d<=a;j++){
                    int k=min(u+lang.hasK*w,(a-d)/3-8*j);
                    int h=min({u-k+w,(r+m+j)/2,(r+j+1)/2+w,
                               u-(lang.hasK?0:k)+(m+j)/2});
                    // In G try each join count. Crediting one more
                    // Kanji costs at most three offset bits.
                    int cost=max(end.lower,d+24*j+3*k-maxD(g,m));
                    assert(cost<=end.upper);
                    int v=minF(g,m)+cost-32*j-9*k-5*h;
                    if(!r)entry[g][q][d]=min(entry[g][q][d],v);
                    suffix[i][q][t][d]=min(suffix[i][q][t][d],v);
                    if(p>0)prefix[i][q][p][d]=min(prefix[i][q][p][d],v);
                }
            }
        }
    }
    for(int i=1;i<=hi;i++)for(int q=1;q<=i+2;q++)for(int d=24;d<D;d++){
        for(int t=1;t<=q;t++)suffix[i][q][t][d]=min(suffix[i][q][t][d],suffix[i][q][t-1][d]);
        for(int p=L-2;p>0;p--)prefix[i][q][p][d]=min(prefix[i][q][p][d],prefix[i][q][p+1][d]);
    }
}
bool allowed(const State &k,int f,int i,int){
    int d=k.dx+(k.mask==SJ?closed(k.run,k.mask):0),q=k.q.size();
    assert(q<=i+2 && i<=hi);
    if(Y==681 && q>10)return false;  // Positive control only.
    if(d>=D||f<suffix[i][q][q][d])return false;
    int stop=q;
    while(stop && lang.ok[Byte(k.q[stop-1])])stop--;
    if(f<suffix[i][q][q-stop][d])return false;
    if(!stop||hi-i>q+4)return true;
    int p=futureG.required(k.q,stop);
    return !p || (p<=hi-i && f>=prefix[i][q][p][d]);
}

// Forget synchronization first. Make a length-three rule into two
// binary rules, with an intermediate letter used only by this rule.
// Compute the maximum number of natives on any circular contraction.
struct Circle{
    static constexpr int W=420;
    struct Rule{int out,h;};
    vector<Rule> edge[W][256];
    bool root[256]{};
    void build(){
        bool one[W][W]{};
        for(int i=0;i<W;i++)one[i][i]=true;
        for(auto p:lang.rules)if(p->x.size()==1)one[Byte(p->x[0])][Byte(p->y[0])]=true;
        for(int k=128;k<256;k++)for(int i=128;i<256;i++)if(one[i][k])
            for(int j=128;j<256;j++)one[i][j]|=one[k][j];
        for(int r:lang.roots)for(int i=128;i<256;i++)root[i]|=one[i][r];
        auto add=[&](int a,int b,int y,int score){
            for(int i=128;i<W;i++)if(one[i][a])
                for(int j=128;j<256;j++)if(one[j][b])edge[i][j].push_back({y,score});
        };
        int z=256;
        for(auto p:lang.rules)if(p->x.size()>=2){
            int a=Byte(p->x[0]),b=Byte(p->x[1]),y=Byte(p->y[0]);
            if(p->x.size()==2)add(a,b,y,p->hanzi||kanji(*p));
            else{
                assert(p->x.size()==3 && z<W);
                add(a,b,z,0);add(z++,Byte(p->x[2]),y,0);
            }
        }
    }
    using Cell=vector<Rule>;
    Cell cells[L][L];
    int maximum(const string&q){
        int n=q.size(),answer=-1;
        for(int i=0;i<n;i++){
            auto &v=cells[i][1];
            v.clear();v.push_back({Byte(q[i]),0});
        }
        int score[W];
        fill(begin(score),end(score),-1);
        for(int w=2;w<=n;w++)for(int i=0;i<n;i++){
            auto &v=cells[i][w];v.clear();
            for(int j=1;j<w;j++){
                auto&left=cells[i][j];
                if(left.empty())continue;
                auto&right=cells[i+j>=n?i+j-n:i+j][w-j];
                for(auto b:right)if(b.out<256)for(auto a:left)for(auto z:edge[a.out][b.out]){
                    int h=a.h+b.h+z.h;
                    if(score[z.out]<0)v.push_back({z.out,h});
                    score[z.out]=max(score[z.out],h);
                }
            }
            for(auto &a:v){a.h=score[a.out];score[a.out]=-1;}
        }
        for(int i=0;i<n;i++)for(auto v:cells[i][n])if(v.out<256&&root[v.out])answer=max(answer,v.h);
        return answer;
    }
} circle;

// A tighter circular chart for the additional page-22 price slices.
// Check it against the original synchronized parser in controlsL().
struct Schedule{
    static constexpr int W=420;
    // Shortest unary paths precede each split. extra=0 records a pending
    // pair for a ternary rule, 1 a binary rule, 2 the ternary completion.
    struct Rule{int out,a,b,extra,loss;};
    vector<Rule> edge[W][256];
    int root[256];
    void build(){
        int one[W][W];
        for(int i=0;i<W;i++)for(int j=0;j<W;j++)one[i][j]=(i==j?0:INF);
        for(auto p:lang.rules)if(p->x.size()==1&&p->x!=p->y)one[Byte(p->x[0])][Byte(p->y[0])]=1;
        for(int k=128;k<256;k++)for(int i=128;i<256;i++)if(one[i][k]<INF)
            for(int j=128;j<256;j++)one[i][j]=min(one[i][j],one[i][k]+one[k][j]);
        fill(begin(root),end(root),INF);
        for(int r:lang.roots)for(int i=128;i<256;i++)root[i]=min(root[i],one[i][r]);
        auto add=[&](int a,int b,int y,int bonus,int loss){
            for(int i=128;i<W;i++)if(one[i][a]<INF)
                for(int j=128;j<256;j++)if(one[j][b]<INF)edge[i][j].push_back({y,one[i][a],one[j][b],bonus,loss});
        };
        int z=256;
        for(auto p:lang.rules)if(p->x.size()>=2){
            int a=Byte(p->x[0]),b=Byte(p->x[1]),y=Byte(p->y[0]);
            if(p->x.size()==2)add(a,b,y,1,!(p->hanzi||kanji(*p)));
            else{
                assert(p->x.size()==3 && z<W);
                add(a,b,z,0,0);add(z++,Byte(p->x[2]),y,2,2);
            }
        }
    }
    // d is the step count minus height. loss counts excess base
    // bytes from ineligible contractions. Neither includes the exit.
    struct Item{int out,h,d,loss;};
    using Cell=vector<Item>;
    Cell cells[L][L];
    int maximum(const string&q,int m,int lossLimit=L){
        // At least ceil((n-w)/2) contractions outside the current
        // interval, plus a terminal, must still fit in m steps.
        int n=q.size(),answer=-1;
        for(int i=0;i<n;i++){
            auto &v=cells[i][1];
            v.clear();v.push_back({Byte(q[i]),0,0,0});
        }
        for(int w=2;w<=n;w++)for(int i=0;i<n;i++){
            auto &v=cells[i][w];v.clear();
            int limit=m-(n-w+1)/2-1;
            for(int j=1;j<w;j++){
                auto&left=cells[i][j];
                if(left.empty())continue;
                // The right child's copy beyond the seam has height
                // one less and d one more. Pending pairs are left children.
                int wrap=i+j>=n;
                auto&right=cells[i+j-(wrap?n:0)][w-j];
                for(auto b:right)if(b.out<256)for(auto a:left)for(auto r:edge[a.out][b.out]){
                    int loss=a.loss+b.loss+r.loss;
                    if(loss>lossLimit)continue;
                    int h=max(a.h+r.a,b.h+r.b-wrap),d=a.d+b.d+wrap+r.extra*h;
                    h+=!!r.extra;
                    if(h+d>limit)continue;
                    // Each parent is monotone in all three coordinates.
                    bool accept=true;
                    for(size_t t=0;t<v.size();){
                        auto item=v[t];
                        if(item.out==r.out){
                            if(item.h<=h && item.d<=d && item.loss<=loss){accept=false;break;}
                            if(item.h>=h && item.d>=d && item.loss>=loss){
                                v[t]=v.back();v.pop_back();continue;
                            }
                        }
                        t++;
                    }
                    if(accept)v.push_back({r.out,h,d,loss});
                }
            }
        }
        for(int i=0;i<n;i++)for(auto v:cells[i][n])if(v.out<256 && v.h+v.d+root[v.out]+1<=m)
            answer=max(answer,n-1-v.loss);
        return answer;
    }
} schedule;

constexpr int weights[][129]={
#include "forward_l.inc"
};
int reducedCost(const int*p,const Edge&e){
    int z=p[128]-p[Byte(e.y[0])-128]-120*int(e.hanzi||kanji(e));
    for(Byte c:e.x)z+=p[c-128];
    assert(z>=0);
    return z;
}
// First cover of the known queue, with arbitrary overhang at the last letter.
struct Price{
    int unit[256],finalUnit[256],pair[256][256],terminal;
    void build(const int *p){
        fill(begin(unit),std::end(unit),INF);
        fill(begin(finalUnit),std::end(finalUnit),INF);
        for(auto &r:pair)fill(begin(r),std::end(r),INF);
        terminal=INF;
        for(auto&row:C[22])for(auto&e:row){
            int z=reducedCost(p,e);
            int a=Byte(e.x[0]);finalUnit[a]=min(finalUnit[a],z);
            if(e.x.size()==1)unit[a]=min(unit[a],z);
            else if(e.x.size()==2){
                int b=Byte(e.x[1]);pair[a][b]=min(pair[a][b],z);
                if(e.y[0]==e.x[1])terminal=min(terminal,z);
            }else assert(Byte(e.x[1])<161);
        }
    }
    int charge(const string&q){
        int e=q.size(),v=0,w=INF;
        for(int j=e-1;j>=0;j--){
            int a=Byte(q[j]);
            int cost=j==e-1?finalUnit[a]:min(unit[a]+v,pair[a][Byte(q[j+1])]+w);
            w=v;v=cost;
        }
        return v+(e>1?terminal:0);
    }
};
Price costs[size(weights)];

// Group the first-pass words by their use in the second pass.
// Prefix entries allow either pass to overhang the known input at its end.
struct LayerTwo {
    static constexpr int count=10;
    static_assert(count<=size(weights));
    using Values=array<int,count>;
    struct Node{
        int child[94]{};
        Values complete,partial;
        Node(){complete.fill(INF);partial.fill(INF);}
    };
    vector<Node> trie{Node{}};
    static void update(Values& dest,const Values& src){
        for(int i=0;i<count;i++)dest[i]=min(dest[i],src[i]);
    }
    static Values add(const Values &a,const Values& b){
        Values c;
        for(int i=0;i<count;i++)c[i]=a[i]+b[i];
        return c;
    }
    void collect(const string&left,const Edge&e,const Values&v,bool allowComplete){
        int k=0;
        for(Byte c:left){
            int t=trie[k].child[c-161];
            if(!t){trie[k].child[c-161]=t=trie.size();trie.emplace_back();}
            k=t;
        }
        for(Byte c:e.x){
            if(!high(c))return;
            int t=trie[k].child[c-161];
            if(!t){trie[k].child[c-161]=t=trie.size();trie.emplace_back();}
            k=t;
            update(trie[k].partial,v);
        }
        if(allowComplete)update(trie[k].complete,v);
    }
    void build(){
        vector<pair<const Edge*,Values>> rev[256];
        auto value=[](const Edge&e){
            Values v;
            for(int i=0;i<count;i++){
                v[i]=reducedCost(weights[i],e);
            }
            return v;
        };
        for(auto& row:C[22])for(auto&e:row)rev[Byte(e.y[0])].push_back({&e,value(e)});
        for(auto& row:C[22])for(auto&e:row){
            auto descend=[&](auto&self,int j,const string&s,const Values&v)->void{
                for(auto&[a,u]:rev[Byte(e.x[j])]){
                    auto next=add(v,u);
                    collect(s,*a,next,j+1==int(e.x.size()));
                    if(j+1<int(e.x.size())&&all_of(a->x.begin(),a->x.end(),high))
                        self(self,j+1,s+a->x,next);
                }
            };
            descend(descend,0,"",value(e));
        }

    }
    Values charge(const string&q){
        int n=q.size();
        assert(all_of(q.begin(),q.end(),high));
        Values cost[L];
        const auto *x=(const Byte*)q.data();
        cost[n].fill(0);
        for(int i=n-1;i>=0;i--){
            cost[i].fill(INF);
            int k=0;
            for(int j=i;j<n;j++){
                k=trie[k].child[x[j]-161];
                if(!k)break;
                if(j==n-1)update(cost[i],trie[k].partial);
                else update(cost[i],add(trie[k].complete,cost[j+1]));
            }
        }
        // The first covering step can have consumed zero, one or two
        // new outputs. Charge up to two complete initial words alone.
        // Each has at most two original letters. Update low indices first
        // to read the preceding round from strictly greater positions.
        for(int a=1;a<=2;a++)for(int i=0;i+a<n&&i<=2*(2-a);i++){
            for(int j=0;j<count;j++){
                int w=costs[j].unit[x[i]]+cost[i+1][j];
                if(i+2<n)w=min(w,costs[j].pair[x[i]][x[i+1]]+cost[i+2][j]);
                cost[i][j]=min(cost[i][j],w);
            }
        }
        return cost[0];
    }
} second;

void checkPrices(){
    if(page!=22)return;
    int i=0;
    for(auto &v:weights){
        for(int x:v)assert(abs(x)<=1000);
        assert(v[128]>=0);
        costs[i++].build(v);
    }
    second.build();
}
bool eligible(const string&q,int g,int d,int f,int m,int done){
    if(page!=22)return true;
    int initial[size(weights)],index=0;
    for(auto &v:weights){
        int score=m*v[128];
        for(Byte c:q)score+=v[c-128];
        initial[index++]=score;
        if(score<0 || f<tail[g][min(L-1,score/120)][d])return false;
    }
    if(!done)for(unsigned i=0;i<size(weights);i++){
        int score=initial[i]-costs[i].charge(q);
        if(score<0 || f<tail[g][min(L-1,score/120)][d])return false;
    }
    if(!done&&q.size()>1){
        auto charge=second.charge(q);
        for(int i=0;i<LayerTwo::count;i++){
            // From six initial high bytes the second pass also
            // leaves at least one step for the terminal.
            int score=initial[i]-charge[i]-(fastChart() && q.size()>=6?costs[i].terminal:0);
            if(score<0 || f<tail[g][min(L-1,score/120)][d])return false;
        }
    }
    return true;
}

void controlsL(){
    vector<pair<string,int>> reverse[256];
    unordered_map<string,int> cur;
    for(auto& row:C[22])for(auto&e:row){
        reverse[Byte(e.y[0])].push_back({e.x,e.hanzi||kanji(e)});
        if(e.x.size()==2&&e.x[1]==e.y[0])cur[e.x.substr(0,1)]=0;
    }
    long long hits=0;
    for(int m=1;m<=10;m++){
        unordered_map<string,int> next;
        for(auto &[q,h]:cur){
            if(all_of(q.begin(),q.end(),high)){
                hits++;
                int upper=schedule.maximum(q,m);
                assert(upper>=h && upper==int(q.size())-parsers[22].minimum(q,m));
                assert(schedule.maximum(q,m,int(q.size())-1-upper)==upper);
                auto test=second.charge(q);
                for(int i=0;i<int(size(weights));i++){
                    auto &p=weights[i];
                    int v=m*p[128]-120*h;
                    for(Byte c:q)v+=p[c-128];
                    assert(costs[i].charge(q)<=v);
                    if(i<LayerTwo::count&&q.size()>1)
                        assert(test[i]+(q.size()>=6?costs[i].terminal:0)<=v);
                }
            }
            if(m<10)for(auto &[x,g]:reverse[Byte(q.back())]){
                int &a=next[x+q.substr(0,q.size()-1)];
                a=max(a,h+g);
            }
        }
        cur.swap(next);
    }
    assert(hits==67121);
    cout<<"Controls "<<hits<<endl;
}

long long states=0,candidates=0,relaxed=0,walk=0,contacts=0;
void finish(const Layer& seeds,int g){
    auto keep=[&](const State &k,int f,int done){
        int q=k.q.size(),d=k.dx;
        if(d>=D || f<tail[g][q-1][d])return false;
        int need=q-pairs.price(page,1,k.q);
        if(need<0 || f<tail[g][need][d] || done+pairs.price(page,0,k.q)>last[g])return false;
        int demand=X-Z+d-f+8*((X+104-Y-3*(g+1)+d+23)/24);
        if(demand>0 && demand>credit(page,k.q))return false;
        if(!eligible(k.q,g,d,f,last[g]-done,done))return false;
        if(!done){
            candidates++;
            int available;
            if(fastChart()){
                // A terminal always accounts for one non-native byte.
                int loss=0;
                while(loss<q && f>=tail[g][q-1-loss][d])loss++;
                available=schedule.maximum(k.q,last[g],loss-1);
            }else available=circle.maximum(k.q);
            if(available<0 || f<tail[g][available][d])return false;
            relaxed++;
        }
        int count=q-parsers[page].minimum(k.q,last[g]-done);
        return count>=0 && f>=tail[g][count][d];
    };
    Layer cur;
    for(auto &[k,f]:seeds){
        int d=k.dx+(k.mask==SJ?closed(k.run,k.mask):0);
        if(d>=D || f<entry[g][k.q.size()][d])continue;
        if(any_of(k.q.begin(),k.q.end(),[](Byte c){return !lang.ok[c];}))continue;
        if(keep(k,f,0))cur.emplace(k,f);
    }
    for(int m=1;!cur.empty() && m<=last[g];m++){
        walk+=cur.size();
        Layer next,done;
        for(auto &[k,f]:cur)for(auto &e:C[page][Byte(k.q.front())]){
            bool end=k.q.size()+1==e.x.size();
            put(end?done:next,k,f,e,2,end);
        }
        for(auto &[k,f]:done){
            int d=k.dx+closed(k.run,k.mask);
            for(int t=m;t<=last[g];t++){
                if(exactPrice && 133+13*g+8*t!=Y)continue;
                for(int prefixRun=0;prefixRun<=int(asciiPrice && t>m);prefixRun++){
                    int j=max(0,t-m-1-prefixRun);
                    auto end=offsets(g,t);
                    int cost=max(end.lower,d+24*j-maxD(g,t));
                    if(cost<=end.upper && f+32*j>=minF(g,t)+cost){
                        contacts++;
                        cout<<"Contact "<<g<<" "<<m<<" "<<t<<" "<<d<<" "<<f<<endl;
                    }
                }
            }
        }
        erase_if(next,[&](auto &p){return !keep(p.first,p.second,m);});
        cur.swap(next);
    }
}

int main(int argc,char**argv){
    assert(argc==9 || argc==10);
    exactPrice=argc==10 && string(argv[9])=="exact";
    asciiPrice=argc==10 && string(argv[9])=="ascii";
    assert(argc==9 || exactPrice || asciiPrice);
    Y=stoi(argv[1]);page=stoi(argv[2]);lo=stoi(argv[3]);hi=stoi(argv[4]);
    int part=stoi(argv[5]),parts=stoi(argv[6]);
    assert(0<=part && part<parts && 15<=lo && lo<=hi && hi<=31);
    assert(0<Y && (Y<=680 || (Y==681 && page==22 && lo==28 && hi==28)));
    if(asciiPrice)assert(Y==680 && hi<=29);
    wordLimit=(Y-133-13*lo-8*int(asciiPrice))/8;
    assert(wordLimit<=M);
    if(exactPrice)assert(page==22 && lo==hi && Y>=669 && 133+13*lo+8*wordLimit==Y);
    read();gIndex.index();
    pairs.load(argv[7]);readpot(argv[8]);
    parsers[page].build(C[page]);
    lang.build();futureG.build();
    if(fastChart() || Y==681)schedule.build();
    if(!fastChart())circle.build();
    ceilings();prepare();checkPrices();
    if(exactPrice)assert(last[lo]==wordLimit && wordLimit>=18);
    if(Y==681)controlsL();
    Layer cur;
    cur[{decode("a1a4"),1<<24,24,0,2}]=32;
    for(int g=1;!cur.empty() && g<=hi;g++){
        Layer next;
        if(fastChart()){
            // Reuse released storage when generating the next frontier.
            next.reserve(cur.size()*2);
            for(auto it=cur.begin();it!=cur.end();){
                auto &[k,f]=*it;
                gIndex.visit(k.q,[&](auto &e){put(next,k,f,e,2,false,g);});
                it=cur.erase(it);
            }
        }else{
            next.reserve(cur.size());
            for(auto &[k,f]:cur)gIndex.visit(k.q,[&](auto &e){
                put(next,k,f,e,2,false,g);
            });
            cur.clear();
        }
        if(g==15 && parts>1)erase_if(next,[&](auto &p){
            unsigned hash=0;
            for(Byte c:p.first.q)hash=hash*257u+c;
            return int(hash%unsigned(parts))!=part;
        });
        states+=next.size();
        if(last[g]){
            if(Y==681)erase_if(next,[](auto &p){static const string q=decode("a1d3a1aea1c0a1eca1c2");return p.first.q!=q;});
            finish(next,g);
        }
        cur.swap(next);
    }
    cout<<"Counts "<<states<<" "<<candidates<<" "<<relaxed<<" "<<walk<<" "<<contacts<<endl;
}
