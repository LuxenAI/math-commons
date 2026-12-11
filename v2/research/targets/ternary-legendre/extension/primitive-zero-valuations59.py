"""Check the local alignment identities using polynomial arithmetic modulo 256."""
from collections import Counter


def need(condition, message):
    if not condition:
        raise ValueError(message)


class LocalRing:
    """(Z/256)[z]/Phi_p with p-1 power-basis coordinates."""
    modulus = 256

    def __init__(self, p):
        self.p = p
        self.one = self.constant(1)
        self.zero = self.constant(0)
        need(len({pow(2, i, p) for i in range(p - 1)}) == p - 1 and
             pow(2, (p-1)//2, p) == p-1 and ((p-1)//2) % 2,
             "primitive field and conjugation")
        # The quadratic period is a root of x²+x+1 modulo two at p=11,59.
        residues = {i*i % p for i in range(1,p)}
        root = self.reduce([int(i in residues) for i in range(p)])
        for divisor in (2,4,8,16,32,64,128):
            error = self.add(self.add(self.mul(root, root), root), self.one)
            correction = self.divide(error, divisor)
            root = self.add(root, tuple(divisor * (c % 2) for c in correction))
        self.omega = root
        self.omega2 = self.mul(root, root)
        need(self.add(self.add(self.omega2, root), self.one) == self.zero and
             self.star(root) == self.omega2, "lifted alphabet or involution")

    def constant(self, n):
        return (n % self.modulus,) + (0,) * (self.p-2)

    def reduce(self, coeffs):
        last = coeffs[-1]
        return tuple((x-last) % self.modulus for x in coeffs[:-1])

    def add(self, x, y):
        return tuple((a+b) % self.modulus for a,b in zip(x,y))

    def subtract(self, x, y):
        return tuple((a-b) % self.modulus for a,b in zip(x,y))

    def scale(self, x, n):
        return tuple((n*a) % self.modulus for a in x)

    def rotate(self, x, j):
        v = (*x, 0)
        return self.reduce([v[(i-j) % self.p] for i in range(self.p)])

    def star(self, x):
        v = (*x, 0)
        return self.reduce([v[-i % self.p] for i in range(self.p)])

    def mul(self, x, y):
        v = [0] * self.p
        for i,a in enumerate(x):
            if a:
                for j,b in enumerate(y):
                    v[(i+j) % self.p] += a*b
        return self.reduce(v)

    def norm(self, x):
        return self.mul(x, self.star(x))

    def valuation(self, x):
        return min(((a & -a).bit_length()-1 for a in x if a), default=8)

    def divide(self, x, n):
        need(all(a % n == 0 for a in x), "nonintegral coordinate division")
        return tuple(a // n for a in x)

    def evaluate(self, word, letters):
        value = self.zero
        for i, digit in enumerate(word):
            value = self.add(value, self.rotate(letters[int(digit)], i))
        return value


def at_place(ring, x, y, letters):
    need(ring.add(ring.norm(x), ring.norm(y)) == ring.constant(2*(ring.p+1)),
         "local norm sum")
    t = ring.valuation(x)
    need(t == ring.valuation(y) and t in (0,1), "common valuation")
    x, y = ring.divide(x, 1 << t), ring.divide(y, 1 << t)
    out = {}
    for phase, letter in enumerate(letters):
        rotated = ring.mul(x, letter)
        for shift in range(ring.p):
            aligned = ring.rotate(rotated, shift)
            delta = ring.subtract(y, aligned)
            k = min(8, t + ring.valuation(delta))
            out[phase, shift] = k
            if k <= t:
                continue
            # With y=aligned+2v, divide the norm sum by two and reduce
            # modulo two. This version of the trace identity avoids inversion.
            v = ring.divide(delta, 2)
            trace = ring.add(ring.mul(v, ring.star(aligned)), ring.mul(aligned, ring.star(v)))
            q = (ring.p+1) // (1 << (2*t))
            error = ring.subtract(ring.add(ring.norm(aligned), trace), ring.constant(q))
            need(ring.valuation(error) >= 1, "next digit of relative norm")
            if t == 0:
                need(k == 1, "regular alignment lifts modulo four")
            elif k >= 3:
                need(ring.valuation(ring.subtract(ring.norm(x), ring.constant(q))) >= k-2,
                     "divided norm congruence")
    need(sum(k > t for k in out.values()) <= 1, "divided alignment uniqueness")
    return out


def physical_control(ring, first, second):
    p = ring.p
    rows = [list(map(int, s)) for s in (first, second)]
    for lag in range(1, p):
        counts = Counter((s[(j+lag) % p]-s[j]) % 3 for s in rows for j in range(p))
        need([counts[i] for i in range(3)] == [2*(p+1)//3-2, 2*(p+1)//3, 2*(p+1)//3],
             "integer pair")
    alignments = []
    for root, square in ((ring.omega, ring.omega2), (ring.omega2, ring.omega)):
        letters = [ring.one,root,square]
        x, y = (ring.evaluate(word, letters) for word in rows)
        vals = at_place(ring, x, y, letters)
        for (phase, shift), k in vals.items():
            if k == 0:
                continue
            w = sum((rows[0][(i-shift) % p]+phase) % 3 != rows[1][i] for i in range(p))
            epsilon = int((min(range(3), key=rows[0].count)+phase) % 3 !=
                          min(range(3), key=rows[1].count))
            need((p-1) * (1 << k) <= p*w-epsilon, "norm/weight bound")
        alignments.append(vals)
    need(all(min(m[key] for m in alignments) == 0 for key in alignments[0]) and
         sum(k >= 2 for m in alignments for k in m.values()) <= 1, "two-place overlap")
    return Counter(k for m in alignments for k in m.values())


def main():
    small = LocalRing(11)
    controls = (("00202111221","02201121012"), ("00202111221","01202122011"),
                ("00202111221","01101202122"))
    for x,y in controls:
        distribution = physical_control(small, x, y)
        print("Period 11", x, y, "place/alignment valuations", sorted(distribution.items()))

    for k, minimum in ((4,19), (5,37)):
        bound = 59**2 * (58 * 2**k)**58
        need((59*(minimum-1))**58 < bound <= (59*minimum)**58, "equal-letter distance threshold")

    r = LocalRing(59)
    # These Eisenstein integers realize the local norm equation. They are
    # local controls, with no implied length-59 physical words.
    def ei(a,b):
        return r.add(r.constant(a), r.scale(r.omega,b))
    cases = [
        (ei(1,-1), ei(12,3), 0, 1),  # norms 3 and 117
        (ei(2,-2), ei(6,-6), 1, 2),  # divided norms 3 and 27
        (ei(6,0), ei(8,-2), 1, 3),   # divided norms 9 and 21
    ]
    for x,y,t,peak in cases:
        vals = at_place(r, x, y, [r.one,r.omega,r.omega2])
        need(Counter(vals.values()) == {t:176,peak:1}, "planted local alignment")
        print("Period 59 local control", "common valuation", t, "exceptional valuation", peak)


if __name__ == "__main__":
    main()
