// Extract all residuals visited below a strict price cutoff at lead <=3.
#define OMIT_WINDOWS_MAIN
#include "native_windows.cpp"
static_assert(QUEUE_LIMIT==3);

// Relax exact prefix and suffix states, checking the final inequalities.
// Retain prefix exits as well, one edge past the expansion threshold.
void window(Prices& d,bool reverse,int limit) {
    U root=reverse?0:start;
    int initial=reverse?0:opener;
    deque<size_t> todo{d.relax(root,initial,false)};
    vector<bool> active(d.keys.size());
    auto step=[&](size_t i,bool checking){
        U v=d.keys[i];
        if(!reverse&&d.weights[i]-h.at(project(v))>=limit)return;
        visit(reverse?R:F,v,reverse,[&](U u,int cost){
            int y=d.weights[i]+cost;
            if(reverse&&y+H(project(u))>=limit)return;
            size_t j=d.relax(u,y,checking);
            if(j!=SIZE_MAX && !active[j]){
                todo.push_back(j);
                active[j]=true;
            }
        });
    };
    while(!todo.empty()){
        size_t i=todo.front();
        todo.pop_front();
        active[i]=false;
        step(i,false);
    }
    assert(d.weights[d.slot(root)]<=initial);
    cout<<(reverse?"Suffix ":"Prefix including exits ")<<d.count<<endl;
    for(size_t i=0;i<d.keys.size();i++)if(d.weights[i]!=inf)step(i,true);
}

// The grouped hash starts every key with the same queue and prefix at
// the same position. Check actual residual equality up to the first hole.
template<class Fun> void match(const Prices& d,U v,int price,int limit,Fun fn){
    for(size_t j=d.first(v);d.weights[j]!=inf;j=(j+1)&d.mask){
        U u=d.keys[j];
        if((u&QSIZE)!=(v&QSIZE))continue;
        int y=price+d.weights[j]-merge(A(u),E(u),A(v),E(v));
        if(y<limit)fn(u,d.weights[j],y);
    }
}

int inv[65536];
set<U> viable;
void take(U v) {
    U q=words(v),p=pre(v);
    assert(!(q>>42));
    U t=(((p>>42)&511)<<48);
    for(int i=0;i<3;i++)t|=U(inv[(q>>(14*i))&ID])<<(16*i);
    viable.insert(t);
}

// Extend prices past the cut as long as some matching label remains
// in the opposite window. That opposite label need not be the minimizer
// on the original path. It suffices to keep a price no larger.
void extend(const Prices& other,bool reverse,int limit,D& d) {
    deque<U> todo;
    for(auto [u,p]:d)todo.push_back(u);
    auto relax=[&](U v,bool checking){
        int cost=d.at(v);
        visit(reverse?R:F,v,reverse,[&](U u,int delta){
            int y=cost+delta;
            auto it=d.find(u);
            if(it!=d.end()&&it->second<=y)return;
            bool ok=false;
            match(other,u,y,limit,[&](U,int,int){ok=true;});
            if(ok){
                assert(!checking);
                d[u]=y;
                todo.push_back(u);
            }
        });
    };
    while(!todo.empty()){
        U v=todo.front();
        todo.pop_front();
        relax(v,false);
    }
    for(auto [v,z]:d){
        take(v);
        relax(v,true);
    }
    cout<<(reverse?"Backward":"Forward")<<" closure "<<d.size()
        <<" cumulative queues "<<viable.size()<<endl;
}

void test(int l,int r) {
#ifdef LENGTH_CUT
    const int lg=l+r==2074?25:27;
    Prices f(lg,true),b(lg,true);
#else
    const int lg=l+r==7533?25:24;
    Prices f(lg,true),b(lg,true);
#endif
    window(f,false,l);
    window(b,true,r);
    int low=inf;
    D df,db;
    for(size_t i=0;i<f.keys.size();i++)if(f.weights[i]!=inf){
        U v=f.keys[i];
        match(b,v,f.weights[i],l+r,[&](U u,int a,int y){
            df[v]=f.weights[i];
            db[u]=a;
            low=min(low,y);
        });
    }
    cout<<"Cut labels "<<df.size()<<" "<<db.size()<<" minimum "<<low<<endl;
    extend(b,false,l+r,df);
    extend(f,true,l+r,db);
    assert(viable.count(177) && viable.count(0));
    cout<<"States"<<endl;
    for(auto u:viable)cout<<u<<"\n";
}

int main(int argc,char**argv) {
#ifdef LENGTH_CUT
    assert(argc==2&&(string(argv[1])=="2074"||string(argv[1])=="2444"));
#else
    assert(argc==2&&(string(argv[1])=="1"||string(argv[1])=="2"||string(argv[1])=="middle"||string(argv[1])=="saving"));
    bool wide=string(argv[1])=="2";
    bool middle=string(argv[1])=="middle";
#endif
    read();
    start=initial_tags|code(177);
    for(int i=1;i<65536;i++)if(dense[i])inv[dense[i]]=i;
    assert(!inv[0]);
#ifdef LENGTH_CUT
    alphaX=betaY=1;
    shrink=aligned_shrink=2;
    opener=25;
    potential();
    if(string(argv[1])=="2074")test(775,1299);
    else test(961,1483);
#else
    alphaX=middle?18:(wide?11:2);
    betaY=middle?43:(wide?27:5);
    shrink=wide?0:2;
    aligned_shrink=middle?2:0;
    opener=betaY*(45-shrink)-alphaX*(45-aligned_shrink);
    potential();
    if(middle)test(24100,39900);
    else if(wide)test(16200,26230);
    else if(string(argv[1])=="saving")test(2875,4658);
    else test(2850,4640);
#endif
}
