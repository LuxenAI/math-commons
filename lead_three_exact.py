"""Eight exact-capacity odd-lead symbols. See LEAD_THREE_EXACT.md."""
from itertools import groupby
import json
from pathlib import Path
from subprocess import check_output

import joint_floor
from cuts import proofs
from joint_floor import whole
from lead_three import BODY, HEAD
from optimize import capacity, certify, solve
from paired import declared, first
from projection import js, units
from transfer_floor import join, window

OUT = Path(__file__).resolve().parent/'out'/'lead-three-exact'

# Setup length, rotation, periods, Shift JIS mask and exit text.
EXITS = {
    196:(74,15,1,0x61da6aa8c009c8440440400000,
         '·℃℃”¤℃⊥§↑℃￥∫∥℃＄÷♂℃∠≤■℃♀●←℃膊∵∩℃眷◆∩℃笑↑∩℃迎∧∩℃短∞∩℃鉚◇∩℃踣∬∩'
         '℃鄒∬∩℃羁聿℃羁宸→楮宸∪楮宸″楮巡垸辄劈耘衢豺硅淹蟹з葸楸麴替釖猊筵倡飧綬軸躲ｶ羝嘶驼邯漯崖豈比亥'),
    301:(81,3,6,0x61da6aa8c000009c404404404000,
         '·￥￥”¤￥＄§↑￥∠∫∥￥♀÷♂￥膊≤■￥眷●←￥笑∵∩￥迎◆∩￥短↑∩￥鉚∧∩￥踣∞∩￥鄒◇∩￥鄒∬∩'
         '￥羁聿￥羁宸＄楮宸∠楮宸♀楮宸△楮宸→楮宸∪楮宸″楮巡垸辄劈耘衢豺硅淹蟹з葸楸麴替釖猊筵倡飧綬軸躲ｶ羝嘶驼邯漯崖豈比亥'),
    327:(75,15,8,0x61c477912c049b4d16d39800800,
         '·℃℃”¤℃℃§↑⊥℃∫∧￥℃臧∞＄℃媛◇∠℃娟∬♀℃魎∬♀℃鲁聊℃糧殖⊥韆遂￥畏邋＄裘槫∠遷槫＋酊槫＋哨槫＋辣槫＋'
         '煞士伢蹭免脖集盛摩佳藻槽荳羞涓匙涓跺丶嘤跣椎袢御徒枯賍孚魴俑摸雌躓蔟翡醵囑骖跟躲ｶ羝嘶驼邯漯崖豈比亥'),
    373:(84,6,10,0xc3b4d551800009c440440440400,
         '·＄＄”¤＄∠§↑＄♀∫∥＄膊÷♂＄眷≤■＄笑●←＄迎∵∩＄短◆∩＄鉚↑∩＄踣∧∩＄鄒∞∩＄鄒◇∩＄鄒∬∩'
         '＄羁聿＄羁宸∠楮宸♀楮宸△楮宸→楮宸∪楮宸″楮巡垸辄劈耘衢豺硅淹蟹з葸楸麴替釖猊筵倡飧綬軸躲ｶ羝嘶驼邯漯崖豈比亥'),
}


def sample(n,level,dual=False):
    assert not dual or (n,level)==(196,'L')
    a,k,count,mask,exit_text = EXITS[n]
    text,raw = join(HEAD,BODY)
    if n==196:
        assert text[5]=='噫' and raw[10:12]==bytes.fromhex('e0e6')
        text,raw = text[:5]+text[6:],raw[:10]+raw[12:]
    text,raw = text[:a],raw[:2*a-3]
    text += (BODY[0][k:]+BODY[0][:k])*count
    raw += (BODY[1][2*k:]+BODY[1][:2*k])*count

    # These codecs specify fixed input bytes only. Actual reader output
    # is evaluated separately on every candidate block and segment.
    words = [b'\xa1\xa4' if c=='·' else c.encode('shift_jis' if mask>>i&1 else 'gb2312')
             for i,c in enumerate(exit_text)]
    if n==196:
        variants = {'L':'GSBBBSBS' if dual else 'U','M':'BSBBSBB','Q':'SGB','H':'BBB'}
        codecs = {'U':'utf8','B':'big5','G':'gb2312','S':'shift_jis'}
        for j,key in enumerate(variants[level]):
            assert exit_text[1+4*j]=='℃'
            words[1+4*j] = '℃'.encode(codecs[key])
        if dual:
            assert text[53]=='·' and raw[104]==0xb7
            raw = raw[:104]+bytes.fromhex('a1a4')+raw[105:]
            assert exit_text[62]+exit_text[67]=='宸楮'
            words[62],words[67] = '宸'.encode('big5'),'楮'.encode()
    text,raw = text+exit_text,raw+b''.join(words)
    assert len(text)==n and len(raw)==2*n-4+(n==196 and level=='L')+dual
    return text,raw


def circuit(text,raw,plan):
    a,k,count,_,_ = EXITS[len(text)]
    start = 2*a-3+(len(raw)==390)
    prefix,labels = [],[]
    for e,m,x in plan.segments:
        if len(labels)<start:
            prefix.append((e,m,x[:start-len(labels)]))
        labels += [(e,m)]*len(x)
    cpp = ''.join(whole(e,b''.join(t[2] for t in g))
                  for e,g in groupby(prefix,lambda t:t[0]))
    assert cpp==text[:a+3]
    query = [(m,e if m==4 else 0,x.hex()) for e,m,x in prefix]
    driver = Path(joint_floor.__file__).with_suffix('.js')
    _,out = json.loads(check_output(['node',str(driver)],input=json.dumps(query).encode()))
    assert ''.join(out)==text[:a]
    for i in range(18*count):
        j = start+2*i
        e = 30 if (i+k)%18<16 else 28
        assert labels[j:j+2]==[(e,13)]*2
        assert whole(e,raw[j:j+2])==text[a+i+3]


def check(n,level,old,new,amount,dual=False):
    text,raw = sample(n,level,dual)
    if dual:
        assert text==sample(n,level)[0] and capacity(old,level)==amount
    assert js(text,raw)['implicit'] is None
    assert text[0]=='”' and (1,3) not in units(raw[:4])[text[0]]
    ends,largest = window((text,raw))
    x = tuple(row['bits'] for row in proofs(text,raw))
    y = ends[0,0]
    assert x==tuple(solve(text,raw,b).bits for b in range(3))
    assert y==tuple(declared(text,raw,b).bits for b in range(3))
    print(n,level,'bytes',len(raw),'largest block',largest,'prices',x,y,flush=True)
    for name,emit,v,bounds,bits in (
            ('previous',certify,old,x,amount),('paired',first,new,y,capacity(new,level))):
        actual,plan,png = emit(text,raw,level)
        assert (actual,plan.bits)==(v,bits)
        assert bounds[(v>=10)+(v>=27)]==bits<=capacity(v,level)
        assert all(bounds[(i>=10)+(i>=27)]>capacity(i,level) for i in range(1,v))
        if name=='paired':
            circuit(text,raw,plan)
        out = OUT/(f'dual-{name}' if dual else f'exact-{n}-{level}-{name}')
        out.with_suffix('.png').write_bytes(png)
        out.with_suffix('.txt').write_text(text+'\n'+raw.hex()+'\n'+''.join(
            f'{e} {m} {x.hex()}\n' for e,m,x in plan.segments))
        print(name,v,level,bits,'spare',capacity(v,level)-bits,'both readers',flush=True)


def verify():
    OUT.mkdir(exist_ok=True,parents=True)
    assert len({sample(196,level)[0] for level in 'LMQH'})==1
    for row in ((196,'L',19,18,5914),(196,'M',22,21,6248),
                (196,'Q',26,25,5962),(196,'H',31,30,6254),
                (301,'H',39,35,9498),(327,'M',30,25,10716),(373,'M',32,27,12094)):
        check(*row)
    check(196,'L',19,18,6360,dual=True)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
