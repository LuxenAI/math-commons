"""Enumerate all inputs attaining a bit minimum for each of 102 QR reductions."""
from collections import Counter,defaultdict
from csv import writer
from zipfile import ZipFile

from emit import render,stream
from hanzi_bound import version
from native_atlas import ARCHIVE,OUT,load
from native_bands import EXACT
from native_cover import candidate
from native_dot import pieces
from native_exact import shortest
from native_limit import table
from native_pair import cells
from native_peak import route_peak
from native_records import COVER,SHIFT_OVERHEAD
from native_residue import potentials,transitions
from native_short import OPENER,start,step
from native_transfer import middle,wide
from native_winners import save
from optimize import band_of,capacity

DATA = OUT/'native-ties.csv'
FILES = OUT/'native-ties.zip'
# X band, Y band, coefficients of -X and +Y, minimum shift score.
BANDS = ((1,1,18,43,62129),(2,1,2,5,7263),(2,2,11,27,41360))


def graph(raw,i,j):
    r,l,x0,y0 = start(i,j)
    nodes = [(OPENER,r,l)]
    index = {nodes[0]:0}
    net,ends = [],[]
    for u,row,last in nodes:
        adj = []
        if u:
            for v,label,c in raw[u]:
                a,b,x,y = step(i,j,row,last,label)
                assert x>=13 and y>=13
                key = v,a,b
                if key not in index:
                    index[key] = len(nodes)
                    nodes.append(key)
                adj.append((index[key],x,y,c))
        else:
            ends.append(len(net))
        net.append(adj)
    end, = ends
    assert (len(net),sum(map(len,net)))==(1398,3310)
    return net,end,x0,y0


WIDE_TIES = 42157  # Strict E cutoff from native_flag.py --wide 42157 672


def targets(rows,i,j,a,b,floor):
    filters = defaultdict(list)
    scopes = {}
    ceiling = 0
    for key,(_,_,u,y,_) in rows.items():
        e,v = key
        if not u<v or (band_of(v-1),band_of(u))!=(i,j):
            continue
        x = capacity(v-1,e)+1
        top = b*y-a*(x+(y-x)%(4 if j==2 else 2))
        ceiling = max(ceiling,top)
        if i==1:
            assert top<64000
            scope = 'any' if top<EXACT else '3'
            if (e,v)==('L',13):
                # Length-sensitive proof in native_tie_discount.py only for this tie.
                assert (x,u,y,top)==(2961,12,2721,63705)
                scope = 'any'
        elif j==1:
            d,t = middle(x,y,overhead=SHIFT_OVERHEAD)
            assert d==top and top<7490
            scope = 'any' if d<COVER or t<EXACT else '4'
        else:
            assert top==wide(x,y) and top<42430
            scope = 'any' if top<WIDE_TIES else '4'
        scopes[key] = scope
        # Two exterior runs or two shifts are too costly. Allow a single
        # run on either side, charging no aligned boundary loss.
        cost = lambda n:(b-a)*13*n+b*(24+2*j)-a*(24+2*i)
        assert top<min(2*floor,floor+2*cost(1),floor+cost(5))
        filters[y].append((key,x,0))
        for n in range(1,5):
            for h in (24,28):
                p,q = 13*n+h+2*i,13*n+h+2*j
                filters[y-q].append((key,x-p,n))
    return ceiling,filters,scopes


def winners(rows,raw,band):
    i,j,a,b,floor = band
    ceiling,filters,scopes = targets(rows,*band)
    net,end,x0,y0 = graph(raw,i,j)
    h = potentials(net,end,a,b)
    assert h[0]+b*y0-a*x0==floor
    path = [pieces()[0][0]]
    result = defaultdict(list)
    visits = complete = 0
    limit = max(filters)

    def walk(u,x,y):
        nonlocal visits,complete
        visits += 1
        if u==end:
            complete += 1
            for key,threshold,outside in filters.get(y,()):
                if x>=threshold:
                    assert outside==0
                    result[key].append((x,tuple(path)))
            return
        for v,dx,dy,cell in net[u]:
            p,q = x+dx,y+dy
            if q<=limit and b*q-a*p+h[v]<=ceiling:
                path.append(cell)
                walk(v,p,q)
                path.pop()

    walk(0,x0,y0)
    print('Bands',i,j,'score ceiling',ceiling,'prefixes',visits,
          'complete walks',complete,'starts',len(result),flush=True)
    assert result.keys()==scopes.keys()
    return result,scopes


def check_input(rows,key,x,path):
    e,v = key
    u,y = rows[key][2:4]
    text = ''.join(r[0] for r in path)
    raw = b''.join(r[3] for r in path)
    tape = list(cells(text,raw))
    assert tape==[(m,c,w) for c,_,m,w in path]
    plans = []
    for aligned,k in ((True,v),(False,u)):
        choices = [shortest(text,tape,d,aligned=aligned) for d in range(3)]
        assert version([p.bits for p in choices],e)==k
        if aligned:
            assert choices[band_of(v-1)].bits==x
        plan = choices[band_of(k)]
        assert len(stream(k,plan.segments))==plan.bits
        assert route_peak(text,raw,plan)==(0 if aligned else 3)
        assert b''.join(w for _,_,w in plan.segments)==raw
        plans.append(plan)
    assert plans[1].bits==y
    return text,raw,plans


def verify():
    if not __debug__:
        raise RuntimeError('Enable assertions')
    rows = load()
    raw = transitions(list(table()),states=candidate())
    results,scopes = {},{}
    for band in BANDS:
        paths,ranges = winners(rows,raw,band)
        results.update(paths)
        scopes.update(ranges)
    assert len(results)==102
    print('Scopes',sorted(Counter(scopes.values()).items()))
    print('Multiplicity',sorted(Counter(map(len,results.values())).items()))
    distinct = set()
    shorter = []
    with ZipFile(FILES,'w') as z,ZipFile(ARCHIVE) as old,DATA.open('w',encoding='ascii',newline='') as f:
        out = writer(f,lineterminator='\n')
        out.writerow(('level','aligned_version','minimum_version','minimum_bits','lead_cap',
                      'winning_inputs','shortest_cells','longest_cells','fewest_dots','most_dots',
                      'earlier_cells','earlier_index'))
        for key in sorted(results):
            e,v = key
            n,_,u,y,_ = rows[key]
            checked = [check_input(rows,key,x,path) for x,path in results[key]]
            checked.sort(key=lambda t:(len(t[0]),t[0],t[1]))
            assert len({(t,r) for t,r,_ in checked})==len(checked)
            sizes = [len(t) for t,_,_ in checked]
            dots = [t.count('·') for t,_,_ in checked]
            assert min(dots)>0
            if min(sizes)<n:
                shorter.append((e,v,n,min(sizes)))
            previous = []
            for k,(text,payload,plans) in enumerate(checked,1):
                stem = f'{e}-{v}-{k}'
                data = (text+'\n'+payload.hex()+'\n').encode('utf8')
                if data==old.read(f'{e}-{v}.txt'):
                    previous.append(k)
                distinct.add(data)
                save(z,stem+'.txt',data)
                for label,ver,plan in zip(('aligned','best'),(v,u),plans,strict=True):
                    save(z,stem+'-'+label+'.segments',''.join(
                        f'{a} {m} {w.hex()}\n' for a,m,w in plan.segments))
                    save(z,stem+'-'+label+'.png',render(text,payload,e,ver,plan.segments))
            old_index, = previous
            out.writerow((e,v,u,y,scopes[key],len(checked),min(sizes),max(sizes),min(dots),max(dots),n,old_index))
            print(e,v,'inputs',len(checked),'cells',min(sizes),max(sizes),
                  'dots',min(dots),max(dots),'prior',old_index,flush=True)
        print('Distinct inputs',len(distinct),'files',len(z.namelist()))
    print('Shorter at the same price',shorter)


if __name__=='__main__':
    verify()
