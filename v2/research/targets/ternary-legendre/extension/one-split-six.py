"""Audit the arithmetic partition of all first rows with one split and six nonreal lags."""
from argparse import ArgumentParser
from collections import Counter
from hashlib import sha256
from math import gcd, prod
from pathlib import Path
import json
import runpy
import subprocess

HERE=Path(__file__).resolve().parent
spec=runpy.run_path(str(HERE/"one-split-spectrum.py"))
proj=runpy.run_path(str(HERE/"fixed-row-projections.py"))
need=proj["need"]


def load_records(p):
    rows=json.loads((HERE/"one-split-six-data.json").read_text())[str(p)]
    need(rows==sorted(rows) and len({(a,b) for a,b,_,_ in rows})==len(rows), "duplicate or unordered records")
    return rows


def check(p,binary,crt=True):
    from flint import fmpz
    output=subprocess.run([str(binary.resolve()),str(p),"6","digits"],
                          input=" ".join(map(str,spec["grids"]()[p]))+"\n",
                          capture_output=True,text=True,check=True).stdout
    tallies,keys,_=spec["read_log"](output.splitlines(),p,True)
    rows=load_records(p)
    need(keys=={(6,a,b) for a,b,_,_ in rows} and tallies[6][-1]==len(rows),
         "certificate list differs from the complete six-lag Fourier search")
    status=Counter();remaining=[]
    for a,b,kind,cert in rows:
        s=proj["normalize"](p,a,b)
        n=proj["rational_norm"](s)
        need(0<n<=(2*((p+1)//3))**(p-1) and gcd(n,3*p)==1, "norm sign, bound or ramification")
        if crt:
            proj["relative_and_three"](s)
        if kind=="unitary":
            d=int(cert)
            need(1<d<=n and n%d==0 and gcd(d,n//d)==1 and d%(3*p)!=1,"unitary divisor mismatch")
        else:
            fs={int(q):e for q,e in cert}
            need(len(fs)==len(cert) and all(q>1 and e>0 for q,e in fs.items()) and
                 prod(q**e for q,e in fs.items())==n,"inexact factor list")
            if kind=="partial":
                need(any(not fmpz(q).is_prime() for q in fs),"partial list is already complete")
            else:
                need(proj["test"](s,fs)==kind,"projection classification")
            if kind in ("open","partial"):
                remaining.append(s)
        status[kind]+=1
    info={"p":p,"rows":len(rows),"counts":dict(sorted(status.items())),
          "residual_rows":len(remaining),"residual_sha256":sha256(("\n".join(sorted(remaining))+"\n").encode()).hexdigest()}
    return info,sorted(remaining)


if __name__=="__main__":
    ap=ArgumentParser(description=__doc__)
    ap.add_argument("binary",type=Path)
    ap.add_argument("--p",type=int,required=True,choices=(53,59))
    ap.add_argument("--export",type=Path)
    ap.add_argument("--resultant-only",action="store_true",
                    help="skip the independent full-list quadratic-subfield CRT check")
    args=ap.parse_args()
    info,rows=check(args.p,args.binary,not args.resultant_only)
    if args.export:args.export.write_text(json.dumps(rows,indent=2)+"\n")
    print(json.dumps(info,sort_keys=True))
