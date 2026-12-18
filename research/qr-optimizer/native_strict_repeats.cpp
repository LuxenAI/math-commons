// Lower bounds on equal-mode adjacencies in complete strict reader shifts.
// A queue slot holds a nonzero scalar index. A pending UTF-8 prefix, if
// present, uses the high slot and a disjoint range of indices.
#include <algorithm>
#include <bitset>
#include <cassert>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <unordered_map>
#include <unordered_set>
#include <vector>
#ifdef NDEBUG
#error Assertions are part of this proof
#endif
using namespace std;
using Key = uint64_t;
constexpr int alphabet=11000, prefix_base=12288;
constexpr Key lo=(1<<14)-1, mask=(Key(1)<<56)-1;
struct Rule {int prefix; Key token; int mode;};
using Rules=unordered_map<Key,vector<Rule>>;
Rules forward_rules,reverse_rules;
int index_of[65536],original[alphabet],symbols,limit;

int symbol(int c){
    assert(0<=c && c<=65535);
    if(c && !index_of[c]){
        assert(++symbols<alphabet);
        original[symbols]=c;
        index_of[c]=symbols;
    }
    return index_of[c];
}
Key pack(Key q,int p,int m){
    assert(q<=mask && (!p || (q>>42)==0));
    return q|(p?Key(prefix_base+p)<<42:0)|(Key(m)<<56);
}
int length(Key q){
    if(q>>42)return 4;
    if(q>>28)return 3;
    if(q>>14)return 2;
    return q!=0;
}
int mode(Key u){return u>>56;}
int prefix(Key u){int k=(u&mask)>>42;return k>=prefix_base?k-prefix_base:0;}
Key queue_of(Key u){return u&(prefix(u)?(Key(1)<<42)-1:mask);}

// At maximum lead, the last step that raised the queue to the maximum
// appended two scalar outputs. While it stays full, their descendants
// remain adjacent in cyclic order under complete one-output transitions.
vector<int> one[alphabet];
vector<pair<int,int>> splits;
bitset<alphabet> siblings[alphabet];
void prepare(){
    int p,c,r,x,y,e,m,rows=0;
    while(cin>>p){
        assert(cin>>c>>r>>x>>y>>e>>m);
        assert(0<=p && p<512 && 0<=r && r<512 && (m==8||m==13));
        assert((c||p) && (!y||x));
        if(!c)assert(!x&&!y);
        if(!p && r)assert(!x&&!y);
        if(p)assert(!y);
        if(!p && !r)assert(x);
        ++rows;
        c=symbol(c);x=symbol(x);y=symbol(y);
        if(!p && !r && !y)one[c].push_back(x);
        if(y)splits.emplace_back(x,y);
        Key t=Key(x)|(Key(y)<<14);
        forward_rules[(Key(p)<<16)|c].push_back({r,t,m==13?1:2});
        reverse_rules[(Key(r)<<32)|t].push_back({p,Key(c),m==13?1:2});
    }
    assert(cin.eof() && rows==167358 && symbols==10403 && index_of[177]);
    unordered_map<int,bitset<alphabet>> descendants;
    unordered_map<int,vector<int>> lists;
    for(auto [a,b]:splits)for(int s:{a,b})if(!descendants.count(s)){
        auto& reached=descendants[s];
        auto& todo=lists[s];
        reached.set(s);todo.push_back(s);
        for(size_t i=0;i<todo.size();i++)for(int z:one[todo[i]])if(!reached[z]){
            reached.set(z);todo.push_back(z);
        }
    }
    assert(descendants.size()==153);
    for(auto [a,b]:splits)for(int z:lists.at(a))siblings[z]|=descendants.at(b);
}
bool possible(Key q){
    int first=q&lo,last=first;
    while(q>>=14){
        int x=q&lo;
        if(siblings[last][x])return true;
        last=x;
    }
    return siblings[last][first];
}

template<class Visit>void transitions(Key u,bool reverse,Visit visit){
    Key q=queue_of(u);
    int p=prefix(u),n=length(q);
    if(reverse){
        // j scalars survive the consumed head. The remaining zero,
        // one or two scalars are exactly the output of the last rule.
        for(int j=max(0,n-2);j<=min(n,limit-1);j++){
            auto it=reverse_rules.find((Key(p)<<32)|(q>>(14*j)));
            if(it==reverse_rules.end())continue;
            Key tail=(q&((Key(1)<<(14*j))-1))<<14;
            for(auto&e:it->second){
                if(tail&&!e.token)continue;
                if(j+bool(e.token)+bool(e.prefix)>limit)continue;
                Key word=tail|e.token;
                if(length(word)==limit&&!possible(word))continue;
                visit(pack(word,e.prefix,e.mode));
            }
        }
    }else{
        auto it=forward_rules.find((Key(p)<<16)|(q&lo));
        if(it==forward_rules.end())return;
        Key tail=q>>14;
        int left=length(tail);
        for(auto&e:it->second){
            if(left+length(e.token)+bool(e.prefix)>limit)continue;
            visit(pack(tail|(e.token<<(14*left)),e.prefix,e.mode));
        }
    }
}

struct Labels {
    vector<Key> keys;
    vector<uint8_t> dist;
    size_t count=0;
    explicit Labels(int power):keys(1<<power),dist(1<<power){}
    size_t slot(Key key)const{
        Key k=key;
        k=(k^(k>>30))*0xbf58476d1ce4e5b9ULL;
        k=(k^(k>>27))*0x94d049bb133111ebULL;
        size_t i=(k^(k>>31))&(keys.size()-1);
        while(keys[i] && keys[i]!=key)i=(i+1)&(keys.size()-1);
        return i;
    }
    int get(Key key)const{
        auto i=slot(key);
        return keys[i]?int(dist[i]):-1;
    }
    bool add(Key key,int d){
        assert(key && d>=0 && d<=8);
        auto i=slot(key);
        if(keys[i])return false;
        assert(++count*10<keys.size()*7);
        dist[i]=d;keys[i]=key;
        return true;
    }
};

vector<Key> cuts;
void explore(bool reverse,int cap,Labels& seen,const Labels* other){
    vector<Key> cur{reverse?pack(0,0,3):pack(index_of[177],0,1)},next;
    seen.add(cur[0],0);
    for(int d=0;d<=cap;d++){
        // Close zero-cost edges at this distance before spending a repeat.
        for(int cost=0;cost<=int(d<cap);cost++)for(size_t i=0;i<cur.size();i++){
            Key u=cur[i];
            if(!cost && other && other->get(u)>=0){
                assert(limit==3 && (cap==8 || (d==6 && other->get(u)==1)));
                cuts.push_back(u);
            }
            assert(reverse || (u&mask));
            transitions(u,reverse,[&](Key v){
                if((mode(v)==mode(u))!=cost)return;
                if(seen.add(v,d+cost))(cost?next:cur).push_back(v);
            });
        }
        cur.swap(next);next.clear();
    }
}

// For each meeting label walk backwards through its minimum-cost prefix
// and forwards through its minimum-cost suffix. Project away the mode.
unordered_set<Key> cover;
void restore(const Labels& side,bool reverse){
    unordered_set<Key> seen(cuts.begin(),cuts.end());
    vector<Key>todo=cuts;
    for(size_t i=0;i<todo.size();i++){
        Key u=todo[i];
        int du=side.get(u);
        cover.insert(u&mask);
        if(mode(u)==3)continue;
        transitions(u,!reverse,[&](Key step){
            if(mode(step)!=mode(u))return;
            for(int m:{1,2,3}){
                Key v=(step&mask)|(Key(m)<<56);
                int dv=side.get(v);
                if(dv<0 || du!=dv+(m==mode(u)))continue;
                if(seen.insert(v).second)todo.push_back(v);
            }
        });
    }
    cout<<"Recovered "<<(reverse?"suffix":"prefix")<<" labels "<<seen.size()<<"\n";
}
// For each meeting find all prefixes/suffixes of cost within the
// respective limit. Revisit if a new route raises a remaining budget.
void recover(const Labels& side, bool rev, int cap){
    unordered_map<Key,int> budgets;
    vector<Key> todo;
    for(auto u:cuts)if(side.get(u)<=cap){
        budgets[u]=cap; todo.push_back(u);
    }
    for(size_t t=0;t<todo.size();t++){
        Key u=todo[t]; int rem=budgets.at(u);
        cover.insert(u&mask);
        if(mode(u)==3)continue;
        transitions(u,!rev,[&](Key step){
            if(mode(step)!=mode(u))return;
            for(int m:{1,2,3}){
                Key v=(step&mask)|(Key(m)<<56);
                int d=side.get(v), allowance=rem-(mode(u)==m);
                if(d<0 || d>allowance)continue;
                if(!budgets.count(v)||budgets.at(v)<allowance){
                    budgets[v]=allowance;
                    todo.push_back(v);
                }
            }
        });
    }
    cout<<"Recovered "<<(rev?"suffix":"prefix")<<" labels "<<budgets.size()<<endl;
}
void through_ten(const char* path){
    limit=3;
    Labels left(23),right(27);
    explore(false,1,left,nullptr);
    explore(true,8,right,&left);
    cout<<"Lead three, prefix "<<left.count<<" suffix "<<right.count<<" meetings "<<cuts.size()<<endl;
    assert(left.count==3127072 && right.count==54209885 && cuts.size()==3135);
    recover(left,false,1);recover(right,true,8);
    cout<<"Cover "<<cover.size()<<endl;
    vector<Key> all(cover.begin(),cover.end());
    sort(all.begin(),all.end());
    ofstream f(path);
    for(Key u:all){
        Key q=queue_of(u);
        f<<prefix(u);
        while(q){f<<" "<<original[q&lo];q>>=14;}
        f<<"\n";
    }
    f.close();assert(f);
}

int main(int argc,char**argv){
    assert(argc==2 || (argc==3 && string(argv[2])=="ten"));
    ios::sync_with_stdio(false);
    prepare();
    if(argc==3){through_ten(argv[1]);return 0;}
    limit=4;
    {
        Labels left(10),right(22);
        explore(false,0,left,nullptr);
        explore(true,3,right,&left);
        assert(left.count==456 && cuts.empty());
        cout<<"Lead four, prefix "<<left.count<<" suffix "<<right.count<<" meetings 0\n";
    }
    limit=3;
    Labels left(23),right(23);
    explore(false,1,left,nullptr);
    explore(true,6,right,&left);
    assert(left.count==3127072 && right.count==5504158 && cuts.size()==8);
    cout<<"Lead three, prefix "<<left.count<<" suffix "<<right.count<<" meetings "<<cuts.size()<<"\n";
    restore(left,false);restore(right,true);
    assert(cover.size()==17477);
    ofstream file(argv[1]);
    for(Key u:cover){
        Key q=queue_of(u);
        file<<prefix(u);
        while(q){file<<" "<<original[q&lo];q>>=14;}
        file<<"\n";
    }
    file.close();assert(file);
    return 0;
}
