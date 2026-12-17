"""Check the early alignment decision on fixed inputs with real and apparent shifts."""
from pathlib import Path
from unittest.mock import patch

from mappings import PLAIN, reversible
from native_exact import declared
from native_queue_bound import paired_floor
from native_pair import MIN_SHIFT, SHIFT_FLOOR, cells, encode, plans
from optimize import capacity

ROOT = Path(__file__).resolve().parent
OUT = ROOT/'out'/'native-fast'


def witness():
    text,h = (ROOT/'out/native-minimum/input.txt').read_text(encoding='utf8').splitlines()
    assert len(text)==MIN_SHIFT and text.startswith('”±') and text.endswith('亥')
    return text,bytes.fromhex(h)


def extend(base,left,right):
    text,raw = base

    def spelling(s):
        return b''.join(PLAIN[c] if c in PLAIN else reversible(c) for c in s)
    return left+text+right,spelling(left)+raw+spelling(right)


def full():
    return extend(witness(),'','漢'+'汉'*21)


def samples():
    base = witness()
    for left in ['','漢','汉','·','、','漢汉'*3,'汉·'*8,'漢'*128,'汉'*320]:
        for right in ['','漢','汉','、','·汉'*4,'漢'+'汉'*21,'汉'*60,'漢汉'*18,'漢'*400]:
            yield extend(base,left,right)
    # Create apparent openings of every shorter length from three to 66.
    for n in range(3,MIN_SHIFT):
        yield extend(('”±',PLAIN['”']+reversible('±')),'','漢'*(n-3)+'亥')
    # Add a second possible closer and exercise the price comparisons.
    for count in range(1,30):
        yield extend(base,'','漢汉'*count+'亥')


def width_grid():
    # Revisit the reductions that survived middle-width repricing.
    before = after = 0
    for level in 'LMQH':
        live = 0
        for v in range(2,41):
            x = capacity(v-1,level)+1
            for u in range(1,v):
                y = capacity(u,level)
                allowed = y+3*(y//25) if u<=9 else y
                if paired_floor(x,2,5,SHIFT_FLOOR)>allowed:
                    continue
                before += 1
                if u<=9:
                    print('Narrow exclusion',level,v,'to',u)
                    continue
                # Xmid <= 13n + 30r and Y >= 13n. A wide aligned
                # spelling repriced at middle widths saves 2r.
                r = (x-y+29)//30 if v<=27 else 0
                need = paired_floor(x+2*r,2,5,SHIFT_FLOOR)
                if need>y:
                    print('Width exclusion',level,v,'to',u,'needs',need,'capacity',y)
                    continue
                live += 1
        print(level,'survive',live)
        after += live
    assert (before,after)==(789,781)
    print('Additional width checks',before,'to',after)


def verify():
    assert capacity(9,'L')==max(capacity(9,e) for e in 'LMQH')==1856
    # For a tie or better with a shift the scaled score cannot reach B.
    assert 27*1856+5*(1856-13*MIN_SHIFT)-72 < 9*SHIFT_FLOOR
    # A narrow aligned fit also rules out faster shifts in the other bands.
    top = 1856+5*(1856-13*MIN_SHIFT)//27
    assert 3*top<SHIFT_FLOOR
    print('Length lower bound',MIN_SHIFT,'narrow capacity',1856,
          'wide ceiling on narrow aligned fits',top,'shift floor',SHIFT_FLOOR)
    width_grid()
    hits = skipped = 0
    with patch('native_exact.declared',wraps=declared) as fallback:
        for text,raw in samples():
            previous = fallback.call_count
            _,answer = plans(text,raw)
            data = list(cells(text,raw))
            exact = declared(text,data)
            assert tuple(p.bits for p in answer)==tuple(p.bits for p in exact)
            hits += 1
            skipped += previous==fallback.call_count
            for plan in answer:
                assert raw==b''.join(w for _,_,w in plan.segments)
    print('Compared',hits,'examples at all three widths, skipped',skipped,
          'full searches, retained',hits-skipped)
    assert hits==174 and 145<skipped<hits
    OUT.mkdir(parents=True,exist_ok=True)
    text,raw = full()
    (OUT/'L-9.txt').write_text(text+'\n'+raw.hex()+'\n',encoding='utf8')
    assert len(text)==89
    with patch('native_exact.declared',side_effect=AssertionError('expected direct plan')):
        for marked,v,price,label in ((True,9,1856,'declared'),(False,8,1537,'auto')):
            k,p,png = encode(text,raw,'L',declared=marked)
            assert (k,p.bits)==(v,price)
            assert all(bool(e)==marked for e,m,w in p.segments)
            f = OUT/f'L-9-{label}.png'
            f.write_bytes(png)
            f.with_suffix('.segments').write_text(
                ''.join(f'{e} {m} {w.hex()}\n' for e,m,w in p.segments),encoding='ascii')
            print(label,len(text),'cells',price,'bits',k,'L verified')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
