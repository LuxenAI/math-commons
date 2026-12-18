"""Sharp grid-area savings with at most one completed scalar ahead."""
from collections import defaultdict, deque
from csv import writer
from fractions import Fraction
from functools import cache
from pathlib import Path
from subprocess import check_output, run

from cuts import proofs
from earliest import lead
from earliest_dp import START, END, copy, graph
from optimize import HEADER, band_of, capacity, certify, solve
from paired import declared, first
from projection import js, units
from source_eci import TEMP
from transfer_floor import window

ROOT = Path(__file__).resolve().parent
OUT = ROOT/'out'/'one-area'
PROGRAM = TEMP/'one-area'
RECORD = {'L':(30,25,13346,10206), 'M':(30,25,10325,7999),
          'Q':(28,24,6683,5311), 'H':(31,26,5980,4768)}


def ratio(a,b):
    return Fraction(17+4*b,17+4*a)**2


def normalized(i,j,cap,*,lengths=False,words=False):
    """A product state adds a normalized row of minimum aligned costs."""
    y,arcs,_ = graph(j,cap)
    x,start = copy(((0,0,0),),'”',bytes.fromhex('a1b1'),i)
    root = START,start
    index = {root:0}
    work = deque([root])
    rows = []
    while work:
        key = work.popleft()
        assert index[key]==len(rows)
        v,row = key
        out = []
        if v!=END:
            for dy,u,c,raw in arcs[v]:
                dx,next_row = copy(row,c,raw,i)
                dest = u,next_row
                if dest not in index:
                    index[dest] = len(index)
                    work.append(dest)
                step = (index[dest],dx,dy)
                if words:
                    step += (c,raw)
                elif lengths:
                    step += (len(raw),)
                out.append(step)
        rows.append((v==END,out))
    return x,y,rows


def profile(i,j,cap):
    x,y,rows = normalized(i,j,cap)
    lines = [f'{len(rows)} {cap} {x} {y}']
    for terminal,out in rows:
        lines.append(f'{int(terminal)} {len(out)}')
        lines.extend(f'{v} {dx} {dy}' for v,dx,dy in out)
    result = check_output([str(PROGRAM)],input=('\n'.join(lines)+'\n').encode())
    points = [tuple(map(int,line.split())) for line in result.splitlines()]
    assert points and all(a<c and b<d for (a,b),(c,d) in zip(points,points[1:]))
    print('Widths',i,j,'budget',cap,'nodes',len(rows),'edges',sum(len(r)for _,r in rows),
          'records',len(points),'first and last',points[0],points[-1],flush=True)
    return points


@cache
def outside(i,j,z):
    # At most two external joins, each requiring a dependent mode to
    # incur an extra declaration. Interior joins are in the profile.
    body = {1:4,2:6,4:8,8:13,13:13}
    price = max(Fraction(HEADER[m][i]+b,HEADER[m][j]+b) for m,b in body.items())
    side = min(HEADER[m][j]+body[m] for m in (4,8,13))
    return int(z*price)+12*min(2,z//side)


def check_grid():
    TEMP.mkdir(exist_ok=True)
    run(['c++','-O3','-std=c++17',str(ROOT/'one_area.cpp'),'-o',str(PROGRAM)],check=True)
    groups = defaultdict(list)
    count = 0
    for level,(a,b,_,_) in RECORD.items():
        for src in range(2,41):
            better = [v for v in range(1,src) if ratio(src,v)<ratio(a,b)]
            if not better:
                continue
            count+=len(better)
            # Versions in different bands use different header widths.
            last = {band_of(v):v for v in better}
            for j,dst in last.items():
                i = band_of(src-1)
                old = capacity(src-1,level)
                budget = capacity(dst,level)
                assert all(capacity(v,level)<=budget for v in better if band_of(v)==j)
                groups[i,j].append((level,src,dst,old,budget))
    with (OUT/'rejections.csv').open('w',newline='') as file:
        table = writer(file)
        table.writerow(['level','source','largest_better_in_band','old_capacity',
                        'budget','copy_upper','margin'])
        for (i,j),tests in sorted(groups.items()):
            cap = max(t[-1] for t in tests)
            points = profile(i,j,cap)
            tight = []
            for level,src,dst,old,budget in tests:
                # With no differing scalar end there is no version gain.
                if budget<points[0][0]:
                    table.writerow([level,src,dst,old,budget,'no excursion',''])
                    continue
                high,x,y = max((x+outside(i,j,budget-y),x,y)
                               for y,x in points if y<=budget)
                assert high<=old,(level,src,dst,high,old)
                table.writerow([level,src,dst,old,budget,high,old-high])
                tight.append((old-high,level,src,dst,old,budget,x,y))
            print('Closest margin',min(tight),flush=True)
    print('Rejected',count,'better pairs of versions with',sum(map(len,groups.values())),'tests')


CASES = {
    'L': (
        '”±±÷膀膀基基諮躐椿椿暑暑嵌嵌И葉靴靴悒悒',
        'a1b1b1a1c08180bb48b0f2b0f28aee8e90f5f1ddcfb4bbb4bbcaeeb44fc7b684499774b975d1'
        'a5d1a5e3a8',22,
        '褶鬻鬻怫怫怫鬻鬻褶褶',
        'e5f7e5f7e2f6e2f69c87e2f6e2f6e5f7e5f7f1de',
        '褶鬻鬻怫怫鲇柒柒ま引引裸ﾂ翊奏犁犁ﾀ鄲鄲瑛懊懊冕冕冕ﾃ眦莊莪簿簿移移痄痄遭遭ﾔ籌籌庠夙轧羅鞅貪宴ﾑ醵囑骖跟跟躲躲ｶ羝羝愣嘶驼邯邯漯漯崖豈比亥',
        'e5f7e5f7e2f6e2f69c87f6d3ac6dc6e2a4dea4de88f8c2e3c2f1b4d7e0e0b3c0e7c0e858e7c0'
        'e7f8bed2b0c3b0c3996ac3e1c3edf6e4b5ddadc3afb2beb2bed2c6d2c6f0e49198d4e2d4c477'
        'e2d4e2d48f67d4fe9785f7b1e6c3d1e7d1f5b69a96e6eee6eeb8fab8fab6e3b6f4c6e3b6e3b6'
        '9a7ccdd5cdd5baaabaaae4f0d1c2e6af94e4baa5',
    ),
    'M': (
        '”±±÷≤●∵◆◆↑↑∧∧＿＿腑腑葉葉靴靴悒悒',
        'a1b1b1a1c0a1c2a1dca1f1a1dfa1bba1f4a1f4a1fc81c8a1c4a1c48151b5c6b8adb8ad9774b9'
        '75d1a5d1a5e3a8',15,
        '褶鬻鬻怫怫怫鬻鬻褶褶',
        'e5f7e5f7e2f6e2f69c87e2f6e2f6e5f7e5f7f1de',
        '褶鬻鬻怫怫鲇柒柒ま引引裸ﾂ翊奏犁犁ﾀ鄲鄲瑛懊懊冕冕冕ﾃ眦莊莪簿簿移移痄痄遭遭ﾔ籌籌庠夙轧羅鞅貪宴ﾑ醵囑骖跟跟躲躲ｶ羝羝愣嘶驼邯邯漯漯崖豈比亥',
        'e5f7e5f7e2f6e2f69c87f6d3ac6dc6e2a4dea4de88f8c2e3c2f1b4d7e0e0b3c0e7c0e858e7c0'
        'e7f8bed2b0c3b0c3996ac3e1c3edf6e4b5ddadc3afb2beb2bed2c6d2c6f0e49198d4e2d4e7b1'
        '8ce2d4e2d48f67d4fe9785f7b1e6c3d1e7d1f5b69a96e6eee6eeb8fab8fab6e3b6f4c6e3b6e3'
        'b69a7ccdd5cdd5baaabaaae4f0d1c2e6af94e4baa5',
    ),
    'Q': (
        '”±±÷≤●●♂♂｡',
        'a1b1b1a1c0a1c2a1dca1b4a1f18189a1e1a1',16,
        '癸癸帷帷帷癸',
        'b9efe1a1e1a19be7e1a1e1a1',
        '癸癸帷帷帷帷癸癸癸帷聖邹梨鞜鞜娃坤坤壑壑陪陪ﾅ翡醵醵囑骖跟跟躲躲ｶ羝羝愣嘶驼邯邯漯漯蓿崖豈姣姣姣比亥',
        'b9efe1a1e1a19be79be7e1a1e1a1b9efe1a1e1a190b9d7de979ceefee8dfcddea95bc0a4c0a4'
        'dbd69486c5e3c5f4e4f4e4f5b69a96e6eee6eeb8fab8fab6e3b6f4c6e3b6e3b69a7ccdd5cdd5'
        'baaabaaae4f0e4f0d1c2e6afe6afe5a7a3e6af94e4baa5',
    ),
    'H': (
        '”±±÷≤●●♂♂♂｡',
        'a1b1b1a1c0a1c2a1dca1b4a1f1a1f18189a1e1a1',13,
        '癸癸帷帷帷癸',
        'b9efe1a1e1a19be7e1a1e1a1',
        '癸癸帷帷帷帷癸癸癸帷聖邹梨鞜鞜娃坤坤壑壑陪陪ﾅ翡翡醵醵囑骖跟跟跟躲躲ｶ羝羝愣嘶驼邯邯漯漯崖豈姣姣姣比亥',
        'b9efe1a1e1a19be79be7e1a1e1a1b9efe1a1e1a190b9d7de979ceefee8dfcddea95bc0a4c0a4'
        'dbd69486c5e3c5bb42f4e4f4e4f5b69a96e6eee6eeb8f2b8fab8fab6e3b6f4c6e3b6e3b69a7c'
        'cdd5cdd5baaabaaae4f0d1c2e6afe6afe5a7a3e6af94e4baa5',
    ),
}


def witness(level):
    a,b,x,y = RECORD[level]
    t,h,n,u,k,v,g = CASES[level]
    text,raw = t+u*n+v,bytes.fromhex(h+k*n+g)
    assert js(text,raw)['implicit'] is None
    assert (1,3) not in units(raw[:4])[text[0]]
    old = tuple(d['bits'] for d in proofs(text,raw))
    assert old==tuple(solve(text,raw,i).bits for i in range(3))
    end,longest = window((text,raw))
    new = end[0,0]
    assert new==tuple(declared(text,raw,i).bits for i in range(3))
    print(level,len(text),'scalars',len(raw),'bytes',old,new,'longest block',longest,flush=True)
    for label,build,prices,want,bits in (
            ('expanded',certify,old,a,x),('paired',first,new,b,y)):
        version,plan,png = build(text,raw,level)
        assert (version,plan.bits)==(want,bits)
        assert prices[band_of(version)]==bits<=capacity(version,level)
        assert all(prices[band_of(v)]>capacity(v,level) for v in range(1,version))
        if label=='paired':
            lead(text,plan)
        dest = OUT/f'{level}-{label}'
        dest.with_suffix('.png').write_bytes(png)
        dest.with_suffix('.txt').write_text(text+'\n'+raw.hex()+'\n'+''.join(
            f'{e} {m} {x.hex()}\n' for e,m,x in plan.segments))
        print(label,version,bits,'spare',capacity(version,level)-bits,'both readers',flush=True)
    print('Retained',ratio(a,b),'saving',f'{100*float(1-ratio(a,b)):.6f}%',flush=True)


def verify():
    OUT.mkdir(parents=True,exist_ok=True)
    check_grid()
    for level in RECORD:
        witness(level)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()

