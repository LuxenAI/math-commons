"""Compare both C++ fixed-anchor winding solvers with exhaustive physical fillings."""
from collections import Counter
from itertools import combinations,product
from pathlib import Path
import subprocess
import tempfile

HERE=Path(__file__).resolve().parent
DRIVER=r'''
int main() {
    int p; Mask a,c;
    while(std::cin>>p>>a>>c) {
        Search s(p,p/2);int size=pop(a);equality::Counts both,sep;
        eq59::Both m(s,a,c,size,both);m.solve();
        for(int r=0;r<(size==s.h?2:1);++r) {
            equality::Matrix x(s,a,c,size==s.h?s.h-1:s.h,size==s.h?s.h-1+r:s.h,sep);
            x.solve();
        }
        std::cout<<"fixed "<<p<<" "<<a<<" "<<c<<" "<<both.binary<<" "<<both.physical<<" "<<both.solutions
                 <<" "<<sep.binary<<" "<<sep.physical<<" "<<sep.solutions<<"\n";
    }
}
'''


def geometries(p,s):
    out=[]
    for chosen in combinations(range(1,p-1),s-1):
        bits={0,*chosen}
        if p-1 in bits:continue
        if any(((j-1)%p in bits)==((j+1)%p in bits)!=(j in bits) for j in range(p)):continue
        out.append(sum(1<<i for i in bits))
    return out


def row_options(p,a,weight):
    free=[j for j in range(p) if not(a>>j)&1]
    out=[]
    for sec in combinations(free,weight):
        b=set(sec);w=tuple(0 if (a>>j)&1 else 1 if j in b else 2 for j in range(p))
        eligible=all(not (w[j]==0 and w[(j+1)%p]==w[(j+2)%p]!=0 or
                          w[j]==w[(j+1)%p]!=0 and w[(j+2)%p]==0) for j in range(p))
        if not eligible:continue
        local=all(not(w[j]==w[(j+1)%p]==w[(j+2)%p]!=0) for j in range(p))
        profile=[]
        for k in range(1,p//2+1):
            freq=Counter((w[(j+k)%p]-v)%3 for j,v in enumerate(w))
            profile.append((freq[0],freq[1]-freq[2]))
        out.append((local,profile))
    return out


def main():
    src=(HERE/"run-equality59.cpp").read_text()
    marker="int main(int argc,char**argv){"
    if src.count(marker)!=1:raise RuntimeError("unexpected source entry")
    src=src.replace(marker,"int production_entry(int argc,char**argv){")
    # The original program's final implicit return becomes explicit on renaming.
    end=src.rfind("}");src=src[:end]+"return 0;\n"+src[end:]+DRIVER
    truth={}; options={}
    for p in (5,11,17):
        h=(p+1)//3
        for size in (h-1,h):
            masks=geometries(p,size)
            if p==17:masks=masks[::max(1,len(masks)//7)]
            for a,c in product(masks,repeat=2):
                counts=[0,0,0]
                for w2 in ([h-1,h] if size==h else [h]):
                    k1=(p,a,h-1 if size==h else h);k2=(p,c,w2)
                    for k in (k1,k2):
                        if k not in options:options[k]=row_options(*k)
                    for (l,x),(m,y) in product(options[k1],options[k2]):
                        if any(i[1]+j[1] for i,j in zip(x,y)):continue
                        counts[0]+=1
                        if l and m:
                            counts[1]+=1
                            counts[2]+=all(i[0]+j[0]==2*h-2 for i,j in zip(x,y))
                truth[p,a,c]=counts
    with tempfile.TemporaryDirectory(prefix="eq59-fixed-") as tmp:
        exe=Path(tmp)/"check";source=Path(tmp)/"fixed.cpp";source.write_text(src)
        subprocess.run(["c++","-O3","-std=c++17","-I",str(HERE),str(source),"-o",str(exe)],check=True)
        data="".join(f"{p} {a} {c}\n" for p,a,c in truth)
        output=subprocess.run([str(exe)],input=data,text=True,capture_output=True,check=True).stdout
    seen=set()
    for row in output.splitlines():
        word=row.split()
        if word[0]!="fixed":continue
        p,a,c,*values=map(int,word[1:])
        if (p,a,c) in seen or values[:3]!=truth[p,a,c] or values[3:]!=truth[p,a,c]:
            raise ValueError(f"fixed-anchor disagreement at {(p,a,c)}: {values}, expected {truth.get((p,a,c))}")
        seen.add((p,a,c))
    if seen!=set(truth):raise ValueError("missing fixed checks")
    totals=[sum(v[j] for v in truth.values()) for j in range(3)]
    print("fixed anchor systems",len(seen),"binary, physical, exact",*totals)


if __name__=="__main__":main()
