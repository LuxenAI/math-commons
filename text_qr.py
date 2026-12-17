"""Choose the QR byte spellings when only Unicode text and level are fixed."""
from argparse import ArgumentParser
from dataclasses import dataclass
from functools import cache
from pathlib import Path
from subprocess import CalledProcessError

import emit
from guess import admissible
from guess_state import START, accepts, extend, prune, restrict, suffixes
from mappings import clean
from text_classes import classes, minimum
from optimize import HEADER, Plan, capacity, offers, pack, switches


@dataclass(frozen=True)
class Result:
    version: int
    plan: Plan
    png: bytes

    @property
    def raw(self):
        return payload(self.plan)


def payload(plan):
    return b''.join(x for _,_,x in plan.segments)


def finish(bits,node):
    groups = []
    words = []
    while node:
        node,e,m,opening,x = node
        words.append(x)
        if opening:
            groups.append((max(e,0),m,b''.join(reversed(words))))
            words = []
    assert not words
    return Plan(bits,tuple(reversed(groups)))


@cache
def choices(c,page,extra):
    """Return all allowed spellings, including assignment-neutral modes."""
    labels = []
    for x,options in offers(c,True).items():
        for e,m in options:
            if e==0 or (e==-1 and page<-2):
                e = page
            elif e<0 and e!=page:
                continue
            elif e>0 and (page<-2 or extra is not None and e not in (page,extra)):
                continue
            labels.append((e,m,x))
    return tuple(labels)


def route(text,band,root,refine=False):
    """Implicit charset, or explicit assignments with a Latin-1 prefix."""
    refine = refine and root!=-26
    if refine:
        windows = suffixes(text,root,choices)
    row = {(root,0,0,START,START):(0,None)}
    for c in text:
        if refine:
            spans,groups,sign = windows.pop()
        leaders = {}
        nxt = {}
        for (page,mode,r,span,group),(cost,link) in row.items():
            # Every explicit change opens a new segment. Guess state
            # disappears at that point, after checking the prefix.
            if refine and page<0 and mode==4 and not accepts(span,min(page,-3)):
                extra = 0
            else:
                extra = switches(leaders,0,page,cost) if page>=-2 else 0
            for e,m,x in choices(c,page,extra):
                changed = e!=page
                opening = changed or mode!=m
                split = refine and page<0 and not opening and m==4
                for new in ((False,True) if split else (opening,)):
                    if new and m==4 and c=='\ufeff' and abs(e)==26:
                        continue
                    if refine and new and page<0 and mode==4 and not accepts(span,min(page,-3)):
                        continue
                    body,phase = pack(m,0 if new else r,len(x))
                    total = cost+body+12*changed+HEADER[m][band]*new
                    local = history = START
                    if refine and e<0:
                        if m==4:
                            local = restrict(extend(START if new else span,x),spans,sign)
                            if local is None:
                                continue
                        if e!=-2:
                            history = restrict(extend(group,x) if m==4 else group,groups,sign)
                            if history is None:
                                continue
                    key = e,m,phase,local,history
                    if key not in nxt or total<nxt[key][0]:
                        nxt[key] = total,(link,e,m,new,x)
        if not nxt:
            return None
        if refine:
            prune(nxt)
        row = nxt
    finals = []
    for (e,m,_,span,group),(cost,node) in row.items():
        if e==-2:
            continue
        if refine and e<0 and (not accepts(group,e) or m==4 and not accepts(span,e)):
            continue
        finals.append((cost,node))
    if finals:
        return finish(*min(finals,key=lambda pair:pair[0]))


def plans(text,band,*,declared=False):
    """Increasing price, with a fallback if a pinned decoder rejects a plan."""
    if band not in range(3) or not text or not all(map(clean,text)) or '\ufffd' in text:
        raise ValueError('Expected clean nonempty Unicode without U+FFFD and band 0, 1 or 2')
    todo = []
    for root in ((-3,-2) if declared else (-26,-3,-20,-2)):
        plan = route(text,band,root)
        if plan is not None:
            todo.append((plan.bits,root,plan))
    seen = set()
    while todo:
        todo.sort(key=lambda item:item[0],reverse=True)
        _,root,plan = todo.pop()
        if not admissible(3 if root==-2 else root,plan.segments):
            plan = route(text,band,root,True)
            if plan is not None:
                assert admissible(3 if root==-2 else root,plan.segments)
                todo.append((plan.bits,root,plan))
        elif plan not in seen:
            seen.add(plan)
            yield plan


def first(text,level,*,declared=False):
    """Encode and verify the smallest working version among the aligned routes."""
    if level not in emit.LEVELS:
        raise ValueError('Expected one of L, M, Q, H')
    if not text or not all(map(clean,text)) or '\ufffd' in text:
        raise ValueError('Expected clean nonempty Unicode without U+FFFD')
    counts = classes(text)
    rejected = None
    for band,(lo,hi) in enumerate(((1,9),(10,26),(27,40))):
        if minimum(counts,band,declared)[0]>capacity(hi,level):
            continue
        for plan in plans(text,band,declared=declared):
            if plan.bits>capacity(hi,level):
                break
            v = next(i for i in range(lo,hi+1) if capacity(i,level)>=plan.bits)
            if len(emit.stream(v,plan.segments))!=plan.bits:
                raise ArithmeticError('Price mismatch')
            try:
                image = emit.render(text,payload(plan),level,v,plan.segments)
            except (CalledProcessError,ValueError) as error:
                rejected = error
                continue
            return Result(v,plan,image)
    raise ValueError('No fitting verified spelling') from rejected


if __name__=='__main__':
    cli = ArgumentParser(description=__doc__)
    cli.add_argument('text')
    cli.add_argument('png',type=Path)
    cli.add_argument('--level',choices='LMQH',default='M')
    cli.add_argument('--declared',action='store_true',
                     help='Require an ECI for Byte encodings other than Latin-1')
    cli.add_argument('--proof',type=Path,help='Write a JSON size certificate, excluding U+FEFF')
    args = cli.parse_args()
    if args.proof and args.png.resolve()==args.proof.resolve():
        cli.error('Use distinct output files')
    if args.proof and '\ufeff' in args.text:
        cli.error('The certificate excludes U+FEFF')
    qr = first(args.text,args.level,declared=args.declared)
    args.png.write_bytes(qr.png)
    print('Version',qr.version,args.level,'bits',qr.plan.bits,'both readers passed')
    print('Raw payload',qr.raw.hex())
    if args.proof:
        from text_proof import record,save
        doc = record(args.text,args.level,args.declared,qr)
        save(args.proof,doc)
        print('Minimum version proved',doc['version_proved'])
        print('Minimum bits proved in this band',doc['bits_proved_in_band'])
