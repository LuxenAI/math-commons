"""Prove the first possible expanded noncopyable assignment costs 182 bits.

A positive interval may start or end at a sign flip. Both endpoints
are included in its price. The no-ECI case is checked separately.
"""
from collections import defaultdict
from heapq import heappop,heappush

from mappings import alphabet,units,HANZI,SHARED,decode1


def catalog(old,rev):
    exact=defaultdict(set)
    longer=defaultdict(set)
    initial=set()
    dots=set()
    for c,words in old.items():
        if c.isascii():
            assert words=={c.encode()}
            continue
        choices=[(e,4,y) for e,y in units(c).items()]
        if (k:=units(c).get(20)) and len(k)==2:
            choices.append((20,8,k))
        if h:=HANZI.get(c):
            choices.append((29,13,h))
        if g:=SHARED.get(c):
            choices.append((30,13,g))
        if rev<0 and (lat:=units(c).get(3)):
            choices.append((0,4,lat))
        for word in words:
            x=word[::rev]
            assert len(x)<=3
            for a,b,data in choices:
                y=data[::rev]
                hit=(a==30 and c=='·')
                item=(x,y,a,b,hit)
                exact[x].add(item)
                for n in range(1,len(x)):
                    longer[x[:n]].add(item)
                # At a cut the expanded word can take the lead outright.
                if len(y)>len(x) and y.startswith(x):
                    initial.add((y[len(x):],item))
                # From a deficit the only possible crossing is -1 to +1.
                if len(y)==len(x)+2 and y[1:2]==x:
                    initial.add((y[2:],item))
                if hit:
                    dots.add((x,y))
                    assert not x.startswith(y) and not y.startswith(x)
                    assert x[-1:]!=y[:1]
                if a==30:
                    assert not (len(x)>len(y) and x.endswith(y))
    # One last unit after the dot could only close by consuming both
    # pending bytes. Its sole possibility would be a three-byte x.
    for x,y in dots:
        for z in longer[y]:
            word,next_word,a,b,hit=z
            assert word!=y+next_word
    return exact,longer,initial


def step(e,m,a,b,y):
    raw=8*len(y) if b==4 else 13
    header=0 if m==b and e==a else 16 if b==13 else 12
    return raw+header+12*(e!=a and a!=0)


def check(old,rev,limit=181):
    exact,longer,initial=catalog(old,rev)
    queue=[]
    distance={}
    def push(r,e,m,seen,p):
        # Dropping the queue by one or two bytes requires at least 8 bits.
        need=8*((len(r)+1)//2)
        if not seen:
            # One dot plus at least two cells after it. A last Latin-1
            # prefix can be free of ECI only when working in reverse.
            need=max(need,13+(28 if e!=30 else 0)+(40 if rev==1 else 28))
        key=(r,e,m,seen)
        if p+need<=limit and p<distance.get(key,limit+1):
            distance[key]=p
            heappush(queue,(p,r,e,m,seen))

    for r,(x,y,a,b,hit) in initial:
        assert not hit
        push(r,a,b,False,step(-1,-1,a,b,y))
    before=after=0
    minimum=None
    while queue:
        p,r,e,m,seen=heappop(queue)
        if p!=distance[r,e,m,seen]:
            continue
        before+=not seen
        after+=seen
        if r[0]<128:
            push(r[1:]+r[:1],e,m,seen,p)
        if e==0 and not seen:
            continue
        opts=set(longer.get(r,()))
        for j in range(1,min(len(r),3)+1):
            opts.update(exact.get(r[:j],()))
        for n in (2,3,4):
            z=(r*4)[:n]
            if decode1(z[::rev],'utf8'):
                opts.add((z,z,26,4,False))
        for x,y,a,b,hit in opts:
            if e==0 and a!=0:
                continue
            q=p+step(e,m,a,b,y)
            if q>limit:
                continue
            word=r+y
            if len(word)<=len(x):
                # First closure or crossing. Either suffices in this relaxation.
                if (hit or seen) and x.startswith(word):
                    minimum=q if minimum is None else min(minimum,q)
            elif word.startswith(x):
                push(word[len(x):],a,b,seen or hit,q)
    return before,after,minimum


def witness():
    from optimize import certify
    from cuts import proofs
    from projection import floor
    from pathlib import Path
    dest=Path('out/onset')
    dest.mkdir(parents=True,exist_ok=True)
    for name,text,h,before,after,oldv in [
        ('first','ط·”¤§¤Гø','d8b7a1a4a1b1a4a7a4c3b8',232,182,3),
        ('gain','ط·”Ī§Ļ§ĶЇгвТ\xa0','d8b7a1a4a1b1cfa7a6a7d3a7d3d2c2a0',368,222,4)]:
        raw=bytes.fromhex(h)
        assert floor(text,raw,0)==after
        for flag in (False,True):
            v,plan,png=certify(text,raw,'M',flag)
            assert v==(2 if flag else oldv)
            assert plan.bits==next(proofs(text,raw,flag))['bits']==(after if flag else before)
            if flag:
                assert any(e==30 and m==13 and b'\xa1\xa4' in x for e,m,x in plan.segments)
            file=dest/f'{name}-{"expanded" if flag else "base"}.png'
            file.write_bytes(png)
        print(name,h,before,after)


def steps():
    from optimize import certify
    from frontier import maximum
    from cuts import proofs
    from projection import floor
    new=[(160,70,'｢山海･川｣篇'),(167,81,'｢山･川･海｣'),(180,82,'｢山海･川･空｣')]
    for t in range(153,182):
        assert maximum(t)==max([69]+[gain for price,gain,_ in new if price<=t])
    for price,gain,text in new+[(175,81,'｢山･川･海｣!')]:
        raw=b''.join(c.encode('shift_jis' if c in '｢･｣!' else 'gb2312') for c in text)
        level='Q' if price<=176 else 'M'
        assert floor(text,raw,0)==price
        for flag in (False,True):
            v,plan,png=certify(text,raw,level,flag)
            assert plan.bits==next(proofs(text,raw,flag))['bits']==price+(0 if flag else gain)
        print('Extended step',text,price,gain)
    # No 9-bit surplus. If all group minima are fixed, sub-10 increments
    # can only be 5 or 8 (two nonzero increments already cost 10).
    stack=[('',0,0)]
    bound=0
    while stack:
        last,c,g=stack.pop()
        if c>176:
            continue
        extra=176-c
        if extra<10:
            extra=max(k for k in (0,5,8) if k<=extra)
        bound=max(bound,c+extra+g)
        if last!='S':
            stack.append(('S',c+20,g+12))
        if last!='H':
            stack.extend([('H',c+29,g+11),('H',c+42,g+12)])
    assert bound==256
    print('2-Q base ceiling',bound)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Run without -O')
    old=dict(alphabet())
    for rev in (1,-1):
        counts=check(old,rev,182)
        print('Direction',rev,'positive states before/after and best price',counts,flush=True)
        assert counts[2]==(182 if rev==1 else None)
    witness()
    steps()
