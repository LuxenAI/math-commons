// Before the mark, charge 72 for a page change and 36 for a
// mode change, waiving changes to 30. After the mark, charge
// 36 per change with one waiver. See PERIOD_PHASE.md.
struct PhasePrefix {
    static constexpr int limit=111;
    unordered_map<string,int> noHit,hit;
    struct Item {string q;int a,m;bool seen,free;};
    void compute(const vector<Rule>& all,bool rev){
        unordered_map<string,vector<Rule>> full,part;
        unordered_map<string,int> costs;
        vector<vector<Item>> bucket(limit+1);
        auto key=[](const Item& i) {
            return i.q+char(i.a)+char(i.m)+char(i.seen+2*i.free);
        };
        auto put=[&](Item i,int p){
            if(p+39*(!i.seen)>limit)return;
            auto [it,inserted]=costs.emplace(key(i),p);
            if(!inserted && it->second<=p)return;
            it->second=p;
            bucket[p].push_back(move(i));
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
                    put({r.y.substr(i+r.x.size()),r.a,r.m,false,true},body(r)-max(0,head(4)-head(r.m)));
        }
        for(int p=0;p<=limit;p++)for(size_t i=0;i<bucket[p].size();++i){
            Item item=bucket[p][i];
            if(p!=costs.at(key(item)))continue;
            auto& [q,a,m,h,f]=item;
            if(h)hit.emplace(q,p);
            noHit.emplace(q,p);
            if(costs.size()>3000000)throw runtime_error("phase prefix too large");
            auto step=[&](const Rule& r){
                if(!a && r.a)return;
                bool change=a!=r.a || m!=r.m;
                if(!h && !r.a)return;
                int charge=0;
                if(change && !(h ? f:r.a==30))
                    charge=(!h && a!=r.a) ? 72:36;
                int newCost=p+charge+body(r);
                if(newCost+39*(!h && !r.hit)>limit)return;
                string z=q+r.y;
                if(z.size()>r.x.size() && z.starts_with(r.x))
                    put({z.substr(r.x.size()),r.a,r.m,h||bool(r.hit),f&&!(h&&change)},newCost);
            };
            if((unsigned char)q.front()<128)put({q.substr(1)+q.front(),a,m,h,f},p);
            if(auto it=part.find(q);it!=part.end())for(auto& r:it->second)step(r);
            for(size_t k=1;k<=min(q.size(),size_t(3));k++)
                if(auto it=full.find(q.substr(0,k));it!=full.end())for(auto& r:it->second)step(r);
            for(size_t k=2;k<=min(q.size(),size_t(4));k++){
                string x=q.substr(0,k);
                if(rev)reverse(x.begin(),x.end());
                if(utfShape(x))step({q.substr(0,k),q.substr(0,k),26,4,0});
            }
        }
        cerr<<"phase "<<rev<<" "<<costs.size()<<" "<<noHit.size()<<" "<<hit.size()<<endl;
    }
    bool possible(const string& q,int page,int rem,bool seen){
        if(seen){
            if(rem>limit-39)return true;
            auto it=noHit.find(q);
            return it!=noHit.end() && it->second<=rem;
        }
        int budget=rem-head(4)-36-(page==30?0:head(13)+36);
        if(budget>limit)return true;
        auto it=hit.find(q);
        return it!=hit.end() && it->second<=budget;
    }
};
