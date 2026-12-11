"""Audit the unsigned-support search by independent signed-walk counts for each shard."""
from argparse import ArgumentParser
from collections import Counter, defaultdict
from hashlib import sha256
from math import comb
from pathlib import Path
import json
import subprocess

HERE = Path(__file__).resolve().parent


def need(condition, message):
    if not condition:
        raise ValueError(message)


def signed_counts(p, parts, ks):
    m, h = p//2, (p+1)//3
    width = min(6,m-1)
    table = [Counter({(0,u-1,0):1}) for u in range(3)]
    for j in range(m-1,width,-1):
        nxt = [Counter() for _ in range(3)]
        for u in range(3):
            for v in range(max(0,u-1),min(3,u+2)):
                for (k,area,free),n in table[v].items():
                    nxt[u][k+(v!=u),area+u-1,free+(v==u==1)] += n
        table = nxt
    suffix = [defaultdict(list) for _ in range(3)]
    for u,entries in enumerate(table):
        for (k,area,free),n in entries.items():
            suffix[u][k,area].append((free,n))
    result = {(k,s):[0,0,0] for k in ks for s in range(parts)}
    for prefix in range(1<<width):
        bit_count = bin(prefix).count("1")
        for k in ks:
            if 0<=k-bit_count<=m-1-width:
                result[k,prefix%parts][0]+=comb(m-1-width,k-bit_count)
    def trace(j,u,mask,used,area,free):
        if j>width:
            for k in ks:
                doubles=(h-1-k-int(k%2==0))//2
                for amount,n in suffix[u][k-used,-area]:
                    f = free+amount
                    if f>=doubles>=0:
                        row=result[k,mask%parts]
                        row[1]+=n
                        row[2]+=n*comb(f,doubles)*(1<<(f-doubles))
            return
        for v in range(max(0,u-1),min(3,u+2)):
            change=(u!=v)
            trace(j+1,v,mask|(int(change)<<(j-1)),used+change,area+u-1,free+(v==u==1))
    trace(1,1,0,0,0,0)
    return result


def native(binary, p, k, s, n):
    return subprocess.run([str(binary.resolve()),*map(str,(p,k,s,n))], capture_output=True,
                          check=True,text=True).stdout


def parse(text):
    lines=text.splitlines()
    need(lines and lines[-1].startswith("result "), "missing count row")
    row=list(map(int,lines[-1].split()[1:]))
    need(len(row)==13 and all(a>=0 for a in row), "invalid count row")
    p,k,s,parts,supports,feasible,geometries,words,soluble,solutions,balanced,exact,d=row
    need(s<parts and k<=(p+1)//3-1 and feasible<=min(supports,geometries) and soluble<=feasible
         and balanced<=words and exact<=balanced and d<61, "inconsistent totals")
    multiplicity=2 if k else 1
    need(solutions>=soluble and balanced<=solutions*multiplicity, "invalid affine counts")
    total=0
    for line in lines[:-1]:
        fields=line.split()
        need(len(fields)==6 and fields[0]=="pair", "unexpected output")
        pp,kk,a,b,scale=map(int,fields[1:])
        need((pp,kk,scale)==(p,k,multiplicity) and not(a&b) and not((a|b)&3), "witness support")
        x=[0,1]+[0 if a>>i&1 else 1 if b>>i&1 else 2 for i in range(2,p)]
        z=[1,2]+x[2:]
        for t in range(1,p):
            diff=[0,0,0]
            for j in range(p):
                diff[(x[(j+t)%p]-x[j])%3]+=1
                diff[(z[j]-z[(j+t)%p])%3]+=1
            need(diff==[2*(p+1)//3-2,2*(p+1)//3,2*(p+1)//3], "invalid integer witness")
        total+=scale
    need(total==exact,"witness count")
    return row


def audit(p,ks,parts,texts):
    expected = signed_counts(p,parts,ks)
    sums = defaultdict(Counter)
    for raw in texts:
        row=parse(raw)
        pp,k,s,n,supports,_,geometries,words,_,_,balanced,exact,_=row
        need((pp,n)==(p,parts) and (k,s) in expected,"unexpected or duplicate shard")
        need([supports,geometries,words]==expected.pop((k,s)), "signed DP coverage differs")
        sums[k].update(supports=supports,geometries=geometries,words=words,balanced=balanced,exact=exact)
    need(not expected,"missing shard")
    return {str(k):dict(sums[k]) for k in sorted(ks)}


def main():
    parser=ArgumentParser(description=__doc__)
    modes=parser.add_subparsers(dest="mode",required=True)
    a=modes.add_parser("controls");a.add_argument("binary",type=Path)
    a=modes.add_parser("pack");a.add_argument("directory",type=Path);a.add_argument("archive",type=Path)
    a.add_argument("--period",type=int,required=True);a.add_argument("--splits",type=int,nargs="+",required=True)
    a.add_argument("--parts",type=int,default=16)
    a=modes.add_parser("replay");a.add_argument("archive",type=Path)
    a.add_argument("--binary",type=Path,help="also regenerate every shard from the producer")
    x=parser.parse_args()
    if x.mode=="controls":
        stops={5:(2,1,1),11:(40,3,0),17:None}
        rows=[list(map(int,line.split())) for line in (HERE/"conjugate-two-search-small.txt").read_text().splitlines()]
        for p,known in stops.items():
            ks=list(range((p+1)//3))
            results=audit(p,ks,1,[native(x.binary,p,k,0,1) for k in ks])
            observed=[sum(t[key] for t in results.values()) for key in ("words","balanced","exact")]
            if known:need(tuple(observed)==known,"small exhaustive control")
            for pp,k,all_exteriors,words,balanced,exact in rows:
                if pp==p:
                    row=results[str(k)]
                    need([row["words"],row["balanced"],row["exact"]]==[words,balanced,exact],
                         "independent direct digit enumeration")
            print(p,"winding-compatible, binary, exact",*observed)
        return
    pin=sha256((HERE/"conjugate-two-polynomial.cpp").read_bytes()).hexdigest()
    if x.mode=="pack":
        p,ks,n=x.period,sorted(set(x.splits)),x.parts
        need((x.directory/"source.sha256").read_text().strip()==pin,"original source pin")
        raw=[(x.directory/f"{p}-{k}-{s}-of-{n}.txt").read_text() for k in ks for s in range(n)]
        record={"period":p,"splits":ks,"parts":n,"producer_sha256":pin,"shards":raw}
    else:
        record=json.loads(x.archive.read_text())
        p,ks,n=record["period"],record["splits"],record["parts"]
        need(record["producer_sha256"]==pin,"producer source changed")
        raw=record["shards"]
        if x.binary:
            for content in raw:
                pp,k,s,parts=parse(content)[:4]
                need(native(x.binary,pp,k,s,parts)==content,"regenerated shard differs")
    summary=audit(p,ks,n,raw)
    if x.mode=="pack":
        record["counts"]=summary
        x.archive.write_text(json.dumps(record,indent=2)+"\n")
    else:need(summary==record["counts"],"summary mismatch")
    for k,row in summary.items():print(p,k,row)


if __name__=="__main__":
    main()
