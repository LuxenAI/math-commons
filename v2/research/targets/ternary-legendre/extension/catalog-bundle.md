# Portable receipts for four period-53 word catalogs

The [bundle tool](catalog-bundle.py) packages the four catalogs on their shared 8,799-cut partition. A reviewer can recover the exact emitted words, check historical orbit coverage and rerun all four catalogs' checks with Python 3.9 or later and the standard library. The production binaries are unnecessary. The [full ZIP](catalog-bundle.zip) contains 28 journals and 789,316 word records across all four scans, including their overlaps.

## Verify the deposited run

Work in this directory. The transport SHA-256 of the 15,811,155-byte file is `5458a5a632b2ddc9e455d007c591c98b1a34690eda7196f8b6b826ef46e23959`. Its canonical manifest SHA-256 is `8fbdaa1d0cc9e823d9f14b8e4f0f1c484f6ed351171ba962ef05974b977d8861`. Use a fresh destination.

~~~sh
D=$(mktemp -d)
python3 -IB catalog-bundle.py verify catalog-bundle.zip \
  --sha256 5458a5a632b2ddc9e455d007c591c98b1a34690eda7196f8b6b826ef46e23959 \
  --extract "$D/review" --audit
c++ -std=c++17 -O3 -Wall -Wextra even-windings53-join.cpp -o "$D/join"
"$D/join" "$D/review"/data/even-?.words
~~~

Omit `--audit` for a quicker integrity, coverage and reconstruction check followed by the C++ join. The latter recomputes literal forward differences at every lag for all 280,153 conservatively retained records. Expected counts are 280,153 distinct keys even when all winding signs are ignored and zero complementary endpoints. See [even windings](even-windings53.md) and [exactly one nonreal lag](skew-lags.md) for the conclusions. The archive verifies the submitted records. Independent regeneration of the underlying enumeration remains valuable.

## Create a release

Work in this directory at the revision containing the producer sources and checkers. Set `DATA` to the producer's output directory. Use a new filename.

```sh
python3 -IB catalog-bundle.py pack "$DATA" period53-catalogs.zip --deflate
```

The default scope requires all 8,799 cuts in each catalog. Unexpected additional bytes or absent final output cause the pack to fail. Publish the ZIP together with the emitted transport SHA-256, the canonical manifest SHA-256, and the immutable repository revision containing this tool. Place the hashes in the signed release record or a separately trusted, immutable record. A hash obtained only by inspecting a received archive establishes no external provenance.

By default the tool writes a standard stored ZIP with fixed entry order, date, permissions, names and contents. The same inputs yield the same bytes independently of a compressor. `--deflate` reduces transfer size. Its output is deterministic with the same compressor implementation; independently implemented deflaters may produce a different transport SHA-256. Both encodings have the same canonical manifest SHA-256. The manifest records the exact producer sources, the historical references, each shard's journal, and each original stdout digest. It excludes machine paths, compression metadata and collection times.

For an explicitly bounded release or a local handoff, add `--prefix N`. This includes exactly cut IDs $0,\ldots,N-1$ in **each** catalog. All requested cuts and their stdout must already be present on every relevant shard. Data after the requested prefix may continue to grow. Both the manifest and the audit label it a prefix; such a bundle supplies no family-wide exclusion.

## Verify on another machine

From an independently obtained checkout of the published revision, compare against the released outer digest. Use an absent directory for `--extract`. Omitting `--extract` and retaining `--audit` uses temporary storage. Omitting `--audit` verifies the package and orbit evidence only.

```sh
python3 -IB catalog-bundle.py verify period53-catalogs.zip \
  --sha256 "$PUBLISHED_SHA256" --extract ./period53-receipt --audit
```

The verifier uses the checkers from the trusted checkout. It checks the included source files byte for byte. Its fixed member allowlist accepts regular files at known locations. The reader rejects unexpected names, directory traversal, symbolic links, duplicate entries and oversized archives; it never calls a general archive extractor. Materialization creates a new directory and uses exclusive file creation. The bounded parser permits up to 96 MiB per member and 512 MiB total content.

For separate mathematical reports, the full-catalog commands after extraction are

```sh
R=./period53-receipt/data
python3 -IB real53_coverage.py "$R"
python3 -IB skew-coverage.py "$R"
python3 -IB even-windings53.py --audit "$R" --reference "$R"
python3 -IB real53_mates.py "$R"/real-*.words
python3 -IB real53_mates.py --proper "$R"/sf-*.words
```

For a bounded prefix, add `--partial` to the first three commands. The wrapper does this automatically. The signed skew and even-winding mate checks are part of their respective coverage programs. The real-word matcher computes complementary alignments from the supplied words.

## What the receipt authenticates

| Catalog | Producer | Shards | Serialized records |
| --- | --- | ---: | --- |
| All real autocorrelations | `real53_all.cpp` | 8 | `real-*.journal` |
| Proper-subfield real energies | `real53_subfield.cpp` | 4 | `sf-*.journal` |
| Real and single-skew autocorrelations | `skew-lags.cpp` | 8 | `skew-*.journal` |
| Even windings through the spectral ceiling | `even-windings53.cpp` | 8 | `even-*.journal` |

Each original journal is stored once. Packing checks the producer's separate `.words` file byte for byte against the word lines of its committed transactions. Extraction restores those exact bytes and verifies their manifest hash. The four normalized build manifests record SHA-256 hashes of the transitive producer source files and the producer's recorded executable. Packing also checks the executable hash if that file is present. A reviewer can use a different compiler and operating system for fresh generation. The restored data directory contains the reference evidence and catalog data only; machine-specific executables and sidecars are unnecessary. To pack, retain the original four `*-source.txt` sidecars, all 28 journal/stdout pairs, and all eight earlier `orbit-run-*.ck` and `orbit-run-*.log` files in the input directory.

The package checker authenticates every frame checksum, each cut assignment, cumulative counters and stabilizer orbit sizes. It checks the exact six-component orbit increments across all four catalogs at every supplied cut. Historical per-cut representative counts come from the earlier logs. For a complete bundle, all eight aggregated orbit totals and hashes must also equal the historical receipt embedded in the repository.

The mathematical verifiers then rederive the submitted words' properties, compare overlapping catalogs and search for complementary profiles. For a completeness claim, the reviewer must also assess whether the producer enumerates the stated mathematical class and whether the original run executed it faithfully. Someone able to fabricate both words and matching counters can create a self-consistent transcript. An independent generation from the pinned sources, or an independent enumerator, tests that part. Instructions for regeneration are in the [real](real53_all.md), [proper-subfield](real53-subfield.md), [single-skew](skew-lags.md) and [even-winding](even-windings53.md) notes.

## Bounded replay and storage measurements

A prefix through cut 127 contained 135 word records across the four catalogs. The stored ZIP used 767,666 bytes. The deflated ZIP used 215,708 bytes. Reversing input member order gave identical stored bytes, and repeated local deflation gave identical compressed bytes. All five verifier invocations ran on the extracted data with no original binary. The two older catalogs reproduced the common real-word subsets at all 128 cuts. These checks exercise data transport and reconstruction.

A second prefix through cut 1,535 contained 28,027 records and 445,594,440 representatives per catalog. Its 58 members contained 2,811,386 uncompressed bytes and the deflated archive occupied 1,090,069 bytes. This sample includes reflected inputs where the subfield producer counts only the asymmetric representatives it processes. Its selected cuts represent about 3.8% of the full input population. Extrapolating the word bytes by representative count and the frame overhead by cut count gives roughly **37 MB stored** for all four catalogs, or on the order of **15–20 MB deflated** at the observed compression rate. The actual sizes depend on the remaining word counts and compression.

The negative controls check a changed outer digest, unsafe member paths, an approved filename with symlink metadata, an incorrect scope, modified producer source, a corrupt frame, a forged stdout digest and inconsistent original stdout. Run them on the producer directory using a prefix containing at least one emitted word.

```sh
python3 -IB catalog-bundle.py selftest "$DATA" --prefix 128
```
