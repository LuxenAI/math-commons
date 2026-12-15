// Arbitrary shared cells before a dot at 10-L. See FORWARD_L_PREFIX.md.
#include "prefix_base.inc"

void profiles(){
    int total=0;
    for(int b=10;b<=V;b++)for(int s=(b+2)/3;s<=b/2;s++)
    for(int g=2;g<=31;g++)for(int m=1;104+8*(b+m)+13*(1+g)<=Y;m++){
        int a=Y-104-8*(b+m)-13*(1+g);
        int w=a>=8?a+12*(b>2*s):0;
        int n=b+2+2*g+m,t=s+1+g+m,budget=8*n+24*t-X+w;
        if(budget<0 || w+8*n+15*(n-t-1)<4*X-3*Z)continue;
        assert(g>=2 && budget<D && b-s+1+g<L && m<=45);
        counts[b][s].push_back({g,m,budget,X-Z+8*t});
        total++;
    }
    assert(total==1849);
}

// i = -1 is the cut before S. For all later calls i+1 cells
// have already been processed, at least one of them a dot.
short needS[H][L][L][D];
int alone[256],joint[256][256];
void complete(Table &dest,Profile p,int i,int maxq,bool all=false){
    auto [g,m,budget,gap]=p;
    int r=g-i;
    for(int q=1;q<=maxq;q++)
    for(int e=max(1,q-r);e<=min(q+r,2*m-1);e++){
        int u=r-abs(q-e);
        if(i<0)u=min(u,r-1);  // A dot is still mandatory.
        int w=min(m>M?e:upper[e>2*g+2][m][e],e-(e>=2*g?3:1));
        for(int d=0;d<=budget;d++)for(int j=0;24*j+d<=budget;j++){
            int k=min(w+u,(budget-d-24*j)/3);
            int h=min({w+u-k,(r+m+j)/2,(r+j+1)/2+w});
            // At U exit an inherited mixed page-20 block can continue.
            // Only after a dot can we apply the adjacency limits to h.
            if(i<0)h=w+u-k;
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
vector<Line> prior[V+1][T+1][L],direct[V+1][T+1][L];
void prepareU(){
    Line sentinel;sentinel.fill(missing);
    for(int b=bmin;b<=bmax;b++)for(int s=(b+2)/3;s<=b/2;s++){
        auto& cut=after[b][s];
        for(auto &row:cut)row.fill(missing);
        if(counts[b][s].empty())continue;
        for(auto p:counts[b][s])complete(cut,p,-1,b-s);
        for(int front=5;front<=b-s;front++){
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
                    int w=min(s-t,b-v-(s-t)-(front-q));
                    if(w<0)continue;
                    // Zero-based position at which the base starts S.
                    int pos=b-v+q-front;
                    auto& a=(pos<q?direct:prior)[v][t][q];
                    if(a.empty())a.resize(pos<q?q:bmax-v+1,sentinel);
                    auto& row=a.at(pos);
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
#include "prefix_pre.inc"

// Only a prefix of the last base word is required if known bytes run out.
struct FirstS{
    struct Node{int next[128]{};bool plain=false,dot=false;};
    vector<Node> tree{Node()};
    void build(){
        for(auto& row:S)for(auto&e:row){
            int i=0;
            for(Byte c:e.x){
                auto& child=tree[i].next[c-128];
                if(!child)child=tree.size();
                i=child;
                if(i==int(tree.size()))tree.emplace_back();
            }
            tree[i].plain|=!e.dot;
            tree[i].dot|=e.dot;
        }
    }
    bool can(const string &q,int i,int n)const{
        if(i==int(q.size()))return true;
        int node=0;
        for(int j=i;j<int(q.size());j++){
            node=tree[node].next[Byte(q[j])-128];
            if(!node)return false;
            if(n && tree[node].dot)return true;
            if(tree[node].plain && can(q,j+1,n+1))return true;
        }
        return true;
    }
} firstS;

// Lower bound the offset of a possible first, unmarked S word.
// At the right boundary the last U base word may overhang the input.
struct Emit{
    struct Node{int next[128]{};int emit=99,cost=99,end=99;};
    vector<Node> tree{Node()};
    size_t locate(const string &q)const{
        for(size_t p=0;p<q.size();p++)if(firstS.can(q,p,0))return p;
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
                tree[i].end=min({tree[i].end,pos,n});
            }
            tree[i].cost=min(tree[i].cost,n);
            tree[i].emit=min(tree[i].emit,pos);
        }
    }
    int first(const string&q)const{
        int n=q.size(),d[L];
        d[n]=0;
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

bool fits(const State &k,int v,int t,int f){
    int q=k.q.size(),d=k.dx;
    auto &a=direct[v][t][q];
    for(int i=0;i<int(a.size());i++)if(f>=a[i][d] && firstS.can(k.q,i,0))return true;
    auto &b=prior[v][t][q];
    if(b.size()<=size_t(q) || f<b[q][d])return false;
    size_t offset=emit.first(k.q);
    return offset<b.size() && f>=b[offset][d];
}
#include "prefix_price.inc"

long long totalS=0,marks=0;
void merge(Layer&into,const Layer&from){
    for(auto&[k,f]:from){
        auto [it,inserted]=into.try_emplace(k,f);
        if(!inserted)it->second=max(it->second,f);
    }
}
void searchG(Layer&cur,int b,int s){
    prepareG(b,s);
    // At depth i, cur has consumed i shared cells and gc has
    // consumed i+1 cells in S followed by G. Try a dot next
    // both as the end of S and as an interior shared cell.
    int maxDepth=0;
    for(auto p:counts[b][s])maxDepth=max(maxDepth,p.g);
    Layer gc;
    for(int i=1;i<=maxDepth;i++){
       Layer more,both,nextg;
       for(auto& [k,f]:cur){
          sIndex.visit(k.q,[&](const Edge&e){
              if(e.dot)put(both,k,f,e,3,false,i,0);
              else if(i<maxDepth && k.dx<D)put(more,k,f,e,2,false);
          });
       }
       totalS+=more.size();
       marks+=both.size();
       merge(more,both);cur.swap(more);
       merge(gc,both);
       while(!gc.empty()){
          auto node=gc.extract(gc.begin());
          gIndex.visit(node.key().q,[&](const Edge&e){
              put(nextg,node.key(),node.mapped(),e,3,false,i+1,0);
          });
       }
       states+=nextg.size();
       if(last[i+1])for(auto& [k,f]:nextg)for(int p=3;p<=24;p++)
           if(!C[p][Byte(k.q.front())].empty() && possible(k,f,i+1,p))accepted++;
       gc.swap(nextg);
    }
}

Layer work[V+1][T+1];
void search(){
    work[0][0][{"",0,0,0,0}]=0;
    long long visited=0,arrivals=0;
    for(int v=0;v<=bmax;v++)for(int t=(v+2)/3;t<=v/2;t++){
        auto &cur=work[v][t];
        visited+=cur.size();
        Layer done;
        while(!cur.empty()){
            auto node=cur.extract(cur.begin());
            auto& k=node.key();
            int f=node.mapped();
            if(v>=bmin && !counts[v][t].empty() && k.q.size()>=5 &&
               k.dx<D && f>=after[v][t][k.q.size()][k.dx]){
                sIndex.visit(k.q,[&](const Edge&e){
                    if(!e.dot)put(done,k,f,e,2,false);
                });
            }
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
        if(!done.empty())searchG(done,v,t);
    }
    cout<<visited<<" "<<arrivals<<" "<<totalS<<" "<<marks<<" "<<states<<" "<<parses<<" "<<accepted<<endl;
    assert(!accepted);
}

void local(){
    Layer cur;
    cur[{"",0,0,0,0}]=0;
    prepareG(10,5);
    int i=0;
    for(auto [a,b]:vector<pair<string,string>>{
        {"d8","d8b7"},{"b7","c2b7"},{"c2","d8a2"},{"b7","c2b7"},
        {"d8","d8b8"},{"a2","a1af"},{"c2b7","a1a4"}}){
        i++;
        auto x=decode(a),y=decode(b);
        Layer next;
        auto& group=i<=5?U:S;
        for(auto&e:group[Byte(x[0])])if(e.x==x && e.y==y){
            for(auto&[k,f]:cur){
                if(i<=5)put(next,k,f,e,0,false,2*i,i);
                else if(i==6)put(next,k,f,e,2,false);
                else put(next,k,f,e,3,false,1);
            }
        }
        assert(next.size()==1);
        cur.swap(next);
        auto &[k,f]=*cur.begin();
        if(i==5){
            assert(k.q==decode("a2c2b7d8b8") && k.dx==72 && f==96);
            assert(f>=after[10][5][5][k.dx]);
        }
        if(i==7)assert(k.q==decode("d8b8a1afa1a4") && k.dx==72 && f==96);
    }
}

int main(int argc,char**argv){
    assert(argc==8);
    Y=683;
    read();
    pairs.load(argv[1]);
    for(int p=3;p<=24;p++)assert(pairs.value[p][1][161][164][0]>=3);
    ifstream in(argv[2]);
    for(auto& a:upper)for(auto& b:a)for(int &c:b){
        in>>c;
        assert(in && c>=0 && c<L);
    }
    readpot(argv[3]);
    bmin=stoi(argv[4]);bmax=stoi(argv[5]);part=stoi(argv[6]);parts=stoi(argv[7]);
    assert(10<=bmin && bmin<=bmax && bmax<=V && 0<=part && part<parts);
    assert(parts==1 || bmin>=15);
    page=22;
    lang.build();schedule.build();checkPrices();
    for(int p=3;p<=24;p++)parsers[p].build(C[p]);
    uIndex.index();gIndex.index();sIndex.index();
    profiles();pairSet();firstS.build();emit.build();prepareU();

    if(bmin==10)local();
    search();
}
