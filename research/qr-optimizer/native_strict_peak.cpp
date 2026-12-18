// Strict native limit of two complete characters. Price all start
// thresholds with the same count widths in a single bounded pass.
#include <algorithm>
#include <cassert>
#include <deque>
#include <fstream>
#include <iostream>
#include <string>
#include <vector>
#ifdef NDEBUG
#error Assertions are part of the proof
#endif
using namespace std;

struct Edge {int u,v,e,m,w,c,x,y;};
struct Label {int edge,prev;};
struct Query {int threshold,x=0,y=0,label=-1;};
struct Event {int x=0,edge=-1,prev=-1;};
vector<vector<int>> adj,rev;
vector<Edge> edges;
int n,close_shift,tail_k,tail_h,ax,ay;
int header(int m,int width){return 12+4*(m==13)+2*width;}

void add(int u,int v,int e,int m,int w,int c,int dm,int de){
    int x=13+dm*(header(m,ax)+12);
    int y=13+de*12+(dm||de)*header(m,ay);
    assert(13<=x && x<=45 && 13<=y && y<=45);
    adj[u].push_back(edges.size());
    rev[v].push_back(edges.size());
    edges.push_back({u,v,e,m,w,c,x,y});
}

void read_graph(const char* file){
    ifstream in(file);
    int u,v,e,m,c,dm,de,w;
    n=130521;
    adj.resize(n);rev.resize(n);
    while(in>>u){
        assert(in>>v>>e>>m>>w>>c>>dm>>de);
        assert(0<=u && u<n && 0<v && v<n && (m==8||m==13));
        add(u,v,e,m,w,c,dm,de);
    }
    assert(in.eof() && edges.size()==378347);
    for(int i=0;i<n;i++)if(adj[i].empty()){
        assert(!close_shift);
        close_shift=i;
    }
    assert(close_shift && adj[0].size()==1);
    Edge opener=edges[adj[0][0]];
    assert(opener.e==15 && opener.m==13);
    for(int j:rev[close_shift])assert(edges[j].e==26 && edges[j].m==13);

    // The two ordinary modes suffice on aligned stretches. Track whether
    // the first shift has happened so an accepting path contains a shift.
    int pre_k=n++,pre_h=n++;
    tail_k=n++;tail_h=n++;
    adj.resize(n);rev.resize(n);
    for(int i:{0,pre_k,pre_h,close_shift,tail_k,tail_h}){
        bool post=i==close_shift||i==tail_k||i==tail_h;
        bool k=i==pre_k||i==tail_k, h=i==pre_h||i==tail_h;
        add(i,post?tail_k:pre_k,20,8,0x8abf,28450,!k,!k);
        add(i,post?tail_h:pre_h,29,13,0xbaba,27721,!(h||i==close_shift),!h);
        if(i)add(i,opener.v,15,13,opener.w,opener.c,k,1);
    }
    assert(n==130525 && edges.size()==378364);
}

vector<int> potential(int a,int b){
    vector<int>d(n,1<<29),active(n);
    deque<int>q;
    for(int t:{close_shift,tail_k,tail_h}){
        d[t]=0;q.push_back(t);
    }
    while(!q.empty()){
        int v=q.front();q.pop_front();active[v]=0;
        for(int id:rev[v]){
            auto&z=edges[id];
            int cost=d[v]+a*z.y-b*z.x;
            if(d[z.u]>cost){
                d[z.u]=cost;
                if(!active[z.u]){q.push_back(z.u);active[z.u]=1;}
            }
        }
    }
    // This scan certifies every lower bound used to prune an extension.
    for(auto&z:edges)assert(d[z.u]<=d[z.v]+a*z.y-b*z.x);
    for(int t:{close_shift,tail_k,tail_h})assert(d[t]<=0);
    return d;
}

void search(int a,int b,int cutoff,int cap,vector<Query>& queries){
    auto g=potential(a,b),minimum=potential(1,0);
    // Every next price is between 13 and 45 greater than the current
    // one. Reuse exactly 46 buckets and clear every event after use.
    vector<vector<Event>> events(46,vector<Event>(n));
    vector<vector<int>> active(46);
    vector<int> seen(n,-1);
    vector<Label> path;
    active[0].push_back(0);
    for(int y=0;y<=cap;y++){
        int ix=y%46;
        for(int u:active[ix]){
            Event ev=events[ix][u];
            events[ix][u]=Event{};
            if(ev.x<=seen[u])continue;
            seen[u]=ev.x;
            assert(path.size()<30000000);
            int id=path.size();
            path.push_back({ev.edge,ev.prev});
            if((u==close_shift||u==tail_k||u==tail_h)&&a*y-b*ev.x<=cutoff){
                for(auto& t:queries)if(t.label<0 && ev.x>=t.threshold){
                    t.x=ev.x;t.y=y;t.label=id;
                }
            }
            for(int j:adj[u]){
                auto& k=edges[j];
                int v=k.v,X=ev.x+k.x,Y=y+k.y;
                if(X<=seen[v] || Y+minimum[v]>cap || a*Y-b*X+g[v]>cutoff)continue;
                int h=Y%46;
                auto& dest=events[h][v];
                if(dest.x<X){
                    if(!dest.x)active[h].push_back(v);
                    dest={X,j,id};
                }
            }
        }
        active[ix].clear();
    }
    cout<<g[0]<<" "<<path.size()<<"\n";
    for(auto& t:queries){
        vector<int> list;
        for(int id=t.label;id>0;id=path[id].prev)list.push_back(path[id].edge);
        cout<<t.threshold<<" "<<t.x<<" "<<t.y<<" "<<list.size()<<"\n";
        reverse(list.begin(),list.end());
        for(int j:list){
            auto&k=edges[j];
            cout<<k.c<<" "<<k.e<<" "<<k.m<<" "<<k.w<<"\n";
        }
    }
}

int main(int argc,char**argv){
    assert(argc==2);
    ios::sync_with_stdio(false);
    int a,b,cutoff,cap;
    assert(cin>>ax>>ay>>a>>b>>cutoff>>cap);
    assert(1<=ay && ay<=ax && ax<=2 && a>0 && a<=200 && b>0 && b<a);
    assert(cutoff>0 && cutoff<=250000 && cap>0 && cap<24000);
    read_graph(argv[1]);
    vector<Query> queries;
    int threshold;
    while(cin>>threshold)queries.push_back({threshold});
    assert(cin.eof() && !queries.empty());
    search(a,b,cutoff,cap,queries);
}
