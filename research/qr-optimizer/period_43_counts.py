"""Sharp savings for individual t under P+43. See PERIOD_43_COUNTS.md."""
from pathlib import Path

from cuts import factors
from emit import render, stream
from kanji_cut import segments
from optimize import capacity, certify
from period import price
from period_43 import count, optimal, slow
from period_phase import read
from period_q14 import OUT as paths, example, optimum as earlier, witness
from period_strict import parse, rule, score
from projection import floor

OUT = Path('out/period-43-counts')


def limit(t, minimum):
    if t<1:
        raise ValueError(t)
    if t<=6 or (t==7 and minimum):
        return earlier(t,42)[0]
    if minimum:
        return 263 if t%3==2 else 260
    if t==7:
        return 239
    return 287 if t>=11 and t%3==2 else 263


def upper():
    # Crossing exclusions and the exterior copy are in PERIOD_43.md.
    _,rows,_ = read(paths/'paths.txt',0,43)
    assert list(map(len,rows))==[58631,608]
    rev = []
    for line in rows[1]:
        _,tag,left,*labels,right = line.split()
        if left!='0':
            continue
        assert right=='0' and tag.endswith('+129')
        k = 0
        chain = []
        for z in labels:
            ab,xy = z.split('=')
            pair = '/'.join(bytes.fromhex(v)[::-1].hex() for v in xy.split('/'))
            _,m,x,y,choices = rule(ab+'='+pair)
            chain.append((x,choices))
            k += (m==4)*(len(y)-1)
        rev.append(segments(chain[::-1])-price(k,0)-43+48)
    assert len(rev)==192 and max(rev)==167
    print('Reverse including both openings, maximum',max(rev))
    high = {}
    shifts = 0
    n = 0
    for line in rows[0]:
        big = line.split()[3].startswith('28.')
        chain,k,y,a,m,tail = parse(line,0,big5=big)
        if tail:
            continue
        d = y-price(k,0)
        g = segments(chain)-y
        # This deliberately detects only four strict improvements.
        move = d==43 and g>215 and ' 29.4=a1/a1b1 29.4=a4/a1e8 ' in line
        if move:
            assert ('30.13=b7/a1a4 29.4=a1/a1b1' in line or
                    '30.13=c2b7/a1a4 29.4=a1/a1b1' in line)
            shifts += 1
        n += 1
        key = k,d,a==29,m,big,move
        high[key] = max(high.get(key,-1000),g)
    assert (n,shifts)==(35905,4) and max(key[0] for key in high)==17
    print('Forward paths',n,'classes',len(high),'excluded for minimizers',shifts)
    for t in range(1,21):
        tops = [max(rev)]*2
        for (k,d,gb,m,big,move),g in high.items():
            if k>t:
                continue
            adjust = score(k,0)+(0,16,8)[(t-k)%3]-score(t,0)
            assert adjust in (0,24)
            for v in (0,1):
                if v and m==13:
                    continue
                fee = (29 if k==t else 0) if gb else 8
                if d+adjust//3+v*fee>43:
                    continue
                gain = g+24*((t>k or big)+v)
                for minimum in (False,True):
                    if minimum and move:
                        continue
                    tops[minimum] = max(tops[minimum],gain)
        assert tops==[limit(t,b) for b in (False,True)],(t,tops)
        print('t',t,'any / minimum',*tops)


def source(t, minimum):
    if minimum and t>=8:
        if t%3==2:
            s,z = optimal()
            p = '😀'*((t-5)//3)
            return p+s[3:],p.encode()+z[12:]
        q,r = divmod(t-7,3)
        assert r in (0,2)
        s,z = example(13)
        p = '😀'*q+('☃' if r else '')
        return p+s[2:],p.encode()+z[8:]
    if minimum or t<7:
        return witness(t,42)
    s,z = slow()
    k = 8 if t%3==2 else 7
    q,r = divmod(t-k,3)
    assert r in (0,2)
    p = '😀'*q+('☃' if r else '')
    if k==7:
        return p+s[2:].replace('··','·'),p.encode()+z[8:10]+z[12:]
    return p+s[2:],p.encode()+z[8:]


def verify():
    OUT.mkdir(exist_ok=True,parents=True)
    upper()
    # PERIOD_Q14 already checked the common rows through six.
    for t in range(7,21):
        for minimum in (False,True):
            s,z = source(t,minimum)
            v,x,_ = certify(s,z,'Q',False)
            w,best,png = certify(s,z,'Q')
            assert max(v,w)<=9
            for expanded,bits in ((True,best.bits),(False,x.bits)):
                rows = list(factors(s,z,expanded))
                assert rows and all(not implicit for implicit,_ in rows)
                assert min(segments(r) for _,r in rows)==bits
            assert floor(s,z,0)==best.bits
            if minimum:
                runs = best.segments
            else:
                a,b,c,d = best.segments
                assert b==(30,13,b'\xa1\xa4\xa1\xb1') and c[0:2]==(29,4)
                runs = a,(30,13,b[2][:2]),(29,4,b[2][2:]+c[2]),d
            y = len(stream(w,runs))
            assert count(runs)==t and x.bits-y==limit(t,minimum)
            assert y<=price(t,0)+43 and y-best.bits==3*(not minimum)
            if not minimum:
                old = next(i for i in range(1,10) if capacity(i,'Q')>=y)
                before = render(s,z,'Q',old,runs)
                if old>w:
                    assert (t,old,w)==(16,5,4)
                    (OUT/'before.png').write_bytes(before)
                    (OUT/'after.png').write_bytes(png)
            print('Equality t',t,'minimizing',minimum,'X',x.bits,'Y',y,'optimum',best.bits,flush=True)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
