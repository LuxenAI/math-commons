"""Replay the sharp examples and independently check their fixed inputs."""
from collections import defaultdict
from csv import writer
from itertools import groupby

from core_double import prices
from core_floor import copyable, js
from core_scale import plan
from core_word_bounds import OPTIMA, ROOT
from emit import render, stream
import extra_words
from joint_floor import whole
from mappings import clean
from optimize import band_of, capacity
from parallel_reverse import backward, prepare
from queue_cost import read

OUT = ROOT/'out'/'core-word-examples'


def examples():
    table,paths = (ROOT/'core_word_plans.txt').read_text(encoding='utf8').strip().split('\n\n')
    words = [(c,int(e),int(m),bytes.fromhex(h)) for c,e,m,h in (s.split() for s in table.splitlines())]
    for line in paths.splitlines():
        c,h,bands,*indices = line.split()
        yield (c,h),tuple(map(int,bands)),tuple(words[int(i)] for i in indices)


def check(rows,target):
    t,r,segs = plan(rows)
    assert all(clean(c) and ord(c)<65536 and c not in '\ufeff\ufffd' for c in t)
    assert all(m in (4,8,13) for c,e,m,w in rows)
    assert target in [(c,w.hex()) for c,e,m,w in rows if not copyable(c,w)]
    done = ''
    leads = []
    for e,part in groupby(rows,key=lambda x:x[1]):
        block = tuple(part)
        before,p = done,b''
        for c,_,m,w in block:
            out,p = read(e,p,w)
            done += out
            assert t.startswith(done)
            leads.append(len(done)-len(leads)-1)
            assert p or leads[-1] or len(leads)==len(t)
        assert not p and done==before+whole(e,b''.join(w for c,_,m,w in block))
    assert done==t and min(leads)==0 and max(leads)<=2
    return t,r,segs,tuple(len(stream(v,segs)) for v in (9,10,27))


def first(costs,e):
    return next(v for v in range(1,41) if costs[band_of(v)]<=capacity(v,e))


def verify():
    OUT.mkdir(exist_ok=True,parents=True)
    plans = list(examples())
    inputs = {}
    direct = {}
    modes = {}
    supplied = {}
    segments = {}
    for i,(target,bands,rows) in enumerate(plans):
        t,r,segs,costs = check(rows,target)
        for b in bands:
            assert costs[b]==OPTIMA[target][b]
            assert (target,b) not in supplied
            supplied[target,b] = i
        for c,e,m,w in rows:
            segments[m,e,w] = c
        for e,m,w in segs:
            segments[m,e,w] = None
        inputs[i] = t,r,backward(t,r)
        direct[i] = costs
        modes[i] = segs
    assert len(plans)==18 and len(supplied)==3*len(OPTIMA)
    # Check single JS words and merged segments in one call to the real parser.
    decoded = dict(js(list(segments)))
    for i,(target,bands,rows) in enumerate(plans):
        assert all(decoded[m,e,w]==c for c,e,m,w in rows)
        assert ''.join(decoded[m,e,w] for e,m,w in modes[i])==inputs[i][0]

    valid = prepare(inputs)
    table = []
    for i,(target,bands,rows) in enumerate(plans):
        c,h = target
        t,r,blocks = inputs[i]
        v = first(direct[i],'H')
        stem = h if 1 in bands else h+'-'+str(bands[0])
        image = render(t,r,'H',v,modes[i])
        (OUT/f'{stem}.png').write_bytes(image)
        (OUT/f'{stem}.txt').write_text(t+'\n'+r.hex()+'\n',encoding='utf8')
        lower, = prices(t,r,blocks,valid,marked=())
        assert all(low<=high for low,high in zip(lower,direct[i],strict=True))
        assert all(lower[b]==direct[i][b] for b in bands)
        if 1 not in bands:
            continue
        assert v==first(OPTIMA[target],'H')
        chosen,path,_ = extra_words.first(t,r,'H')
        assert chosen==v and path.bits==lower[1]
        assert lower[0]>capacity(9,'H')
        versions = [first(OPTIMA[target],e) for e in 'LMQH']
        table.append([c,h,*OPTIMA[target],*versions,len(t),len(r)])
        print(c,h,'bits',OPTIMA[target],'versions L M Q H',versions,'middle witness',len(t),len(r))
        if c in '€嶸':
            pos = 40 if c=='€' else 34
            x,e,m,w = rows[pos]
            assert e==20 and m==(8 if c=='€' else 4)
            before = rows[:pos]+((x,e,12-m,w),)+rows[pos+1:]
            old_t,old_r,old_segs = plan(before)
            assert (old_t,old_r)==(t,r)
            pair = prices(t,r,blocks,valid,marked=(pos,))
            old = len(stream(v+1,old_segs))
            assert pair[int(m==8)][1]==lower[1] and pair[int(m==4)][1]==old
            assert old==(2729 if c=='€' else 3086)
            assert lower[1]<=capacity(v,'H')<old<=capacity(v+1,'H')
            (OUT/f'{stem}-before.png').write_bytes(render(t,r,'H',v+1,old_segs))
            print('Verified reduction',x,old,'to',lower[1],'bits',v+1,'to',v,'H')
    assert len(table)==10
    with (OUT/'bounds.csv').open('w',encoding='utf8',newline='') as f:
        sheet = writer(f,lineterminator='\n')
        sheet.writerow(['scalar','hex','narrow','middle','wide','L','M','Q','H','middle_scalars','middle_bytes'])
        sheet.writerows(table)
    print('All 30 prices attained on 18 inputs. Verified 20 images.')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
