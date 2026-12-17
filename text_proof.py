"""Replay the price and version bounds for one text-only symbol."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path

import emit
from free_floor import INF, ROOTS, SET, WIDTH, body_floor, choices
from optimize import band_of, capacity
from text_classes import classes, minimum


def aligned(text,band):
    """Whole-segment minimum with rounding postponed until the segment closes."""
    pages = (0,)+tuple(sorted(SET))
    # Fractional costs in sixths of a bit, exact for every packing group.
    header = {m:6*(4+4*(m==13)+w[band]) for m,w in WIDTH.items()}
    rate = {1:20,2:33,4:48,8:78,13:78}
    opened = {}
    closed = dict.fromkeys(ROOTS+(0,),0)
    switch = 12
    for c in text:
        nxt = {}
        ends = {}
        for p in ROOTS+pages:
            enter = min(closed.get(p,INF),switch if p>0 else INF)
            for m,n in choices(c,p).items():
                price = min(opened.get((p,m),6*INF),6*enter+header[m])+n*rate[m]
                nxt[p,m] = price
                ends[p] = min(ends.get(p,INF),(price+5)//6)
        opened,closed = nxt,ends
        switch = 12+min(closed.get(p,INF) for p in pages)
    return {e:closed.get(e,INF) for e in ROOTS},min(closed.get(p,INF) for p in SET)


def floors(text,declared=False):
    counts = classes(text)
    # Every difference has both forced endpoints. Otherwise only
    # aligned paths can compete. See BLOCK_FLOOR and QUEUE_FLOOR.
    diverge = (not declared and '”±' in text and
               ('豈比亥' in text or '姣比亥' in text))
    payload = sum(map(body_floor,text)) if diverge else None
    rows = []
    for band in range(3):
        implicit,explicit = aligned(text,band)
        base = min(explicit,implicit[-3] if declared else min(implicit.values()))
        differing = payload+14*(12+(12,14,16)[band]) if diverge else None
        simple = minimum(counts,band,declared)[0]
        low = max(simple,min(base,differing) if diverge else base)
        rows.append({'versions':('1-9','10-26','27-40')[band],
                     'count_floor':simple,'aligned_floor':base if base<INF else None,
                     'different_boundaries_floor':differing,'lower_bits':low})
    return rows


def record(text,level,declared,qr):
    """Build a reproducible receipt with separate bit and version claims."""
    if '\ufeff' in text:
        raise ValueError('The proof excludes U+FEFF')
    rows = floors(text,declared)
    v = qr.version
    prev = [{'version':i,'capacity':capacity(i,level),
             'minimum_bits':rows[band_of(i)]['lower_bits']}
            for i in (min(hi,v-1) for lo,hi in ((1,9),(10,26),(27,40)) if lo<v)]
    lower = rows[band_of(v)]['lower_bits']
    if lower>qr.plan.bits:
        raise ArithmeticError('Unexpected lower bound above witness')
    return {'text':text,'level':level,'declared':declared,'version':v,'side':17+4*v,
            'bits':qr.plan.bits,'capacity':capacity(v,level),'raw_hex':qr.raw.hex(),
            'png_sha256':sha256(qr.png).hexdigest(),
            'segments':[[e,m,w.hex()] for e,m,w in qr.plan.segments],
            'bounds':rows,'smaller_band_endpoints':prev,
            'version_proved':all(r['minimum_bits']>r['capacity'] for r in prev),
            'bits_proved_in_band':lower==qr.plan.bits}


def save(path,data):
    path.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf8')


def replay(path,png):
    from text_qr import first
    doc = json.loads(path.read_text(encoding='utf8'))
    t,e,d = (doc[k] for k in ('text','level','declared'))
    if not isinstance(d,bool):
        raise ValueError('Expected a Boolean for declared')
    image = png.read_bytes()
    qr = first(t,e,declared=d)
    if qr.png!=image or record(t,e,d,qr)!=doc:
        raise ValueError('Image or proof differs from the reproduced result')
    emit.verify(image,t,qr.raw,e,qr.version)
    return doc


if __name__=='__main__':
    cli = ArgumentParser(description=__doc__)
    cli.add_argument('proof',type=Path)
    cli.add_argument('png',type=Path)
    args = cli.parse_args()
    data = replay(args.proof,args.png)
    print('Verified PNG and both readers')
    print('Minimum version proved',data['version_proved'])
    print('Minimum bits proved in this band',data['bits_proved_in_band'])
