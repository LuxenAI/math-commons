// Exact-length resource bounds and a second DP indexed by aligned deficit.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <string>
#include <vector>
#ifdef NDEBUG
#error Assertions are required
#endif
using namespace std;

constexpr int P=8;
constexpr int A[P]={1,0,1,2,1,2,3,3}, B[P]={0,1,1,1,2,3,2,1};
constexpr int inf=60000;
using Bounds=array<uint16_t,P>;
struct Edge {int to,d,e;};
struct Case {int x,y,cap;};

int main(int argc,char** argv){
    bool curve=argc==2 && string(argv[1])=="--curve";
    assert(argc==1 || curve);
    ios::sync_with_stdio(false);
    int n,t,m,h;
    assert(cin>>n>>t>>m>>h);
    assert(n>0 && m>0 && t>0 && (h==43 || h==45));
    vector<vector<Edge>> net(n);
    vector<Bounds> seed(n);
    for(auto& row:seed)row.fill(inf);
    for(int k=0;k<t;k++){
        int v;assert(cin>>v);
        seed.at(v).fill(0);
    }
    for(int k=0;k<m;k++){
        int u,v,x,y;
        assert(cin>>u>>v>>x>>y);
        assert(0<=v && v<n && 13<=x && x<=h && 13<=y && y<=45);
        assert((h-x)%2==0 && (y-13)%2==0);
        net.at(u).push_back({v,(h-x)/2,(y-13)/2});
    }
    vector<Case> cases;
    int cap=0;
    Case c;
    while(cin>>c.x>>c.y>>c.cap){
        cases.push_back(c);cap=max(cap,c.cap);
    }
    assert(cin.eof() && cap>0 && cap<=650);
    // The largest weighted cost of a real path is at most 650*16*5.
    vector<vector<Bounds>> lb;
    lb.push_back(move(seed));
    for(int k=1;k<=cap;k++){
        vector<Bounds> row(n);
        auto& prev=lb.back();
        for(int u=0;u<n;u++){
            auto& val=row[u];
            val.fill(inf);
            for(auto [v,d,e]:net[u]){
                const auto& z=prev[v];
                for(int a=0;a<P;a++){
                    int trial=z[a]+A[a]*d+B[a]*e;
                    if(trial<val[a])val[a]=trial;
                }
            }
        }
        lb.push_back(move(row));
    }
    auto possible=[](const Bounds& b,int d,int e){
        for(int a=0;a<P;a++)if(b[a]>A[a]*d+B[a]*e)return false;
        return true;
    };
    for(auto [x,y,limit]:cases){
        int result=0,price=0,first=0,floor=0;
        int64_t visits=0;
        vector<pair<int,int>> points;
        for(int k=(x+h-1)/h;k<=min(limit,y/13);k++){
            // For exactly k cells, X = hk-2d and Y = 13k+2e.
            // Once there is a feasible price, only a strict improvement
            // can change the minimum over lengths up to the next limit.
            int budget=price?price-1:y;
            if(budget<13*k)break;
            int D=(h*k-x)/2,E=(budget-13*k)/2;
            if(!possible(lb[k][0],D,E))continue;
            if(!first)first=k;
            // Fix the largest allowed d to get a lower bound for e
            // at this length. The first coefficient pair only bounds d.
            int least=0;
            for(int a=1;a<P;a++){
                int need=lb[k][0][a]-A[a]*D;
                if(need>0)least=max(least,(need+B[a]-1)/B[a]);
            }
            floor=13*k+2*least;
            // At each (vertex, exact accumulated d) retain the least e.
            // A sparse list of touched indices keeps resets inexpensive.
            int stride=D+1;
            vector<int> now{0},later;
            vector<uint16_t> cost(n*stride,inf),next(n*stride,inf);
            cost[0]=0;
            for(int r=k;r>0 && !now.empty();r--){
                const auto& bound=lb[r-1];
                visits+=now.size();
                for(int tag:now){
                    int u=tag/stride,cur=tag%stride,val=cost[tag];
                    cost[tag]=inf;
                    for(auto [v,dd,ee]:net[u]){
                        int d=cur+dd,e=val+ee;
                        if(d>D || e>E || !possible(bound[v],D-d,E-e))continue;
                        int key=v*stride+d;
                        if(next[key]==inf)later.push_back(key);
                        if(e<next[key])next[key]=e;
                    }
                }
                swap(cost,next);swap(now,later);later.clear();
            }
            if(now.empty())continue;
            int best=inf;
            for(int tag:now){
                assert(lb[0][tag/stride][0]==0);
                best=min(best,int(cost[tag]));
            }
            result=k;price=13*k+2*best;
            assert(first<=result && floor<=price && price<=budget);
            if(!curve)break;
            points.push_back({result,price});
        }
        assert(result>0);
        if(curve){
            cout<<visits;
            for(auto [k,p]:points)cout<<" "<<k<<" "<<p;
            cout<<"\n";
            continue;
        }
        cout<<result<<" "<<price<<" "<<visits<<" "<<first<<" "<<floor<<"\n";
    }
}
