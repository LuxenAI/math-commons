"""Check the early alignment decision on fixed inputs with real and apparent shifts."""
from argparse import ArgumentParser
from pathlib import Path
from statistics import median
from time import perf_counter
from unittest.mock import patch

from mappings import PLAIN, reversible
from native_exact import declared
from native_queue_bound import paired_floor
from native_pair import MIN_SHIFT, SHIFT_FLOOR, _clip, _previous, cells, encode, needs_search, plans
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


def previous(start,span,segments,raw):
    """Replay the original guard, using the original, unclipped endpoints."""
    return _previous(span,*_clip(start,span,segments))


def padded():
    # Keep both true endpoint spellings. Change the number of internal
    # cells first and the number of mode boundaries second.
    text,raw = witness()
    for unit,limit in [('汉',140),('漢汉',40)]:
        for n in range(1,limit):
            yield (
                text[:22]+unit*n+text[22:],
                raw[:44]+b''.join(PLAIN.get(c) or reversible(c) for c in unit)*n+raw[44:])


def groups():
    from zipfile import ZipFile
    from native_atlas import ARCHIVE
    from native_exact_check import sample
    yield 'original',list(samples()),(174,24,0)
    yield 'interior',list(padded()),(178,135,30)
    ties = [extend(witness(),'','漢汉'*20+part*n+'亥')
            for n in range(1,8)
            for part in ('·、汉','汉、·','·、汉、·','汉。·。汉','。·、','、'*8,'·汉')]
    yield 'boundaries',ties,(49,49,35)
    prices = []
    with ZipFile(ARCHIVE) as z:
        for e in 'LMQH':
            for v in range(1,41):
                text,h = z.read(f'{e}-{v}.txt').decode('utf8').splitlines()
                prices.append((text,bytes.fromhex(h)))
    yield 'versions',prices,(160,102,102)
    text,raw,_ = sample('mark')
    yield 'forced',[(n*text,n*raw) for n in (1,2,4,8)],(4,4,4)


def run_group(items,guard):
    with patch('native_pair.needs_search',guard):
        return [plans(text,raw) for text,raw in items]


def match(items,guard):
    with patch('native_exact.declared',wraps=declared) as fallback:
        result = run_group(items,guard)
        return result,fallback.call_count


def benchmark(items,repeat):
    times = {previous:[],needs_search:[]}
    for i in range(repeat):
        for guard in ((previous,needs_search) if i%2 else (needs_search,previous)):
            start = perf_counter()
            run_group(items,guard)
            times[guard].append(perf_counter()-start)
    a,b = median(times[previous]),median(times[needs_search])
    print('Median seconds',format(a,'.5f'),format(b,'.5f'),'ratio',format(a/b,'.2f'))


def compare(repeat):
    all_items = []
    for label,items,expected in groups():
        before,old = match(items,previous)
        after,new = match(items,needs_search)
        assert (len(items),old,new)==expected
        assert after==before
        for (text,raw),(_,answer) in zip(items,after,strict=True):
            assert answer==declared(text,list(cells(text,raw)))
            assert all(raw==b''.join(w for _,_,w in p.segments) for p in answer)
        print(label,'inputs',len(items),'full searches',old,'to',new,
              'identical declared plans',3*len(items))
        if repeat:
            benchmark(items,repeat)
        all_items.extend(items)
    print('Total',len(all_items),'inputs')
    if repeat:
        benchmark(all_items,repeat)


def verify(repeat=0):
    assert capacity(9,'L')==max(capacity(9,e) for e in 'LMQH')==1856
    # For a tie or better with a shift the scaled score cannot reach B.
    assert 27*1856+5*(1856-13*MIN_SHIFT)-72 < 9*SHIFT_FLOOR
    # A narrow aligned fit also rules out faster shifts in the other bands.
    top = 1856+5*(1856-13*MIN_SHIFT)//27
    assert 3*top<SHIFT_FLOOR
    print('Length lower bound',MIN_SHIFT,'narrow capacity',1856,
          'wide ceiling on narrow aligned fits',top,'shift floor',SHIFT_FLOOR)
    width_grid()
    compare(repeat)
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
    cli = ArgumentParser(description=__doc__)
    cli.add_argument('--benchmark',type=int,default=0)
    verify(cli.parse_args().benchmark)
