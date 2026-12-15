"""Sharp paired price when both lengths are fixed. See JOINT_LENGTHS.md."""
from typing import NamedTuple

from optimize import HEADER

BASE = (1094,1168,1218)


class Recipe(NamedTuple):
    bits: int
    copies: int
    utf8: int
    digits: int
    special: bool = False


def recipe(scalars,raw_bytes,band):
    """Minimum over inputs with these lengths and differing reader boundaries.

    Return None for an impossible length pair. Capacity is checked separately.
    Counts for the three extensions are in scalars.
    """
    t = scalars-33
    d = raw_bytes-scalars-30
    if not 0<=d<=3*t:
        return None
    a = BASE[band]
    if band==1 and (t,d) in ((6,8),(7,9)):
        return Recipe(a+126+16*(t-6),0,0,0,True)
    h,b,l = (HEADER[i][band] for i in (1,4,8))

    def digits(n):
        return h+(10*n+2)//3 if n else 0

    # With only copies and one other mode, maximize the copies.
    x = min(d,(3*t-d)//2)
    price = a+min(16*x,l+13*x)
    if d==x:
        best = Recipe(price+digits(t-x),x,0,t-x)
    else:
        best = Recipe(price+b+8*(d+t-2*x),x,t-x,0)
    # With a Byte segment and packed digits, use no copies.
    if d:
        y = (d+2)//3
        other = Recipe(a+b+8*(d+y)+digits(t-y),0,y,t-y)
        best = min(best,other)
    return best


def floor_bits(scalars,raw_bytes,band):
    choice = recipe(scalars,raw_bytes,band)
    return choice.bits if choice else float('inf')
