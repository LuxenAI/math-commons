// Exact residual coverage for all strict shifts of n+d <= 103 at lead four.
#define SUM_TOUR_ONLY
#include "native_strict_sum.cpp"
#include <set>
#include <map>

// At a label, the largest affordable budget covers all smaller budgets.
unordered_map<Key,int> history[2];
void trace_path(const Labels& labels,Key u,bool rev,int allowance){
    int d=labels.get(u);
    if(d<0||d>allowance)return;
    auto& memo=history[rev];
    if(memo.count(u)&&memo[u]>=allowance)return;
    memo[u]=allowance;
    if(rev && !queue_of(u)&&!prefix(u))return;
    if(!rev && allowance==1)return;
    transitions(u,!rev,[&](Key step){
        if(mode(step)!=mode(u))return;
        for(int m:{1,2,3}){
            Key v=(step&mask)|(Key(m)<<56);
            trace_path(labels,v,rev,allowance-1-(m==mode(u)));
        }
    });
}
int main(int argc,char**argv){
    ios::sync_with_stdio(false);prepare();seed();
    assert(argc==2);
    limit=4;
    constexpr int a=43,cap=103;
    Labels left(27),right(27);
    // The first prefix with charge at least a costs at most a+1.
    tour(left,false,a+1);cout<<"left "<<left.count<<endl;
    tour(right,true,cap-a);cout<<"right "<<right.count<<endl;
    assert(left.count==32019776 && right.count==43725350);
    int meetings=0;
    for(size_t i=0;i<left.keys.size();i++){
        Key u=left.keys[i];if(!u)continue;
        for(int m:{1,2}){
            Key v=pack(queue_of(u),prefix(u),m);
            int z=right.get(v);if(z<0)continue;
            int rem=cap-(mode(u)==m);
            if(left.dist[i]+z>rem)continue;
            meetings++;
            trace_path(left,u,false,min(a+1,rem-z));
            trace_path(right,v,true,min(cap-a,rem-left.dist[i]));
        }
    }
    set<Key> states;
    for(auto& side:history)for(auto& item:side)states.insert(item.first&mask);
    cout<<"meetings "<<meetings<<" labels "<<history[0].size()<<" "<<history[1].size()<<" states "<<states.size()<<endl;
    assert(meetings==38 && history[0].size()==97 && history[1].size()==287);
    assert(states.size()==231);
    ofstream f(argv[1]);
    map<int,int> depths;
    for(Key u:states){
        Key q=queue_of(u);assert(length(q)<=2);depths[length(q)]++;
        f<<prefix(u);
        while(q){f<<" "<<original[q&lo];q>>=14;}
        f<<"\n";
    }
    for(auto [d,c]:depths)cout<<"depth "<<d<<" count "<<c<<endl;
    f.close();assert(f);
}
