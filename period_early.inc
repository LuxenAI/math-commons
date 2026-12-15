// Lower bounds on the body price before a suffix without a mark.
// No opening costs or label restrictions are used in this graph.
// See PERIOD_EARLY.md for the two openings added at lookup.
struct Early {
    static constexpr int limit=97;
    unordered_map<string,int> dist[2];
    void compute(const vector<Rule>& all,bool rev){
        unordered_map<string,vector<Rule>> full,part;
        vector<vector<pair<string,int>>> bucket(limit+1);
        auto put=[&](const string& q,int seen,int p){
            if(p+39*(!seen)>limit)return;
            auto [it,inserted]=dist[seen].emplace(q,p);
            if(!inserted && it->second<=p)return;
            it->second=p;
            bucket[p].emplace_back(q,seen);
        };
        for(auto r:all){
            if(!rev && !r.a)continue;
            if(rev){
                reverse(r.x.begin(),r.x.end());
                reverse(r.y.begin(),r.y.end());
            }
            full[r.x].push_back(r);
            for(size_t i=1;i<r.x.size();++i)part[r.x.substr(0,i)].push_back(r);
            if(r.a)for(size_t i=0;i+r.x.size()<r.y.size();++i)
                if(r.y.substr(i,r.x.size())==r.x)
                    put(r.y.substr(i+r.x.size()),r.hit,body(r));
        }
        for(int p=0;p<=limit;p++)for(size_t i=0;i<bucket[p].size();++i){
            // New states at p can reallocate this vector.
            auto [q,h]=bucket[p][i];
            if(p!=dist[h].at(q))continue;
            auto step=[&](const Rule& r){
                if(p+body(r)+39*(!h && !r.hit)>limit)return;
                string z=q+r.y;
                if(z.size()>r.x.size() && z.starts_with(r.x))
                    put(z.substr(r.x.size()),h||r.hit,p+body(r));
            };
            if((unsigned char)q.front()<128)put(q.substr(1)+q.front(),h,p);
            if(auto it=part.find(q);it!=part.end())for(auto& r:it->second)step(r);
            for(size_t k=1;k<=min(q.size(),size_t(3));k++)
                if(auto it=full.find(q.substr(0,k));it!=full.end())for(auto& r:it->second)step(r);
            for(size_t k=2;k<=min(q.size(),size_t(4));k++){
                string x=q.substr(0,k);
                if(rev)reverse(x.begin(),x.end());
                if(utfShape(x))step({q.substr(0,k),q.substr(0,k),26,4,0});
            }
        }
        cerr<<"early "<<rev<<" "<<dist[0].size()<<" "<<dist[1].size()<<endl;
    }
    bool possible(const string& q,int page,int rem){
        int budget=rem-head(4)-36-(page==30?0:head(13)+36);
        if(budget>limit)return true;
        auto it=dist[1].find(q);
        return it!=dist[1].end() && it->second<=budget;
    }
};
