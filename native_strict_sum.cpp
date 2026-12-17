// Exact n+d cut for strict first-return shifts. Reuse only the strict
// rule parser, residual transitions and exact label table.
#define main strict_repeat_main
#include "native_strict_repeats.cpp"
#undef main
#include <deque>
// Reverse closure treating scalars and unfinished prefixes independently.
// Start at agreement. In any completing path an earlier rule must have a
// retained output prefix and retained every scalar that it appends.
bool good[alphabet],productive[512];
void seed(){
    bool done;
    good[0]=productive[0]=true;
    do{
        done=true;
        for(auto& [a,R]:forward_rules){
            int p=a>>16,c=a&65535;
            if(good[c]&&productive[p])continue;
            for(auto e:R)if(productive[e.prefix]&&good[e.token&lo]&&good[e.token>>14]){
                good[c]=true;productive[p]=true;done=false;break;
            }
        }
    }while(!done);
    assert(count(good,good+alphabet,true)==8584);
    assert(count(productive,productive+512,true)==368);
}
bool admissible(Key u){
    if(!productive[prefix(u)])return false;
    for(Key q=queue_of(u);q;q>>=14)if(!good[q&lo])return false;
    return true;
}

// Every arc costs one or two. At distance d the residue class d mod 3
// can contain only labels tentatively assigned d, including stale entries
// superseded at a smaller distance. The opener costs one. In reverse the
// first cell has no neighbor yet and therefore also costs one.
void tour(Labels& seen,bool reverse,int cap){
    deque<Key> work[3];
    Key start=reverse?pack(0,0,3):pack(index_of[177],0,1);
    int initial=!reverse;
    work[initial].push_back(start);
    seen.add(start,initial);
    for(int d=initial;d<=cap;d++){
        auto& layer=work[d%3];
        while(!layer.empty()){
            Key u=layer.front();layer.pop_front();
            if(seen.get(u)<d)continue;
            assert(seen.get(u)==d && (reverse || (u&mask)));
            if(d==cap)continue;
            transitions(u,reverse,[&](Key v){
                int price=d+1+(mode(u)==mode(v));
                if(price>cap||!admissible(v))return;
                auto i=seen.slot(v);
                if(seen.keys[i]&&seen.dist[i]<=price)return;
                if(!seen.keys[i]){assert(++seen.count*10<seen.keys.size()*7);seen.keys[i]=v;}
                seen.dist[i]=price;work[price%3].push_back(v);
            });
        }
    }
}

#ifndef SUM_TOUR_ONLY
using Lengths=bitset<102>;
unordered_map<Key,Lengths> prefix_memo,suffix_memo;
// Traverse all tight predecessors, starting from each minimizing split.
// A bit is set for every attained number of cells. The two memo tables
// also record the full set of residuals occurring on these paths.
Lengths attain(const Labels& labels,Key u,bool rev){
    auto& memo=rev?suffix_memo:prefix_memo;
    auto it=memo.find(u);
    if(it!=memo.end())return it->second;
    int d=labels.get(u);
    assert(d>=0);
    Lengths ans;
    if(u==(rev?pack(0,0,3):pack(index_of[177],0,1))){
        assert(d==!rev);
        ans.set(!rev);
    }else{
        transitions(u,!rev,[&](Key step){
            if(mode(step)!=mode(u))return;
            for(int m:{1,2,3}){
                Key v=(step&mask)|(Key(m)<<56);
                int z=labels.get(v);
                if(z>=0 && z+1+(mode(u)==m)==d)ans|=attain(labels,v,rev)<<1;
            }
        });
    }
    assert(ans.any());
    memo.emplace(u,ans);
    return ans;
}
int main(int argc,char**argv){
    assert(argc==3);
    ios::sync_with_stdio(false);
    prepare();seed();
    limit=stoi(argv[1]);
    assert(limit==3 || limit==4);
    // Stop at the first prefix costing at least a. The crossing costs
    // a or a+1 cumulatively. Both incident modes matter when splicing.
    int a=limit==3?38:42;
    int b=101-a;
    Labels left(limit==3?23:26),right(limit==3?22:26);
    tour(left,false,a+1);tour(right,true,b);
    int low=9999;vector<pair<Key,Key>> meetings;
    for(size_t i=0;i<left.keys.size();i++){
        Key u=left.keys[i];if(!u)continue;
        for(int m:{1,2}){
            Key v=pack(queue_of(u),prefix(u),m);
            int z=right.get(v);if(z<0)continue;
            int price=left.dist[i]+z+(mode(u)==m);
            if(price<low){low=price;meetings.clear();}
            if(price==low)meetings.emplace_back(u,v);
        }
    }
    cout<<"lead "<<limit<<" cut "<<a<<" prefix "<<left.count<<" suffix "<<right.count<<" best "<<low<<" meetings "<<meetings.size()<<endl;
    assert(low==101);
    if(limit==3)assert(left.count==1187829 && right.count==997539 && meetings.size()==4);
    else assert(left.count==25733002 && right.count==36563681 && meetings.size()==14);
    Lengths all;
    for(auto [u,v]:meetings){
        Lengths x=attain(left,u,false),y=attain(right,v,true);
        for(int i=0;i<=101;i++)if(x[i])all|=y<<i;
    }
    for(int i=0;i<=101;i++)assert(all[i]==(67<=i && i<=92));
    vector<Key> states;
    for(auto& item:prefix_memo)states.push_back(item.first&mask);
    for(auto& item:suffix_memo)states.push_back(item.first&mask);
    sort(states.begin(),states.end());
    states.erase(unique(states.begin(),states.end()),states.end());
    cout<<"Tight prefix "<<prefix_memo.size()<<" suffix "<<suffix_memo.size()<<" residuals "<<states.size()<<endl;
    assert(states.size()==159);
    ofstream f(argv[2]);
    for(Key u:states){
        Key q=queue_of(u);
        assert(length(q)<=2);
        f<<prefix(u);
        while(q){f<<" "<<original[q&lo];q>>=14;}
        f<<"\n";
    }
    f.close();assert(f);
}
#endif
