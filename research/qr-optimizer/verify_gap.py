"""Exercise the saving bound on extremal bands, including losing cases."""
from collections import Counter

from gap_savings import intervals
from optimize import capacity, solve
from paired import can_improve, declared, divergent_possible


def verify():
    stats = Counter()
    for j,hi in enumerate((9,26,40)):
        for k,(_,t,r,_) in intervals(j).items():
            t,r = 'Ą'+t,b'\xc0'+r
            assert len(r)-len(t)==k
            base = solve(t,r,j)
            fresh = declared(t,r,j)
            assert (fresh.bits<base.bits)==(k>=38)
            for level in 'LMQH':
                limit = min(base.bits-1,capacity(hi,level))
                previous = divergent_possible(t,r,j,limit)
                keep = can_improve(t,r,j,base,limit)
                win = fresh.bits<=limit
                assert previous or not keep
                assert keep==win
                stats['trials']+=1
                stats['old searches']+=previous
                stats['new searches']+=keep
                stats['wins']+=win
        print('Cumulative through width',j,stats,flush=True)
    assert stats=={'trials':180,'old searches':98,'new searches':67,'wins':67}


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
