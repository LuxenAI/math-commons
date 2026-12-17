"""Incremental states for guess.agrees on any byte string."""
from functools import lru_cache

# UTF is 4 on all-ASCII, -1 on failure and 0..3 pending high bytes
# otherwise. SJIS has one pending-lead flag and a trailing token run
# of -2..2 (negative P, positive K). BAD and FORCED are absorbing run
# states, except an invalid byte can still turn FORCED into BAD.
# Keep K counts 0, 1, 2 separate, 2 adjacent (code 3), >=3 (code 4).
# The final integer equals 10 * high - length until it is irrelevant.
BAD, FORCED = -3, 3
START = ((4,False,0,0),0)


@lru_cache(16384)
def transition(flags,word):
    utf,pending,run,k = flags
    delta = 0
    for x in word:
        if utf in (0,4):
            if x>=128:
                utf = -1 if x<192 or x>=248 else 1 if x<224 else 2 if x<240 else 3
        elif utf>0:
            # The pinned guess accepts any high byte as a continuation.
            utf = utf-1 if x>=128 else -1

        if run==BAD:
            continue
        delta += 9 if 160<=x<=191 or x in (215,247) else -1
        if 128<=x<160:
            run = FORCED
        if pending:
            pending = False
            if not (64<=x<=126 or 128<=x<=252):
                run = BAD
            elif run!=FORCED:
                run = min(0,run)-1
                if run==-3:
                    run = FORCED
        elif x<128:
            if run!=FORCED:
                run = 0
        elif 161<=x<=223:
            if run!=FORCED:
                if k==0:
                    k = 1
                elif k==1:
                    k = 3 if run==1 else 2
                else:
                    k = 4
                run = max(0,run)+1
        elif 129<=x<=159 or 224<=x<=239:
            pending = True
        else:
            run = BAD
        if run in (BAD,FORCED):
            k = 0
    return (utf,pending,run,k),delta


def extend(summary,word):
    flags,score = summary
    flags,delta = transition(flags,word)
    return flags,0 if flags[2] in (BAD,FORCED) else score+delta


def accepts(summary,assignment):
    (utf,pending,run,k),score = summary
    if utf==4 or assignment==-26:
        return True
    if utf==0:
        return False
    if pending or run==BAD:
        return assignment==-3
    jis = run==FORCED or score>=0 or k==3
    return jis==(assignment==-20)


def prune(row):
    """Prune by price and both density scores for identical parser flags.

    Within one group, smaller scores help Latin-1 and larger scores
    help Shift JIS. Equal future data adds the same increments until
    both scores become irrelevant or both reset. A prefix minimum
    tree finds prior states no worse on all three coordinates.
    """
    groups = {}
    for key,(price,_) in row.items():
        e,m,r,(flags,x),(all_flags,y) = key
        if e>=0:
            continue
        if e==-20:
            x,y = -x,-y
        group = e,m,r,flags,all_flags
        groups.setdefault(group,[]).append((price,x,y,key))
    for values in groups.values():
        if len(values)<2:
            continue
        ranks = {x:i for i,x in enumerate(sorted({item[1] for item in values}),1)}
        minima = [None]*(len(ranks)+1)
        for _,x,y,key in sorted(values):
            i = ranks[x]
            while i and (minima[i] is None or minima[i]>y):
                i -= i&-i
            if i:
                del row[key]
                continue
            i = ranks[x]
            while i<len(minima) and (minima[i] is None or minima[i]>y):
                minima[i] = y
                i += i&-i


def _stop(flags,sign):
    """Acceptance of the current flags, as a test on sign * score.

    (always_available, least_threshold, greatest_threshold) ranges
    over allowed continuations. None endpoints mean no
    continuation with a density-sensitive outcome.
    """
    utf,pending,run,k = flags
    if utf!=4 and utf!=0 and not pending and run not in (BAD,FORCED) and k!=3:
        cutoff = int(sign<0)
        return False,cutoff,cutoff
    return accepts((flags,0),-20 if sign>0 else -3),None,None


def _merge(left,right,step):
    available,a,b = left
    also,c,d = right
    if c is None:
        return available or also,a,b
    if a is None:
        return available or also,c-step,d-step
    return available or also,min(a,c-step),max(b,d-step)


def suffixes(text,root,choices):
    """Precompute density tests for every possible future closure.

    Local closures can follow any contiguous prefix of the suffix.
    Aggregate closures take a subsequence of the remaining Byte
    words. When no other mode can encode a character it is mandatory.
    The explicit-ECI route has no aggregate check.
    """
    sign = 1 if root==-20 else -1
    flags = {START[0]}
    steps = []
    for c in text:
        labels = choices(c,root,0)
        word = next((x for e,m,x in labels if m==4),None)
        required = root!=-2 and not any(m!=4 for e,m,x in labels)
        steps.append((flags,word,required))
        if word:
            add = {transition(f,word)[0] for f in flags}
            if not add<=flags:
                flags = flags | add
    end = {f:_stop(f,sign) for f in flags}
    local = group = end
    windows = []
    for flags,word,required in reversed(steps):
        windows.append((local,group,sign))
        nxt,aggregate = {},{}
        for f in flags:
            if not word:
                nxt[f] = end[f]
                if root!=-2:
                    aggregate[f] = group[f]
                continue
            after,step = transition(f,word)
            nxt[f] = _merge(end[f],local[after],sign*step)
            if root!=-2:
                skip = (False,None,None) if required else group[f]
                aggregate[f] = _merge(skip,group[after],sign*step)
        local,group = nxt,aggregate
    return windows


def restrict(summary,table,sign):
    flags,score = summary
    possible,low,high = table[flags]
    if low is None:
        return (flags,0) if possible else None
    if sign*score<low:
        return (flags,sign*(low-1)) if possible else None
    if sign*score>high:
        return flags,sign*high
    return summary
