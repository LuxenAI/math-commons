// A declared UTF-8 run, arbitrary Hanzi runs and a singleton page.
// See FORWARD_L_RUNS.md.
#include "runs_base.inc"

// Keep the largest affordable Hanzi length for each discount.
int limit[D];
void profiles(){
    int total=0;
    for(int b=0;b<=V;b++)for(int s=(b+2)/3;s<=b/2;s++)
    for(int g=2;g<=31;g++)for(int m=1;104+8*(b+m)+13*(1+g)<=Y;m++){
        int a=Y-104-8*(b+m)-13*(1+g);
        int pay=a<18?8*(a/8):a;
        int w=pay?pay+12*(b>2*s || !b):0;
        int n=b+2+2*g+m,t=s+1+g+m,budget=8*n+24*t-X+w;
        // The all-Byte copy needs no extra 12. If U was wholly
        // aligned and no ASCII fits, at least two virtual bytes
        // there must correspond to a single opening.
        if(8*n+24*t+pay-24*(!b&&!pay)<X)continue;
        if(budget<0 || w+8*n+15*(n-t-1)<4*X-3*Z)continue;
        assert(g>=2 && budget<D && b-s+1+g<L && m<=M && b<=16);
        counts[b][s].push_back({g,m,budget,X-Z+8*t});
        total++;
    }
    assert(total==286);
}

// At this cut i+1 Hanzi words have been processed. Before the first
// dot require a remaining non-native cell and allow zero lead.
short needS[H][L][L][D];
int alone[256],joint[256][256];
void complete(Table &dest,Profile p,int i,int maxq,bool all=false,bool pre=false){
    auto [g,m,budget,gap]=p;
    int r=g-i;
    for(int q=pre?0:1;q<=maxq;q++)
    for(int e=max(1,q-r);e<=min(q+r,2*m-1);e++){
        int u=r-abs(q-e);
        if(pre)u=min(u,r-1);  // A dot is still mandatory.
        int w=min(upper[e>2*g+2][m][e],e-(e>=2*g+2?3:1));
        for(int d=0;d<=budget;d++)for(int j=0;24*j+d<=budget;j++){
            int k=min(w+u,(budget-d-24*j)/3);
            int h=min({w+u-k,(r+m+j)/2,(r+j+1)/2+w});
            // At U exit an inherited mixed page-20 block can continue.
            // Only after a dot can we apply the adjacency limits to h.
            if(pre)h=w+u-k;
            int z=gap+d-8*j-6*k-5*h;
            dest[q][d]=min(dest[q][d],z);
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
    memset(needS,0x3f,sizeof(needS));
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
    for(int i=0;i<H;i++)for(int q=1;q<L;q++)for(int t=1;t<=q;t++)
      for(int d=0;d<D;d++){
        auto& a=needS[i][q][t][d];
        a=min(a,needS[i][q][t-1][d]);
      }
}


// Ignore the bytes appended after this cut. Permit a partial G word
// at the end of the queue, followed immediately by a mark.
struct Distance{
    struct Node{int next[128]{};bool terminal=false;};
    vector<Node> trie{Node()};
    void build(){
        for(auto& row:G)for(auto& e:row){
            int i=0;
            for(Byte c:e.x){
                auto& child=trie[i].next[c-128];
                if(!child)child=trie.size();
                i=child;
                if(i==int(trie.size()))trie.emplace_back();
            }
            trie[i].terminal=true;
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

bool allowed(const State&k,int f,int i,int t){
    if(!k.phase)return true;
    i--;
    assert(!t && i>=0 && i<H && k.q.size()<L);
    int d=k.dx+(k.mask==SJ?closed(k.run,k.mask):0);
    if(d>=D)return false;
    if(k.phase==1)return f>=before[i+1][k.q.size()][d] &&
                         i+1+distanceTo.mark(k.q)<=limit[d];
    int q=k.q.size();
    if(!q||f<needG[i][q][d])return false;
    int mask=alone[Byte(k.q.back())],stop=q;
    while(mask && stop){
        stop--;
        if(stop)mask&=joint[Byte(k.q[stop-1])][Byte(k.q[stop])];
    }
    return f>=needS[i][q][q-stop][d];
}

#include "runs_price.inc"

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
          }else{
             gIndex.visit(k.q,expand);
             sIndex.visit(k.q,[&](const Edge&e){if(e.dot)expand(e);});
          }
       }
       if(last[i-1])for(auto& [k,f]:next)if(k.phase==3)for(int p=3;p<=24;p++)
           if(!C[p][Byte(k.q.front())].empty() && possible(k,f,i-1,p))accepted++;
       cur.swap(next);
    }
}
Layer work[V+1][T+1];
void search(){
    work[0][0][{"",0,0,0,0}]=0;
    for(int v=0;v<=16;v++)for(int t=(v+2)/3;t<=v/2;t++){
        auto &cur=work[v][t];
        ts[0]+=cur.size();
        if(v+2<=16)for(auto& [k,f]:cur){
            auto take=[&](const Edge&e){
                int r=v+e.y.size();
                if(r<=16)put(work[r][t+1],k,f,e,0,false);
            };
            if(!v)for(auto &row:U)for(auto&e:row)take(e);
            else uIndex.visit(k.q,take);
        }
        searchG(cur,v,t);
        Layer().swap(cur);
    }
    cout<<ts[0]<<" "<<ts[1]<<" "<<ts[3]<<" "<<parses<<" "<<accepted<<endl;
    assert(!accepted);
}

void controls(const string& file){
    // The relaxed automaton allows the two-run control. Give it
    // the exact 681-bit profile before applying the extra opening.
    int old=Y;
    Y=681;
    auto saved=counts[2][1];
    counts[2][1]={{28,23,79,X-Z+8*53}};
    prepareG(2,1);
    ifstream in(file);
    Layer cur;
    cur[{"",0,0,0,0}]=0;
    for(int i=0;i<30;i++){
        string a,z;
        in>>a>>z;
        assert(in);
        auto x=decode(a),y=decode(z);
        auto& group=i==0?U:i==1?S:G;
        Layer next;
        for(auto&e:group[Byte(x[0])])if(e.x==x && e.y==y)
            for(auto&[k,f]:cur)put(next,k,f,e,i?3:0,false,i);
        assert(next.size()==1);
        cur.swap(next);
        if(!i){
            auto& [k,f]=*cur.begin();
            assert(f>=before[0][k.q.size()][k.dx]);
        }
    }
    auto&[k,f]=*cur.begin();
    assert(k.q==decode("a1d3a1aea1c0a1eca1c2"));
    assert(possible(k,f,28,22) && parses==1);
    parses=0;
    counts[2][1]=saved;
    Y=old;
}

int main(int argc,char**argv){
    assert(argc==5);
    Y=657;
    read();
    pairs.load(argv[1]);
    for(int p=3;p<=24;p++)assert(pairs.value[p][1][161][164][0]>=3);
    ifstream in(argv[2]);
    for(auto& a:upper)for(auto& b:a)for(int &c:b){
        in>>c;
        assert(in && c>=0 && c<L);
    }
    readpot(argv[3]);
    page=22;
    lang.build();schedule.build();checkPrices();
    for(int p=3;p<=24;p++)parsers[p].build(C[p]);
    uIndex.index();gIndex.index();sIndex.index();
    profiles();pairSet();prepareZero();distanceTo.build();
    controls(argv[4]);
    search();
}
