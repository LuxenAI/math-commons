"""List every optimal (text, prescribed bytes) pair for four wide QR cases."""
from collections import defaultdict
from csv import writer
from itertools import groupby
from pathlib import Path
from zipfile import ZIP_DEFLATED,ZipFile,ZipInfo

from emit import render,stream
from hanzi_bound import version
from native_atlas import ARCHIVE,OUT
from native_cover import candidate
from native_dot import pieces
from native_exact import shortest
from native_pair import cells
from native_peak import route_peak
from native_records import WIDE,WIDE_COVER,load
from native_residue import build,potentials,table,transitions
from native_short import start
from optimize import capacity

TARGETS = {
    ('M',40):(27,8774,17730,418,179,1),
    ('Q',39):(27,6454,12026,290,114,4),
    ('H',38):(28,5127,8771,219,78,2),
    ('H',40):(29,5528,9780,240,90,1),
}
FILES = OUT/'native-winners.zip'
DATA = OUT/'native-winners.csv'


def budgets():
    rows = load()
    result = defaultdict(list)
    assert (WIDE,WIDE_COVER)==(41360,42113)
    for (e,v),(_,_,u,y,_) in rows.items():
        if u<27:
            continue
        x = capacity(v-1,e)+1
        score = 27*y-11*(x+(y-x)%4)
        if score>=WIDE_COVER:
            assert (e,v) not in TARGETS
            continue
        assert (u,y)==TARGETS[e,v][:2]
        assert score<min(2*WIDE,WIDE+16*54)
        print(e,v,'target',u,y,'score ceiling',score)
        # Include both one-cell modes. A merge in the aligned spelling
        # would only lower the complete X from the sum of the two prices.
        for extra in (0,41,45):
            result[y-extra].append((e,v,x-extra,extra))
    assert len(result)==3*len(TARGETS)
    return result


def enumerate_winners(net,end,h,filters):
    """Walk every path capable of completing below the strict score cutoff."""
    limit = max(filters)
    x0,y0 = start(2,2)[2:]
    assert (x0,y0)==(45,45) and 27*y0-11*x0+h[0]==WIDE
    assert all(dx>=13 and dy>=13 for adj in net for _,dx,dy,_ in adj)
    path = [pieces()[0][0]]
    result = defaultdict(list)
    visits = complete = 0

    def trace(u,x,y):
        nonlocal visits,complete
        visits += 1
        if u==end:
            complete += 1
            for e,v,threshold,extra in filters.get(y,()):
                if x>=threshold:
                    assert extra==0
                    result[e,v].append((x,tuple(path)))
            return
        for j,dx,dy,cell in net[u]:
            p,q = x+dx,y+dy
            if q<=limit and p<=capacity(40,'L') and 27*q-11*p+h[j]<WIDE_COVER:
                path.append(cell)
                trace(j,p,q)
                path.pop()
    trace(0,x0,y0)
    assert (visits,complete)==(264098,13293)
    print('Visited prefixes',visits,'complete walks',complete)
    return result


def save(z,name,contents):
    info = ZipInfo(name)
    info.compress_type = ZIP_DEFLATED
    z.writestr(info,contents)


def replay(key,stem,path,z):
    e,v = key
    u,y,x,n,m,_ = TARGETS[key]
    text = ''.join(c for c,a,b,w in path)
    raw = b''.join(w for c,a,b,w in path)
    tape = list(cells(text,raw))
    assert len(tape)==n and text.count('·')==m
    assert tape==[(b,c,w) for c,a,b,w in path]
    data = (text+'\n'+raw.hex()+'\n').encode('utf8')
    save(z,stem+'.txt',data)
    markup = [(a,b,b''.join(z[3] for z in seq))
              for (a,b),seq in groupby(path,key=lambda item:item[1:3])]
    assert len(stream(u,markup))==y
    for flag,label,k,bits in ((True,'aligned',v,x),(False,'best',u,y)):
        plans = [shortest(text,tape,b,aligned=flag) for b in range(3)]
        assert version([p.bits for p in plans],e)==k
        plan = plans[2]
        assert plan.bits==bits and route_peak(text,raw,plan)==(0 if flag else 3)
        save(z,stem+'-'+label+'.png',render(text,raw,e,k,plan.segments))
        save(z,stem+'-'+label+'.segments',''.join(
            f'{a} {b} {w.hex()}\n' for a,b,w in plan.segments))
    return data


def verify():
    if not __debug__:
        raise RuntimeError('Enable assertions')
    targets = budgets()
    raw = transitions(list(table()),states=candidate())
    net,end,_ = build(raw,2,(1398,3310))
    h = potentials(net,end,11,27)
    result = enumerate_winners(net,end,h,targets)
    assert result.keys()==TARGETS.keys()
    with ZipFile(FILES,'w') as z,ZipFile(ARCHIVE) as old,DATA.open('w',encoding='ascii',newline='') as f:
        out = writer(f,lineterminator='\n')
        out.writerow(('level','aligned_version','minimum_version','minimum_bits','aligned_bits',
                      'cells','middle_dots','winning_inputs','prior_example_number'))
        for key,(u,y,x,n,m,num) in TARGETS.items():
            e,v = key
            values = sorted(result[key])
            assert len(values)==num and {p for p,_ in values}=={x}
            inputs = [replay(key,f'{e}-{v}-{i}',path,z) for i,(_,path) in enumerate(values,1)]
            assert len(set(inputs))==num
            earlier = 1+inputs.index(old.read(f'{e}-{v}.txt'))
            out.writerow((e,v,u,y,x,n,m,num,earlier))
            print(e,v,'winning inputs',num,'cells',n,'middle dots',m,'earlier example',earlier)
        assert len(z.namelist())==40


if __name__=='__main__':
    verify()
