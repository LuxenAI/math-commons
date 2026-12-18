"""Grouped reverse search and channel-specific prices for the Shift JIS crossing."""
from argparse import ArgumentParser
from subprocess import run

from larger import TMP
from mappings import SHARED,units
from shift_depth import write
from shift_exit import ENTRIES,backward,crossing,rules,shortest
from shift_witness import example


def fees():
    pages=rules()
    dist,entries=crossing(backward(pages[20]))
    assert entries==ENTRIES
    prices={}
    for q in sorted(entries):
        values=tuple(shortest(pages[20],dist,[q],band) for band in range(3))
        prices[q[:-2]]=values
        print('Channel',q.hex(),values,flush=True)
    assert list(prices.values())==[
        (464,472,472),(426,440,440),(465,483,485),(426,440,440),(465,483,485)]
    return prices


def controls(path):
    def words(text,plan):
        i=0
        for page,mode,data in plan:
            while data:
                c=text[i]
                word=SHARED[c] if page==30 else units(c)[page]
                assert data.startswith(word)
                data=data[len(word):]
                yield page,mode,word
                i+=1
    with path.open('w') as f:
        for name in ('original','compact','shorter','high','grouped'):
            text,_,base,start,*rest=example(**({} if name=='original' else {name:True}))
            rows=list(zip(words(text,base),words(text,start)))
            assert rows[-1][1]==(30,13,b'\xa1\xa4')
            print(len(rows)-1,file=f)
            for (_,_,x),(e,m,y) in rows[:-1]:
                print(x.hex(),y.hex(),e,m,file=f)


def check(band,cap,controls_only=False):
    prices={} if controls_only else fees()
    TMP.mkdir(exist_ok=True)
    binary=TMP/'shift-channels'
    data=TMP/f'channels-{band}.txt'
    tests=TMP/'channels-controls.txt'
    write(data,(131,141,141)[band],band)
    controls(tests)
    run(['g++','-D_GLIBCXX_ASSERTIONS','-O3','-std=c++20','-Wall','-Wextra',
         'shift_depth.cpp','-o',binary],check=True)
    with data.open() as f:
        run([binary,'--controls',tests],stdin=f,check=True)
    if controls_only:
        return
    with data.open() as f:
        f.readline()
        f.readline()
        count,*targets=f.readline().split()
        targets=list(map(bytes.fromhex,targets))
        assert int(count)==len(targets)==15
        assert set(targets)=={x+q for x in units('·').values() for q in prices}
        minimum=min(row[band] for row in prices.values())
        offsets=[prices[q[-7:]][band]-minimum for q in targets]
        assert 0<=max(offsets)<=cap
        f.seek(0)
        result=run([binary,str(cap),*map(str,offsets)],stdin=f,text=True,
                   capture_output=True,check=True)
    lines=result.stdout.splitlines()
    assert len(lines)==15
    for target,line,extra in zip(targets,lines,offsets,strict=True):
        assert line.startswith(f'Excluded {cap-extra} calls ')
        print(target.hex(),line)
    total=cap+1+(41,43,45)[band]+minimum+(120,139,141)[band]
    print('Band',band,'minimum at least',total,flush=True)
    if band==0 and cap==345:
        assert total==933
    if band==0 and cap==356:
        assert total==944
    if band==0 and cap==364:
        assert total==952
    if band==1 and cap==382:
        assert total==1005
    if band==2 and cap==390:
        assert total==1017


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('--band',type=int,default=0,choices=(0,1,2))
    parser.add_argument('--cap',type=int)
    parser.add_argument('--controls-only',action='store_true')
    args=parser.parse_args()
    check(args.band,args.cap if args.cap is not None else (364,382,390)[args.band],
          args.controls_only)
