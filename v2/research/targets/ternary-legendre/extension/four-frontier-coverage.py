"""Reconcile the four-edit exclusions without counting a template twice."""
from argparse import ArgumentParser
from collections import Counter
from itertools import permutations, product
from math import comb
from pathlib import Path
import json
import runpy

HERE=Path(__file__).resolve().parent
base=runpy.run_path(str(HERE/"four-progressions.py"))
join=runpy.run_path(str(HERE/"four-frontier-join.py"))
require=base["require"]


def read(stem):
    return json.loads((HERE/(stem+".json")).read_text())


def audit_orbits(p):
    """Expand the compact census by literal affine maps, label permutations and row swaps."""
    h=(p+1)//3
    letters=range(3)
    targets=set(permutations((h,h,h-1)))
    def exteriors(row):
        counts=tuple(row.count(a) for a in letters)
        return {tuple(t-c for t,c in zip(target,counts)) for target in targets
                if all(t>=c for t,c in zip(target,counts))}
    balanced=set()
    for labels in product(permutations(letters,2),repeat=4):
        x,y=zip(*labels)
        if exteriors(x)&exteriors(y):
            balanced.add(labels)
    seen=set()
    shapes=base["all_shapes"](p)
    for shape,size in shapes.items():
        sites=base["positions"](shape)
        orbit=set()
        symmetries=[]
        for d in range(1,p):
            for b in range(p):
                image=tuple((d*i+b)%p for i in sites)
                support=tuple(sorted(image))
                orbit.add(support)
                if support==sites:
                    symmetries.append(tuple(image.index(i) for i in sites))
        require(len(orbit)==size and seen.isdisjoint(orbit),"overlapping or miscounted support "+shape)
        seen.update(orbit)
        covered=set()
        for key in base["templates"](p,shape):
            arrows=tuple(base["ARROWS"][e] for e in key)
            labels={tuple((perm[arrows[i][swap]],perm[arrows[i][1-swap]]) for i in order)
                    for order in symmetries for perm in permutations(letters) for swap in (0,1)}
            require(covered.isdisjoint(labels),"overlapping labels "+shape)
            covered.update(labels)
        require(covered==balanced,"incomplete or unbalanced labels "+shape)
    require(len(seen)==comb(p,4),"incomplete support census")
    return {"p":p,"support_orbits":len(shapes),"labeled_supports":len(seen),
            "balanced_labelings_per_support":len(balanced),"labeled_templates":len(seen)*len(balanced)}


def count(p,write=None):
    shapes=base["all_shapes"](p)
    all_keys={(s,base["packed_key"](k)) for s in shapes for k in base["templates"](p,s)}
    live=all_keys.copy()
    stages={}
    def remove(name,keys):
        require(not keys-all_keys,"noncanonical template in "+name)
        stages[name]=len(live&keys)
        live.difference_update(keys)
    n=read("four-frontier-norm")[str(p)]
    projections={(r[0],r[1]) for r in n["records"]}
    complete={(r[0],r[1]) for r in n["complete_pass"]}
    partial={(r[0],r[1]) for r in n["partial"]}
    noninert=projections|complete|partial
    require(len(noninert)==sum(len(n[k]) for k in ("records","complete_pass","partial")),"overlapping norms")
    orig=read("four-progressions")[str(p)]
    require(len(all_keys-noninert)==orig["inert_exclusions"],"baseline cardinality")
    remove("inert",all_keys-noninert)
    remove("global_norm",projections)
    quartic=read("four-frontier-quartic")[str(p)]
    require({(r[0],r[1]) for r in quartic}==complete and len(quartic)==len(complete),"quartic input coverage")
    remove("biquadratic", {(r[0],r[1]) for r in quartic if r[-1]==0})
    factors=read("four-frontier-factor")[str(p)]
    factor_keys={(r[0],r[1]) for r in factors}
    require(factor_keys<=partial and len(factor_keys)==len(factors),"new factorization coverage")
    newly_complete={(r[0],r[1]) for r in factors if r[2]=="complete_pass"}
    remove("additional_factors",{(r[0],r[1]) for r in factors if r[2] not in ("partial","complete_pass")})
    complete|=newly_complete
    partial-=newly_complete
    local=read("four-frontier-places")[str(p)]
    place_keys={(r[0],r[1]) for r in local}
    require(len(place_keys)==len(local) and all(0<r[3]<2*r[4] for r in local),"individual-place certificates")
    remove("individual_places",place_keys)
    recur={(s,k) for s,k in live if base["square_failure"](p,s,tuple(map(int,k)))}
    remove("reciprocal_square",recur)
    srows=read("four-frontier-shared").get(str(p),[])
    shared=set()
    if srows:
        require({r["shape"] for r in srows}==set(shapes) and len(srows)==len(shapes),"common-color support coverage")
        for row in srows:
            for phase,consistent,lifts,hits in row["cases"]:
                require(0<=consistent<=lifts and hits==0,"invalid common-color row")
                shared.add((row["shape"],phase))
        require(shared=={(s,k) for s,k in all_keys if all(int(c)%3==0 for c in k)},"common-color orientations")
    remove("two_letter",shared)
    short_keys={(r["pattern"],r["phases"]) for r in orig["runs"]}
    require(len(short_keys)==len(orig["runs"]) and short_keys=={(s,k) for s,k in all_keys
            if base["positions"](s)[-1]<=orig["full_diameter"]},"short support coverage")
    remove("short_progression",short_keys)
    direct=set()
    for r in read("four-frontier-join")["rows"]:
        if r["p"]!=p:continue
        key=(r["shape"],r["phase"])
        require(key not in direct,"duplicate direct join")
        join["verify_tree"](r,r["tree"],None)
        direct.add(key)
    remove("other_direct_joins",direct)
    mod4=runpy.run_path(str(HERE/"four-frontier-mod4.py"))
    lift_keys=set()
    for row in read("four-frontier-mod4")["rows"]:
        if row["p"]!=p:continue
        key=(row["shape"],row["phase"])
        require(key not in lift_keys,"duplicate modulo-four join")
        mod4["verify_tree"](p,*key,row["tree"],(),None)
        lift_keys.add(key)
    remove("modulo_four_joins",lift_keys)
    require(len(live)+sum(stages.values())==len(all_keys),"coverage mismatch")
    unresolved=[{"shape":s,"phase":k,"norm_status":"composite cofactor" if (s,k) in partial else "complete factorization"}
                for s,k in sorted(live)]
    symmetric=set()
    non_sidon=set()
    for shape in shapes:
        sites=set(base["positions"](shape))
        if len({(i-j)%p for i in sites for j in sites if i!=j})<12:
            non_sidon.add(shape)
        if any({(j-i)%p for i in sites}==sites for j in range(p)):
            symmetric.add(shape)
    live_shapes={s for s,k in live}
    symmetric_sets=sum(shapes[s] for s in symmetric)
    require(symmetric_sets==p*((p-1)//2)*((p-3)//2)//2,"wrong count of labeled parallelograms")
    non_sidon_sets=sum(shapes[s] for s in non_sidon)
    require(non_sidon_sets==p*(p-1)*(5*p-31)//8,"wrong count of four-sets with a repeated difference")
    result={"p":p,"total":len(all_keys),"disjoint_exclusions":stages,"remaining":len(live),
            "surviving_support_orbits":len(live_shapes),"remaining_with_complete_norm":len(live&complete),
            "minimum_unresolved_affine_diameter":min((base["positions"](s)[-1] for s in live_shapes),default=None),
            "fully_excluded_labeled_supports":sum(size for s,size in shapes.items() if s not in live_shapes),
            "symmetric_support_orbits":len(symmetric),"labeled_symmetric_supports":symmetric_sets,
            "remaining_on_symmetric_supports":sum(s in symmetric for s,k in live),
            "non_sidon_support_orbits":len(non_sidon),"labeled_non_sidon_supports":non_sidon_sets,
            "remaining_on_non_sidon_supports":sum(s in non_sidon for s,k in live),
            "remaining_by_diameter":dict(sorted(Counter(base["positions"](s)[-1] for s,k in live).items()))}
    if write:
        write.write_text(json.dumps({"counts":result,"unresolved":unresolved},indent=2)+"\n")
    return result


if __name__=="__main__":
    parser=ArgumentParser(description=__doc__)
    parser.add_argument("--audit-orbits",action="store_true",help="expand all support and label orbits independently")
    parser.add_argument("--p",type=int,choices=(53,59))
    parser.add_argument("--export",type=Path,help="save the residual template list for the selected length")
    args=parser.parse_args()
    if args.export and not args.p:parser.error("--export requires one length")
    for p in ([args.p] if args.p else (53,59)):
        if args.audit_orbits:print(json.dumps(audit_orbits(p)))
        print(json.dumps(count(p,args.export)))
