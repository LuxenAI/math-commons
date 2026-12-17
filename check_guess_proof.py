"""Check a decoder-aware text certificate by exhaustive segment boundaries."""
from collections import Counter
from functools import cache
from itertools import product
from random import Random

from guess import agrees
from mappings import CODECS, PLAIN, HANZI, SHARED, units
from optimize import band_of, capacity
from text_classes import classes, minimum

AN = '0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ $%*+-./:'
HEAD = {1:(14,16,18),2:(13,15,17),4:(12,20,20),8:(12,14,16),13:(16,18,20)}
NEG = (-3,-20,-26)
PAGES = (0,*sorted(CODECS),30)
INF = (10**9,)*3
ZERO = (0,)*3

NATURAL = [
    ('¡Vamos!','H'), ('£5 each','H'), ('1½ cups','H'), ('ﾌﾟﾘﾝ x2','H'),
    ('15°C / 59°F','Q'), ('£9.99 + £2 P&P','M'), ('£2 each, 3 for £5','L'),
]


def least(a,b):
    return min(a[0],b[0]),min(a[1],b[1]),min(a[2],b[2])


def add(a,b):
    return a[0]+b[0],a[1]+b[1],a[2]+b[2]


@cache
def words(c,p):
    # Page zero is the Latin-1 part of an eventual ECI plan.
    u = units(c)
    forms = {}
    if c in AN[:10]:
        forms[1] = c.encode()
    if c in AN:
        forms[2] = c.encode()
    if (abs(p) or 3) in u:
        forms[4] = u[abs(p) or 3]
    if (p<0 or p==20) and len(u.get(20,b''))==2:
        forms[8] = u[20]
    table = PLAIN if p<0 else HANZI if p==29 else SHARED if p==30 else {}
    if c in table:
        forms[13] = table[c]
    return forms


@cache
def cost(mode,n):
    if mode==1:
        body = (10*n+2)//3
    elif mode==2:
        body = (11*n+1)//2
    elif mode==4:
        body = 8*n
    else:
        body = 13*n
    return add(HEAD[mode],(body,)*3)


def all_segments(text,i,page):
    """Every possible final position of each mode from this start."""
    for m in words(text[i],page):
        raw = b''
        for j in range(i,len(text)):
            part = words(text[j],page).get(m)
            if part is None:
                break
            raw += part
            value = cost(m,len(raw) if m==4 else j-i+1)
            yield j+1,value,raw if m==4 else b''


def brute(text,local=True,aggregate=True):
    """Whole segments and literal aggregate bytes. For short inputs only."""
    assert text and '\ufeff' not in text and '”±' not in text
    # At each boundary store page, actual Byte history, and best
    # prices in all three version bands. No guessed parser summaries.
    rows = [{p:{} for p in NEG+PAGES} for _ in range(len(text)+1)]
    for p in NEG+(0,):
        rows[0][p][b''] = ZERO
    for i in range(len(text)):
        row = rows[i]
        switch = INF
        for p in PAGES:
            if row[p]:
                switch = least(switch,row[p][b''])
        for p in NEG+PAGES:
            if p>0 and switch!=INF:
                row[p][b''] = least(row[p].get(b'',INF),add(switch,(12,)*3))
            if not row[p]:
                continue
            for j,price,raw in all_segments(text,i,p):
                if local and p in (-3,-20,0) and not agrees(raw,p or -3):
                    continue
                suffix = raw if aggregate and p in (-3,-20) else b''
                dest = rows[j][p]
                for group,prior in row[p].items():
                    key = group+suffix
                    dest[key] = least(dest.get(key,INF),add(price,prior))
    default = declared = INF
    for p,by_history in rows[-1].items():
        if p==0:
            continue
        for group,value in by_history.items():
            if aggregate and p in (-3,-20) and not agrees(group,p):
                continue
            default = least(default,value)
            if p==-3 or p>0:
                declared = least(declared,value)
    return default,declared


def old_floor(text,relaxed,declared):
    # Reconstruct the pre-refinement lower bound at 6d7e89e.
    counts = classes(text)
    return tuple(max(minimum(counts,b,declared)[0],relaxed[b]) for b in range(3))


def fits(prices,level):
    return next((v for v in range(1,41) if prices[band_of(v)]<=capacity(v,level)),None)


def suite():
    yield from (t for t,e in NATURAL)
    yield from map(''.join,product('0Aa£¡Àｶﾂ｡漢馆😀',repeat=3))
    for x in ('£','¡','¡£','À¡','Ã©','é','ｶ','ﾂ｡','ﾌﾟﾘﾝ','¡漢','ﾂ｡馆','£€'):
        for n in (2,3,4,5,8,9,10,11):
            yield x+'a'*n
            yield x+'0'*n+x
            yield 'A'*n+x+'9'
    for a,b in product(('À','¡','Ã','£','¥','ﾂ','｡','ｶ','漢','馆','😀','€'),repeat=2):
        yield a+'1234567'+b
        yield a+'AA00AA'+b
    rng = Random(419238)
    for _ in range(480):
        chars = rng.choice(['aA01£×Â¡À©¥ÿA0','｡ｶﾂﾝｺｲﾌﾟ:0Aa館馆漢','1A0£¡¥ｶΔИ馆€ｺAB😀'])
        yield ''.join(rng.choices(chars,k=rng.randint(4,11)))


def verify(compare=True,old_module=None):
    from text_qr import plans
    assert brute('À00000000À')[0][0]==86
    assert brute('À00000000À',aggregate=False)[0][0]==81
    assert brute('£00000000ÿ')[0][0]==92
    assert brute('£00000000ÿ',local=False)[0][0]==81
    from guess_floor import price
    seen = Counter()
    for text in dict.fromkeys(suite()):
        relaxed = brute(text,False,False)
        exact = brute(text)
        for d in (False,True):
            before = old_floor(text,relaxed[d],d)
            prices = exact[d]
            assert all(a<=b for a,b in zip(before,prices,strict=True))
            if old_module:
                check = tuple(r['lower_bits'] for r in old_module.floors(text,d))
                assert before==check,(text,d,before,check)
            if compare:
                new = tuple(price(text,b,d) for b in range(3))
                assert new==prices,(text,d,new,prices)
            if before!=prices:
                actual = tuple(next(plans(text,b,declared=d)).bits for b in range(3))
                assert actual==prices,(text,d,actual,prices)
            seen[d,'texts'] += 1
            seen[d,'higher_bits'] += sum(a<b for a,b in zip(before,prices,strict=True))
            seen[d,'changed_levels'] += sum(fits(before,e)!=fits(prices,e) for e in 'LMQH')
            seen[d,'changed_texts'] += any(fits(before,e)!=fits(prices,e) for e in 'LMQH')
    for d in (False,True):
        print('Declared',d,{k:v for (key,k),v in seen.items() if key==d},flush=True)


def examples(compare=True,old_module=None):
    from text_qr import first
    from guess_floor import price
    for text,level in NATURAL+[('ﾂ｡ﾂ｡馆'*90,'H'),('¡¡¡¡¡漢漢'*75,'H')]:
        relaxed = brute(text,False,False)
        exact = brute(text)
        for d in (False,True):
            before = old_floor(text,relaxed[d],d)
            qr = first(text,level,declared=d)
            old_version = fits(before,level)
            assert qr.version==fits(exact[d],level)
            b = band_of(qr.version)
            assert qr.plan.bits==exact[d][b]
            if old_module:
                doc = old_module.record(text,level,d,qr)
                assert doc['version_proved']==(old_version==qr.version)
            if compare:
                assert all(price(text,k,d)==exact[d][k] for k in range(3))
            print(repr(text[:20]),level,d,len(text),before[b],qr.plan.bits,
                  old_version,qr.version,flush=True)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
    examples()
