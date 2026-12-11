"""Validate disjoint first-two-transition shards with an independent counting DP."""
from argparse import ArgumentParser
from functools import lru_cache
from math import comb
from pathlib import Path
from subprocess import run
import os
import tempfile


def need(ok, why):
    if not ok:
        raise ArithmeticError(why)


@lru_cache(None)
def tail(sites, u, changes, area):
    """Count completions by number of ternary pairs, with endpoint area included."""
    if changes < 0 or changes > sites or abs(area) > sites+1:
        return ()
    if not sites:
        return (1,) if changes == 0 and area == u-1 else ()
    rest = tail(sites-1, u, changes, area-u+1)
    counts = [0]*(sites+1)
    for i,n in enumerate(rest):
        counts[i+int(u==1)] += n
    for other in (u-1,u+1):
        if 0 <= other <= 2:
            for i,n in enumerate(tail(sites-1, other, changes-1, area-u+1)):
                counts[i] += n
    return tuple(counts)


def expected(p, k, parts):
    m,h = p//2,(p+1)//3
    nmid = (h-1-k-int(k%2==0))//2
    output = [[0,0] for _ in range(parts)]
    def accumulate(shard, dist, prefix):
        for n,count in enumerate(dist):
            free = n+prefix
            if 0 <= nmid <= free:
                output[shard][0] += count
                output[shard][1] += count*comb(free,nmid)*2**(free-nmid)
    if k < 2:
        accumulate(0,tail(m-1,1,k,0),0)
        return output
    tag = 0
    for f in range(1,m):
        for g in range(f+1,m):
            for sign in (-1,1):
                accumulate(tag%parts,tail(m-1-g,1,k-2,sign*(g-f)),f-1)
            tag += 1
    return output


def validate(lines,p,k,parts):
    found = {}
    sizes = expected(p,k,parts)
    for line in lines:
        if line.startswith('hit '):
            raise ValueError('positive hit requires a separate word certificate: '+line)
        row = list(map(int,line.split()))
        need(len(row)==12 and row[:2]==[p,k] and row[3]==parts,'row header')
        i = row[2]
        need(0<=i<parts and i not in found and row[4:6]==sizes[i], 'shard identity or independent counts')
        geo,words,sol,solutions,dim,valid,balanced,hits = row[4:]
        need(min(row[4:])>=0 and geo>=sol and solutions>=valid>=balanced>=hits and words>=balanced,'stages')
        need((sol==0 and solutions==0 and dim==0) or (sol>0 and (1<<dim)<=solutions<=sol*(1<<dim)),'nullity')
        need(hits==0,'positive count requires word verification')
        found[i]=row[4:]
    need(len(found)==parts,'missing shard')
    return [max(row[x] for row in found.values()) if x==4 else sum(row[x] for row in found.values())
            for x in range(8)]


def run_shard(exe,dirpath,p,k,i,parts):
    dest=dirpath/f'p{p}-k{k:02d}-s{i:02d}-n{parts}.txt'
    if dest.exists():
        return
    out=run([exe,str(p),str(k),'--shard',str(i),str(parts)],check=True,capture_output=True,text=True).stdout
    need(out.strip() and list(map(int,out.splitlines()[-1].split()))[:4]==[p,k,i,parts],'worker identity')
    with tempfile.NamedTemporaryFile(mode='w', dir=dirpath,delete=False) as f:
        f.write(out)
    try:
        # If another worker won the race, require the exact same completed result.
        try: os.link(f.name,dest)
        except FileExistsError: need(dest.read_text()==out,'conflicting shard')
    finally:
        Path(f.name).unlink()


if __name__=='__main__':
    ap=ArgumentParser(description=__doc__)
    ap.add_argument('--period',type=int,choices=(5,11,17,53,59),required=True)
    ap.add_argument('--k',type=int,required=True)
    ap.add_argument('--parts',type=int,default=16)
    ap.add_argument('--dir',type=Path)
    ap.add_argument('--run',type=Path,help='compute missing shard files under --dir')
    ap.add_argument('--only',type=int,help='run one shard and return')
    ap.add_argument('--receipt',type=Path,help='read a combined per-shard receipt')
    args=ap.parse_args();p,k,n=args.period,args.k,args.parts
    need(0<=k<(p+1)//3 and n>0,'parameters')
    if args.run:
        need(args.dir is not None,'shard directory');args.dir.mkdir(parents=True,exist_ok=True)
        if args.only is not None: need(0<=args.only<n,'shard range')
        for i in range(n) if args.only is None else [args.only]:
            run_shard(args.run.resolve(),args.dir,p,k,i,n)
        if args.only is not None: raise SystemExit(0)
    if args.receipt:
        lines=[l for l in args.receipt.read_text().splitlines() if l.split()[:2]==list(map(str,[p,k]))
               or l.split()[:3]==['hit',str(p),str(k)]]
    elif args.dir:
        lines=[]
        for i in range(n):
            lines.extend((args.dir/f'p{p}-k{k:02d}-s{i:02d}-n{n}.txt').read_text().splitlines())
    else:
        ap.error('use --receipt or --dir')
    print(p,k,*validate(lines,p,k,n))
