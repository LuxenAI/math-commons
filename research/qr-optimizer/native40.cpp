// Maximum strict native pairs in a direct S to C suffix.
#include <algorithm>
#include <cassert>
#include <cstdio>
#include <iostream>
#include <string>
#include <vector>
using namespace std;
constexpr int N=7, LIMIT=40;
struct Rule {
    int y,d;
    string x;
    int cost()const { return y>=128; }
    int score()const { return x.size()==2 && d==0; }
};
struct Path {
    // Concatenation has symbol -1. Untouched leaves have a literal
    // byte, while rewritten nodes have a rule number plus 256.
    int symbol, left=-1, right=-1;
};
vector<Path> paths;
vector<Rule> rules;
struct Record { int end,cost,score,path; };
struct Matrix {
    vector<Record> rows[2*N];
    vector<int> starts;
    void add(int i,int j,int cost,int score,Path value) {
        if(cost>=LIMIT)return;
        auto& row=rows[i];
        Record a{j,cost,score,int(paths.size())};
        for(auto& b:row)if(b.end==j){
            if(b.cost<=cost && b.score>=score)return;
            if(cost<=b.cost && score>=b.score){
                b=a;
                paths.push_back(value);
                return;
            }
        }
        if(row.empty())starts.push_back(i);
        row.push_back(a);
        paths.push_back(value);
    }
    void clear(){
        for(int i:starts)rows[i].clear();
        starts.clear();
    }
};
Matrix layers[2][256],pairwise,joined;
void product(const Matrix& a,const Matrix& b, Matrix& out) {
    out.clear();
    for(int i:a.starts)for(auto& x:a.rows[i])
        for(auto& y:b.rows[x.end])
            out.add(i,y.end,x.cost+y.cost,x.score+y.score,{-1,x.path,y.path});
}
vector<pair<int,int>> edges[256];
void seed(const Rule& rule,int id,int depth,int start,int here) {
    if(depth==int(rule.x.size())){
        layers[0][rule.y].add(start+N,here+N,rule.cost(),rule.score(),{256+id});
        return;
    }
    for(auto [i,j]:edges[(unsigned char)rule.x[depth]])
        if(depth==0 || i==here)seed(rule,id,depth+1,depth?start:i,j);
}
string parts[2],body[LIMIT];
void unpack(int id,int layer){
    auto p=paths.at(id);
    if(p.symbol==-1){
        unpack(p.left,layer);
        unpack(p.right,layer);
    } else if(!layer && p.symbol<256){
        parts[1]+=char(p.symbol);
    } else {
        const auto& r=rules.at(p.symbol-256);
        body[layer]+=char(r.y);
        if(layer)unpack(p.left,layer-1);
        else parts[0]+=r.x;
    }
}
void show(const string& s){ for(unsigned char c:s)printf("%02x",c); }
int main() {
    int accept,n,m;cin>>accept>>n>>m;
    while(n--){
        int c,i,j;cin>>c>>i>>j;
        edges[c].emplace_back(i,j);
        layers[0][c].add(i,j,0,0,{c});
        if(j==accept)layers[0][c].add(i,N,0,0,{c});
    }
    vector<int> terminal;
    for(int i=0;i<m;i++){
        int k,y,d,c;cin>>k>>y>>d;
        string x;while(k--){cin>>c;x+=char(c);}
        rules.push_back({y,d,x});
        auto& r=rules.back();
        if(x.size()>1 && x.back()==char(y)){
            assert(x.size()==2 && d==1);
            terminal.push_back(i);
        }
        seed(r,i,0,0,0);
    }
    assert(cin);
    struct Answer{int score=-1,depth,path,last;};
    Answer best[LIMIT+1];
    for(int h=0;h<LIMIT;h++){
        auto prev=layers[h%2],next=layers[1-h%2];
        for(int t:terminal){
            auto& r=rules[t];
            auto& mat=prev[(unsigned char)r.x[0]];
            for(int i:mat.starts)for(auto& x:mat.rows[i])if(x.end==i+N){
                for(int k=x.cost+1;k<=LIMIT;k++)if(best[k].score<x.score)
                    best[k]={x.score,h,x.path,r.y};
            }
        }
        if(h+1==LIMIT)break;
        for(int j=0;j<256;j++)next[j].clear();
        for(int j=0;j<int(rules.size());j++){
            auto& r=rules[j];auto& x=r.x;
            auto* v=prev+(unsigned char)x[0];
            if(x.size()>=2){
                product(*v,prev[(unsigned char)x[1]],pairwise);
                v=&pairwise;
            }
            if(x.size()>=3){
                product(*v,prev[(unsigned char)x[2]],joined);
                v=&joined;
            }
            for(int i:v->starts)for(auto& a:v->rows[i])
                next[r.y].add(i,a.end,a.cost+r.cost(),a.score+r.score(),{256+j,a.path});
        }
    }
    for(int m=1;m<=LIMIT;m++)if(best[m].score>best[m-1].score){
        auto& x=best[m];
        parts[0].clear();parts[1].clear();
        for(auto& s:body)s.clear();
        unpack(x.path,x.depth);
        printf("%d %d ",m,x.score);
        show(parts[0]+parts[1]);printf(" ");
        for(auto& s:body)show(s);
        printf("%02x\n",x.last);
    }
}
