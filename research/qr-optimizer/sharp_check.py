"""Reverse price check and classification of inputs attaining 1,449 paired bits.

Run from the QR lab root after installing the pinned dependencies. Uses the
shared one-lead transition generator. The price recursion uses all declared
aligned labels, and bounds the exterior by a separate segment knapsack.
"""
from collections import Counter
from functools import cache
from importlib.metadata import version
from io import BytesIO
import json
from subprocess import check_output

from PIL import Image
import zxingcpp

from cuts import factors
from earliest_dp import START, END, graph
import emit
from guess import agrees
from mappings import CODECS, clean, decode1, units
from optimize import capacity, offers, solve
from paired import declared
from projection import units as cpp
from short_lead import expanded


def segments(limit):
    """Narrow and middle prices of whole exterior segments."""
    for n in range(1,limit+1):
        for m,y,x in [(1,14+(10*n+2)//3,16+(10*n+2)//3),
                      (2,13+(11*n+1)//2,15+(11*n+1)//2),
                      (8,12+13*n,14+13*n),(13,16+13*n,18+13*n),
                      (4,12+8*n,20+8*n)]:
            if y<=limit:
                yield y,x,m,n
    yield 12,12,7,1


def exterior(limit):
    """Any order of segments. Two independent possible declaration losses."""
    items = list(segments(limit))
    best = [[0]*4 for _ in range(limit+1)]
    for z in range(1,limit+1):
        for y,x,m,n in items:
            if y>z:
                continue
            for flags in range(4):
                prev = best[z-y]
                b = prev[flags]+x
                if m==4:
                    # The prefix may use one Byte on 15. A necessary
                    # restoration of 26 requires at least two UTF-8 bytes.
                    if flags&1:
                        b = max(b,prev[flags-1]+x+12)
                    if flags&2 and n>=2:
                        b = max(b,prev[flags-2]+x+12)
                best[z][flags] = max(best[z][flags],b)
    return [r[3] for r in best]


@cache
def extend(costs,c,code):
    """Retain every aligned label, with offsets from the least current cost."""
    nxt = {}
    for e,m in offers(c,True)[code]:
        if e<=0:
            continue
        body = {4:8*len(code),8:13,13:13}[m]
        candidates = []
        for a,h,d in costs:
            if a==e and h==m:
                candidates.append(d+body)
            else:
                candidates.append(d+body+{4:20,8:14,13:18}[m]+12*(e!=a))
        nxt[e,m] = min(candidates)
    floor = min(nxt.values())
    return floor,tuple(sorted((e,m,d-floor) for (e,m),d in nxt.items()))


def interiors():
    initial,edges,tail = graph(0,1449)
    intro,state = extend(((0,0,0),),'”',b'\xa1\xb1')
    assert (intro,initial)==(43,41)
    end = exterior(1449-initial-tail[START])
    assert end[20]==40 and max(end[:20])==21
    assert all(units(chr(n))[29]==bytes([n]) for n in range(128) if clean(chr(n)))
    assert {e for e,m in offers('亥',True)[b'\xba\xa5'] if e>0}=={29}

    @cache
    def best(v,r,z):
        if v==END:
            return end[z]
        return max(dx+best(u,r2,z-dy) for dy,u,c,w in edges[v]
                   if z>=dy+tail[u] for dx,r2 in [extend(r,c,w)])

    for cap,expected in [(1448,1727),(1449,1736)]:
        upper = intro+best(START,state,cap-initial)
        print('Limit',cap,'reverse upper',upper,'cached states',best.cache_info().currsize)
        assert upper==expected
    assert capacity(10,'M')==1728 and capacity(9,'L')>=1736
    records = Counter()
    words = set()

    def walk(v,r,z,price,t,w):
        if price+best(v,r,z)<=capacity(10,'M'):
            return
        if v==END:
            words.add((t,w))
            records[1449-z,price,len(t),len(w),z,end[z]] += 1
            return
        for dy,u,c,uword in edges[v]:
            if z>=dy+tail[u]:
                dx,r2 = extend(r,c,uword)
                walk(u,r2,z-dy,price+dx,t+c,w+uword)

    walk(START,state,1449-initial,intro,'”',b'\xa1\xb1')
    print('Surviving paths by interval prices, lengths, exterior prices',dict(records))
    assert records=={(1429,1696,45,86,20,40):4}
    assert len(words)==4 and len({t for t,w in words})==2
    return sorted(words)


def prefixes():
    for n in range(128,256):
        word = bytes([n])
        c = decode1(word,CODECS[15])
        if c is not None:
            assert clean(c) and units(c)[15]==word and (1,15) in cpp(word)[c]
            yield c,word


# Batch the same module-center test as read.js. Decode the PNGs in C++ too.
NODE = r"""
const Decoder = require("@zxing/library/cjs/core/qrcode/decoder/Decoder").default;
if (process.versions.node !== "24.22.3" ||
    require("@zxing/library/package.json").version !== "0.23.0") {
  throw new Error("Unexpected JS reader version");
}
for (const line of require("fs").readFileSync(0, "utf8").trim().split("\n")) {
  const n = Math.sqrt(line.length);
  const bits = Array.from({length: n}, (_, i) =>
      Array.from(line.slice(n*i,n*i+n), c => c==="1"));
  const result = new Decoder().decodeBooleanArray(bits);
  console.log(JSON.stringify([result.getText(), result.getECLevel()]));
}
"""


def png_grid(t,r,v,plan):
    assert b''.join(x for _,_,x in plan.segments)==r
    bits = emit.stream(v,plan.segments)
    assert len(bits)==plan.bits<=capacity(v,'M')
    image = Image.open(BytesIO(emit._make(bits,'M',v))).convert('L')
    side = (17+4*v+2*emit.BORDER)*emit.BOX
    assert image.size==(side,side)
    result = zxingcpp.read_barcode(image,formats=zxingcpp.BarcodeFormat.QRCode,
                                   text_mode=zxingcpp.TextMode.Plain,is_pure=True)
    assert result and result.valid
    assert (result.text,result.bytes,result.ec_level)==(t,r,'M'),(t[0],v)
    points = range(emit.BORDER*emit.BOX+emit.BOX//2,side-emit.BORDER*emit.BOX,emit.BOX)
    pixels = image.load()
    return ''.join('1' if pixels[x,y]<128 else '0' for y in points for x in points)


def verify():
    assert version('zxing-cpp')=='2.3.0'
    options = list(prefixes())
    assert len(options)==96
    winners = set()
    accepted = bytearray()
    for i,(core,data) in enumerate(interiors(),1):
        stats = Counter()
        matches = bytearray()
        grids = []
        texts = []
        for c,w in options:
            text,raw = c+core,w+data
            # Each input has only one aligned factorization. The first byte
            # can be undeclared iff Latin-1 agrees in the guessed interval.
            [(g,chain)] = factors(text,raw,True)
            assert not g and len(chain)==46 and chain[0][0]==w
            assert (0,4) not in chain[1][1] and expanded(chain,1)==1736
            implicit = units(c).get(3)==w and agrees(w,-3)
            old,new = solve(text,raw,1),declared(text,raw,0)
            assert (old.bits,new.bits)==(1724 if implicit else 1736,1449)
            assert solve(text,raw,0).bits>capacity(9,'M')
            assert capacity(8,'M')<new.bits<=capacity(9,'M')
            stats[old.bits] += 1
            if not implicit:
                winners.add((text,raw))
                matches.extend(w)
            for v,plan in [(10 if implicit else 11,old),(9,new)]:
                grids.append(png_grid(text,raw,v,plan))
                texts.append(text)
        assert stats=={1736:79,1724:17}
        if i==1:
            accepted = matches
        assert accepted==matches
        lines = check_output(['node','-e',NODE],input=('\n'.join(grids)+'\n').encode())
        for text,line in zip(texts,lines.splitlines(),strict=True):
            assert json.loads(line)==[text,'M'],text[0]
        print('Interior',i,core,data.hex())
        print('Expanded prices',dict(stats),'paired 1449 both readers passed',len(grids),flush=True)
    assert len(winners)==316 and len({t for t,_ in winners})==158
    print('Winning prefixes on 15',accepted.hex())
    print('316 winning inputs with 158 distinct texts, 68 one-version controls, 768 PNGs')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
