// Two declared groups after shared Hanzi. See PERIOD_Q12.md.
#include <algorithm>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <string>
#include <unordered_map>
#include <vector>
using namespace std;

using Mask=uint32_t;
struct Edge {string x,y; int page;};
static string unhex(const string& h){
    string out;
    for(size_t i=0;i<h.size();i+=2)out+=char(stoi(h.substr(i,2),nullptr,16));
    return out;
}
using Mtab=unordered_map<string,Mask>;
using One=unordered_map<string,int>;
constexpr Mask S=1u<<30,F=1u<<26;
struct Inv{
    string dot;
    int dir;
    unordered_map<string,Mtab> full,rest;
    Mask pages=0;
    Mtab seeds;
    One hit,ready,early,future;
    static constexpr int cap=87;
    void add(Edge t){
        if(dir>0 && t.page==0)return;
        auto& x=t.x;auto& y=t.y;
        if(dir<0){reverse(x.begin(),x.end());reverse(y.begin(),y.end());}
        assert(!y.empty() && y.size()<=3 && !x.empty() && x.size()<=3);
        if(t.page==30){
            assert(y.size()==2);
            if(dir>0)assert(x.find("\xa1\xa4")==string::npos && (unsigned char)x.front()!=0xa4);
            else if(x.find("\xa4")!=string::npos)assert(x=="\xa4\xbc\xef");
            if(y==(dir>0?"\xa1\xa4":"\xa4\xa1"))assert(x.size()<=2 && x.back()!=y.front());
        }
        Mask m=1u<<t.page;pages|=m;
        full[y][x]|=m;
        for(size_t k=1;k<min(x.size(),y.size());k++){
            if(x.ends_with(y.substr(0,k)))rest[y.substr(k)][x.substr(0,x.size()-k)]|=m;
        }
        if(x.size()>y.size()&&x.ends_with(y))seeds[x.substr(0,x.size()-y.size())]|=m;
        if(x.size()==y.size()+2&&x.substr(1,1)==y)seeds[x.substr(0,1)]|=m;
    }
    template<class Emit>void rotations(string z,Mask m,Emit emit){
        for(size_t i=0;i<z.size();i++){
            if(!emit(z,m) || (unsigned char)z.back()>=128)return;
            rotate(z.begin(),z.end()-1,z.end());
        }
    }
    // Reverse every non-ASCII transition under one of the mask pages.
    // A short q can hold only a proper suffix of y.
    template<class Emit>void pred(const string& q,Mask m,Emit emit){
        for(int i=1;i<=min(3,int(q.size()));i++){
            auto at=full.find(q.substr(q.size()-i));
            if(at==full.end())continue;
            for(auto& [x,v]:at->second)if(m&v)rotations(x+q.substr(0,q.size()-i),m&v,emit);
        }
        if(q.size()<3){
            auto at=rest.find(q);
            if(at!=rest.end())for(auto& [z,v]:at->second)if(m&v)rotations(z,m&v,emit);
        }
        // The identity word must end the concatenation of itself
        // and q. This fixes it to the corresponding cyclic suffix.
        if(m&F){
            string r;
            for(int i=1;i<=4;i++){
                r=q[(q.size()*4-i)%q.size()]+r;
                if(i==1)continue;
                auto a=(unsigned char)(dir>0?r.front():r.back());
                if((i==2&&a>=0xc2&&a<=0xdf)||(i==3&&a>=0xe0&&a<=0xef)||(i==4&&a>=0xf0&&a<=0xf4))
                    rotations((r+q).substr(0,q.size()),F,emit);
            }
        }
    }
    static bool offer(One& table,const string& q,int price){
        auto [it,put]=table.try_emplace(q,price);
        if(put)return true;
        if(it->second<=price)return false;
        it->second=price;
        return true;
    }
    // Move back through any additional shared cells after the dot.
    void consider(const string& q,int price){
        if(q.ends_with(dot))offer(hit,q,price);
        if(price+13>cap)return;
        if(q.find(dot)==string::npos && !(dir>0&&(unsigned char)q.front()==0xa4))return;
        if(!offer(ready,q,price))return;
        pred(q,S,[&](const string& z,Mask){consider(z,price+13);return true;});
    }
    void first(){
        dot=dir>0?"\xa1\xa4":"\xa4\xa1";
        if(dir<0)seeds["\x83"]=pages;
        for(auto& [q,m]:seeds)for(unsigned char b:q)assert(b>=128);
        // row carries one fixed page, two carries a page change.
        // The tenth step is consumed immediately without materializing
        // that layer. Include a change at that final step as well.
        Mtab row=seeds,two;
        for(int i=2;8*i<=cap;i++){
            Mtab nr,nt;
            auto single=[&](const string& q,Mask m){
                auto& old=nr[q];Mask fresh=m&~old;old|=m;
                return !!fresh;
            };
            auto last=[&](const string& q,Mask m){
                if(m&F)offer(future,q,8*(i+1));
                if(q.ends_with(dot))offer(hit,q,8*(i+1));
                return true;
            };
            auto second=[&](const string& q,Mask m){
                if(m&F)offer(future,q,8*i);
                consider(q,8*i);
                if(8*(i+2)>cap)pred(q,m,last);
                else nt[q]|=m;
                return true;
            };
            for(auto& [q,m]:row){
                pred(q,m,single);
                pred(q,pages,second);
            }
            for(auto& [q,m]:two)pred(q,m,second);
            if(8*(i+2)>cap){for(auto& [q,m]:nr)pred(q,pages,last);break;}
            row.swap(nr);two.swap(nt);
        }
    }
    One extend(const One& entries,Mask mask,int step){
        vector<vector<string>> layers(cap+1);
        One out;
        auto add=[&](const string& q,int cost){
            if(!offer(out,q,cost))return;
            layers[cost].push_back(q);
        };
        for(auto& [q,v]:entries)add(q,v);
        for(int cost=0;cost+step<=cap;cost++)for(auto& q:layers[cost]){
            if(out.at(q)!=cost)continue;
            pred(q,mask,[&](const string& z,Mask){add(z,cost+step);return true;});
        }
        return out;
    }
    void finish(){
        for(auto& [q,v]:hit){
            auto at=full.find(dot);assert(at!=full.end() && q.ends_with(dot));
            for(auto& [x,m]:at->second)if(m&S)rotations(x+q.substr(0,q.size()-2),S,[&](const string& z,Mask){offer(early,z,v);return true;});
        }
        auto before=extend(early,S,13);
        auto front=extend(before,F,8);
        cerr<<"Two-page index "<<dir<<", post "<<hit.size()<<" dot "<<early.size()
            <<" S "<<before.size()<<" UTF-8 "<<front.size()<<endl;
        assert(hit.size()==(dir>0?431:581));
        assert(early.size()==(dir>0?1320:1899));
        assert(before.size()==(dir>0?1320:1951));
        assert(front.size()==(dir>0?1861:2806));
        auto emit=[&](const One& row,int tag){
            for(auto& [q,v]:row){
                cout<<dir<<" "<<tag<<" ";
                for(unsigned char c:q)cout<<"0123456789abcdef"[c/16]<<"0123456789abcdef"[c%16];
                cout<<" "<<v<<"\n";
            }
        };
        emit(hit,1);emit(before,2);emit(front,26);
        assert(future.size()==(dir>0?117413:64348));
        cerr<<"Fixed F to any "<<future.size()<<endl;
        emit(future,3);
        for(int page:{20,28,29}){
            auto more=extend(before,1u<<page,8);
            cerr<<"Page "<<page<<" pre-S "<<more.size()<<endl;
            emit(more,page);
        }
    }
};
int main(){
    vector<Edge> all;
    string x,y;int e,m,flag;Mask mask;
    while(cin>>x>>y>>e>>m>>mask>>flag)all.push_back({unhex(x),unhex(y),e});
    assert(cin.eof() && all.size()>100000);
    for(int d:{1,-1}){
        Inv inv;inv.dir=d;
        for(auto& t:all)inv.add(t);
        inv.first();
        inv.finish();
    }
}
