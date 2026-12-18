"""Replay emitter and two-reader boundary tests with python3 -m unittest test_emit."""
import unittest

from qrcode import base

from emit import LEVELS, render, stream, verify


class EmitterTest(unittest.TestCase):
    def test_exact_fill(self):
        seg = [(0, 1, b'012'), (0, 2, b'HELLO $'), (0, 4, b'abcdefgh')]
        raw = b'012HELLO $abcdefgh'
        self.assertEqual(len(stream(1, seg)), 152)
        png = render(raw.decode(), raw, 'L', 1, seg)
        for text, payload, level in [
            ('other', raw, 'L'), (raw.decode(), raw + b'0', 'L'), (raw.decode(), raw, 'Q')
        ]:
            with self.assertRaises(ValueError):
                verify(png, text, payload, level, 1)
        with self.assertRaises(ValueError):
            render(raw.decode(), raw, 'M', 1, seg)

    def test_implicit_byte_kanji_hanzi(self):
        raw = bytes.fromhex('ce c3 d9 89 77 c7 b0 b9 dd')
        seg = [(0, 4, raw[:3]), (0, 8, raw[3:5]), (0, 13, raw[5:])]
        self.assertEqual(len(stream(1, seg)), 103)
        render('ﾎﾃﾙ駅前馆', raw, 'Q', 1, seg)

    def test_eci_switch_and_reuse(self):
        raw = bytes.fromhex('d8 b7 a1 a4 a1 b1 d8 b7')
        seg = [(26, 4, raw[:2]), (30, 13, raw[2:4]), (30, 13, raw[4:6]),
               (26, 4, raw[6:])]
        self.assertEqual(len(stream(1, seg)), 3 * 12 + 2 * 28 + 2 * 29)
        render('ط·”ط', raw, 'M', 2, seg)

    def test_reject_invalid_segments(self):
        for seg in [
            [], [(0, 8, b'x')], [(0, 13, b'xx')], [(0, 1, b'x')], [(0, 4, b'')],
            [(26, 4, b'x'), (0, 4, b'x')], [(0, 4, b'a' * 256)],
        ]:
            with self.assertRaises(ValueError):
                stream(1, seg)

    def test_all_version_level_pairs(self):
        # Byte-mode headers cost 12 or 20 bits. Leave exactly 4 bits to terminate.
        for version in range(1, 41):
            for level, ec in LEVELS.items():
                with self.subTest(version=version, level=level):
                    cap = sum(b.data_count for b in base.rs_blocks(version, ec))
                    raw = b'x' * (cap - (2 if version < 10 else 3))
                    seg = [(0, 4, raw)]
                    self.assertEqual(len(stream(version, seg)), 8 * cap - 4)
                    render(raw.decode(), raw, level, version, seg)


if __name__ == '__main__':
    unittest.main()
