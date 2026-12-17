// Shortest strict witnesses at completed lead two. Each input line asks
// for a path with aligned price >= x and competing price <= y.
#include <algorithm>
#include <cassert>
#include <deque>
#include <fstream>
#include <iostream>
#include <vector>
#ifdef NDEBUG
#error Edge and terminal inequalities require enabled assertions
#endif
using namespace std;
struct Edge {int u,v,e,m,w,c,x,y;};
struct Bound {int a,b,c; vector<int> f;};
struct Event {int x,y,via,parent;};
struct Path {int edge,parent;};
vector<Edge> edges;
vector<vector<int>> out,in;
vector<Bound> bounds;
int ax,ay,vertices,finish,post_k,post_h;

bool accepted(int u){return u==finish||u==post_k||u==post_h;}
void add(int u,int v,int e,int m,int w,int c,bool mode_change,bool page_change){
    int x=13+(24+2*ax+4*(m==13))*mode_change;
    int y=13+(12+2*ay+4*(m==13))*(mode_change||page_change)+12*page_change;
    out[u].push_back(edges.size());
    in[v].push_back(edges.size());
    edges.push_back({u,v,e,m,w,c,x,y});
}

void read_graph(const char* path){
    // native_strict_peak.graph supplies the graph of a single strict shift.
    constexpr int single=130521;
    vertices=single+4;
    out.resize(vertices);in.resize(vertices);
    ifstream source(path);
    int u,v,e,m,w,c,change,declare;
    while(source>>u){
        assert(source>>v>>e>>m>>w>>c>>change>>declare);
        assert(0<=u&&u<single&&0<v&&v<single&&(m==8||m==13));
        assert((change==0||change==1)&&(declare==0||declare==1));
        add(u,v,e,m,w,c,change,declare);
    }
    assert(source.eof()&&edges.size()==378347);
    for(int i=0;i<single;i++)if(out[i].empty()){
        assert(!finish);finish=i;
    }
    assert(finish&&out[0].size()==1);
    auto first=edges[out[0].front()];
    assert(first.e==15&&first.m==13);
    for(int id:in[finish])assert(edges[id].e==26&&edges[id].m==13);

    // Last aligned mode on either side of a shift. A common boundary
    // permits another opener. Assignment changes at every such join.
    int pre_k=single,pre_h=single+1;
    post_k=single+2;post_h=single+3;
    for(int i:{0,pre_k,pre_h,finish,post_k,post_h}){
        bool k=i==pre_k||i==post_k;
        bool h=i==pre_h||i==post_h;
        add(i,accepted(i)?post_k:pre_k,20,8,0x8abf,28450,!k,!k);
        add(i,accepted(i)?post_h:pre_h,29,13,0xbaba,27721,!h&&i!=finish,!h);
        if(i)add(i,first.v,15,13,first.w,first.c,k,true);
    }
    assert(edges.size()==378364);
}

void potential(int a,int b,int c){
    vector<int> f(vertices,1<<29),pending(vertices);
    deque<int> q;
    for(int t:{finish,post_k,post_h}){
        f[t]=0;pending[t]=1;q.push_back(t);
    }
    while(!q.empty()){
        int v=q.front();q.pop_front();pending[v]=0;
        for(int id:in[v]){
            auto&e=edges[id];
            int z=f[v]+a*e.y-b*e.x+c;
            if(z>=f[e.u])continue;
            f[e.u]=z;
            if(!pending[e.u]){pending[e.u]=1;q.push_back(e.u);}
        }
    }
    // The proof uses only these inequalities and the coefficient signs.
    assert(a>=0&&b>=0&&c>=0);
    for(auto&e:edges)assert(f[e.u]<=a*e.y-b*e.x+c+f[e.v]);
    for(int t:{finish,post_k,post_h})assert(f[t]<=0);
    cout<<a<<" "<<b<<" "<<c<<" "<<f[0]<<"\n";
    bounds.push_back({a,b,c,move(f)});
}

bool possible(int n,int x,int y,int u){
    for(auto&g:bounds)if(g.a*y-g.b*x+g.c*n<g.f[u])return false;
    return true;
}

bool search(int x,int y,int cap,int lower,long long&visited){
    vector<vector<Event>> current(vertices),next(vertices);
    vector<int> active{0},following;
    vector<Path> trace;
    current[0].push_back({0,0,-1,-1});
    int winner=-1,length=0,bx=0,by=y+1;
    for(int k=0;k<=cap;k++){
        for(int u:active){
            auto&ev=current[u];
            sort(ev.begin(),ev.end(),[](auto&a,auto&b){
                return a.y==b.y?a.x>b.x:a.y<b.y;
            });
            int max_x=-1;
            for(auto&t:ev){
                // For the same vertex and length, an earlier Y and
                // at least as high X dominate under all continuations.
                if(t.x<=max_x)continue;
                max_x=t.x;
                int link=trace.size();
                trace.push_back({t.via,t.parent});
                if(accepted(u)&&t.x>=x&&t.y<by){
                    bx=t.x;by=t.y;length=k;winner=link;
                }
                if(k==cap||winner>=0)continue;
                for(int id:out[u]){
                    auto&e=edges[id];
                    int X=t.x+e.x,Y=t.y+e.y;
                    if(!possible(cap-k-1,x-X,y-Y,e.v))continue;
                    if(next[e.v].empty())following.push_back(e.v);
                    next[e.v].push_back({X,Y,id,link});
                }
            }
            ev.clear();
        }
        current.swap(next);active.swap(following);following.clear();
        if(winner>=0)break;
    }
    visited+=trace.size();
    if(winner<0)return false;
    assert(length==cap);
    cout<<x<<" "<<y<<" "<<lower<<" "<<length<<" "
        <<bx<<" "<<by<<" "<<visited<<"\n";
    vector<int> walk;
    for(int i=winner;i>0;i=trace[i].parent)walk.push_back(trace[i].edge);
    assert(int(walk.size())==length);
    reverse(walk.begin(),walk.end());
    for(int id:walk){
        auto&e=edges[id];
        cout<<e.c<<" "<<e.e<<" "<<e.m<<" "<<e.w<<"\n";
    }
    return true;
}

int main(int argc,char**argv){
    ios::sync_with_stdio(false);
    assert(argc==2&&(cin>>ax>>ay));
    assert(1<=ay&&ay<=ax&&ax<=2);
    read_graph(argv[1]);
    int h=ax==1?41:43,s=ay==1?32:34;
    potential(0,1,h);
    potential(1,2,2*h-s);
    potential(5,7,7*h-5*s);
    if(ay==2){
        potential(5,6,6*h-5*s);potential(25,19,0);
    }else if(ax==2){
        potential(15,17,17*h-15*s);potential(200,143,0);
    }else{
        potential(14,17,17*h-14*s);potential(191,143,0);
    }
    potential(1,0,0);
    int x,y;
    while(cin>>x>>y){
        assert(x>0&&x<=24000&&y>0&&y<=24000);
        int k=0;
        while(k<=y/13&&!possible(k,x,y,0))k++;
        int lower=k;
        long long visited=0;
        while(k<=y/13&&!search(x,y,k,lower,visited))k++;
        assert(k<=y/13);
    }
    assert(cin.eof());
    return 0;
}
