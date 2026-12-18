// Read a fully priced graph, derive integer bounds and minimize input length.
#include <string>
#include "native_length_search.hpp"

// The first accepted length is already known. Every subsequent query
// permits one additional cell and requires a strict bit improvement.
void frontier(){
    int x,first,y,end,floor;
    while(cin>>x>>first>>y>>end>>floor){
        assert(x>0&&first>0&&end>=first&&y>=floor&&floor>0);
        for(int k=first+1;k<=end&&y>floor;++k){
            long long visited=0;
            if(!search(x,y-1,k,first,visited,&y))cout<<"0 "<<visited<<"\n";
            assert(y>=floor);
        }
        assert(y==floor);
    }
    assert(cin.eof());
}

int main(int argc,char**argv){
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
    if(argc==1)queries();
    else{
        assert(argc==2&&string(argv[1])=="--frontier");
        frontier();
    }
}
