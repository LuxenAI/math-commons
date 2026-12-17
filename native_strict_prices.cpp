// Exact price sweeps on the strict repeat cover at completed lead three.
#include <algorithm>
#include <cassert>
#include <cstdint>
#include <deque>
#include <fstream>
#include <iostream>
#include <sstream>
#include <string>
#include <unordered_map>
#include <vector>
#ifdef NDEBUG
#error The verifier needs assertions
#endif

using namespace std;
using Key=uint64_t;
using Index=uint32_t;
constexpr Key mask=(Key(1)<<48)-1;
struct Label {Index at; int page,mode;};
struct Edge {Index to; int cost;};
struct Rule {Key add; int page,mode;};
struct Mix {
    size_t operator()(Key x)const{
        x=(x^(x>>30))*0xbf58476d1ce4e5b9ULL;
        x=(x^(x>>27))*0x94d049bb133111ebULL;
        return x^(x>>31);
    }
};
vector<Label> states;
vector<Index> start;
vector<Edge> edges;
Index finish;
int bound;

void graph(const char* file){
    vector<Key> keys;
    unordered_map<Key,Index,Mix> address;
    string line;
    ifstream f(file);
    while(getline(f,line)){
        istringstream row(line);
        Key p,c;
        assert(row>>p && p<512);
        Key key=p<<48;
        int j=0;
        while(row>>c){
            assert(c>0 && c<65536 && j<3-int(p!=0));
            key|=c<<(16*j++);
        }
        assert(row.eof() && !address.count(key));
        address[key]=keys.size();
        keys.push_back(key);
    }
    assert(f.eof() && address.count(0) && address.count(177));
    unordered_map<Key,vector<Rule>,Mix> rules;
    Key p,c,r,x,y;
    int e,m,rows=0;
    while(cin>>p){
        assert(cin>>c>>r>>x>>y>>e>>m);
        assert(p<512 && r<512 && c<65536 && x<65536 && y<65536);
        assert((m==8||m==13) && e>0 && e<64);
        assert((p||c) && (c||(!x&&!y)) && (x||!y));
        rules[p<<48|c].push_back({r<<48|y<<16|x,e,m});
        ++rows;
    }
    assert(cin.eof() && rows==167358);
    // Resolve labels only when reached by a legal edge from the opener.
    vector<vector<Index>> at(keys.size());
    states.push_back({0,0,0});
    auto add=[&](Key k,int a,int b,Label last){
        auto it=address.find(k);
        if(it==address.end())return;
        Index q=it->second,v=0;
        for(auto id:at[q])if(states[id].page==a && states[id].mode==b){v=id;break;}
        if(!v){
            assert(states.size()<100000000);
            v=states.size();
            states.push_back({q,a,b});
            at[q].push_back(v);
        }
        bool change=last.page!=a;
        int w=13+12*change+(b==13?20:16)*(change||last.mode!=b);
        edges.push_back({v,w});
    };
    start.push_back(0);
    add(177,15,13,states[0]);
    for(Index u=1;u<states.size();u++){
        start.push_back(edges.size());
        Label last=states[u];
        Key k=keys[last.at],tail=(k&mask)>>16;
        int slots=tail>65535?2:int(bool(tail));
        auto it=rules.find(k&(~mask|65535));
        if(it==rules.end())continue;
        for(auto t:it->second){
            Key words=t.add&mask;
            if(slots+(words>65535?2:int(bool(words)))+int(bool(t.add>>48))>3)continue;
            add((t.add&~mask)|tail|(words<<(16*slots)),t.page,t.mode,last);
        }
        assert(edges.size()<1000000000);
    }
    start.push_back(edges.size());
    auto target=at[address.at(0)];
    assert(target.size()==1 && states[target[0]].mode==13);
    finish=target[0];
    cerr<<"Residuals "<<keys.size()<<" vertices "<<states.size()<<" edges "<<edges.size()<<endl;
}

int repeat(Index u,Index v){return states[u].mode==states[v].mode;}

vector<int> distances(bool reverse){
    vector<Index> ends,adj;
    if(reverse){
        ends.resize(start.size());
        for(auto t:edges)ends[t.to+1]++;
        for(Index j=1;j<ends.size();j++)ends[j]+=ends[j-1];
        auto ptr=ends;
        adj.resize(edges.size());
        for(Index u=0;u<states.size();u++)
            for(Index j=start[u];j<start[u+1];j++)adj[ptr[edges[j].to]++]=u;
    }
    const auto& pos=reverse?ends:start;
    vector<int> d(states.size(),bound+1);
    Index root=reverse?finish:0;
    d[root]=0;
    deque<Index> queue={root};
    while(!queue.empty()){
        Index u=queue.front();queue.pop_front();
        for(Index j=pos[u];j<pos[u+1];j++){
            Index v=reverse?adj[j]:edges[j].to;
            int w=repeat(u,v);
            if(d[v]<=d[u]+w)continue;
            d[v]=d[u]+w;
            if(w)queue.push_back(v);else queue.push_front(v);
        }
    }
    for(Index u=0;u<states.size();u++)for(Index j=pos[u];j<pos[u+1];j++){
        Index v=reverse?adj[j]:edges[j].to;
        assert(d[v]<=d[u]+repeat(u,v));
    }
    assert(d[root]==0 && d[reverse?0:finish]==8);
    return d;
}

struct Move {Index from,to_and_price;};
struct Best {uint16_t mid,wide;};
vector<Move> step[2];
int number[2],terminal[16];

int parity(int repeats,Index v){
    return (repeats&1)^(states[v].mode==13);
}
void lift(){
    auto f=distances(false),g=distances(true);
    vector<int> base(states.size());
    for(Index u=0;u<states.size();u++){
        int a=f[u],b=bound-g[u],side=parity(a,u);
        if(a>b)continue;
        // Each vertex can have multiple repeat counts of either parity.
        // Store a separate base for the second parity in the next pass.
        base[u]=number[side];
        number[side]+=(b-a)/2+1;
    }
    vector<int> odd(states.size());
    for(Index u=0;u<states.size();u++){
        int a=f[u]+1,b=bound-g[u],side=parity(a,u);
        if(a>b)continue;
        odd[u]=number[side];
        number[side]+=(b-a)/2+1;
    }
    auto index=[&](Index v,int d){
        int r=d-f[v];
        assert(r>=0 && d+g[v]<=bound);
        int k=(r%2?odd[v]:base[v])+r/2;
        assert(0<=k && k<number[parity(d,v)] && k<(1<<26));
        return Index(k);
    };
    assert(index(0,0)==0);
    for(int t=8;t<=bound;t++)terminal[t]=index(finish,t);
    for(Index u=0;u<states.size();u++)for(int j=f[u];j+g[u]<=bound;j++){
        Index from=index(u,j);
        int side=parity(j,u)^1;
        for(Index i=start[u];i<start[u+1];i++){
            auto t=edges[i];
            int d=j+repeat(u,t.to);
            if(d+g[t.to]>bound)continue;
            assert(side==parity(d,t.to));
            Index dest=index(t.to,d);
            step[side].push_back({from,(dest<<6)|Index(t.cost)});
        }
    }
    vector<Edge>().swap(edges);vector<Label>().swap(states);vector<Index>().swap(start);
    cerr<<"Layered vertices "<<number[0]+number[1]<<" edges "<<step[0].size()+step[1].size()<<endl;
}

int main(int argc,char**argv){
    ios::sync_with_stdio(false);
    assert(argc==3);
    bound=stoi(argv[2]);assert(10<=bound && bound<=12);
    graph(argv[1]);lift();
    constexpr uint16_t inf=50000;
    vector<Best> label[2];
    for(int i:{0,1})label[i].assign(number[i],{inf,inf});
    label[0][0]={0,0};
    for(int n=1;n<=769;n++){
        auto& prev=label[1-(n&1)];
        auto& cur=label[n&1];
        fill(cur.begin(),cur.end(),Best{inf,inf});
        for(auto t:step[n&1]){
            int w=t.to_and_price&63;
            auto a=prev[t.from];
            auto& b=cur[t.to_and_price>>6];
            b.mid=min<int>(b.mid,a.mid+w-2*(w!=13));
            b.wide=min<int>(b.wide,a.wide+w);
        }
        for(int j=8;j<=bound;j++)if((n+j)%2){
            auto a=cur[terminal[j]];
            assert((a.mid==inf)==(a.wide==inf));
            if(a.mid==inf)continue;
            assert(13*n<=a.mid && a.mid<=a.wide && a.wide<=45*n);
            cout<<n<<" "<<j<<" "<<a.mid<<" "<<a.wide<<"\n";
        }
    }
}
