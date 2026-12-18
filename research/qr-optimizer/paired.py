"""Opt-in QR search with independent scalar boundaries for two pinned readers.

A candidate must pass both readers on the final PNG. See PAIRED.md.
"""
from argparse import ArgumentParser
from functools import cache
from pathlib import Path
from subprocess import CalledProcessError

import emit
from length_bound import floor_bits
from mappings import PLAIN, clean, units
from optimize import AN, HEADER, Plan, capacity, pack, solve, switches
from projection import units as cpp_units


@cache
def js_options(c):
    """One JavaScript scalar, with native modes independent of the ECI."""
    byte = units(c)
    sjis = byte.get(20)
    modes = []
    if sjis and len(sjis) == 2:
        modes.append((8,sjis))
    if c in PLAIN:
        modes.append((13,PLAIN[c]))
    if c in AN:
        modes.append((2,c.encode()))
        if c in AN[:10]:
            modes.append((1,c.encode()))
    return byte,tuple(modes)


def declared(text,raw,band):
    """Least price in the declared submodel. Keep the C++ byte cursor ahead."""
    return _search(text,raw,band)


def _search(text,raw,band,starts=None,*,spellings=None):
    """Search from the original root or from completed undeclared prefixes."""
    if not text or not isinstance(raw,bytes) or not all(map(clean,text)) or '\ufffd' in text:
        raise ValueError('Expected clean, nonempty Unicode without U+FFFD and prescribed bytes')
    if band not in range(3):
        raise ValueError

    if spellings is None:
        spellings = js_options

    @cache
    def pages(q,i):
        if i == len(text) or q == len(raw):
            return {}
        choices = cpp_units(raw[q:q+4]).get(text[i],())
        table = {e:n for n,e in choices}
        assert len(table)==len(choices)
        return table

    @cache
    def cpp_to(q,i,e,end):
        while q < end:
            n = pages(q,i).get(e)
            if n is None:
                return None
            q += n
            i += 1
        return q,i

    # p: JS byte cursor, q: end of last actual or prepaid C++ word,
    # i: C++ scalar cursor, e: assignment, last: mode, r: packing phase.
    if starts is None:
        row = {(0,0,0,0,0,0):(0,None)}
        last_start = 0
    else:
        row = {}
        last_start = max(starts,default=0)
    for j,c in enumerate(text):
        if starts is not None and j in starts:
            # An entire aligned prefix was charged by the prefix solver.
            # Its first explicit declaration always starts a new segment.
            row[j,j,j,0,0,0] = starts[j]
        nxt = {}
        leaders = {}
        byte,universal = spellings(c)
        limit = len(raw)-len(text)+j+1
        for (p,q,i,prev,last,r),(cost,link) in row.items():
            if p == q:
                options = pages(q,i)
                # An ASCII-only leading segment needs no declaration.
                if starts is None and prev==0 and c.isascii() and 3 in options:
                    options = (*options,0)
                if len(options)>1:
                    extra = switches(leaders,(p,i),prev,cost)
                    if extra==0:
                        options = (prev,) if prev in options else ()
                    elif extra is not None:
                        options = tuple(e for e in options if e==prev or e==extra)
            else:
                options = (prev,)
            for e in options:
                changed = e != prev
                word = byte.get(e or 3) if e or c.isascii() else None
                if isinstance(word,tuple):
                    # A reader may accept several byte sequences for a
                    # scalar on the same page. Try each at this offset.
                    modes = universal+tuple((4,x) for x in word)
                else:
                    modes = universal+((4,word),) if word else universal
                for m,x in modes:
                    end = p+len(x)
                    if end>limit or not raw.startswith(x,p):
                        continue
                    opening = changed or last!=m
                    if opening and m==4 and e==26 and c=='\ufeff':
                        continue
                    result = cpp_to(q,i,e or 3,end)
                    if result is None:
                        continue
                    v,h = result
                    if v+len(text)-h > len(raw):
                        continue
                    price,phase = pack(m,0 if opening else r,len(x))
                    total = cost+12*changed+HEADER[m][band]*opening+price
                    state = end,v,h,e,m,phase
                    if state not in nxt or total<nxt[state][0]:
                        node = (link,p,e,m) if opening else link
                        nxt[state] = total,node
        if not nxt and j>=last_start:
            return None
        row = nxt
    finals = [item for (p,q,i,e,_,_),item in row.items()
              if e and p==q==len(raw) and i==len(text)]
    if not finals:
        return None
    bits,link = min(finals,key=lambda t:t[0])
    end = len(raw)
    segments = []
    while link:
        link,start,e,m = link
        segments.append((e,m,raw[start:end]))
        end = start
    return Plan(bits,tuple(reversed(segments)))


def divergent_possible(text,raw,band,ceiling):
    """Necessary conditions for a declared plan with differing boundaries.

    Call after input validation. The caller already considers aligned plans.
    See JOINT_LENGTHS.md for the length bound and the U+FEFF exception.
    """
    if '\ufffd' in text:
        return False  # Outside declared()'s alphabet.
    if '\ufeff' in text:
        return True
    if floor_bits(len(text),len(raw),band)>ceiling:
        return False
    first = text.find('”±')
    if first<0 or max(text.rfind('豈比亥'),text.rfind('姣比亥'))<first+30:
        return False
    start = raw.find(b'\xa1\xb1')
    return start>=0 and raw.rfind(b'\xe6\xaf\x94\xe4\xba\xa5')>=start+57


# Sharp maxima for X - Y by K = bytes minus scalars, starting at K = 38.
# Independently checked by gap_savings.py and gap_multi.py.
SAVINGS = ((32,70,94,123,147,176,200,222,234,246,258,270,281),
           (32,74,100,132,158,190,216,240,252,264,276,288,300),
           (20,64,92,126,154,188,216,240,252,264,276,288,300))


def can_improve(text,raw,band,base,ceiling):
    """Can a fitting declared plan still beat the expanded solution?

    See EARLIEST.md, SHORTEST.md, JOINT_LENGTHS.md, GAP_SAVINGS.md
    and GAP_MULTI.md.
    The direct declared() API still prices non-improving paths as well.
    """
    if not divergent_possible(text,raw,band,ceiling):
        return False
    if '\ufeff' in text:
        return True
    k = len(raw)-len(text)
    if k<38 or len(text)<42 or len(raw)<80 or ceiling<(1329,1457,1513)[band]:
        return False
    if k-38<len(SAVINGS[band]):
        # A declared aligned copy always exists at these gaps.
        return base is not None and base.bits-SAVINGS[band][k-38]<=ceiling
    return True


def first(text,raw,level):
    """Check the old optimizer and the declared search in ascending bands."""
    return _first(text,raw,level)


def _first(text,raw,level,alternative=None,*,extra_plans=None):
    rejected = None
    for band,(lo,hi) in enumerate(((1,9),(10,26),(27,40))):
        base = solve(text,raw,band)
        ceiling = capacity(hi,level)
        if base is not None:
            ceiling = min(ceiling,base.bits-1)
        fresh = declared(text,raw,band) if can_improve(text,raw,band,base,ceiling) else None
        choices = [p for p in (base,fresh) if p]
        if alternative is not None:
            extra = alternative(text,raw,band,ceiling)
            if extra is not None:
                choices.append(extra)
        if extra_plans is not None:
            for plan in extra_plans(text,raw,band):
                if plan is not None and plan not in choices:
                    choices.append(plan)
        for plan in sorted(choices,key=lambda p:p.bits):
            if plan.bits>capacity(hi,level):
                continue
            v = next(k for k in range(lo,hi+1) if capacity(k,level)>=plan.bits)
            if len(emit.stream(v,plan.segments)) != plan.bits:
                raise ArithmeticError('Price mismatch')
            try:
                png = emit.render(text,raw,level,v,plan.segments)
            except (CalledProcessError,ValueError) as error:
                # Actual reader acceptance takes precedence over a table
                # candidate. The original verified route may still fit.
                if plan is base and alternative is None:
                    raise
                rejected = error
                continue
            return v,plan,png
    raise ValueError('No verified fitting path in these grammars') from rejected


if __name__=='__main__':
    cli = ArgumentParser()
    cli.add_argument('text')
    cli.add_argument('hex')
    cli.add_argument('png',type=Path)
    cli.add_argument('--level',choices='LMQH',default='M')
    a = cli.parse_args()
    v,plan,png = first(a.text,bytes.fromhex(a.hex),a.level)
    a.png.write_bytes(png)
    print('Version',v,a.level,'bits',plan.bits,'both readers passed')
