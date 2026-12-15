"""One potential Byte join on the unmarked reverse 88-bit exit."""
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory

from larger import tables
from terminal83 import contacts, finish, index


def check(rules, cap, joins=1, budget=4):
    print('C words through', cap, 'joins', joins, 'd', budget)
    for page in (7, 21, 23, 22):
        tally = Counter()

        def seeds():
            for state in contacts(rules[page], cap, joins, budget):
                tally[state[2:]] += 1
                yield state

        counts, terminal = finish(seeds(), rules, joins, budget)
        print(page, 'contacts (d, joins)', sorted(tally.items()), 'phases', counts, 'exit', terminal,
              flush=True)
        assert terminal is None
        if page != 22:
            assert not tally and counts == [0, 0, 0]
        elif cap == 30:
            assert tally == {(3, 0): 20, (4, 0): 495, (5, 0): 10134}
            assert counts == [10880, 1612, 1771]
        elif cap == 55:
            assert tally == {(4, 1): 366153, (4, 0): 66929, (3, 1): 1899, (3, 0): 343}
            assert counts == [446790, 62310, 64092]
        elif cap == 25:
            assert tally == {(4, 1): 635, (4, 0): 211}
            assert counts == [846, 187, 189]
        elif cap == 45:
            assert tally == {(4, 1): 97654, (4, 0): 21310, (3, 1): 1512, (3, 0): 334}
            assert counts == [126607, 17789, 18291]


def verify():
    with TemporaryDirectory() as tmp:
        path = Path(tmp)/'words.txt'
        tables(path)
        rules = index(path)
    q = bytes.fromhex('a1a4e781b8e5')
    _, terminal = finish([(q, 0, 4, 1)], rules, 1)
    assert terminal
    print('Control with join already spent', terminal)
    check(rules, 25)
    check(rules, 30, 0, 5)
    check(rules, 45)
    check(rules, 55)
    print('One join through d=4, at least 56 C words and', 88+13+8*(56+3), 'bits')
    print('Zero joins through d=5, at least 31 C words and', 88+13+8*(31+3), 'bits')


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable assertions')
    verify()
