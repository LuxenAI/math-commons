// The extra adjustment is the least adjusted suffix cost after
// prepending up to Depth cells. Stop at an unmarked residual.
constexpr int Depth=12, Radius=365000;
using Z = int64_t;
Z den, letter[65536], pending[512];
bool marked[65536];
int price[64][64];
int initial(const Queue& q,Z& b) {
    b=pending[q.prefix()];
    int count=0;
    for(int j=0;j<q.n;j++){ count+=marked[q.a[j]]; b+=letter[q.a[j]]; }
    return count;
}
// One inverse edge. Except for the adjacent boundary cost, every
// price change depends only on this local rule.
struct Step {
    Z shift;
    int delta, marks;
    C head, tag;
};
using Moves=vector<Step>;
unordered_map<U,Moves> preceding;
const Moves* singles[65536];
bool pair_last[65536];
unordered_map<U,array<int,64>> minimum_gap;
void setup(const char* path,const char* markers) {
    ifstream in(path);
    assert(in>>den && den>0 && den<=10000000);
    int k,count=0;Z z;
    while(in>>k){
        assert(in>>z && k && k>-512 && k<65536 && -100000000000LL<z && z<100000000000LL);
        (k<0?pending[-k]:letter[k])=z;
        count++;
    }
    assert(in.eof() && count==8743);
    ifstream mark(markers);
    count=0;
    while(mark>>k){
        assert(k>0 && k<65536 && k!=177 && !marked[k]);
        marked[k]=true;count++;
    }
    assert(mark.eof() && count==3850);
    for(int i=0;i<64;i++)for(int j=0;j<64;j++)
        price[i][j]=j?charge(i,j)*scale:0;
    for(const auto& [key,rows]:forward_rules){
        auto& gap=minimum_gap[key];
        gap.fill(100000000);
        for(const auto& row:rows){
            int j=row.tag&63;
            for(int i=1;i<64;i++)
                gap[i]=min(gap[i],L[i]+price[i][j]-H[j]);
        }
    }
    for(const auto& [key,rows]:reverse_rules){
        int p=key>>32,x=(key>>16)&65535,y=key&65535;
        assert(x || !y);
        if(y)pair_last[y]=true;
        auto& moves=preceding[key];
        for(const auto& row:rows){
            int r=row.tag>>6,c=row.x,i=row.tag&63;
            // The only zero-output step ending with empty prefix
            // is the closer at empty queue.
            assert(p || x || !c);
            Z w=pending[r]-pending[p]+letter[c]-letter[x]-letter[y];
            int d=extra+P[r]-P[p]+V[c]-V[x]-V[y]+H[i];
            moves.push_back({w,d,marked[c]-marked[x]-marked[y],C(c),row.tag});
        }
    }
    for(auto& item:preceding){
        U key=item.first;
        if(!(key>>32) && !(key&65535))singles[(key>>16)&65535]=&item.second;
    }
}
// Compare the depth-limited adjustment at residual (p,q), with
// next label j, to need without constructing a tree. All ancestors
// prepend at most one head. Reserve that space before the queue.
bool high(C* a,int n,int p,int j,int depth,Z b,int count,int need) {
    if(need>Radius)return false;
    if(need<=-Radius || b>=den*need)return true;
    if(!depth || count<2 || n>=Max)return false;
    for(int k=p?0:1;k<=min(n,2);k++){
        int m=n-k;
        const Moves* list;
        if(!p && k==1)list=singles[a[m]];
        else{
            if(k==2 && !pair_last[a[m+1]])continue;
            auto it=preceding.find(rulekey(p,k?a[m]:0,k==2?a[m+1]:0));
            list=it==preceding.end()?nullptr:&it->second;
        }
        if(!list)continue;
        for(const auto& step:*list){
            if(!step.head && m)continue;
            int i=step.tag&63;
            int d=step.delta+price[i][j]-H[j];
            assert(d>=0);
            C* prev=a-(step.head!=0);
            if(step.head)*prev=step.head;
            if(!high(prev,m+(step.head!=0),step.tag>>6,i,depth-1,
                     b+step.shift,count+step.marks,need-d))return false;
        }
    }
    return true;
}
bool accept(const Queue& q,bool reverse,int slack) {
    Z b;
    int count=initial(q,b);
    C buf[Max+Depth];C* a=buf+Depth;
    int p=q.prefix(),i=q.tag&63;
    if(reverse){
        if(slack>Radius)return true;
        if(slack<=-Radius || b>=den*slack)return false;
        if(count<2)return true;
        copy_n(q.a,q.n,a);
        return !high(a,q.n,p,i,Depth,b,count,slack);
    }
    U key=rulekey(p,q.n?q.a[0]:0);
    auto it=minimum_gap.find(key);
    if(it==minimum_gap.end())return clamp(b,-Radius*den,Radius*den)>=den*(1-slack);
    int gap=it->second[i];
    assert(gap>=0);
    if(clamp(b,-Radius*den,Radius*den)>=den*(1-slack+gap))return true;
    if(count<2)return false;
    copy_n(q.a,q.n,a);
    for(const auto& row:forward_rules.at(key)){
        int j=row.tag&63;
        int need=1-slack+L[i]+price[i][j]-H[j];
        if(high(a,q.n,p,j,Depth,b,count,need))return true;
    }
    return false;
}
