"""Compare strict QR prices through twelve repeats at leads two and three."""
from argparse import ArgumentParser
from csv import writer
from fractions import Fraction
from hashlib import sha256
from itertools import groupby
from pathlib import Path
from subprocess import check_output,run
from tempfile import TemporaryDirectory
from zipfile import ZipFile

from native_strict_peak import graph
from native_strict_repeats import OUT,ROOT,strict
from native_strict_ten import aligned,profiles,compare,PRICES
from native_strict_length import verify_input
from native_pair import cells
from optimize import capacity

DATA = OUT/'native-strict-deeper.txt'
TWO = OUT/'native-strict-deeper-two.txt'
BOUNDS = OUT/'native-strict-deeper.csv'
GRID = OUT/'native-strict-deeper-grid.csv'
ARCHIVE = OUT/'native-strict-deeper.zip'
DIGEST = '4b3134aa0f96d70c7bdebb243eb75327216db1fb004d060700b54e5196c178e9'
COVER = 'a7b205669bc0d0feb7abdc757fa74ee7753928b26993552932e3284d261d3869'
LOW = 'bd407c5ea6045c236bdc6172ec3ad8b43d5a95d2b729aabd7fbb143922e53902'


def compile_source(exe,source):
    run(['g++','-O3','-std=c++17',ROOT/source,'-o',exe],check=True)


def prices_three():
    with TemporaryDirectory() as tmp:
        exe,states = Path(tmp)/'verify',Path(tmp)/'states'
        data = ''.join(f'{p} {c} {r} {x} {y} {e} {m}\n'
                       for p,c,r,x,y,(_,e,m,_) in strict()).encode('ascii')
        compile_source(exe,'native_strict_deeper.cpp')
        log = check_output([exe,states,'12'],input=data)
        print(log.decode(),end='',flush=True)
        assert sha256(states.read_bytes()).hexdigest()==COVER
        compile_source(exe,'native_strict_prices.cpp')
        return check_output([exe,states,'12'],input=data)


def prices_two():
    with TemporaryDirectory() as tmp:
        exe,edges = Path(tmp)/'verify',Path(tmp)/'edges'
        graph(edges)
        raw = []
        ends = set(range(130521))
        with edges.open(encoding='ascii') as f:
            for line in f:
                u,v,e,m,w,c,mc,ec = map(int,line.split())
                price = 13+12*ec+(16+4*(m==13))*(ec or mc)
                raw.append(f'{u} {v} {1-mc} {price}\n')
                ends.discard(u)
        end, = ends
        compile_source(exe,'native_strict_ten.cpp')
        data = f'130521 {end} 769\n'+''.join(raw)
        return check_output([exe],input=data.encode('ascii'))


def parse(data):
    rows = [tuple(map(int,line.split())) for line in data.splitlines()]
    result = {(n,d):(m,w) for n,d,m,w in rows}
    assert len(rows)==len(result)
    return result


def check(prices,prior):
    # A cell costs 13, a separate mode run at least one header.
    # For n>=770, even these relaxed costs already exceed capacity.
    assert 31*770-18*12-2>capacity(40,'L')
    assert 29*770-16*12-2>capacity(26,'L')
    assert {key:value for key,value in parse(PRICES.read_bytes()).items() if key[0]<=769}=={
        key:value for key,value in prices.items() if key[1]<=10}
    assert len(prices)==1587 and len(prior)==1360
    assert prior.keys()=={k for k in prices if k[1]>8}
    changed = []
    for (n,d),(m,w) in prior.items():
        a,b = prices[n,d]
        assert a<=m and b<=w
        if (m,w)!=(a,b):
            assert d==12 and a>capacity(26,'L') and b>capacity(40,'L')
            changed.append(n)
    assert len(changed)==30 and min(changed)==709
    print('Lead-two pairs',len(prior),'lead-three pairs',len(prices),
          'formal changes',len(changed),'first',min(changed))
    # Exactly one isolated shift with 8..12 internal repeats. Extend it
    # by arbitrary ordinary cells on both sides, retaining total repeats.
    all_rows = list(profiles(prices,769,12))
    assert len(all_rows)==4753
    for h,s,c,floor,band in ((3,32,37,893,26),(4,34,39,899,40)):
        values = [(r[h]-s*r[0]+c*r[1],r[0]) for r in all_rows if r[h]<=capacity(band,'L')]
        assert min(values)[0]==floor
        print('Band through',band,'minimum intercept',floor,'first length',min(values)[1])
    assert min(n+d for n,d,*_ in all_rows)==101
    return all_rows


def grid(items,cap):
    """Optimize the destination, then price, requiring both true fits."""
    eligible = [row for row in items if row[1]<=cap]
    winners = []
    for e in 'LMQH':
        for v in range(12,41):
            low,high = capacity(v-1,e),capacity(v,e)
            fits = [(n,d,t,m,w) for n,d,t,m,w in eligible
                    if aligned(n,d,t,v-1)>low and aligned(n,d,t,v)<=high]
            if not fits:
                continue
            # Prices are independent minima for the two width bands.
            for j,first,last in ((3,11,min(v-1,26)),(4,27,v-1)):
                y,n,d,t = min((r[j],*r[:3]) for r in fits)
                if first>last or y>capacity(last,e):
                    continue
                u = next(u for u in range(first,last+1) if y<=capacity(u,e))
                winners.append((cap,e,v,u,y,n))
                break
    return winners


def record(items,prior):
    two = list(profiles(prior,769,12))
    with GRID.open('w',encoding='ascii',newline='') as f:
        out = writer(f,lineterminator='\n')
        out.writerow(('repeat_limit','level','aligned_version','minimum_version','minimum_bits',
                      'fewest_cells_at_minimum_bits'))
        for cap,expected in [(10,88),(11,89),(12,90)]:
            rows = grid(items,cap)
            assert len(rows)==expected
            assert rows==grid(two,cap)
            out.writerows(rows)
            drop = max(v-u for _,_,v,u,*_ in rows)
            area = max(1-Fraction((4*u+17)**2,(4*v+17)**2) for _,_,v,u,*_ in rows)
            assert drop==4 and area==Fraction(4000,17689)
            print('Through',cap,'repeats, reductions',len(rows),'maximum drop',drop,'area',area)
    with BOUNDS.open('w',encoding='ascii',newline='') as f:
        out = writer(f,lineterminator='\n')
        out.writerow(('repeat_limit','level','aligned_version','destination','achieved_length',
                      'length_floor_lead_three','bits_at_achieved_length',
                      'joint_at_lead_three','shorter_miss_within_repeat_limit'))
        for cap,expected in [(11,(75,70)),(12,(77,72))]:
            rows = compare([row for row in items if row[1]<=cap],cap)
            total = sum(r[3]==r[4] for r in rows),sum(r[6] for r in rows)
            assert total==expected
            for e,v,u,n,lo,bits,joint,miss in rows:
                assert miss is None or miss>0
                out.writerow((cap,e,v,u,n,lo,bits,int(joint),miss))
            print('Length proof through',cap,'counts',*total,'largest gap',max(r[3]-r[4] for r in rows))


def examples():
    source = {}
    with (ROOT/'native_strict_deeper_examples.txt').open(encoding='utf8') as f:
        for line in f:
            key = line.strip()[1:-1]
            if key.count('-')==1:
                key += '-11'
            text,raw,assign = next(f).rstrip('\n'),bytes.fromhex(next(f)),bytes.fromhex(next(f))
            source[key] = [(c,e,m,w) for (m,c,w),e in zip(cells(text,raw),assign,strict=True)]
    assert len(source)==4
    source['Q-34-11'] = source['M-29-11']
    with ZipFile(ARCHIVE,'w') as archive:
        for key,n,u,x,y in [('M-29-11',230,25,9562,7846),('Q-34-11',230,32,9562,8290),
                            ('L-29-11',293,25,12269,9869),('M-29-12',231,25,9575,7841),
                            ('L-29-12',294,25,12282,9864)]:
            e,v,d = key.split('-')
            walk = source[key]
            assert len(walk)==n and n-len(list(groupby(walk,key=lambda r:r[2])))==int(d)
            actual = verify_input(e,int(v),u,walk,x,y,archive,key=key)
            assert actual==x
            print(key,'cells',n,'destination',u,'bits',x,y)


def verify(replay=False):
    if not __debug__:
        raise RuntimeError('Enable assertions')
    OUT.mkdir(exist_ok=True)
    a,b = (DATA.read_bytes(),TWO.read_bytes()) if replay else (prices_three(),prices_two())
    assert sha256(a).hexdigest()==DIGEST and sha256(b).hexdigest()==LOW
    if not replay:
        DATA.write_bytes(a)
        TWO.write_bytes(b)
    print('Using saved prices' if replay else 'Rebuilt prices','SHA256',DIGEST,LOW)
    prior = parse(b)
    record(check(parse(a),prior),prior)
    examples()


if __name__=='__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--replay',action='store_true',help='Reuse the two checked price files')
    verify(**vars(parser.parse_args()))
