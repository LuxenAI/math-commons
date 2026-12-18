"""Audit the complete length versus bit-price curves from right to left."""
from csv import writer
from hashlib import sha256
from io import StringIO
from pathlib import Path
from subprocess import run,check_output
from tempfile import TemporaryDirectory

from native_open_length_audit import backward,network,targets
from optimize import capacity


def reverse(exe):
    arcs = backward()
    rows = targets('native-prices.csv')
    result = {}
    for i,j in ((1,1),(2,1),(2,2)):
        size,ends,edges = network(arcs,i,j)
        cases = [(e,v,u) for e,v,u in rows if (1+(v>27),1+(u>=27))==(i,j)]
        src = f'{size} {len(ends)} {len(edges)} {41+2*i}\n'
        src += ' '.join(map(str,ends))+'\n'
        src += ''.join(f'{a} {b} {x} {y}\n' for a,b,x,y in edges)
        src += ''.join(f'{capacity(v-1,e)+1} {capacity(u,e)} {rows[e,v,u]["input_cells"]}\n'
                       for e,v,u in cases)
        output = check_output([exe,'--curve'],input=src,text=True)
        visits = kept = 0
        for key,line in zip(cases,output.splitlines(),strict=True):
            seen,*knots = map(int,line.split())
            visits += seen
            lengths,prices = knots[::2],knots[1::2]
            assert lengths and len(lengths)==len(prices)
            assert lengths==sorted(set(lengths))
            assert prices==sorted(set(prices),reverse=True)
            kept += len(lengths)
            stop = int(rows[key]['input_cells'])
            assert lengths[-1]<=stop and prices[-1]==int(rows[key]['minimum_bits'])
            points = dict(zip(lengths,prices))
            curve = []
            for k in range(lengths[0],stop+1):
                if k in points:
                    best = points[k]
                curve.append(best)
            result[key] = lengths[0],curve
        print('Reverse bands',i,j,'targets',len(cases),'points',kept,'labels',visits,flush=True)
    assert result.keys()==rows.keys()
    return result


def encode(result):
    buf = StringIO()
    out = writer(buf,lineterminator='\n')
    out.writerow(('level','aligned_version','minimum_version','minimum_cells','last_cells','prices_by_limit'))
    for (e,v,u),(n,curve) in sorted(result.items()):
        out.writerow((e,v,u,n,n+len(curve)-1,' '.join(map(str,curve))))
    return buf.getvalue().encode('ascii')


def verify(path=None):
    if not __debug__:
        raise RuntimeError('Enable assertions')
    with TemporaryDirectory() as tmp:
        exe = Path(tmp)/'audit'
        cpp = Path(__file__).with_name('native_open_length_audit.cpp')
        run(['g++','-O3','-std=c++17',cpp,'-o',exe],check=True)
        result = reverse(exe)
    rows = targets('native-open-length.csv')
    assert result.keys()==rows.keys()
    ceiling = points = count = 0
    for (e,v,u),(n,curve) in result.items():
        r = rows[e,v,u]
        assert n==int(r['minimum_cells']) and curve[0]==int(r['minimum_bits_at_minimum_cells'])
        count += len(curve)
        points += len(set(curve))
        for k,prev in enumerate(curve[:-1],start=n+1):
            # The split into middle and wide prices needs only r<=k
            # aligned runs and a header saving of 2 per competing run.
            y = prev-1
            m = y if u<=26 else (15*y+13*k)//16
            ceiling = max(ceiling,(25+2*(v>27))*k+m-capacity(v-1,e)-1)
    assert ceiling<2444
    data = encode(result)
    # The forward table was expanded independently in the same column order.
    assert (len(rows),count,points,ceiling)==(102,743,659,2435)
    assert sha256(data).hexdigest()=='4d9cadd51b4c213a71d0e99ef8d5205f344f8fa6b2b4ccdb6494e9d918316df0'
    if path is not None:
        path.write_bytes(data)
    print('Rows',len(rows),'limits',count,'Pareto points',points,'plateaus',count-points)
    print('Largest B ceiling after first length',ceiling)
    print('Expanded CSV SHA256',sha256(data).hexdigest())


if __name__=='__main__':
    from argparse import ArgumentParser
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--csv',type=Path,help='Write an expanded table of prices by length limit')
    verify(parser.parse_args().csv)
