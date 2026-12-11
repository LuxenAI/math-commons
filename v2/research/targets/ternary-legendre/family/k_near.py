"""Cross-check the last three records by solving for both deviations."""
from math import gcd

ROWS = (
    (7, 37, 9477379, 181, 6007, 18061, -1),
    (53, 67, 826151, 7, 4517, 742253, -1),
    (19, 383, 722837, 37, 43, 26449201, -1),
)


def splits(P, k, d, e, c1, c2):
    # z=(3x-F^2)/P and w=(3y-G^2)/P must both be integers.
    H = k//P * (18*d - 16*e)
    L = 34*k*d + 2
    for F in (c1, c2, c1*c2):
        G = d//F
        f, g = F*F, G*G
        if gcd(f, g) != 1 or P*H != L-2*f*g or not 0 < L < 5*f*g:
            raise ValueError("assumptions changed")
        base = H * pow(g, -1, f) % f
        for z in (base-f, base):
            w, rem = divmod(H-g*z, f)
            if rem:
                raise ArithmeticError("nonintegral deviation")
            x, a = divmod(f+P*z, 3)
            y, b = divmod(g+P*w, 3)
            if a or b or min(x, y) <= 0:
                continue
            if 3*g*x+3*f*y != L:
                raise ArithmeticError("incorrect projection")
            yield F, x, y


def check(rows):
    for a1, a2, X, c1, c2, Y, e in rows:
        k, d = a1*a2*X, c1*c2*Y
        if d != 8*k+e or (k+e) % 24 or k <= 10**8:
            raise ValueError("invalid input")
        hits = [list(splits(P, k, d, e, c1, c2)) for P in (X, a2, a1)]
        if not (hits[0] and hits[1] and not hits[2]):
            raise ArithmeticError((k, hits))
        print("k", k, "accepted (F,x,y) at X and a2", hits[:2], "none at", a1)


if __name__ == "__main__":
    check(ROWS)
