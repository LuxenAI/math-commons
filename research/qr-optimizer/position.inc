// Length and position of one or two neighbours in the queue.
// Scores are m+d. See POSITION.md and position.py.
struct PositionBound {
    static constexpr int N=15,INF=30000;
    using Item=pair<int,int>;
    vector<unsigned short> P[N+1],S[N+1];
    int val(int n,int i,int a,int b) const {
        return P[n][i*65536+256*a+b];
    }
    int one(int n,int i,int a) const {return S[n][i*256+a];}
    int bound(const string& r) const {
        int n=r.size();
        if(!n || n>N)return 0;
        if(n==1)return one(1,0,(unsigned char)r[0]);
        int ans=val(n,n-1,(unsigned char)r.back(),(unsigned char)r.front());
        for(int i=1;i<n;i++)ans=max(ans,val(n,i-1,(unsigned char)r[i-1],(unsigned char)r[i]));
        return ans;
    }
    void build(const vector<Edge>& rules) {
        vector<int> unary[256];
        vector<Edge> big;
        int cost[4]={INF,INF,INF,INF};
        for(auto& e:rules) {
            int x=e.x.size();
            if (!x || x>3 || e.y.size()!=1 || (unsigned char)e.y[0]<128 || e.d<0)
                throw runtime_error("Unexpected position rule");
            if(x==1) {
                if(e.d) throw runtime_error("Unexpected unary cost");
                unary[(unsigned char)e.y[0]].push_back((unsigned char)e.x[0]);
            }else big.push_back(e);
            cost[x]=min(cost[x],e.d+1);
            if(x==3 && e.x[1]==e.y[0])
                throw runtime_error("Unexpected strict crossing");
        }
        for(int n=1;n<=N;n++) {
            priority_queue<Item> todo;
            S[n].assign(n*256,INF);
            auto mark=[&](int i,int a,int c){
                int key=i*256+a;
                if(S[n][key]>c) {
                    S[n][key]=c;
                    todo.emplace(-c,key);
                }
            };
            // A shorter queue already has its complete labels.
            // A touched mark moves to its last letter y.
            for(auto& e:big) {
                int h=e.x.size(),next=n+1-h,y=(unsigned char)e.y[0];
                if(next<0)continue;
                if(!next && e.x.back()!=e.y[0])continue;
                int price=e.d+1+(next?one(next,next-1,y):0);
                for(int j=0;j<min(h,n);j++)mark(j,(unsigned char)e.x[j],price);
            }
            for(int h=2;h<=3;h++)for(int i=h;i<n;i++)for(int a=0;a<256;a++)
                mark(i,a,cost[h]+one(n+1-h,i-h,a));
            // Undo every length-preserving step at unit cost.
            while(!todo.empty()){
                auto [neg,key]=todo.top();todo.pop();
                if(-neg!=S[n][key])continue;
                int i=key/256,a=key%256;
                if(i<n-1)mark(i+1,a,1-neg);
                else for(int c:unary[a])mark(0,c,1-neg);
            }
            if(n<2)continue;
            P[n].assign(n*65536,INF);
            auto pairmark=[&](int i,int a,int b,int c){
                int key=i*65536+a*256+b;
                if(P[n][key]>c) {
                    P[n][key]=c;
                    todo.emplace(-c,key);
                }
            };
            // Untouched adjacent pairs shift toward the front.
            for(int h=2;h<=3;h++)for(int i=h;i<n-1;i++)
                for(int a=0;a<256;a++)for(int b=0;b<256;b++)
                    pairmark(i,a,b,cost[h]+val(n+1-h,i-h,a,b));
            for(auto& e:big){
                int h=e.x.size(),next=n+1-h,y=(unsigned char)e.y[0],price=e.d+1;
                if(next<0 || (!next && e.x.back()!=e.y[0]))continue;
                // If both letters are consumed they merge into y.
                // Otherwise an internal pair wraps or vice versa.
                int both=price+(next?one(next,next-1,y):0);
                for(int i=0;i+1<min(h,n);i++)
                    pairmark(i,(unsigned char)e.x[i],(unsigned char)e.x[i+1],both);
                if(h>=n)pairmark(n-1,(unsigned char)e.x[n-1],(unsigned char)e.x[0],both);
                else for(int a=0;a<256;a++){
                    pairmark(h-1,(unsigned char)e.x.back(),a,price+val(next,next-1,y,a));
                    pairmark(n-1,a,(unsigned char)e.x[0],price+val(next,next-2,a,y));
                }
            }
            while(!todo.empty()){
                auto [neg,key]=todo.top();todo.pop();
                if(-neg!=P[n][key])continue;
                int i=key>>16,a=(key>>8)&255,b=key&255;
                if(i<n-2)pairmark(i+1,a,b,1-neg);
                else if(i==n-2)for(int c:unary[b])pairmark(n-1,a,c,1-neg);
                else for(int c:unary[a])pairmark(0,c,b,1-neg);
            }
        }
    }
};
