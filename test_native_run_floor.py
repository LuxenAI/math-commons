"""Independent byte-level regression for the extra segment at closure."""
from unittest import TestCase

from mappings import HANZI, PLAIN, reversible
from native_run_floor import DECLARATIONS, SEGMENTS


class RunFloor(TestCase):
    def test_forced_ending(self):
        cells = [(chr(i),8,w) for i in range(65536)
                 if (w:=reversible(chr(i))) and len(w)==2]
        cells += [(c,13,w) for c,w in {**HANZI,'·':PLAIN['·']}.items()]
        self.assertEqual(len(cells),13977)

        # An empty resulting queue with zero or one pending byte
        # rules out a nonempty preceding queue. That would require
        # no output, leaving both new bytes pending. Therefore the
        # word finishes its own JS character, possibly starting the next.
        def parents(tail):
            return [(c,m,(c.encode()+tail)[:-2]) for c,m,w in cells
                    if (c.encode()+tail).endswith(w)]

        self.assertEqual(parents(b''),[('亥',13,b'\xe4')])
        self.assertEqual(parents(b'\xe4'),[('比',8,b'\xe6\xaf')])
        self.assertEqual((DECLARATIONS,SEGMENTS),(31,32))
        # Both forced cells share assignment 26. They require separate
        # mode headers in addition to the first and last Hanzi surcharge.
        self.assertEqual([12*DECLARATIONS+h*SEGMENTS+2*4 for h in (14,16)],
                         [828,892])
