// Backward exact price test with supplier bounds.
// See SHIFT_DEPTH.md and SHIFT_CHANNELS.md. The two caches test full keys. Eviction only repeats work.
#ifdef NDEBUG
#error Enable assertions
#endif
#include <bits/stdc++.h>
using namespace std;
using Byte=unsigned char;
string decode(string s){
    string q;
    assert(!(s.size()%2));
    for(size_t i=0;i<s.size();i+=2)q+=char(stoi(s.substr(i,2),nullptr,16));
    return q;
}
constexpr int width=33, inf=1000000;
int page(int l){return l==31?20:l==32?29:l;}
int label(int e,int m){
    if(m==8){assert(e==20);return 31;}
    if(m==13){assert(e==29||e==30);return e==29?32:30;}
    assert(m==4 && 1<=e && e<30);
    return e;
}
int header[width],weight[256],bound;
int price(string_view q){
    int t=0;
    for(Byte c:q)t+=weight[c];
    return t;
}
int fees(int l,int r){return int(page(l)!=page(r))*12+int(l!=r)*header[l];}
using Row=array<int,width>;
using Group=uint64_t;
Group bit(int l){return Group(1)<<l;}
bool cp(int l){return (l>=3 && l<=18)||(l>=21 && l<=24);}
int low(Group r){return __builtin_ctzll(r);}
int due(Group a,Group b){return a&b?0:fees(low(a),low(b));}
int best(const Row& v,Group r){
    int z=inf;
    while(r){z=min(z,v[low(r)]);r&=r-1;}
    return z;
}
struct Edge{string x,y;int l,c;Group g;};
struct Choices{
    vector<Edge> inverse;
    map<int,int> supplier;
    // Full visible words impose both a marginal and an absolute charge.
    struct Floor { int l,d,m; };
    vector<Floor> floors;
    void require(int l,int d,int m) {
        for(auto f:floors) if(f.l==l && f.d<=d && f.m<=m) return;
        erase_if(floors,[&](Floor f){return f.l==l && f.d>=d && f.m>=m;});
        floors.push_back({l,d,m});
    }
    void push(Edge e) {
        if (cp(e.l)) for(auto& a:inverse)if(cp(a.l)&&a.x==e.x&&a.y==e.y){
           a.g|=e.g;return;
        }
        inverse.push_back(e);
    }
    void put(int l,int v){
        auto [it,ok]=supplier.emplace(l,v);
        if(!ok)it->second=min(it->second,v);
    }
};
struct Book{
    unordered_map<string_view,Choices> exact,part;
    deque<string> pool;
    unordered_map<string,vector<pair<int,int>>> start,front;
    vector<string> targets;
    Book(){
        int hb,hk,hh,n,e,m,t;
        string a,b;
        cin>>bound>>hb>>hk>>hh;
        fill(header,header+width,hb);
        header[31]=hk;
        header[30]=header[32]=hh;
        for(int &x:weight)cin>>x;
        cin>>n;
        while(n--){cin>>a;targets.push_back(decode(a));}
        cin>>n;
        while(n--){cin>>a>>e>>m>>t;front[decode(a)].emplace_back(label(e,m),t);}
        int count=0;
        while(cin>>a>>e>>m>>b){
            int l=label(e,m);
            string x=decode(a),y=decode(b);
            int c=m==4?int(y.size())*8:13;
            int d=6*c+price(x)-price(y);
            assert(d>=0 && x.size()<=3 && y.size()<=3);
            Edge rule{x,y,l,c,bit(l)};
            pool.push_back(y);
            string_view code=pool.back();
            exact[code].push(rule);
            exact[code].put(l,d);
            for(size_t k=0;k<y.size();k++){
                auto &row=part[code.substr(k)];
                row.put(l,d);
                if(k && x.ends_with(code.substr(0,k)))row.push(rule);
            }
            if(y.size()>x.size() && y.starts_with(x))
                start[y.substr(x.size())].emplace_back(l,c);
            if(y.size()==3 && x.size()==1 && y[1]==x[0])
                start[y.substr(2)].emplace_back(l,c);
            count++;
        }
        assert(cin.eof() && count==181938);
        for(auto &[q,r]:start)for(auto [l,v]:r)
            assert(page(l)==26 || page(l)>=28);
    }
};
int utf(string_view w,bool partial){
    Byte b=w[0];
    int n=w.size();
    for(Byte a:w.substr(1))if((a&192)!=128)return 0;
    if((n==2 && b>=194 && b<=223)||(n==3 && b>=224 && b<=239)||
       (n==4 && b>=240 && b<=244))return n;
    return partial && n<=3 && b>=128 && b<=191 ? n+1:0;
}
struct Solver:Book {
    struct Cache{string q; Row v;};
    vector<Cache> memo=vector<Cache>(1<<19);
    struct Visit{string q;Group l=0; int best=-1;};
    vector<Visit> seen=vector<Visit>(1<<22);
    Row initial;
    Row distance[256];
    void useful(){
        // Lower bound for ever holding byte b, charged through the transition
        // to the following label. Nodes (b,label) are ordered by surplus.
        using Item=pair<int,int>;
        vector<vector<Item>> edges(256*width);
        auto id=[](int b,int l){return b*width+l;};
        priority_queue<Item,vector<Item>,greater<Item>> pq;
        auto relax=[&](int z,int c){
            int& v=distance[z/width][z%width];
            if(c<v){v=c;pq.emplace(c,z);}
        };
        for(int c=0;c<256;c++) {
            distance[c].fill(inf);
            for(int l=0;l<width;l++)for(int r=0;r<width;r++)
                edges[id(c,l)].emplace_back(id(c,r),6*fees(l,r));
        }
        for(auto& [q,v]:start)for(auto [l,c]:v)for(Byte b:q)relax(id(b,l),6*c-price(q));
        for(auto& [y,v]:exact)for(auto& e:v.inverse){
            int cost=6*e.c+price(e.x)-price(e.y);
            for(Group g=e.g;g;g&=g-1)for(Byte b:e.y)
                edges[id(Byte(e.x[0]),low(g))].emplace_back(id(b,low(g)),cost);
        }
        while(!pq.empty()){
            auto [c,z]=pq.top();pq.pop();
            if(distance[z/width][z%width]!=c)continue;
            for(auto [v,d]:edges[z])relax(v,c+d);
        }
        for(auto& [y,v]:part) v.supplier.clear();
        for(auto& [y,v]:exact)for(auto& e:v.inverse){
            int delta=6*e.c+price(e.x)-price(e.y);
            for(Group g=e.g;g;g&=g-1){
                int l=low(g);
                for(size_t k=0;k<e.y.size();k++){
                    size_t need=e.x.size();
                    for(size_t i=1;i<=k && i<e.x.size();i++)
                        if(e.x.ends_with(y.substr(0,i)))need=e.x.size()-i;
                    int source=0;
                    for(size_t j=0;j<need;j++)source=max(source,distance[Byte(e.x[j])][l]);
                    int m=source+delta;
                    if(k==0)v.require(l,delta,m);
                    if(k>=e.x.size() && y.starts_with(e.x))
                        m=min(m,6*e.c-price(y.substr(e.x.size())));
                    if(k==2 && e.x.size()==1 && y[1]==e.x[0])
                        m=min(m,6*e.c-price(y.substr(2)));
                    part.at(y.substr(k)).put(l,max(0,m-initial[l]));
                }
            }
        }
    }
    long long steps=0,calls=0,visits=0,builds=0;
    Solver(){
        for(int l=0;l<width;l++)
            initial[l]=(page(l)==26 || page(l)>=28)?0:144;
        useful();
    }
    // Minimize surplus and header cost by the following label, in sixths.
    Row supply(string_view q){
        if(q.empty())return initial;
        auto &slot=memo[hash<string_view>{}(q)%memo.size()];
        if(q==slot.q)return slot.v;
        builds++;
        Row v;
        v.fill(inf);
        int common=inf;
        for(size_t n=1;n<=min(q.size(),size_t(4));n++){
            string_view w=q.substr(q.size()-n);
            bool first=q.size()==n,plain=n==1 && Byte(w[0])<128;
            int size=utf(w,first);
            auto &table=first?part:exact;
            auto it=table.find(w);
            if(!plain && !size && it==table.end())continue;
            Row prev=supply(q.substr(0,q.size()-n));
            if(plain)for(int j=0;j<width;j++)
                v[j]=min(v[j],max(prev[j],distance[Byte(w[0])][j]));
            auto add=[&](int l,int delta,int floor=0){
                int cost=max(prev[l]+delta,floor);
                v[l]=min(v[l],cost);
                int paid=cost+6*header[l];
                common=min(common,paid+72);
                if(page(l)==20 || page(l)==29){
                    int r=l==20?31:l==29?32:page(l);
                    v[r]=min(v[r],paid);
                }
            };
            if(size){
                int fee=0;
                for(Byte b:w)fee=max(fee,distance[b][26]);
                add(26,48*size,48*size+fee);
            }
            if(it!=table.end()){
                if(first)for(auto [l,d]:it->second.supplier)add(l,d);
                else for(auto [l,d,m]:it->second.floors)add(l,d,m);
            }
        }
        for(int &value:v)value=min(value,common);
        slot.q=q;slot.v=v;
        return v;
    }
    // q is the remaining lead. r is the already paid right label.
    // The largest remaining allowance dominates each smaller visit.
    void search(const string &q,Group r,int left){
        assert(!q.empty());
        if(left<int(q.size())*12)return;
        calls++;
        auto &old=seen[(hash<string>{}(q)^((r*0x9e3779b97f4a7c15ull>>19)))%seen.size()];
        if(old.l==r && old.best>=left && old.q==q)return;
        old={q,r,left};
        if(price(q)+best(supply(q),r)>6*left)return;
        visits++;
        auto meet=front.find(q);
        if(meet!=front.end())for(auto [l,t]:meet->second)
            assert(t-(12+header[low(r)]-due(r,bit(l)))>left);
        if(left+12+header[low(r)]<=bound)return;
        if(Byte(q.back())<128){
            string p=q.back()+q.substr(0,q.size()-1);
            if(p!=q)search(p,r,left);
        }
        auto root=start.find(q);
        if(root!=start.end())for(auto [l,t]:root->second)assert(t+due(bit(l),r)>left);
        auto expand=[&](auto &table,string_view w){
            auto it=table.find(w);
            if(it==table.end())return;
            string_view tail=string_view(q).substr(0,q.size()-w.size());
            Row v=supply(tail);
            int p0=price(tail);
            for(auto &[x,y,l,t,h]:it->second.inverse){
                int n=int(q.size()+x.size())-int(y.size());
                if(n<=0)continue;
                steps++;
                Group g=(h&r)?h&r:h;
                int remain=left-t-due(h,r);
                if(remain<12*n)continue;
                if(w.size()==y.size() && price(x)+p0+best(v,g)>6*remain)continue;
                string p=(x+q).substr(0,n);
                assert(p+y==x+q);
                search(p,g,remain);
            }
        };
        if(q.size()<3)expand(part,q);
        for(size_t n=1;n<=min(q.size(),size_t(4));n++){
            auto w=string_view(q).substr(q.size()-n);
            if(utf(w,false))search(string(w)+q.substr(0,q.size()-n),bit(26),left-8*int(n)-due(bit(26),r));
            expand(exact,w);
        }
    }
};
// Costs for concrete prefixes are computed independently in both directions.
// A valid prefix must survive the supplier tests at every intermediate queue.
void control(Solver& proof,istream& data,int n){
    assert(n>=2);
    struct Item{string x,y,q;int l,t;};
    vector<Item> items;
    string q;
    int last=0,left=0;
    for(int i=0;i<n;i++){
        string a,b;
        int e,m;
        data>>a>>b>>e>>m;
        string x=decode(a),y=decode(b);
        assert((q+y).starts_with(x));
        q=(q+y).substr(x.size());
        assert(!q.empty());
        int l=label(e,m),t=(m==4?8*int(y.size()):13);
        if(!i)left+=12+header[l];
        else left+=fees(l,last);
        left+=t;
        items.push_back({x,y,q,l,t});
        last=l;
    }
    assert(find(proof.targets.begin(),proof.targets.end(),q)!=proof.targets.end());
    left-=12+header[30]-fees(30,last);
    Group r=bit(30);
    bool split=false;
    for(int i=n-1;i>=0;i--){
        auto& [x,y,target,l,t]=items[i];
        assert(price(target)+best(proof.supply(target),r)<=6*left);
        if(left+12+header[low(r)]<=bound){
            bool met=false;
            for(auto [origin,c]:proof.front.at(target))
                if(c-(12+header[low(r)]-due(r,bit(origin)))<=left)met=true;
            assert(met);
            split=true;
        }
        if(!i){
            bool start=false;
            for(auto [origin,c]:proof.start.at(target))
                if(origin==l&&c==t&&c+due(bit(l),r)<=left)start=true;
            assert(start);
            break;
        }
        bool entire=target.size()>=y.size();
        auto& table=entire?proof.exact:proof.part;
        auto it=table.find(entire?y:target);
        assert(it!=table.end());
        Group h=0;
        for(auto& e:it->second.inverse)if(e.x==x&&e.y==y&&(e.g&bit(l)))h=e.g;
        assert(h);
        left-=t+due(h,r);
        r=(h&r)?h&r:h;
        if(entire){
            string tail=target.substr(0,target.size()-y.size());
            assert(price(x)+price(tail)+best(proof.supply(tail),r)<=6*left);
        }
    }
    assert(split);
}
int main(int argc,char **argv){
    Solver proof;
    if(argc==3 && string(argv[1])=="--controls"){
        // Every reached forward prefix is an independent upper bound
        // on all byte distances and on the entire supplier table row.
        int rows=0;
        for(auto& [q,labels]:proof.front){
            auto values=proof.supply(q);
            for(auto [l,t]:labels){
                int surplus=6*(t-12-header[l])-price(q);
                for(Byte b:q)assert(proof.distance[b][l]<=surplus);
                for(int r=0;r<width;r++)assert(values[r]<=surplus+6*fees(l,r));
                rows++;
            }
        }
        cout<<"Verified "<<rows<<" forward labels and "<<rows*width
            <<" supplier inequalities"<<endl;
        ifstream f(argv[2]);
        int n,total=0;
        while(f>>n){control(proof,f,n);total++;}
        assert(f.eof() && total==5);
        cout<<"Verified "<<total<<" complete prefix controls"<<endl;
        return 0;
    }
    assert(argc==2 || argc==int(proof.targets.size())+2);
    int cap=stoi(argv[1]),next=2;
    for(const string &q:proof.targets){
        int limit=cap-(argc>2?stoi(argv[next++]):0);
        assert(limit>=0 && limit<=cap);
        proof.search(q,bit(30),limit);
        cout<<"Excluded "<<limit<<" calls "<<proof.calls<<" built "<<proof.builds<<" expanded "<<proof.visits<<" steps "<<proof.steps<<endl;
    }
}
