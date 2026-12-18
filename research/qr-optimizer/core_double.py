"""Optimize two isolated 81 61 segments and certify fixed-input prices."""
from csv import writer
from pathlib import Path

from core_scale import construct, maximum, plan, price, version_band
from emit import render, stream
from optimize import capacity
from parallel_reverse import backward, offer, prepare, segments
from projection import js
from source_eci import single

OUT = Path(__file__).resolve().parent/'out'/'core-double'
EVENT = (20,4,b'\x81a')
DELTA = (3,9,7)


def upgrade(segs):
    """Rewrite isolated Byte segments to Kanji for the two pinned readers."""
    out = []
    for i,item in enumerate(segs):
        if (item==EVENT and (i==0 or segs[i-1][0]!=20)
                and (i+1==len(segs) or segs[i+1][0]!=20)):
            item = (20,8,item[2])
        out.append(item)
    return out


def specimen(n,mask,band=1):
    """Bit zero selects Kanji at the first sign, bit one at the second."""
    rows = construct(band,n)
    positions = [i for i,row in enumerate(rows) if row==('∥',20,8,b'\x81a')]
    assert len(positions)==2
    for j,i in enumerate(positions):
        assert rows[i-1][1]!=20 and rows[i+1][1]!=20
        if not (mask>>j)&1:
            rows[i] = ('∥',*EVENT)
    return plan(rows)


def implicit_possible(t,r):
    """Allow C++ to choose one of its guesses or native pages per scalar."""
    live = {0}
    for c in t:
        live = {j for i in live for j in range(i+1,min(len(r),i+4)+1)
                if any(single(e,r[i:j])==c for e in (3,20,26,29,32))}
        if not live:
            return False
    return len(r) in live


def prices(t,r,blocks,valid,*,marked=None):
    """Minimize over all parsed segments, tracking the chosen Kanji positions."""
    assert js(t,r)['implicit'] is None or not implicit_possible(t,r)
    return declared_prices(t,r,blocks,valid,marked=marked)


def declared_prices(t,r,blocks,valid,*,marked=None):
    """Only the explicit ECI branch. Callers check implicit alternatives separately."""
    assert ord(t[0])!=r[0]
    signs = [i for i,c in enumerate(t) if c=='∥'] if marked is None else marked
    assert len(signs)==len(set(signs))<=5 and all(0<=i<len(t) for i in signs)
    states = [{} for _ in range(len(r)+1)]
    states[-1][len(t),len(t),0] = (0,0,0)
    for j in range(len(r),0,-1):
        for (p,q,mask),value in states[j].items():
            for i,k,e in blocks[j,p]:
                inside = [{} for _ in range(j-i+1)]
                inside[-1][q,mask] = value
                for b in range(j,i,-1):
                    if not inside[b-i]:
                        continue
                    for a in range(i,b):
                        for code in segments(e,r[a:b]):
                            if code not in valid:
                                continue
                            out,delta = valid[code]
                            for (end,z),base in inside[b-i].items():
                                start = end-len(out)
                                if start<0 or t[start:end]!=out:
                                    continue
                                native = 0
                                if code[0]==8:
                                    for bit,pos in enumerate(signs):
                                        if start<=pos<end:
                                            native |= 1<<bit
                                offer(inside[a-i],(start,z|native),base,delta)
                fee = 12 if e<128 else 20
                for (u,z),base in inside[0].items():
                    offer(states[i],(k,u,z),base,(fee,)*3)
    return [states[0][0,0,z] for z in range(1<<len(signs))]


def census():
    counts = [0,0,0]
    with (OUT/'capacities.csv').open('w',encoding='utf8',newline='') as f:
        sheet = writer(f,lineterminator='\n')
        sheet.writerow(['version','level','capacity_bits','both_byte','one_kanji','both_kanji'])
        for v in range(1,41):
            b = version_band(v)
            for level in 'LMQH':
                cap = capacity(v,level)
                row = []
                for j in range(3):
                    d = (2-j)*DELTA[b]
                    n = maximum(v,level)
                    if n:
                        while n>=64 and price(b,n)+d>cap:
                            n -= 1
                        if n>=64:
                            assert price(b,n)+d<=cap<price(b,n+1)+d
                            _,_,segs = specimen(n,(1<<j)-1,b)
                            assert len(stream(v,segs))==price(b,n)+d
                            counts[j] += 1
                        else:
                            n = None
                    if n is None:
                        assert cap<price(b,64)+d
                    row.append(n)
                sheet.writerow([v,level,cap,*row])
    print('Feasible rows out of 160, by number of Kanji signs',counts,flush=True)


def verify():
    OUT.mkdir(parents=True,exist_ok=True)
    census()
    # All lengths where the two switches change the minimum version
    # at the first feasible version of the peak-two construction.
    targets = {}
    for lev,v in zip('LMQH',(10,11,14,16),strict=True):
        for n in range(64,maximum(v,lev)+1):
            if price(1,n)<=capacity(v,lev)<price(1,n)+18:
                targets.setdefault(n,[]).append((lev,v))
    assert sorted(targets)==[65,66,72,73,85,86]
    cases = {}
    for n in sorted(targets):
        t,r,_ = specimen(n,3)
        cases[n] = t,r,backward(t,r)
    valid = prepare(cases)
    for n,(t,r,blocks) in cases.items():
        fees = prices(t,r,blocks,valid)
        print(n,'scalars',len(r),'bytes, masks 00 01 10 11',fees,flush=True)
        (OUT/f'{n}.txt').write_text(t+'\n'+r.hex()+'\n',encoding='utf8')
        for mask in range(4):
            text,raw,segs = specimen(n,mask)
            assert (text,raw)==(t,r)
            assert upgrade(segs)==specimen(n,3)[2]
            costs = tuple(len(stream(i,segs)) for i in (9,10,27))
            assert fees[mask]==costs
            assert costs==tuple(x+(2-mask.bit_count())*d for x,d in zip(fees[3],DELTA,strict=True))
            (OUT/f'{n}-{mask}.segments').write_text(
                ''.join(f'{e} {m} {w.hex()}\n' for e,m,w in segs),encoding='utf8')
            for lev,v in targets[n]:
                first = next(i for i in range(1,41) if capacity(i,lev)>=costs[version_band(i)])
                assert first==v+int(costs[1]>capacity(v,lev))
                png = render(t,r,lev,first,segs)
                (OUT/f'{n}-{lev}-{mask}.png').write_bytes(png)
                print(lev,'mask',mask,'minimum version',first,'bits',costs[1],'verified',flush=True)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
