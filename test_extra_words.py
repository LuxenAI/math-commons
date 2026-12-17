"""Regression cases for the optional expanded word inventory."""
from pathlib import Path
from unittest import TestCase

from core_scale import plan
import extra_words
import paired
import parallel_word

ROOT = Path(__file__).resolve().parent


def specimen():
    words = [line.split() for line in (ROOT/'extra_79.txt').read_text(encoding='utf8').splitlines()]
    return plan([(c,int(e),int(m),bytes.fromhex(h)) for c,e,m,h in words])


class AdditionalWords(TestCase):
    def test_both_words_survive(self):
        old,native = parallel_word.spellings('魲')
        self.assertNotIn(20,old)
        byte,modes = extra_words.spellings('魲')
        self.assertEqual(byte[20],(b'\xee\xe3',b'\xfc\x42'))
        self.assertEqual(modes,native)
        self.assertNotIn(20,parallel_word.spellings('魲')[0])
        self.assertEqual(byte[26],old[26])

    def test_alias_without_context(self):
        for w in extra_words.spellings('魲')[0][20]:
            with self.subTest(w=w),self.assertRaises(ValueError):
                extra_words.first('魲',w,'L')

    def test_same_page_search_keeps_every_alternative(self):
        # Exercise both orders independently of reader-specific aliases.
        text = 'あ'
        raw = text.encode('shift_jis')
        for words in [(raw,b'XX'),(b'XX',raw)]:
            found = paired._search(text,raw,1,spellings=lambda c:({20:words},()))
            self.assertEqual(found.segments,((20,4,raw),))

    def test_context(self):
        text,raw,segments = specimen()
        self.assertEqual((len(text),len(raw),text[31]),(79,161,'魲'))
        self.assertNotIn('∥',text)
        with self.assertRaises(ValueError):
            parallel_word.first(text,raw,'L')
        v,path,_ = extra_words.first(text,raw,'L')
        self.assertEqual((v,path.bits,path.segments),(12,2706,tuple(segments)))

    def test_preserve_earlier_candidates(self):
        text,h = (ROOT/'out/core-four-curve/171.txt').read_text(encoding='utf8').splitlines()[:2]
        v,path,_ = extra_words.first(text,bytes.fromhex(h),'H')
        self.assertEqual((v,path.bits),(19,2728))
        for s in ('123456789','café'):
            self.assertEqual(extra_words.first(s,s.encode(),'M'),parallel_word.first(s,s.encode(),'M'))
