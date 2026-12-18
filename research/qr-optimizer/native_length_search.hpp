// Minimum number of cells under two opposing QR bit constraints.
// The state captures all information needed for continuation.
#pragma once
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
int vertices;
vector<int> accepting;
vector<bool> terminal;

void initialize(int count){
    vertices=count;
    out.resize(vertices);in.resize(vertices);terminal.resize(vertices);
}
void accept(int v){
    assert(!terminal.at(v));
    terminal[v]=true;accepting.push_back(v);
}
void insert_edge(Edge e){
    assert(e.x>=13&&e.x<=45&&e.y>=13&&e.y<=45);
    out.at(e.u).push_back(edges.size());
    in.at(e.v).push_back(edges.size());
    edges.push_back(e);
}

void potential(int a,int b,int c){
    vector<int> f(vertices,1<<29),pending(vertices);
    deque<int> q;
    for(int t:accepting){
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
    for(int t:accepting)assert(f[t]<=0);
    cout<<a<<" "<<b<<" "<<c<<" "<<f[0]<<"\n";
    bounds.push_back({a,b,c,move(f)});
}

bool possible(int n,int x,int y,int u){
    for(auto&g:bounds)if(g.a*y-g.b*x+g.c*n<g.f[u])return false;
    return true;
}

bool search(int x,int y,int cap,int lower,long long&visited,int* cost=nullptr){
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
                if(terminal[u]&&t.x>=x&&t.y<by){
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
    if(cost)*cost=by;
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

void queries(){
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
}
