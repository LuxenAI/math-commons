// Lead-three strict residual cover for shifts through eleven or twelve repeats.
// Build with -I. from the directory containing native_strict_repeats.cpp.
#define main strict_repeat_main
#include "native_strict_repeats.cpp"
#undef main
#include <deque>

namespace {
constexpr int dimension=1740;
int number[alphabet],token[dimension],size_of_union;
vector<pair<int,int>> moves[dimension];
uint8_t price[dimension][dimension][6];
vector<unsigned> bucket[13];

// The outsider is the untracked member of a full queue, and x,y denote the
// descendants of the split outputs. The three phases are (o,x,y), (x,y,o),
// and (y,o,x). In each phase record the mode of the preceding data cell.
void offer(int x,int y,int phase,int m,int d){
    assert(0<x && x<dimension && 0<y && y<dimension);
    int i=phase*2+(m-1);
    if(d>=13||price[x][y][i]<=d)return;
    price[x][y][i]=d;
    bucket[d].push_back((x*dimension+y)*6+i);
}
void collect(int c){
    if(!number[c]){
        assert(++size_of_union<dimension);
        number[c]=size_of_union; token[size_of_union]=c;
    }
}
void set_up(){
    for(auto [a,b]:splits){collect(a);collect(b);}
    for(int i=1;i<=size_of_union;i++)for(int y:one[token[i]])collect(y);
    assert(size_of_union==1737);
    for(auto& layer:price)for(auto& row:layer)fill(begin(row),end(row),255);
    for(auto& [key,rules]:forward_rules)if(!(key>>16))for(auto e:rules){
        if(e.prefix)continue;
        if(e.token>>14){
            // Unconditional optimistic seed for all entries using two or more
            // repeats. Entries costing zero or one are added exactly below.
            offer(number[e.token&lo],number[e.token>>14],0,e.mode,2);
        }else if(number[key])moves[number[key]].emplace_back(number[e.token],e.mode);
    }
}
void close_pairs(const Labels& left){
    // Every entry at cost <= 1 starts in an exact two-scalar prefix label.
    for(size_t i=0;i<left.keys.size();i++){
        Key u=left.keys[i];
        if(!u || prefix(u) || length(queue_of(u))!=2)continue;
        transitions(u,false,[&](Key v){
            if(length(queue_of(v))!=3)return;
            int d=left.dist[i]+(mode(u)==mode(v));
            offer(number[(v>>14)&lo],number[(v>>28)&lo],0,mode(v),d);
        });
    }
    for(int d=0;d<13;d++){
        auto& layer=bucket[d];
        for(size_t j=0;j<layer.size();j++){
            unsigned z=layer[j];
            int x=z/6/dimension,y=z/6%dimension,i=z%6,m=i%2+1;
            if(price[x][y][i]!=d)continue;
            if(i<2)for(int k:{1,2})offer(x,y,1,k,d+(m==k));
            else if(i<4)for(auto [r,k]:moves[x])offer(r,y,2,k,d+(m==k));
            else for(auto [r,k]:moves[y])offer(x,r,0,k,d+(m==k));
        }
        vector<unsigned>().swap(layer);
    }
}
inline int lower(Key u){
    Key q=queue_of(u);
    if(length(q)!=3)return 0;
    int a=number[q&lo],b=number[(q>>14)&lo],c=number[q>>28],m=mode(u);
    // m is the NEXT mode. Join to an opposite previous mode at cost zero
    // or an equal previous mode at cost one. All three rotations may compete.
    return min({int(price[b][c][2-m]),int(price[a][b][4-m]),int(price[c][a][6-m]),
                price[b][c][m-1]+1,price[a][b][m+1]+1,price[c][a][m+3]+1});
}

void suffixes(int cap,Labels& seen,const Labels& left){
    deque<Key> current{pack(0,0,3)};
    seen.add(current[0],0);
    for(int d=0;d<=cap;d++){
        auto extend=[&](Key u,int cost){
            transitions(u,true,[&](Key v){
                if((mode(v)==mode(u))!=cost || d+lower(v)>cap+2)return;
                // Same slots and distances as Labels::add, with a larger cap.
                auto i=seen.slot(v);
                if(seen.keys[i])return;
                assert(++seen.count*10<seen.keys.size()*8);
                seen.dist[i]=d;seen.keys[i]=v; current.push_back(v);
            });
        };
        // Run every one-cost edge out of the preceding closed layer. No
        // pointer into the table can be invalidated since it never resizes.
        if(d)for(size_t i=0;i<seen.keys.size();i++)
            if(seen.dist[i]==d-1 && seen.keys[i])extend(seen.keys[i],1);
        while(!current.empty()){
            Key u=current.front();current.pop_front();
            if(left.get(u)>=0)cuts.push_back(u);
            extend(u,0);
        }
        cout<<"Reverse "<<d<<" labels "<<seen.count<<" meetings "<<cuts.size()<<endl;
    }
}
}
// The low nibble keeps the minimum distance. The high nibble records one
// plus the largest remaining budget seen while recovering the cover.
void mark(Labels& side,bool rev,int cap,vector<Key>& out){
    size_t count=0;
    deque<Key> queue;
    auto visit=[&](Key u,int rem){
        if(rem<0)return;
        auto i=side.slot(u);
        if(!side.keys[i])return;
        auto& label=side.dist[i];
        if((label&15)>rem || (label>>4)>rem)return;
        if(!(label>>4)){out.push_back(u&mask);++count;}
        label=(label&15)|((rem+1)<<4);
        queue.push_back(u);
    };
    for(auto u:cuts)visit(u,cap);
    while(!queue.empty()){
        Key u=queue.front();queue.pop_front();
        if(mode(u)==3)continue;
        int rem=(side.get(u)>>4)-1;
        transitions(u,!rev,[&](Key step){
            if(mode(step)!=mode(u))return;
            for(int m:{1,2,3})visit((step&mask)|(Key(m)<<56),rem-(mode(u)==m));
        });
    }
    cout<<"Recovered "<<(rev?"suffix":"prefix")<<" labels "<<count<<endl;
}

int main(int argc,char**argv){
    assert(argc==3);
    int bound=stoi(argv[2]);
    assert(10<=bound && bound<=12);
    ios::sync_with_stdio(false);
    prepare();
    limit=3;
    Labels left(23);
    explore(false,1,left,nullptr);
    assert(left.count==3127072);
    set_up();close_pairs(left);
    Labels right(bound==10?26:bound==11?27:28);
    suffixes(bound-2,right,left);
    cout<<"Lead three, prefix "<<left.count<<" suffix "<<right.count<<" meetings "<<cuts.size()<<endl;
    vector<Key> all;
    mark(left,false,1,all);mark(right,true,bound-2,all);
    sort(all.begin(),all.end());
    all.erase(unique(all.begin(),all.end()),all.end());
    cout<<"Cover "<<all.size()<<endl;
    ofstream f(argv[1]);
    for(Key u:all){
        Key q=queue_of(u);
        f<<prefix(u);
        while(q){f<<" "<<original[q&lo];q>>=14;}
        f<<"\n";
    }
    f.close();assert(f);
}
