// Price every extra raw byte after the first per scalar at a fixed rate.
#include "core_three.cpp"

extern "C" int weighted(int left,int right,int cap,int peak,const U16* h,Supply supply,
                        int rate,int approach) {
    assert(1<=peak && peak<=cap && cap==3 && left<INF && right<INF);
    assert(rate>=0 && rate<=30);
    Search back(right,cap,peak,true,h,supply);
    if (approach) {
        back.offer(0,0x2225,0,0);
    } else {
        back.offer(0,0x8c48,26*16+8,51+3*rate+h[8]+h[13]);
        back.offer(0,0x59e3,26*16+13,51+3*rate+h[8]+2*h[13]);
    }
    back.run();
    Search front(left,cap,peak,false,h,supply);
    if (approach)
        front.offer(0,0xb1,15*16+13,25+rate+h[13]);
    else
        front.offer(0,0x2016,0,0);
    front.run();
    return front.meet(back);
}
