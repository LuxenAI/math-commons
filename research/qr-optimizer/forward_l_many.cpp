// Additional marks in a shared Hanzi run. See FORWARD_L_MANY.md.
#include "many_base.inc"

// A path through the next dot consists of S words. For a partial
// suffix allow the final word to overhang the known bytes.
struct SharedWords{
    struct Node{int next[128]{};bool terminal=false,dot=false;};
    vector<Node> tree{Node()};
    void build(){
        for(auto& row:S)for(auto&e:row){
            int i=0;
            for(Byte c:e.x){
                auto& child=tree[i].next[c-128];
                if(!child)child=tree.size();
                i=child;
                if(i==int(tree.size()))tree.emplace_back();
            }
            tree[i].terminal=true;
            tree[i].dot|=e.dot;
        }
    }
    bool reaches(string_view q,int i,bool partial)const{
        int node=0;
        for(int j=i;j<int(q.size());j++){
            node=tree[node].next[Byte(q[j])-128];
            if(!node)return false;
            if(tree[node].dot || (tree[node].terminal && reaches(q,j+1,partial)))return true;
        }
        return partial;
    }
} sharedWords;
#include "many_tests.inc"

const string full=decode("c2b7");
int dotWidth(const string &q){
    return q.starts_with(char(183))?1:q.starts_with(full)?2:0;
}
bool additional(const string &q){
    return sharedWords.reaches(string_view(q).substr(0,q.size()-2),0,false);
}

// No prices or U length cap here. At length eight, a first mark
// preserving the lead must use C2 B7. Only a queue already containing
// these two bytes can ever gain that front by equal-length U rewrites.
void lead(){
    unordered_set<string> seen;
    vector<string> todo;
    seen.insert("");todo.push_back("");
    array<int,9> count{};
    while(!todo.empty()){
        string q=move(todo.back());todo.pop_back();
        count[q.size()]++;
        int x=dotWidth(q);
        if(x && q.size()+2-x<=8)assert(!sharedWords.reaches(q,x,false));
        auto step=[&](const Edge&e){
            int n=q.size()+e.y.size()-e.x.size();
            if(!n || n>8)return;
            string r=q+e.y;
            if(!r.starts_with(e.x))return;
            r.erase(0,e.x.size());
            if(n==8 && r.find(full)==string::npos)return;
            if(seen.insert(r).second)todo.push_back(move(r));
        };
        if(q.empty())for(auto& row:U)for(auto&e:row)step(e);
        else uIndex.visit(q,step);
    }
    assert((count==array<int,9>{1,9,34,262,2004,17259,189795,1859691,157811}));
    cout<<"Positive U closure";
    for(int i=1;i<=8;i++)cout<<" "<<count[i];
    cout<<endl;
}

// For the local byte floors, the B7 position is at most the remaining
// U bytes plus one, since neither U nor the first dot decreases lead.
void lengths(){
    unordered_set<string> layer[22];
    layer[0].insert("");
    for(int i=0;i<=21;i++){
        int hits=0,adjacent=0;
        for(auto &q:layer[i]){
            int x=dotWidth(q);
            if(x && sharedWords.reaches(q,x,false)){
                hits++;
                adjacent+=dotWidth(q.substr(x))>0;
            }
            if(i+2>21)continue;
            auto step=[&](const Edge&e){
                int j=i+e.y.size();
                if(j>21)return;
                string r=q+e.y;
                if(r.size()==e.x.size() || !r.starts_with(e.x))return;
                r.erase(0,e.x.size());
                if(emit.first(r)<=21-j+1)layer[j].insert(move(r));
            };
            if(!i)for(auto& row:U)for(auto&e:row)step(e);
            else uIndex.visit(q,step);
        }
        if(i<17)assert(hits==0);
        else cout<<"U bytes "<<i<<" second "<<hits<<" adjacent "<<adjacent<<endl;
        if(i<21)assert(!adjacent);
        if(i==17)assert(hits==10);
        if(i==21)assert(hits==16 && adjacent==6);
    }
}

long long sharedCount,marks;
Layer follow[H];
// No shared word up through the final dot can consume any of the
// A1 A4 from the first dot. Stop freely just after each further dot.
void extend(const State &k,int f,int i,int rest){
    if(!rest || i+2>=H)return;
    sIndex.visit(k.q,[&](const Edge&e){
        int n=e.x.size();
        if(n>rest)return;
        Layer path;
        put(path,k,f,e,3,false,i+1,0);
        if(path.empty())return;
        sharedCount++;
        auto &[l,z]=*path.begin();
        if(e.dot){
            auto [it,inserted]=follow[i+1].try_emplace(l,z);
            if(!inserted)it->second=max(it->second,z);
            marks++;
        }
        extend(l,z,i+1,rest-n);
    });
}
void searchG(Layer &initial,int b,int s){
    prepareG(b,s);
    for(auto&[k,f]:initial)extend(k,f,0,int(k.q.size())-2);
    Layer().swap(initial);
    Layer cur;
    for(int i=2;i<H;i++){
        for(auto&[k,f]:follow[i-1]){
            auto [it,inserted]=cur.try_emplace(k,f);
            if(!inserted)it->second=max(it->second,f);
        }
        Layer().swap(follow[i-1]);
        if(cur.empty())continue;
        Layer next;
        next.reserve(cur.size());
        while(!cur.empty()){
            auto node=cur.extract(cur.begin());
            gIndex.visit(node.key().q,[&](const Edge&e){
                put(next,node.key(),node.mapped(),e,3,false,i,0);
            });
        }
        states+=next.size();
        if(last[i])for(auto& [k,f]:next)for(int p=3;p<=24;p++)
            if(!C[p][Byte(k.q.front())].empty() && possible(k,f,i,p))accepted++;
        cur.swap(next);
    }
}
#include "many_walk.inc"

void control(const string& file){
    ifstream in(file);
    for(int b:{17,21}){
        int v=0;
        Layer cur;
        cur[{"",0,0,0,0}]=0;
        for(int i=1;i<=(b==17?11:10);i++){
            string a,z;
            in>>a>>z;
            assert(in);
            auto x=decode(a),y=decode(z);
            auto &group=i<=8?U:S;
            Layer next;
            if(i<=8)v+=y.size();
            for(auto&e:group[Byte(x[0])])if(e.x==x && e.y==y)
                for(auto&[k,f]:cur)put(next,k,f,e,i<=8?0:2,false,
                                        b==21 && i<=8?v:0,i);
            assert(next.size()==1);
            cur.swap(next);
            auto &[k,f]=*cur.begin();
            if(i==9){
                assert(v==b && k.q.size()==9 && additional(k.q));
                if(b==21)assert(k.dx==6 && f==18 && f>=after[b][8][9][k.dx]);
            }
            if(i==10 && b==21)assert(k.dx==30 && f==50);
        }
    }
}

int main(int argc,char**argv){
    assert(argc==5);
    Y=stoi(argv[4]);assert(Y==683);
    read();uIndex.index();gIndex.index();sIndex.index();
    for(auto& row:U)for(auto& e:row){
        assert(e.x.size()<=e.y.size());
        if(e.y==full && e.x.size()==2)assert(e.x==full);
    }
    sharedWords.build();emit.build();
    lead();lengths();
    pairs.load(argv[1]);readpot(argv[2]);
    for(int p=3;p<=24;p++)assert(pairs.value[p][1][161][164][0]>=3);
    parts=1;bmin=17;bmax=32;
    profiles();pairSet();prepareU();
    control(argv[3]);
    search();
    cout<<"Further S steps "<<sharedCount<<" marks "<<marks<<endl;
}
