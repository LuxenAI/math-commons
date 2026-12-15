"""Executable certificate suite. Use -a to cover every stated parameter."""
import argparse
import json
from pathlib import Path
from time import monotonic

from cases import END,START,cycle,section,hotel
from cuts import proofs
from optimize import solve,capacity,certify

JAPAN={'L':'東京駅ﾊﾞｽ乗車案内','M':'東京駅ﾀｸｼｰ乗場','Q':'渋谷駅ﾊﾞｽ停','H':'ｺｲﾝﾛｯｶｰ'}


def expect(n,k,other,b,flag):
    byte=(12,20,20)[b]
    hanzi=16+2*b
    if other:
        if flag:
            return 48+3*byte+hanzi+8*(n+3)-6
        return (n-3)*(byte+12)+8*(n+3)+min(0,hanzi-byte-3)
    if flag:
        return 3*(byte+12)+8*(n+k)+hanzi+12+13
    return (n-1)*(byte+12)+8*(n+2+k)


def verify_floor(n,k=0,other=False):
    case=section((n-35)//6) if other else cycle(n,k)
    for flag in (False,True):
        for b,row in enumerate(proofs(*case,flag)):
            bits=expect(n,k,other,b,flag)
            assert row['bits']==bits,(n,k,other,b,flag,bits,row['bits'])
            assert solve(*case,b,flag).bits==bits
    return 6


def check_all():
    t=monotonic()
    count=0
    for n in range(32,593):
        for k in range(4):
            count+=verify_floor(n,k)
        if n%100==0:
            print(n,count,round(monotonic()-t,1),flush=True)
    for k in range(94):
        count+=verify_floor(35+6*k,other=True)
    assert count==14028
    print('Matching prices, disjoint-window bounds and shortest paths',count,flush=True)


def paired(path,name,level,case):
    row={'name':name,'level':level,'text':case[0],'hex':case[1].hex()}
    pairs=[]
    for flag in (False,True):
        v,p,png=certify(*case,level,flag)
        b=int(v>=10)+int(v>=27)
        floors=list(proofs(*case,flag))
        assert floors[b]['bits']==p.bits,(name,b,floors[b]['bits'],p.bits)
        for i in range(1,v):
            assert floors[int(i>=10)+int(i>=27)]['bits']>capacity(i,level)
        tag='expanded' if flag else 'base'
        file=f'{name}-{tag}.png'
        (path/file).write_bytes(png)
        row[tag]={'version':v,'bits':p.bits,'file':file,'floor':floors[b],
                  'segments':[(e,m,x.hex()) for e,m,x in p.segments]}
        pairs.append((v,p.bits))
    print(name,pairs,flush=True)
    return row


def examples(path):
    path.mkdir(parents=True,exist_ok=True)
    records=[paired(path,'hotel','Q',hotel())]
    for level,text in JAPAN.items():
        n=END[level]
        records.append(paired(path,'label-'+level,level,(text,text.encode('shift_jis'))))
        for label,case in [('start',cycle(START[level])),('end',cycle(n)),
                           ('full',cycle(n,1 if level=='M' else 3))]:
            records.append(paired(path,label+'-'+level,level,case))
        assert records[-1]['base']['bits']==capacity(40,level)
        if level!='M':
            records.append(paired(path,'section-'+level,level,section((n+2-35)//6)))
    (path/'verified.json').write_text(json.dumps(records,ensure_ascii=False,indent=1)+'\n')
    assert len(records)==20
    print('Verified images',2*len(records))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('-a','--all',action='store_true')
    parser.add_argument('--only-bounds',action='store_true')
    args=parser.parse_args()
    if not __debug__:
        raise RuntimeError('Run without -O')
    if args.all:
        check_all()
    else:
        for n in (32,33,34,35,591):
            verify_floor(n)
        verify_floor(593,other=True)
    if not args.only_bounds:
        examples(Path('out'))
