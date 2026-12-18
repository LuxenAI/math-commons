"""Check the profile arithmetic below 2000 points. See ENDPOINTS.md."""
from collections import Counter

from expanded_prices import arithmetic, cases

# counts, peak, neutral peak, two-neutral peak, seven-join rows,
# seven-join rows with J=80 or 92, ASCII Byte peak, tight headers and GB
EXPECTED = {
    ('L',662): (51807,1818,1054,414,0,0,7,3418,488),
    ('M',550): (59036,1866,1102,404,31,0,7,4568,458),
    ('L',663): (60707,1868,1104,464,40,30,7,3698,512),
    ('Q',449): (61997,1888,1124,426,46,0,7,5448,143),
    ('M',551): (68414,1916,1152,454,77,43,7,4938,539),
    ('L',664): (72118,1918,1154,514,82,0,7,4487,506),
    ('Q',451): (84906,1988,1224,526,216,96,7,7144,178),
    ('Q',450): (72872,1938,1174,476,159,22,7,6515,194),
}


def verify(expected_cases=EXPECTED):
    assert 7*264==1848 and 8*264>2000 and 50*(12+12+16)==2000
    for (level,y),expected in expected_cases.items():
        rows = list(arithmetic(level,y,endpoints=True))
        gb,patterns = cases(level,y,tight=True)
        data = (len(rows),max(r[7] for r in rows),
                max(r[7] for r in rows if r[9]),
                max(r[7] for r in rows if r[9]==3),
                sum(r[7]>=1848 for r in rows),
                sum(r[7]>=1848 and r[0] in (80,92) for r in rows),
                max(r[8] for r in rows if not r[9]),len(patterns),len(gb))
        assert data==expected,(level,y,data)
        assert data[1]<2000 and data[3]<600 and data[6]<8
        special = Counter(r[0] for r in rows if r[9] and r[7]>=1200)
        assert special==({76:8,84:6,88:4,96:2} if (level,y)==('Q',451) else {})
        if special:
            assert max(special)-24<76
            print('Neutral scores at least 1200 by opening bits',sorted(special.items()))
        print('Data',level,y,*data,flush=True)


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
