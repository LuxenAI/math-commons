"""Three-scalar lead with a complete shifted circuit. See LEAD_THREE.md."""
from fractions import Fraction
from itertools import groupby
import json
from pathlib import Path
from subprocess import check_output

import joint_floor
from emit import stream
from five_versions import audit, price, routes, sample
from joint_floor import whole
from lead_setup import catalogue, check_path, index, search
from mappings import PLAIN
from orbit import version
from paired import declared
from projection import js, units
from transfer_floor import Transfer, join, window

HEAD = (
    '”±腽鋺琥噫剡每藩·×·≠·☆·∵·◆·↑·∥·♂·■·←·∩·℃·⊥·￥·＄·∠·♀·△·”÷'
    '·§÷·∫÷·÷÷·≤≤·●●·♂♂·■■·←←·∩∩·℃℃',
    bytes.fromhex(
        'a1b1817debf0e7fae0e6e0e6d8dfc3bfb7aaa1a4a1c1a1a4a1d9a1a4a1eea1a4a1dfa1a4a1f4a150'
        'a1fca1a4a1cea1a4a1e1a1a4a1f6a1a4a1fba1a4a1c9a1a4a1e6a1a4a1cda1a4a3a4a1a4a1e7a1a4'
        'a1cfa1a4a1e2a1a4a1f7b7a1b1a1d2a150a1eca1d2a150a1d2f7b7a1c2a1c2a1a4a1dca1dca1a4a1'
        'f1a1f1a1a4a1e1a1e1a1a4a1f6a1f6a1a4a1fba1fba1a4a1c9a1c9a1a4a1e6a1e6'
    ),
)
TAIL = (
    '·⊥⊥·￥￥·＄＄·←←·∩∩”¤∩∩§↑∩∩∫∧∩∩⌒∞∩∩∠◇∩∩♀∬∩∩膊∬∩∩眷∬∩∩笑'
    '∬∩∩迎∬∩∩短∬∩∩鉚∬∩∩踣∬∩∩鄒∬∩∩羁聿∩羁宸℃楮宸→楮宸∪楮宸″楮巡垸辄劈耘衢豺硅淹'
    '蟹з葸楸麴替釖猊筵倡飧綬軸躲ｶ羝嘶驼邯漯崖豈比亥',
    bytes.fromhex(
        'a1a4a1cda1cda1a4a3a4a3a4a1a4a1e7a1e7a1a4a1fba1fba1a4a1c9a1c9a1b1a1e8a1c9a1c9a1ec'
        'a1fca1c9a1c9a1d2a1c4a1c9a1c9a1d0a1dea1c9a1c9a1cfa1f3a1c9a1c9818a81e8a1c9a1c9b2b2'
        '81e8a1c9a1c9e1c581e8a1c9a1c98fce81e8a1c9a1c9d3ad81e8a1c9a1c9925a81e8a1c9a1c9e7f4'
        '81e8a1c9a1c9f5db81e8a1c9a1c9e7be81e881bfa1c9eebfe3e4a1c9eebfe5b7a1e6e8fae5b7a1fa'
        'e8fae5b7a1c8e8fae5b7a1e59eb88f84dbf9e9fcc5fce3cfe1e9e6b7b9e89fb9d0b78478dddf9eb4'
        'f4f091d6e7d9e2a5f3db98e7e2b88ef88eb2b6e3b6e3b69a7ccdd5baaae4f0d1c2e6af94e4baa5'
    ),
)

RING = '⊥￥＄←∩℃'
WORD = ''.join('·'+c+c for c in RING)
BODY = WORD,b''.join(PLAIN[c] for c in WORD)
CASE = HEAD,BODY,TAIL
OUT = Path(__file__).resolve().parent/'out'/'lead-three'


def setup():
    """Minima over monotone, individually copyable setup words."""
    graph = index(catalogue()[0])
    goal = '·∩∩'
    for band,want in zip((None,0,1,2),(71,1747,1844,1900),strict=True):
        value,steps = search(graph,goal,band)
        assert value==want and steps[0][1]==15
        text,raw = check_path(goal,steps,band,value)
        if band in (1,2):
            assert (text[1:],raw[1:])==(HEAD[0][:-6],HEAD[1][:-12])
        if band is not None:
            plan = [(e,m,b''.join(x for _,_,_,x in g))
                    for (e,m),g in groupby(steps,lambda v:v[1:3])]
            assert len(stream((1,10,27)[band],plan))==value


def first_declaration():
    text,raw = HEAD
    assert text[:10]=='”±腽鋺琥噫剡每藩·' and raw[:2]==b'\xa1\xb1'
    # A later declaration forces Latin-1 on all earlier bytes.
    assert set(units(raw[:4])[text[0]])=={(1,15),(2,29),(2,30)}
    # No declarations allow guessed Byte plus native Kanji and Hanzi.
    # Relax by letting every C++ scalar choose any of these decoders.
    for i,e in enumerate((29,20,29,20,20,29,29,29,29)):
        options = units(raw[2*i:2*i+4])[text[i]]
        assert {(n,f) for n,f in options if f in (3,20,26,29)}=={(2,e)}
    assert raw[18:20]==b'\xa1\xa4' and set(units(raw[18:22])[text[9]])=={(2,30)}
    print('No-ECI path fails at scalar ten, byte offset 18',flush=True)


def table():
    first_declaration()
    assert whole(30,BODY[1][:32])+whole(28,BODY[1][32:])==WORD[3:]+WORD[:3]
    assert HEAD[0].endswith(WORD[12:]) and TAIL[0].startswith(WORD[:12])
    assert HEAD[1].endswith(BODY[1][24:]) and TAIL[1].startswith(BODY[1][:24])

    # Use the same window proof as transfer_floor.transfer with the distinct
    # initial declaration test above. Both reader offsets are independent.
    start,a = window(HEAD,body=BODY)
    zero,b = window(join(HEAD,TAIL))
    assert start=={(3,0):(1854,1952,2010),(0,0):(2727,2906,3022)}
    assert zero=={(0,0):(5443,5709,5925)}
    repeat,finish = {},{}
    largest = max(a,b)
    for state in start:
        repeat[state],c = window(BODY,state,BODY)
        end,d = window(join(BODY,TAIL),state)
        finish[state] = end[0,0]
        largest = max(largest,c,d)
    assert repeat=={(0,0):{(0,0):(570,594,618)},(3,0):{(3,0):(290,294,298)}}
    assert finish=={(0,0):(3495,3637,3763),(3,0):(3879,4051,4213)}
    assert largest==44
    return Transfer(zero[0,0],start,repeat,finish,largest)


def circuit(n,v):
    """Check all cells of the actual winning paired plan."""
    text,raw = sample(CASE,n)
    assert js(text,raw)["implicit"] is None
    plan = declared(text,raw,int(v>=10)+int(v>=27))
    start = len(HEAD[1])-12
    steps = 18*(n+1)
    a = len(HEAD[0])-6
    prefix,labels = [],[]
    pos = 0
    for e,m,x in plan.segments:
        if pos<start:
            prefix.append((e,m,x[:start-pos]))
        labels += [(e,m)]*len(x)
        pos += len(x)

    cpp = ''.join(whole(e,b''.join(t[2] for t in g))
                  for e,g in groupby(prefix,lambda t:t[0]))
    assert cpp==text[:a+3]
    query = [(m,e if m==4 else 0,x.hex()) for e,m,x in prefix]
    driver = Path(joint_floor.__file__).with_suffix('.js')
    _,out = json.loads(check_output(['node',str(driver)],input=json.dumps(query).encode()))
    assert ''.join(out)==text[:a]
    repeated = [(30,13)]*8+[(28,13)]*4+[(30,13)]*24
    assert labels[start:start+2*steps]==repeated*(n+1)
    for i in range(steps):
        j = start+2*i
        x = raw[j:j+2]
        assert x==PLAIN[text[a+i]]
        assert whole(labels[j][0],x)==text[a+i+3]
    assert text[a:a+3]==text[a+steps:a+steps+3]=='·∩∩'
    print('Lead three verified through',steps,'Hanzi cells',flush=True)


def verify():
    OUT.mkdir(exist_ok=True,parents=True)
    setup()
    q = table()
    print(q,flush=True)
    assert window(sample(CASE,17))==({(0,0):q.price(17)},44)
    routes(CASE,q,29)
    for n in range(30):
        assert price(q,n,0)==(5652+570*n,5949+594*n,6167+618*n)
        assert q.price(n)==(5443+290*n,5709+294*n,5925+298*n)
    assert not version(price(q,29,0),'L')
    for n,level,x,y in [(0,'M',22,21),(4,'L',23,20)]:
        circuit(n,y)
        audit('three',CASE,q,n,level,x,y,OUT)
    for level,expected in zip('LMQH',((17,34,26),(19,40,31),(10,39,32),(5,39,34)),strict=True):
        choices=[]
        for n in range(30):
            x,y = (version(price(q,n,k),level) for k in (0,1))
            if x:
                assert y
                choices.append((1-Fraction(4*y+17,4*x+17)**2,n,x,y))
        saving,n,x,y = max(choices)
        assert (n,x,y)==expected
        circuit(n,y)
        audit('three',CASE,q,n,level,x,y,OUT)
        print(level,'grid reduction',f'{100*float(saving):.6f}%',flush=True)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
