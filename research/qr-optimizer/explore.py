"""Verify four transport labels and a lower bound independent of reader charsets.

Assume one Model 2 symbol with raw bytes equal to the concatenation of the
numeric and alphanumeric ASCII, byte payloads, Kanji Shift-JIS pairs and
subset-1 Hanzi pairs. Exclude FNC1 transformations and structured append.
All ECIs are free in the bound. Character decoding can be arbitrary.

The optional --scan probes additional one- and two-byte mappings. Its
negative results concern the pinned readers and tested batches only.
"""
import argparse
import json
import subprocess

# The halfwidth katakana, including the separate dakuten, are intentional.
# Each pair of symbols has exactly the same text, bytes and correction level.
LABELS = (
    ('L', '東京駅ﾊﾞｽ乗車案内', '938c8b9e8977cadebd8fe68ed488c493e0', 148),
    ('M', '東京駅ﾀｸｼｰ乗場', '938c8b9e8977c0b8bcb08fe68fea', 124),
    ('Q', '渋谷駅ﾊﾞｽ停', '8f61924a8977cadebd92e2', 100),
    ('H', 'ｺｲﾝﾛｯｶｰ', 'bab2dddbafb6b0', 68),
)
ALNUM = b'0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ $%*+-./:'


def potential(raw):
    """Lower bounds for all raw prefixes. No character mapping tables used.

    At i, relax every interval i..j starting a segment, charging the smallest
    header width across all versions. Ignore count overflow and allow any
    trail byte for Kanji or Hanzi and any Hanzi lead >= A1. A real segment
    thus costs at least p[j] - p[i]. Summing over its symbol telescopes to
    p[n] - p[0]. This even allows boundaries inside Unicode characters.
    """
    p = [0] + [float('inf')] * len(raw)
    for i in range(len(raw)):
        digits = alnum = kanji = hanzi = True
        for j in range(i + 1, len(raw) + 1):
            b, n = raw[j - 1], j - i
            digits &= 48 <= b <= 57
            alnum &= b in ALNUM
            if n % 2 == 1:
                kanji &= 0x81 <= b <= 0x9f or 0xe0 <= b <= 0xeb
                hanzi &= b >= 0xa1
            cost = 12 + 8 * n
            if digits:
                cost = min(cost, 14 + (10 * n + 2) // 3)
            if alnum:
                cost = min(cost, 13 + (11 * n + 1) // 2)
            if n % 2 == 0 and (kanji or hanzi):
                cost = min(cost, (12 if kanji else 16) + 13 * (n // 2))
            p[j] = min(p[j], p[i] + cost)
    return p


def labels():
    from optimize import certify, capacity

    for level, text, hex_data, bits in LABELS:
        raw = bytes.fromhex(hex_data)
        assert text.encode('shift_jis') == raw
        assert potential(raw)[-1] == bits == 12 + 8 * len(raw)
        assert bits <= capacity(1, level) < bits + 12 <= capacity(2, level)
        for expanded in (False, True):
            version, plan, _ = certify(text, raw, level, expanded)
            assert version == (1 if expanded else 2)
            assert plan.segments == ((0 if expanded else 20, 4, raw),)
            assert plan.bits == bits + (0 if expanded else 12)
        print(f'{level} {text}   {bits + 12} -> {bits} bits   v2 -> v1   floor {bits}')


# Probe the actual ECI names passed to Node by the pinned ZXing JS decoder.
# Exclude aliases for Latin-1 and ECI 26, whose UTF-8 encoding is unique.
PROBE = r"""
const E = require('@zxing/library/cjs/core/common/CharacterSetECI').default;
const rows = {}, unsupported = [];
for (let e = 2; e <= 30; e++) {
  if (e === 26) continue;
  let name, dec;
  try { name = E.getCharacterSetECIByValue(e).getName(); }
  catch { continue; }
  try { dec = new TextDecoder(name, {fatal: true}); }
  catch { unsupported.push(e); continue; }
  const row = rows[e] = [];
  function add(buf) {
    let s;
    try { s = dec.decode(buf); } catch { return; }
    if ([...s].length === 1) row.push([s, buf.toString('hex')]);
  }
  for (let i = 128; i < 256; i++) add(Buffer.from([i]));
  if ([20, 28, 29].includes(e)) {
    for (let i = 0x8000; i <= 0xffff; i++) add(Buffer.from([i >> 8, i & 255]));
  }
}
process.stdout.write(JSON.stringify([rows, unsupported]));
"""


def scan():
    from audit import cpp
    from mappings import clean, reversible, units

    rows, unsupported = json.loads(subprocess.check_output(['node', '-e', PROBE]))
    assert unsupported == [2, 25, 30]
    print('Node rejects the ZXing byte-mode aliases for ECI', unsupported)
    for key, row in rows.items():
        e = int(key)
        extra = [(c, x) for c, h in row if clean(c)
                 and (x := bytes.fromhex(h)) != units(c).get(e)]
        # ECI 27 means ASCII. Both readers also tolerate 96 high bytes
        # matching ECI 3 exactly. These are out of scope and save no bits.
        if e == 27:
            duplicate = [(c, x) for c, x in extra if x == units(c).get(3)]
            assert len(duplicate) == 96 and not cpp(27, 4, duplicate)
            extra = [(c, x) for c, x in extra if x != units(c).get(3)]
            print('ECI 27   excluded non-ASCII aliases of ECI 3', len(duplicate))
        if not extra:
            continue
        checked = 0
        # Uniform token lengths avoid combining a lone lead and the next pair.
        for width in (1, 2):
            pairs = [v for v in extra if len(v[1]) == width]
            for i in range(0, len(pairs), 1400):
                batch = pairs[i:i + 1400]
                checked += len(cpp(e, 4, batch))
        print(f'ECI {e}   JS extra units {len(extra)}   C++ mismatches {checked}')
        assert checked == len(extra)

    # ECI 30 is still usable with native modes. Test the entire current
    # reversible Kanji table, independently of Python EUC-KR mappings.
    pairs = [(c, x) for i in range(65536)
             if (x := reversible(c := chr(i))) and len(x) == 2]
    bad = sum(len(cpp(30, 8, pairs[i:i + 1400])) for i in range(0, len(pairs), 1400))
    print(f'ECI 30   Kanji units {len(pairs)}   C++ mismatches {bad}')
    assert bad == len(pairs) == 6872


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--scan', action='store_true', help='also probe decoder extensions')
    args = parser.parse_args()
    labels()
    if args.scan:
        scan()
