"""Exact witnesses and lower-bound controls for individual ternary hopping words."""
from collections import Counter

WORDS = {
    5: "01221",
    11: "02210011212",
    23: "00100212011211001212222",
    47: "00010222211010221102201122102202021200112110101",
    29: "21002221121012011010102111112",
    41: "22020112120211010012211222111020020002110",
    134: "01121112222101111011012012102122212001221202010022112112111200112220020201120001020211021020100200210022000111122020120012122202021000",
    17: "12010222001110212",
    53: "21220022001011112202111100210122011201010020210221202",
    62: "21200001022022120202021101221210121002211220010110110112011022",
    98: "12211112001111001022121020010122222221102120010100211012002220122012002010210222011021211012100012",
    197: "12202210110200110101112212122212212222022120110201200110000222200200111120001120020112010001212111001020220101102120200012021021111212110000002120101120002010222100210200012201212021012202102211001",
}
HIST = {
    5:{1:4},
    11:{3:10},
    23:{3:2,7:12,8:8},
    47:{12:4,13:2,14:4,15:16,16:20},
    29:{10:28},
    41:{12:14,13:12,14:14},
    134:{26:1,41:18,43:6,44:30,45:78},
    17: {2:2,5:8,6:6},
    53: {15:6,16:8,17:18,18:20},
    62: {17:2,18:2,19:18,20:11,21:28},
    89: {29:22,30:66},
    98: {30:1,31:18,32:54,33:24},
    197: {64:70,65:28,66:98},
}


def require(ok, why):
    if not ok:
        raise ArithmeticError(why)


def cyclotomic89():
    # Digits on the eight cosets of <2> in the group of 88 units.
    a = [None]*89
    a[0] = 0
    for j,c in ((1,1),(3,0),(5,0),(9,2),(11,2),(13,2),(19,1),(33,1)):
        for k in range(11):
            pos = j*pow(2,k,89)%89
            require(a[pos] is None, "coset collision")
            a[pos] = c
        require(pow(2,11,89)==1, "wrong multiplier order")
    require(None not in a, "missing position")
    return "".join(map(str,a))


def verify(n,w):
    require(n>1 and n%3==2 and len(w)==n and set(w)<=set("012"), "invalid parameters")
    h = (n+1)//3
    d = next((j for j in range(1,n) if pow(3,j,n)==n-1),None)
    if n not in (5,11,23,29,41,47):
        require(d is not None and h%3==0, "lower-bound hypotheses fail")
    hist = Counter(sum(a==w[(i+s)%n] for i,a in enumerate(w)) for s in range(1,n))
    require(hist==HIST[n] and max(hist)==(h-1 if n in (5,11) else h) and sum(hist.values())==n-1,"wrong shift counts")
    require(sum(k*v for k,v in hist.items()) == sum(t*(t-1) for t in Counter(w).values()),
            "total match count disagrees")
    lower = "averaging" if n in (5,11) else "constant-agreement census" if n in (23,29,41,47) else f"self-conjugacy exponent {d}"
    print(n,"peak",max(hist),lower,"histogram",dict(sorted(hist.items())))


if __name__ == "__main__":
    for n,w in sorted({**WORDS,89:cyclotomic89()}.items()):
        verify(n,w)
