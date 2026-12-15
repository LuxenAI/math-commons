// Included inside Search when checking PERIOD_Q.md.
    array<unordered_map<string,int>,31> direct;
    bool mayMark(const State& s,int p) const{
        if(s.page!=26 || s.r.size()>40)return true;
        // If a change precedes S, then at most one declaration follows S.
        if(dir>0 && p+177<=cap){
            if(p+185<=cap && s.extra<QR_H7)return true;
            if(cap-p-89>112)return true;
            for(int a=3;a<=30;a++){
                auto it=direct[a].find(s.r);
                if(it!=direct[a].end() && it->second<=cap-p-89)return true;
            }
        } else if(dir<0 && p+32+65+124<=cap)return true;
        return projectMark(s.r,QR_H7-s.extra);
    }
    // Project the known prefix onto F then S. Zero room forces S.
    bool projectMark(const string& q,int room) const{
        if(q.size()>40)return true;
        int a[42]={},b[42]={};
        int n=q.size();
        for(int i=n-1;i>=0;i--){
            int v=(unsigned char)q[i];
            b[i]=v<128?b[i+1]:100;
            a[i]=v<128?a[i+1]:100;
            for(int k=1;k<=min(3,n-i);k++){
                auto z=q.substr(i,k);
                for(int page:{26,30}){
                    auto it=fixed[page].find(z);
                    if(it!=fixed[page].end())for(auto& t:it->second){
                        if(page==30)b[i]=min(b[i],t.dot?0:b[i+k]);
                        else a[i]=min(a[i],int(t.y.size())-1+a[i+k]);
                    }
                    if(k==n-i && partial[page].contains(z)){
                        if(page==30)b[i]=0;else a[i]=min(a[i],1);
                    }
                }
            }
            a[i]=min(a[i],b[i]);
            // Uncatalogued UTF-8 identities of two to four bytes.
            for(int j=2;j<=4;j++) a[i]=min(a[i],j-1+a[min(i+j,n)]);
        }
        return a[0]<=room;
    }
    Mask singles[256]={};
    Mask paired[2][256][256]={};
    static constexpr Mask multi=(1u<<20)|(1u<<26)|(1u<<28)|(1u<<29)|(1u<<30);
    Mask finalPages(const string& q) const{
        unsigned char a=q.front(),b=q.back();
        Mask bits=q.size()==1?singles[a]:paired[1][b][a];
        for(size_t i=1;i<q.size() && bits;i++)bits &= paired[0][(unsigned char)q[i-1]][(unsigned char)q[i]];
        return bits|multi;
    }
    void readPairs(const string& pairs){
        ifstream fm(pairs);
        int d,i,j,k,b;
        while(fm>>d>>i>>j>>k>>b) if(d==dir){
            if(i<0)singles[j]=b;
            else paired[k][i][j]=b;
        }
        assert(fm.eof());
    }
    void readDirect(const string& paths,const string& pairs){
        readPairs(pairs);
        if(dir<0) return;
        ifstream fi(paths);
        int a,c; string q;
        while(fi>>a>>q>>c)direct[a][unhex(q)]=c;
        assert(fi.eof() && !direct[30].empty());
    }
    bool directPossible(const State& s,int room)const{
        auto check=[&](int a){auto it=direct[a].find(s.r);return it!=direct[a].end()&&it->second<=room;};
        return check(30) || (s.page!=30 && check(s.page));
    }
    struct Closing {int any; Mask pages;};
    unordered_map<string,Closing> canClose;
    void prepareClose(){
        // Relax each remaining high scalar to eight bits. A page also
        // admits a final unmarked word in reverse scan direction.
        array<vector<const Edge*>,256> back;
        using Layer=unordered_map<string,Mask>;
        Layer row;
        Mask all=0;
        for(auto& [x,list]:exact)for(auto& t:list){
            Mask m=1u<<t.page;
            all|=m;
            auto& y=t.y;
            if(x.size()>y.size() && x.ends_with(y))row[x.substr(0,x.size()-y.size())]|=m;
            if(x.size()==y.size()+2 && x.substr(1,1)==y)row[x.substr(0,1)]|=m;
            back[(unsigned char)y.back()].push_back(&t);
        }
        if(dir<0)row["\x83"]=all;
        for(auto& [q,m]:row)for(unsigned char a:q)assert(a>=128);
        for(int i=1;i<=10;i++){
            Layer next;
            for(auto& [q,pages]:row){
                Mask fresh=pages;
                auto [it,first]=canClose.try_emplace(q,Closing{8*i,0});
                fresh &= ~it->second.pages;
                it->second.pages |= fresh;
                if(!fresh || i==10)continue;
                if(fresh&(1u<<26))assert(dir<0 && q=="\x83");
                for(auto t:back[(unsigned char)q.back()]){
                    Mask m=fresh&(1u<<t->page);
                    if(!m)continue;
                    auto& y=t->y;
                    if(q.size()>=y.size()&&!q.ends_with(y))continue;
                    string z=t->x+q;
                    if(z.size()<=y.size() || !z.ends_with(y))continue;
                    z.resize(z.size()-y.size());
                    for(size_t j=0;j<z.size();j++){
                        auto& value=next[z];
                        if(value&m)break;
                        value|=m;
                        if((unsigned char)z.back()>=128)break;
                        rotate(z.begin(),z.end()-1,z.end());
                    }
                }
            }
            row.swap(next);
        }

    }
    bool willChange(const State& s,int bodyRoom,int scoreRoom,int& fuel)const{
        if(bodyRoom<8 || scoreRoom<0 || 8*int((s.r.size()+1)/2)>bodyRoom)return false;
        if(--fuel<0 || bodyRoom>87)return true;
        if(auto it=canClose.find(s.r);it!=canClose.end() && it->second.any<=bodyRoom)return true;
        if(bodyRoom<16 || (s.page==26 && s.extra==QR_H7))return false;
#ifdef QR_Q12
        if(s.page==26)return affordable(3,s.r,bodyRoom);
#else
        if(s.page==26)return true;
#endif
        auto onward=[&](const auto& row,const string& prefix){
            auto it=row.find(prefix);
            if(it==row.end())return false;
            for(auto& t:it->second){
                int extra=s.extra+(t.mode==4?int(t.y.size())-1:0);
                if(extra>QR_H7)continue;
                auto common=s.mask&t.mask;
                int cost=price(s,t);
                int delta=unitScore(t,cost,common!=0);
                if(delta>scoreRoom || cost+8>bodyRoom)continue;
                string z=s.r+t.y;
                if(z.size()>t.x.size() && z.starts_with(t.x)){
                    State next{z.substr(t.x.size()),common?common:t.mask,t.page,t.mode,s.first,true,s.crossed,extra,false};
                    if(willChange(next,bodyRoom-cost,scoreRoom-delta,fuel))return true;
                }
            }
            return false;
        };
        if((unsigned char)s.r[0]<128)return true;
        if(onward(partial[s.page],s.r))return true;
        for(size_t i=1;i<=min(size_t(3),s.r.size());i++)if(onward(fixed[s.page],s.r.substr(0,i)))return true;
        return false;
    }
    bool shortEnd(const string& q,int page,int mode,int room,int& fuel) const{
        if(room<8 || int((q.size()+1)/2)*8>room)return false;
        if(room<=64){
            auto it=bounded.find(q);
            if(it==bounded.end())return false;
            for(auto t:it->second) {
                if(t.page!=page && (dir>0 || t.page))continue;
                int open=(page!=t.page||mode!=t.mode)?header(t.mode):0;
                if(t.price+open<=room)return true;
            }
            return false;
        }
        if(room<=87){
            auto it=canClose.find(q);
            return it!=canClose.end() && (it->second.pages&(1u<<page));
        }
        if(page==26)return dir<0 && q=="\x83";
        if(--fuel<0)return true;
        string q2=q;
        for (size_t r=0;r<q.size();r++){
            if(dir<0 && page && q2=="\x83")return true;
            auto probe=[&](const auto& row,const string& prefix){
                auto it=row.find(prefix);
                if(it==row.end())return false;
                for(auto& t:it->second) {
                    string z=q2+t.y;
                    if(t.x.size()>=z.size()){
                        if(t.x.starts_with(z))return true;
                    }else if(z.starts_with(t.x)&&shortEnd(z.substr(t.x.size()),page,t.mode,room-body(t)-(t.mode==mode?0:header(t.mode)),fuel))return true;
                }
                return false;
            };
            if(probe(partial[page],q2))return true;
            for(size_t i=1;i<=min(size_t(3),q2.size());i++) if(probe(fixed[page],q2.substr(0,i)))return true;
            if ((unsigned char)q2[0]>=128) break;
            rotate(q2.begin(),q2.begin()+1,q2.end());
        }
        return false;
    }
    bool nextPages(const State& s,int p,int f) {
        bool ending=false;
        bool unmarked=!s.dot && (f+316>budget || (s.page==26 && p+(dir>0?177:221)>cap));
        bool stuck=s.dot && f+96>budget;
        auto probe=[&](auto& byWord,auto& extended) {
            if(auto it=extended.find(s.r);it!=extended.end())for(auto& t:it->second) visit(s,p,f,t);
            for(size_t i=1;i<=min(size_t(3),s.r.size());++i) {
                auto it=byWord.find(s.r.substr(0,i));
                if(it!=byWord.end()) for(auto& t:it->second) visit(s,p,f,t);
            }
        };
        auto page=[&](int a) {probe(fixed[a],partial[a]);};
        if(s.dot && !stuck && f+192>budget){
            Mask allowed=finalPages(s.r);
            if(cap-p<=111){
                auto it=canClose.find(s.r);
                allowed &= 1u|(it==canClose.end()?0:it->second.pages);
            }
            allowed|=1u<<s.page;
            for(unsigned a=0;a<=30;a++)if((allowed>>a)&1)page(a);
        }else if(unmarked || stuck) {
            page(s.page);
            if(unmarked && s.page!=30) page(30);
            if(stuck && dir<0 && s.page) page(0);
            ending=s.page!=26;
        }else probe(exact,longer);
        return ending;
    }

#ifdef QR_Q12
    // 1 immediately after dot, 2 before S, 3 UTF-8 in first exit
    // group, other tags before S on that page. See PERIOD_Q12.md.
    array<unordered_map<string,int>,31> two;
    set<string> shared;
    void readTwo(const string& path){
        ifstream input(path);
        int side,tag,weight;
        string code;
        while(input>>side>>tag>>code>>weight)
            if(side==dir)two.at(tag)[unhex(code)]=weight;
        assert(input.eof());
        for(int label:{1,2,3,20,26,28,29})assert(!two[label].empty());
    }
    bool affordable(int label,const string& q,int room) const{
        auto it=two[label].find(q);
        return it!=two[label].end() && it->second<=room;
    }
    bool beforeMark(const State& s,int p,int f) const{
        int label=s.page;
        if(s.page==30 && f+316>budget)label=2;
        else if(label!=20 && label!=26 && label!=28 && label!=29)return true;
        int room=cap-p-(label==2?61:89);
        return room>87 || affordable(label,s.r,room) ||
               (dir>0 && directPossible(s,room+24));
    }
#endif
