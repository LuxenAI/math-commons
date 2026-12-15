"""Exact scan of all column triples for a fixed row triple a<b<c.
Support lemma (d(h,j) != 0 iff h=j=0 or 1<=j<=h-1): det d[(a,b,c),(x,y,z)] = 0 unless
x<=a-1, y<=b-1, z<=c-1 (if x>=a row a vanishes on {x,y,z}; if y>=b rows a,b are both
supported on column x only, hence dependent; if z>=c column z vanishes). For a>=1 also x>=1.
So for a>=2 we scan 1<=x<=a-1, x<y<=b-1, y<z<=c-1, which covers every minor that can be nonzero.
Returns count, negatives, nontrivial zeros, and the minimum of det/perm over positive minors."""
def scan_rows(D, a, b, c, negs_out=None):
    ra, rb, rc = D[a], D[b], D[c]
    cnt = 0; neg = 0; zero = 0
    best = 2.0; arg = None
    if a == 0:
        xs_max = 0  # row 0 supported on column 0 only
        xlo = 0
    else:
        xs_max = a - 1; xlo = 1
    for y in range(xlo + 1, b):
        rby, rcy, ray = rb[y], rc[y], ra[y]
        xr = range(xlo, min(y - 1, xs_max) + 1)
        if len(xr) == 0:
            continue
        axs = [(x, ra[x], rb[x], rc[x]) for x in xr]
        for z in range(y + 1, c):
            rbz, rcz, raz = rb[z], rc[z], ra[z]
            m1 = rby*rcz - rbz*rcy; p1 = rby*rcz + rbz*rcy
            m2 = ray*rcz - raz*rcy; p2 = ray*rcz + raz*rcy
            m3 = ray*rbz - raz*rby; p3 = ray*rbz + raz*rby
            for x, ax, bx, cx in axs:
                cnt += 1
                det = ax*m1 - bx*m2 + cx*m3
                if det > 0:
                    r = det / (ax*p1 + bx*p2 + cx*p3)
                    if r < best:
                        best = r; arg = (x, y, z)
                elif det < 0:
                    neg += 1
                    if negs_out is not None and len(negs_out) < 100:
                        negs_out.append(((a, b, c), (x, y, z), det))
                else:
                    if ax*p1 + bx*p2 + cx*p3 > 0:
                        zero += 1
    return cnt, neg, zero, best, arg
