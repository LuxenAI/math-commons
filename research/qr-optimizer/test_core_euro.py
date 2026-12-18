"""Regression checks at the first euro-sign byte count."""
from collections import Counter
from csv import DictReader
from unittest import TestCase

from core_encode import first, layout, read_product, solve
from core_euro import OUT, prices
from core_byte_join import OUT as JOIN
from extra_words import spellings
from paired import _search


class Euro(TestCase):
    def test_all_texts(self):
        tables = read_product('core_template_euro.txt')
        self.assertEqual(len(tables),5)
        for t,rows in tables.items():
            self.assertEqual(layout(t),rows)
            self.assertEqual(t[33],'€')
            for i in range(7):
                raw = b''.join(r[(i+j)%len(r)][3] for j,r in enumerate(rows))
                self.assertEqual(len(raw),154)
                for b in range(3):
                    price = solve(t,raw,b).bits
                    self.assertEqual(_search(t,raw,b,spellings=spellings).bits,price)
            self.assertIsNone(solve(t,raw[:-1],1))
            self.assertIsNone(solve(t,raw+b'!',1))

    def test_exact_fill(self):
        text,h = (OUT/'3176.txt').read_text(encoding='utf8').splitlines()
        v,plan,png = first(text,bytes.fromhex(h),'Q')
        self.assertEqual((v,plan.bits),(18,3176))
        self.assertEqual(png,(OUT/'3176-byte.png').read_bytes())

    def test_counts(self):
        counts,_ = prices(read_product('core_template_euro.txt'))
        with (OUT/'prices.csv').open(encoding='utf8') as f:
            self.assertEqual(counts,Counter({int(r['byte_bits']):int(r['pairs']) for r in DictReader(f)}))

    def test_other_minimum(self):
        with (JOIN/'prices.csv').open(encoding='utf8') as f:
            counts = {int(r['byte_bits']):int(r['pairs']) for r in DictReader(f) if int(r['bytes'])==153}
        self.assertEqual(sum(counts.values()),1443360)
        self.assertEqual(counts[min(counts)],3)
        self.assertEqual(sum(k for d,k in counts.items() if 2568<=d<=2592),621424)
