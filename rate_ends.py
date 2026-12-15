"""A fixed pair of ends can change the aligned optimum. See MIXED_RATIO.md."""
from optimize import certify, offers, solve


def test():
    t = '€‘'
    head = bytes.fromhex('80a1')
    tail = 'ŽДľ'
    end = bytes.fromhex('aeb4c4be')
    for a,b in ((t,head),(tail,end)):
        assert all(e>0 for e,m,x in solve(a,b,2).segments)
    for c,x in zip('ŪŽ',(b'\xae',b'\xde')):
        assert not any(len(w)>1 and w.startswith(x) for w in offers(c,True))
    pages = [{e for e,m in offers(c,True)[bytes([x])] if e>0}
             for c,x in zip('ŪŽ',bytes.fromhex('aede'))]
    assert pages[0].isdisjoint(pages[1])
    for n in (1,2,12,24,200):
        word = 'ŪŽ'*n
        raw = bytes.fromhex('aede')*n
        a = ('€'+word,b'\x80'+raw)
        b = (t+word+tail,head+raw+end)
        x,y = solve(*a,2),solve(*b,2)
        assert x.bits==40+80*n and y.bits==237+16*n
        assert (6,4,bytes.fromhex('deae')*n) in y.segments
        print(n,'wide costs',x.bits,y.bits,flush=True)
        if n==200:
            for case in (a,b):
                v,plan,_ = certify(*case,'L')
                print('Separate input',v,'L',plan.bits,'both readers',flush=True)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    test()
