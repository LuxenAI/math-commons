# Replay of the full period-53 catalog audit

At revision `93d75a9e75360223d2afc011c6e287e5576a5be4`, the [catalog verifier](catalog-bundle.py) recovered the four period-53 catalogs and completed all five Python mathematical audit invocations. The archive covered **8,799 cuts and 789,316 recorded words** across the four catalogs, including overlaps. The transport and canonical manifest digests matched the [deposited digests](catalog-bundle.md). The command exited 0 with `mathematical_audits_run` set to `true`.

| Audit | Result on the deposited data |
|---|---|
| Real and proper-subfield coverage | Matched the historical coverage on all 8,799 cuts and all 75 proper-subfield words across the two catalogs. |
| Single-skew coverage | Confirmed the 224,243 shared zero-skew words. The 60,602 distinct single-skew profiles gave zero complementary profiles. |
| Even-winding coverage and mate test | The spectral test retained 280,144 candidates. Zero complementary profiles, zero primitive-zero spectral passes, and zero literal pair witnesses. |
| All-real mate test | 224,243 unordered colorings, 224,000 agreement-profile orbits, zero confirmed complementary alignments. |
| Proper-subfield real mate test | 75 unordered colorings, 75 agreement-profile orbits, zero confirmed complementary alignments. |

The even-winding candidate digest was `dd08eae086cfd2d4f2c3d12951eac356af1f1b72ff20d6ae19356502ae3c7dce`. These checks reconstruct and retest the submitted records. Regenerating the original candidate population is a separate calculation described in the [catalog notes](catalog-bundle.md).

From this directory, run the following to capture the audit output. Its SHA-256 on this replay was `e35ddcf4970490c29a8126551f73daab247c966777d8c76c30f5735777441c0d`.

~~~sh
python3 -IB catalog-bundle.py verify catalog-bundle.zip \
  --sha256 5458a5a632b2ddc9e455d007c591c98b1a34690eda7196f8b6b826ef46e23959 \
  --audit > catalog-audit.log
sha256sum catalog-audit.log
~~~
