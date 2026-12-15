"""Common heuristic on reversible clean units for the two pinned decoders."""
from functools import lru_cache
import re

UTF=re.compile(rb'(?:[\x00-\x7f]|[\xc0-\xdf][\x80-\xff]|[\xe0-\xef][\x80-\xff]{2}|[\xf0-\xf7][\x80-\xff]{3})*')
SJIS=re.compile(rb'[\x00-\x7f]|[\xa1-\xdf]|[\x81-\x9f\xe0-\xef][\x40-\x7e\x80-\xfc]')


@lru_cache(8192)
def agrees(raw,assignment):
    if raw.isascii() or assignment==-26:
        return True
    if UTF.fullmatch(raw):
        return False
    tokens=SJIS.findall(raw)
    if b''.join(tokens)!=raw:
        return assignment==-3
    kinds=''.join('P' if len(x)==2 else 'A' if x.isascii() else 'K' for x in tokens)
    high=sum(160<=x<=191 or x in (215,247) for x in raw)
    jis=(any(128<=x<160 for x in raw) or 10*high>=len(raw) or
         'PPP' in kinds or 'KKK' in kinds or ('KK' in kinds and kinds.count('K')==2))
    return jis==(assignment==-20)


def admissible(assignment,segments):
    unmarked=[x for e,m,x in segments if e==0 and m==4]
    codec=-3 if assignment>0 else assignment
    if not all(agrees(x,codec) for x in unmarked):
        return False
    return assignment>0 or agrees(b''.join(unmarked),codec)
