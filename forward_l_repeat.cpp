// A departure before the last ط. See FORWARD_L_REPEAT.md.
// The generated header contains the same primitives as forward_l.cpp.
#include "forward_l_base.inc"

constexpr int V=29,T=14,L=32,D=128,H=29,missing=30000;
const string arabic=decode("d8b7");
using Table=array<array<int,D>,L>;
Table after[V+1][T+1],needG[H],entry[H],tail[H];
short prior[V-15][V+1][T+1][L][D];
int last[H],extraHeader;
struct Profile{int g,m,budget,gap;};
vector<Profile> counts[V+1][T+1];
long long states,parses,accepted;

void profiles(){
    int total=0;
    for(int b=16;b<=V;b++)for(int s=(b+3)/3;s<=b/2;s++)
    for(int g=1;g<=16;g++)for(int m=1;104+8*(b+m)+13*(1+g)<=680;m++){
        int a=680-104-8*(b+m)-13*(1+g);
        int w=a>=8?a+12*(b>2*s):0;
        int n=b+2+2*g+m,t=s+1+g+m,budget=8*n+24*t-X+w;
        if(budget<24 || w+8*n+15*(n-t-1)<4*X-3*Z)continue;
        assert(budget<D && b-s+1+g<L && m<=43);
        counts[b][s].push_back({g,m,budget,X-Z+8*t});
        total++;
    }
    assert(total==390);
}

// At a G cut after i cells, lower-bound the necessary accumulated
// middle credit for each (lead, narrow discount). i=0 is the dot cut.
void complete(Table &dest,Profile p,int i,int maxq){
    auto [g,m,budget,gap]=p;
    int r=g-i;
    for(int q=i?1:8;q<=maxq;q++)
    for(int e=max(1,q-r);e<=min(q+r,2*m-1);e++){
        int w=e-(e>=2*g+2?3:1),u=r-abs(q-e);
        for(int d=24;d<=budget;d++)for(int j=0;24*j+d<=budget;j++){
            int k=min(w+u,(budget-d-24*j)/3);
            int h=min({w+u-k,(r+m+j)/2,(r+j+1)/2+w});
            dest[q][d]=min(dest[q][d],gap+d-8*j-6*k-5*h);
        }
    }
}

// Minimize over possible final U sizes, leads and credits. The first
// index of prior is a lower limit on the final number of U bytes.
void prepareU(){
    for(auto& a:prior)for(auto& b:a)for(auto& c:b)for(auto& d:c)
        fill(begin(d),end(d),missing);
    for(int b=16;b<=V;b++)for(int s=(b+3)/3;s<=b/2;s++){
        auto& cut=after[b][s];
        for(auto &row:cut)row.fill(missing);
        for(auto p:counts[b][s])complete(cut,p,0,b-s+1);
        for(int front=8;front<=b-s+1;front++){
            int need[T+1][D];
            for(int w=0;w<=T;w++)for(int d=0;d<D;d++){
                int least=missing;
                for(int j=1;d+24*j<D;j++)for(int k=0;k<=w && d+24*j+3*k<D;k++){
                    int f=cut[front][d+24*j+3*k];
                    if(f<missing)least=min(least,f-32*j-5*w-4*k);
                }
                need[w][d]=least;
            }
            for(int t=1;t<s;t++)for(int v=2*t;v<=min(3*t,b-2*(s-t));v++){
                if(b-v>3*(s-t)-1)continue;
                for(int q=1;q<=min(v-t,front);q++){
                    int w=min(s-t-1,b-v-(s-t)+1-(front-q));
                    if(w<0)continue;
                    auto& row=prior[b-16][v][t][q];
                    for(int d=0;d<D;d++)row[d]=min<int>(row[d],need[w][d]);
                }
            }
        }
    }
    for(int b=V-1;b>=16;b--)for(int v=2;v<b;v++)for(int t=1;t<=v/2;t++)
    for(int q=1;q<=v-t;q++)for(int d=0;d<D;d++){
        auto& x=prior[b-16][v][t][q][d];
        x=min(x,prior[b-15][v][t][q][d]);
    }
}

void prepareG(int b,int s){
    extraHeader=12*(b>2*s);
    for(auto p:{needG,entry,tail})for(int i=0;i<H;i++)for(auto&row:p[i])row.fill(missing);
    fill(begin(last),end(last),0);
    for(auto p:counts[b][s]){
        auto [g,m,budget,gap]=p;
        last[g]=max(last[g],m);
        for(int d=24;d<=budget;d++)for(int w=0;w<L;w++){
            int j=(budget-d)/24,k=min(w,(budget-d)%24/3);
            tail[g][w][d]=min(tail[g][w][d],gap+d-8*j-5*w-k);
        }
        for(int i=1;i<=g;i++)complete(needG[i],p,i,b-s+1+i);
        complete(entry[g],p,g,b-s+1+g);
    }
}

bool allowed(const State &k,int f,int i,int t){
    int q=k.q.size(),d=k.dx;
    assert(q>0 && q<L);
    if(d>=D)return false;
    if(k.phase==3)return i<H && f>=needG[i][q][d];
    assert(i<=V-2 && t<=T);
    auto p=k.q.find(arabic);
    int b=max(16,i+(p==string::npos?q+3:int(p)+2));
    return b<=V && f>=prior[b-16][i][t][q][d];
}

bool possible(const State &k,int f,int g,int p){
    int n=k.q.size(),d=k.dx;
    if(f<entry[g][n][d] || f<tail[g][n-1][d])return false;
    int w=n-pairs.price(p,1,k.q);
    if(w<0 || f<tail[g][w][d] || pairs.price(p,0,k.q)>last[g])return false;
    int need=X-Z+d-f+8*((X+104-Y-3*(g+1)+d+23-extraHeader)/24);
    if(need>0 && need>credit(p,k.q))return false;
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
    for(int v=0;v<=V-2;v++)for(int t=(v+2)/3;t<=v/2;t++){
        auto &cur=work[v][t];
        visited+=cur.size();
        Layer next,done;
        while(!cur.empty()){
            auto node=cur.extract(cur.begin());
            const auto& k=node.key();
            int f=node.mapped();
            auto take=[&](const Edge&e){
                if(v+2>=16 && e.y==arabic && k.q.starts_with(arabic))
                    put(next,k,f,e,1,false);
                int r=v+e.y.size();
                if(r<=V-2)put(work[r][t+1],k,f,e,0,false,r,t+1);
            };
            if(!v)for(auto &row:U)for(auto&e:row)take(e);
            else uIndex.visit(k.q,take);
        }
        Layer().swap(cur);
        for(auto&[k,f]:next)for(auto &e:S[Byte(k.q.front())])if(e.dot)
            put(done,k,f,e,2,false);
        arrivals+=done.size();
        erase_if(done,[&](auto &item){
            auto& k=item.first;
            int q=k.q.size(),d=k.dx;
            assert(q>=8 && q<=v+2-(t+1)+1 && d>=24);
            return d>=D || item.second<after[v+2][t+1][q][d];
        });
        kept+=done.size();
        if(!done.empty())searchG(done,v+2,t+1);
    }
    cout<<"U states "<<visited<<" dot arrivals "<<arrivals<<" retained "<<kept<<endl;
    cout<<"G states "<<states<<" C parses "<<parses<<" accepted "<<accepted<<endl;
    assert(accepted==0);
}

// Reconstruct both 16-byte local examples, and follow the exact 681
// witness through its 28 G words. Only controls read these fixed paths.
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
    for(int ok:{0,1}){
        start();
        for(int i=1;i<=7;i++)step(U,0,ok?2*i:0,i);
        step(U,1);step(S,2);
        auto& [k,f]=*cur.begin();
        assert(k.q==decode(ok?"c48bd195d8b7a1a4":"c2a2c2a0d8b7a1a4"));
        assert(k.dx==(ok?24:120) && f==(ok?32:160));
        assert((f>=after[16][8][8][k.dx])==bool(ok));
    }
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
    cout<<"Controls U 120 rejected, 24 retained, 681 witness passes G and C"<<endl;
}

int main(int argc,char**argv){
    assert(argc==4);
    Y=680;
    read();uIndex.index();gIndex.index();
    pairs.load(argv[1]);readpot(argv[2]);
    for(int p=3;p<=24;p++){
        assert(pairs.value[p][1][161][164][0]>=3);
        parsers[p].build(C[p]);
    }
    profiles();
    prepareU();
    controls(argv[3]);
    search();
}
