// Read a fully priced graph, derive integer bounds and minimize input length.
#include "native_length_search.hpp"

int main(){
    ios::sync_with_stdio(false);
    int n,m,t;
    assert(cin>>n>>m>>t);
    assert(n>0&&m>0&&t>0);
    initialize(n);
    for(int i=0;i<t;i++){
        int v;assert(cin>>v);accept(v);
    }
    for(int i=0;i<m;i++){
        Edge e;
        assert(cin>>e.u>>e.v>>e.e>>e.m>>e.w>>e.c>>e.x>>e.y);
        insert_edge(e);
    }
    int a,b,c;
    while(cin>>a&&a>=0){
        assert(cin>>b>>c);
        potential(a,b,c);
    }
    assert(a==-1);
    queries();
}
