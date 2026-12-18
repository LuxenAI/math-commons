# Smaller QR codes for the same text

The encoder chooses the byte encoding and QR segments. It checks
the final PNG with zxing-cpp 2.3.0 and ZXing JS 0.23.0. It preserves
Unicode text and the selected correction level. The raw bytes can
change. Use a fixed-payload encoder for binary data.

## Run it

Use Python 3.12 and Node 24.22.3 with npm. From the extracted folder
on Linux or macOS, run

```sh
python3 -m pip install --target .deps -r requirements.txt
npm ci --ignore-scripts --no-audit --no-fund
export PYTHONPATH="$PWD/.deps"
python3 text_qr.py 'https://example.com/café/東京駅' url.png --level L --declared --proof url.json
python3 text_proof.py url.json url.png
```

Start with `--declared`. It labels non-Latin-1 Byte data to reduce
guessing by scanners. Omitting it permits smaller symbols in some
cases. One of the extra readers misread 13 of 17 test images with
automatic detection. All eight readers passed 29 images in the
declared test. These were clean image tests. Try the actual devices
you expect to use.

## Results

| Unchanged text | Level | UTF-8 → declared | Grid area saved |
|---|---|---|---:|
| https://example.com/café/東京駅 | L | 29 × 29 → 25 × 25 | 25.68% |
| 新宿駅南口集合 | Q | 29 × 29 → 21 × 21 | 47.56% |
| สวัสดีครับ | Q | 29 × 29 → 21 × 21 | 47.56% |
| Thai book-exchange notice | H | 173 × 173 → 97 × 97 | 68.56% |
| 380 copies of halfwidth ｶ | H | 173 × 173 → 97 × 97 | 68.56% |

The included Thai notice is an original 381-character example.
It fills all 3,080 bits of 20-H. Its UTF-8 control requires 39-H.
The last row is a synthetic limit case using 3,072 bits. The 68.56% area
saving is sharp within the tested model against the smallest
version requiring canonical UTF-8. Area excludes the quiet zone.

## Reading the proof

Each JSON report contains the original text, chosen bytes, segments,
PNG digest and independent lower bounds. Keep it as private as the
message itself. `version_proved` means every smaller version was
ruled out. `bits_proved_in_band` means the plan meets the lower
bound using the same header widths. False means the corresponding
question is unresolved. The proof code excludes U+FEFF.

The lower bound counts six character classes and also prices every
aligned segment using fractional bits until the segment closes. It checks
each inferred Byte encoding locally and across the full message. For
the default route it allows differing reader boundaries under the
lab model. No historical priority is claimed.

In the synthetic repair-L example, placing one Kanji character inside
the preceding Byte segment is enough to make both readers recognize
Shift JIS. This takes 27-L instead of 36-L for the best aligned encoding
without inferred Shift JIS. The bytes in the two PNGs differ.

Run `python3 -m unittest -v test_text_qr` for short regressions and
`python3 check_guess_state.py` for the guessed-encoding checks.
