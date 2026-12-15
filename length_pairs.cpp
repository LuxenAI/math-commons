// Whole-domain replay for JOINT_LENGTHS.md. Costs exclude the seed.
#include <algorithm>
#include <array>
#include <cassert>
#include <iostream>
#include <vector>
using namespace std;
#ifdef NDEBUG
#error Assertions required
#endif
constexpr int inf=100000000;
using Row=vector<int>;

struct Line {
    int least=inf, last=inf;
    void visit(int price,const Row& caps,int j,char axis,int t,int d) {
        // An earlier fit, then a miss, then a fit starts another component.
        if (last>price && last>least) {
            auto it=lower_bound(caps.begin(),caps.end(),max(least,price));
            for (;it!=caps.end() && *it<last;++it)
                cout<<"break "<<j<<" "<<*it<<" "<<axis<<" "<<t<<" "<<d<<" "<<last<<" "<<price<<"\n";
        }
        least=min(least,price);
        last=price;
    }
};

int main() {
    for (int j=0;j<3;++j) {
        int a=array<int,3>{1094,1168,1218}[j],b=j?20:12,l=12+j*2,h=14+j*2;
        Row caps(j==0?36:j==1?68:56);
        for (int& value:caps) {
            cin>>value;
            assert(cin && value>0);
        }
        sort(caps.begin(),caps.end());
        const int cap=caps.back()-a,nt=cap*3/10,nd=cap*3/32;
        Row histogram(cap+1);
        // For each d keep the last three costs before digits, the last
        // Byte cost, and the digit costs in a ring indexed by t modulo 4.
        Row data(nd+1,inf),prev(nd+1,inf),past(nd+1,inf),last(nd+1,inf);
        Row bytes(nd+1,inf),priorBytes(nd+1,inf);
        array<Row,4> num;
        for (Row& row:num) row.assign(nd+1,inf);
        vector<Line> gap(nd+1),raw(nt+nd+1);
        for (int t=0;t<=nt;++t) {
            Line scalar;
            for (int d=0;d<=min(3*t,nd);++d) {
                int copies=d==t ? min(16*t,l+13*t):inf;
                // One more UTF-8 scalar, opening Byte after copies if needed.
                int v=inf;
                for (int k=0;k<=3 && k<=d;++k) {
                    int open=(d-k==t-1)?b+min(16*(t-1),l+13*(t-1)):inf;
                    v=min(v,min(priorBytes[d-k],open)+8*(1+k));
                }
                bytes[d]=v;
                // Last one or two digits in a new segment, or a full triple.
                int z=inf;
                if (t>=1) z=min(z,prev[d]+h+4);
                if (t>=2) z=min(z,past[d]+h+7);
                if (t>=3) z=min(z,min(last[d]+h,num[(t+1)%4][d])+10);
                num[t%4][d]=z;
                data[d]=min(copies,v);
                int value=min(data[d],z);
                auto digits=[h](int i){return i?h+(10*i+2)/3:0;};
                int x=min(d,(3*t-d)/2);
                int cost=min(16*x,l+13*x)+(d==x?digits(t-x):b+8*(d+t-2*x));
                int q=(d+2)/3;
                if (d) cost=min(cost,b+8*(d+q)+digits(t-q));
                assert(value==cost);
                // Apply the two exceptions only at their actual lengths.
                if (j==1 && t==6 && d==8) value=126;
                if (j==1 && t==7 && d==9) value=142;
                if (value<=cap) ++histogram.at(value);
                scalar.visit(value+a,caps,j,'m',t,d);
                raw[t+d].visit(value+a,caps,j,'n',t,d);
                gap[d].visit(value+a,caps,j,'k',t,d);
            }
            swap(last,past);
            swap(past,prev);
            swap(prev,data);
            swap(priorBytes,bytes);
        }
        for (int i=1;i<=cap;++i) histogram[i]+=histogram[i-1];
        for (int c:caps)
            cout<<"pairs "<<j<<" "<<c<<" "<<(c<a?0:histogram.at(c-a))<<"\n";
    }
}
