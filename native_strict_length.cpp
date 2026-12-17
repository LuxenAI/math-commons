// Shortest strict witnesses at completed lead two. Each input line asks
// for a path with aligned price >= x and competing price <= y.
#include "native_length_search.hpp"
int ax,ay,finish,post_k,post_h;
bool accepted(int u){return u==finish||u==post_k||u==post_h;}
void add(int u,int v,int e,int m,int w,int c,bool mode_change,bool page_change){
    int x=13+(24+2*ax+4*(m==13))*mode_change;
    int y=13+(12+2*ay+4*(m==13))*(mode_change||page_change)+12*page_change;
    insert_edge({u,v,e,m,w,c,x,y});
}

void read_graph(const char* path){
    // native_strict_peak.graph supplies the graph of a single strict shift.
    constexpr int single=130521;
    initialize(single+4);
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

int main(int argc,char**argv){
    ios::sync_with_stdio(false);
    assert(argc==2&&(cin>>ax>>ay));
    assert(1<=ay&&ay<=ax&&ax<=2);
    read_graph(argv[1]);
    for(int v:{finish,post_k,post_h})accept(v);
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
    queries();
}
