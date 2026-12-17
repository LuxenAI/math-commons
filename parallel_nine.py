"""Prove a tight 40-L to 31-L reduction and replay every competing route."""
from hashlib import sha256
import json
from pathlib import Path

from optimize import capacity
import emit
import parallel_bound
import parallel_full
import parallel_word
import prefixed

OUT = Path('out/parallel-nine')
TARGETS = {
    'first':(663,801,22499,14722,14715),
    'fill':(676,815,22497,14751,14744),
    'window1':(667,806,22497,14750,14743),
    'window2':(684,823,22497,14749,14742),
    'window3':(687,825,22497,14748,14741),
    'window4':(676,814,22497,14747,14740),
    'window5':(670,810,22497,14746,14739),
    'edge':(682,819,22497,14745,14738),
}
MODES = {0:'without',4:'byte',8:'kanji'}


def example(label, filename='parallel_nine.json'):
    fixture = json.loads(Path(__file__).with_name(filename).read_text())
    p = fixture['cases'][label]
    core = fixture['core']['middle']
    a = bytes.fromhex(fixture['core']['first'])
    start,tail = p['start'],p['end']
    left,b,right = (bytes.fromhex(p[k]) for k in ('left','second','right'))
    connector,body = p['connector'],bytes.fromhex(p['pairing'])
    digits = p.get('digits','')
    assert len(core)==49 and core[8:10]=='∥‖'
    assert len(a)==94 and a[16:18]==bytes.fromhex('8161')
    assert len(connector)==len(body) and (not body or body[-1]==0xb7)
    assert start[0] in 'طظ' and left[:2]==start[0].encode()
    if start[0]=='ظ':
        assert not connector and not body
    text = start[0]+connector+start[1:]+core+tail+digits
    raw = left[:2]+body+left[2:]+a+b+right+digits.encode()
    return text,raw


def check(label, targets=TARGETS, version=31, folder=OUT, filename='parallel_nine.json'):
    text,raw = example(label,filename)
    n,size,earlier,byte,kanji = targets[label]
    assert (len(text),len(raw))==(n,size)
    rows = parallel_full.verify(text,raw,label,folder)
    assert set(rows)==set(MODES)
    assert [rows[m][-1] for m in MODES]==[earlier,byte,kanji]
    # A cap in one width band must be tested against that band's price.
    for m,values in rows.items():
        assert values[0]>capacity(9,'L') and values[1]>capacity(26,'L')
        v = next(v for v in range(27,41) if capacity(v,'L')>=values[2])
        assert capacity(v-1,'L')<values[2]
        image = (folder/(label+'-'+MODES[m]+'.png')).read_bytes()
        emit.verify(image,text,raw,'L',v)
    # Independently compare both word-level searches to the whole-block bound.
    for m,extended,first in [(0,False,prefixed.first),(8,True,parallel_word.first)]:
        assert tuple(parallel_bound.price(text,raw,extended,b)[0] for b in range(3))==rows[m]
        v,plan,png = first(text,raw,'L')
        assert (v,plan.bits)==((40,earlier) if not extended else (version,kanji))
        assert b''.join(x for e,mode,x in plan.segments)==raw
        assert len(emit.stream(v,plan.segments))==plan.bits
        emit.verify(png,text,raw,'L',v)
        (folder/(label+('-new.png' if extended else '-old.png'))).write_bytes(png)
    if label=='fill':
        assert earlier-kanji==capacity(39,'L')+1-capacity(version,'L')=={31:7753,30:8617,29:9449}[version]
        assert kanji==capacity(version,'L')
    if label=='edge':
        assert earlier==capacity(39,'L')+1 and byte==capacity(version,'L')+1
    assert byte-kanji==7
    assert tuple(u-v for u,v in zip(rows[4],rows[8],strict=True))==(3,9,7)
    print(label,'old, Byte and Kanji',earlier,byte,kanji,'wide bits',flush=True)
    return dict(scalars=n,bytes=size,raw_sha256=sha256(raw).hexdigest(),
                versions=[40,version+int(byte>capacity(version,'L')),version],
                bounds={MODES[k]:rows[k] for k in MODES})


def verify():
    OUT.mkdir(parents=True,exist_ok=True)
    data = {k:check(k) for k in TARGETS}
    (OUT/'prices.json').write_text(json.dumps(data,indent=2)+'\n')
    cap = capacity(31,'L')
    band = [item['bounds'] for tag,item in data.items() if tag!='first']
    assert all(row['without'][-1]==capacity(39,'L')+1 for row in band)
    assert sorted(row['kanji'][-1] for row in band)==list(range(cap-6,cap+1))
    assert all(row['kanji'][-1]<=cap<row['byte'][-1] for row in band)
    print('Eight fixed inputs, five verified images per input. All seven prices attained.')
    print('A 7753-bit saving for 40-L to 31-L is sharp.')


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
