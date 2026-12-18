// Price reversed walks by exact aligned cost. Keep the entire table, so each
// row can pull directly from earlier rows without a rolling distance window.
#include <algorithm>
#include <cassert>
#include <iostream>
#include <vector>
#ifdef NDEBUG
#error Enable assertions for the savings audit
#endif
using namespace std;

struct Arc { int from, x, cost; };

int main(){
    ios::sync_with_stdio(false);
    int n,k,limit,count;
    assert(cin>>n>>k>>limit>>count);
    assert(n>0 && k>0 && limit>=13 && limit<=23648 && count>0 && count<n);
    vector<int> ends(count);
    for(int& u:ends)assert(cin>>u && u>0 && u<n);
    // The low 11 bits break ties by the number of aligned exterior cells.
    // Both totals are bounded by 45 times floor(limit/13) bits, while
    // any walk can use at most floor(23648/13) = 1819 cells.
    constexpr int unit=2048,inf=1000000000;
    static_assert(23648/13<unit && (23648/13)*45*unit+1819<inf);
    vector<vector<Arc>> incoming(n);
    for(int a=0;a<k;a++){
        int u,v,x,y,out;
        assert(cin>>u>>v>>x>>y>>out);
        assert(0<=u && u<n && 0<=v && v<n);
        assert(13<=x && x<=45 && 13<=y && y<=45 && (out==0 || out==1));
        incoming[v].push_back({u,x,unit*y+out});
    }
    int extra;
    assert(!(cin>>extra) && cin.eof());
    vector<vector<int>> price(limit+1,vector<int>(n,inf));
    price[0][0]=0;
    for(int x=1;x<=limit;x++){
        // A terminal can also be an intermediate boundary of a longer walk.
        for(int v=0;v<n;v++){
            int best=inf;
            for(auto arc:incoming[v])if(x>=arc.x)
                best=min(best,price[x-arc.x][arc.from]+arc.cost);
            price[x][v]=best;
        }
        int chosen=inf;
        for(int end:ends)chosen=min(chosen,price[x][end]);
        if(chosen<inf && chosen/unit<=limit)
            cout<<x<<" "<<chosen/unit<<" "<<chosen%unit<<"\n";
    }
}
