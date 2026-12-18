"""Price aligned QR text backwards, then enforce both reader guesses forwards."""
from free_floor import INF, ROOTS, SET, WIDTH, choices
from guess_state import START, accepts, extend
from mappings import units

RATE = {1:20,2:33,4:48,8:78,13:78}


def headers(band):
    return {m:6*(4+4*(m==13)+w[band]) for m,w in WIDTH.items()}


def bits(price):
    return (price+5)//6


def declarations(text,h):
    """tail[i] includes the mandatory first declaration at offset i."""
    tail = [INF]*(len(text)+1)
    starts = {}
    closed = dict.fromkeys(SET,0)
    for i in reversed(range(len(text))):
        opened = {}
        ends = {}
        for p in SET:
            enter = min(closed.get(p,INF),tail[i+1])
            for m,n in choices(text[i],p).items():
                cost = min(starts.get((p,m),6*INF),6*enter+h[m])+RATE[m]*n
                opened[p,m] = cost
                ends[p] = min(ends.get(p,INF),bits(cost))
        tail[i] = 12+min(ends.values())
        starts,closed = opened,ends
    return tail


def relaxed(text,page,h,tail):
    """Lower costs with a fresh start or an already open segment at each cut."""
    rest = [(0 if page else INF,{})]
    for i in reversed(range(len(text))):
        closed,opened = rest[-1]
        row = {m:min(6*closed,opened.get(m,6*INF))+n*RATE[m]
               for m,n in choices(text[i],page).items()}
        # An open entry excludes its header. It may extend to the end
        # without ever reaching a fresh start.
        finish = tail[i] if page==0 else INF
        start = min((bits(z+h[m]) for m,z in row.items()),default=INF)
        rest.append((min(finish,start),row))
    rest.reverse()
    return rest


def aligned(text,band):
    """No guess filters. Also used for comparison to whole-segment enumeration."""
    h = headers(band)
    tail = declarations(text,h)
    prices = {p:relaxed(text,p,h,tail)[0][0] for p in (*ROOTS,0)}
    return {p:prices[p] for p in ROOTS},prices[0]


def checked(text,page,h,tail,rest,limit):
    """Prove the optimum below limit, returning limit if there is none."""
    prefix = page==0
    target = -3 if prefix else page
    opened = {}
    closed = {START:0}
    for i,c in enumerate(text):
        if prefix and closed:
            limit = min(limit,closed[START]+tail[i])
        if not opened and not closed:
            break
        lower,carry = rest[i+1]
        row = {}
        ends = {}
        for m,n in choices(c,page).items():
            charge = n*RATE[m]
            word = units(c)[-target] if m==4 else None
            link = carry.get(m,6*INF)
            def add(z,local,group):
                z += charge
                # Compare in sixths so a merge across this cut pays only
                # one rounding. A guess can only raise continuation cost.
                if min(bits(z)+lower,bits(z+link))>=limit:
                    return
                if word:
                    local = extend(local,word)
                    if not prefix:
                        group = extend(group,word)
                key = (m,local,group)
                if z<row.get(key,6*INF):
                    row[key] = z
                    if not word or accepts(local,target):
                        ends[group] = min(ends.get(group,INF),bits(z))
            for group,value in closed.items():
                add(6*value+h[m],START,group)
            for (mode,local,group),z in opened.items():
                if mode==m:
                    add(z,local,group)
        opened,closed = row,ends
    if not prefix:
        for group,value in closed.items():
            if accepts(group,target):
                limit = min(limit,value)
    return limit


def price(text,band,declared=False):
    """Aligned minimum, including local and aggregate guess restrictions."""
    if not text or '\ufeff' in text:
        raise ValueError('Expected nonempty text without U+FEFF')
    h = headers(band)
    tail = declarations(text,h)
    best = tail[0]
    if not declared:
        best = min(best,relaxed(text,-26,h,tail)[0][0])
    for page in ((0,-3) if declared else (0,-3,-20)):
        rest = relaxed(text,page,h,tail)
        if rest[0][0]<best:
            best = checked(text,page,h,tail,rest,best)
    return best
