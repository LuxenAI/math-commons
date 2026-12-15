// Backward exact price test with supplier bounds.
// See SHIFT_DEPTH.md. The two caches test full keys. Eviction only repeats work.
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
struct Edge{string x,y;int l,c;};
struct Choices{
    vector<Edge> inverse;
    map<int,int> supplier;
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
            Edge rule{x,y,l,c};
            pool.push_back(y);
            string_view code=pool.back();
            exact[code].inverse.push_back(rule);
            exact[code].put(l,d);
            for(size_t k=0;k<y.size();k++){
                auto &row=part[code.substr(k)];
                row.put(l,d);
                if(k && x.ends_with(code.substr(0,k)))row.inverse.push_back(rule);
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
    struct Visit{string q;int l=0,best=-1;};
    vector<Visit> seen=vector<Visit>(1<<22);
    Row initial;
    long long steps=0,calls=0,visits=0,builds=0;
    Solver(){
        for(int l=0;l<width;l++)
            initial[l]=(page(l)==26 || page(l)>=28)?0:144;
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
            if(plain)for(int j=0;j<width;j++)v[j]=min(v[j],prev[j]);
            auto add=[&](int l,int delta){
                int cost=prev[l]+delta;
                v[l]=min(v[l],cost);
                int paid=cost+6*header[l];
                common=min(common,paid+72);
                if(page(l)==20 || page(l)==29){
                    int r=l==20?31:l==29?32:page(l);
                    v[r]=min(v[r],paid);
                }
            };
            if(size)add(26,48*size);
            if(it!=table.end())for(auto [l,d]:it->second.supplier)add(l,d);
        }
        for(int &value:v)value=min(value,common);
        slot.q=q;slot.v=v;
        return v;
    }
    // q is the remaining lead. r is the already paid right label.
    // The largest remaining allowance dominates each smaller visit.
    void search(const string &q,int r,int left){
        assert(!q.empty());
        if(left<int(q.size())*12)return;
        calls++;
        auto &old=seen[(hash<string>{}(q)^(r*0x9e3779b9u))%seen.size()];
        if(old.l==r && old.best>=left && old.q==q)return;
        old={q,r,left};
        if(price(q)+supply(q)[r]>6*left)return;
        visits++;
        auto meet=front.find(q);
        if(meet!=front.end())for(auto [l,t]:meet->second)
            assert(t-(12+header[r]-fees(r,l))>left);
        if(left+12+header[r]<=bound)return;
        if(Byte(q.back())<128){
            string p=q.back()+q.substr(0,q.size()-1);
            if(p!=q)search(p,r,left);
        }
        auto root=start.find(q);
        if(root!=start.end())for(auto [l,t]:root->second)assert(t+fees(l,r)>left);
        auto expand=[&](auto &table,string_view w){
            auto it=table.find(w);
            if(it==table.end())return;
            for(auto &[x,y,l,t]:it->second.inverse){
                int n=int(q.size()+x.size())-int(y.size());
                if(n<=0)continue;
                steps++;
                int remain=left-t-fees(l,r);
                if(remain<12*n)continue;
                string p=(x+q).substr(0,n);
                assert(p+y==x+q);
                search(p,l,remain);
            }
        };
        if(q.size()<3)expand(part,q);
        for(size_t n=1;n<=min(q.size(),size_t(4));n++){
            auto w=string_view(q).substr(q.size()-n);
            if(utf(w,false))search(string(w)+q.substr(0,q.size()-n),26,left-8*int(n)-fees(26,r));
            expand(exact,w);
        }
    }
};
int main(int argc,char **argv){
    assert(argc==2);
    Solver proof;
    int limit=stoi(argv[1]);
    for(const string &q:proof.targets){
        proof.search(q,30,limit);
        cout<<"Excluded "<<limit<<" calls "<<proof.calls<<" built "<<proof.builds<<" expanded "<<proof.visits<<" steps "<<proof.steps<<endl;
    }
}
