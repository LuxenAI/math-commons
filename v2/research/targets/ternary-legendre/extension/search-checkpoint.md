# Resuming the period-53 and period-59 searches

Start from the [current questions](../frontier.md). Use a checkout of the research branch and a persistent directory outside it. All commands here run in `v2/research/targets/ternary-legendre/extension`. Keep the same working directory across restarts. Review any new positive word by counting all three differences at every directed shift. Coverage below records completed work only.

## Restore and check inputs

The [compressed checkpoint](search-checkpoint.json.gz) has SHA-256 `240cda39c4b27103263b3d6d2eb98d6865ceee478413640e4b27433aed4d3dec`. It contains text records, no executables. The [reader](search-checkpoint.py) checks the digest and producer sources, regenerates both Fourier packets from their rows and restores the saved cuts. Repeating a restore checks existing bytes without replacing a divergent file. Use a clean output location for a different revision. Completed records can be independently replayed against the original mathematical constraints.

~~~sh
R="$HOME/ternary-legendre-progress"
mkdir -p "$R/bin"
python3 -IB search-checkpoint.py restore "$R"
python3 -IB search-checkpoint.py fixed "$R"
python3 -IB search-checkpoint.py units "$R"
for stem in asymmetric59-lift fixed-row-batch binary-unitary-filter affine-one-quarter
do
  c++ -O3 -std=c++17 "$stem.cpp" -o "$R/bin/$stem" || exit 1
done
~~~

Use one writer per job. For the three searches below the optional `--shard 0/2` and `--shard 1/2` partition the full job indices, including after restarts. Keep both indices on a common output tree. The other two searches have their own partition conventions. Choose concurrent jobs to fit the machine's CPU and memory.

## Five search queues

1. **Four edits at 59.** [Build, resume, and merge the modulo-four receipts](four-frontier-mod4.md#continuing-the-period-59-search). The [completed union](four-frontier-coverage.md) now excludes all 5,264 templates. To regenerate the final 520, use their original baseline and solver revision.
2. **Three conjugated edits on a progression.** [Rebuild the three controls](conjugate-three-ap.md). The mixed orientations and all 32 triangle shards are complete at both 53 and 59. Check the tracked receipt with `python3 -IB conjugate-three-ap.py --triangles conjugate-three-triangles.txt --require-complete`.
3. **Primitive-zero differences at 59.** The archive contains 10,092 completed tasks, covering orbits 0 through 5 and 1,190 tasks in orbit 6. Regenerate packets for the six complete orbits, continue 6 and 7, then write a new *separate* [full receipt](asymmetric59-lift.md).

~~~sh
python3 -IB asymmetric59-receipt.py "$R/asym59-frontier.json" "$R/asym59-exact" \
  --compare asymmetric59-results.json --packets
python3 -IB asymmetric59-sweep.py "$R/bin/asymmetric59-lift" "$R/asym59-frontier.json" \
  "$R/asym59-exact" --orbits 6 7
python3 -IB asymmetric59-receipt.py "$R/asym59-frontier.json" "$R/asym59-exact" \
  --packets --write "$R/asymmetric59-results.json"
~~~

4. **Arbitrary mates of six-lag first rows at 59.** Both fixed-row groups have 45 of 60 cuts, leaving 30. Check the [physical-mask receipts](one-split-six.md) after completion. A partial audit checks saved masks but supplies no exclusion for missing cuts.

~~~sh
python3 -IB fixed-row-batch.py controls "$R/bin/fixed-row-batch"
for g in 59-1-0 59-2-0
do
  python3 -IB fixed-row-batch.py audit "$R/single-batch59" "$g" --slices 3 --partial
done
python3 -IB search-checkpoint.py fixed "$R" --binary "$R/bin/fixed-row-batch"
python3 -IB fixed-row-evidence.py pack "$R/single-batch59" "$R/physical59.json.gz" \
  --slices 3 --complete --summary "$R/physical59.json"
python3 -IB fixed-row-evidence.py replay "$R/physical59.json.gz" --complete
~~~

5. **Sparse unitary quotient at 53.** The [unit argument](even-windings53.md#consequences-over-the-four-element-field) forces a unitary quotient over the four-element field. Its support has odd size since the constant coefficient of its Hermitian autocorrelation is 1. A uniquely represented nonzero difference of support sites is impossible since it would contribute a single nonzero phase. The [enumerator](binary-unitary-filter.cpp) uses these constraints after centering and anchoring. The archive has all 35 cuts for odd weights 3 through 11, five of 13 cuts at weight 13, and 20 control cuts at 7 and 11. Use `python3 -IB search-checkpoint.py units "$R" --binary "$R/bin/binary-unitary-filter"`. The [support-count audit](binary-unitary-audit.md) derives each cut size and checks the small-period totals by direct cyclic multiplication. All eight transferred cuts have since finished. The [complete census and replay](binary-unitary-53-census.md) combine the baseline with the continuation receipt.

## Further material

* The [one-edit calculation](affine-one-quarter.cpp) concerns a relative multiplier whose square is minus one at 53. All 128 raw cuts for 2, 4, 6 and 8 adjacent splits are in `$R/quarter-one`. Regenerate one via `"$R/bin/affine-one-quarter" 53 2 0 32`. The [quartet reduction and period-17 control](affine-one-quarter-reduction.md) complete the one-edit exclusion for multipliers 23 and 30. Other multipliers remain outside this calculation.
* The four-run [anchor](four-run-masks.cpp) and [word](four-run-pilot.cpp) pilots have their raw data in `$R/four-run`. Build both with C++17. Feed the second program the contents of `grid59`, then one anchor mask per line from column three of `four-masks.txt` for the requested period and size. Arguments `59 19 4` produced `pilot59a` and `59 20 2` produced `pilot59b`. These candidate lists require a mate search. The [completed majority bound](run-equality59.md) is separate.
* The [four full period-53 catalogs](catalog-bundle.md) and the [run-equality receipts](run-equality59.md) already have separate archives. They do not require the interrupted-search checkpoint.

To retain a later snapshot, pause new submissions at cut boundaries and run `python3 -IB search-checkpoint.py pack "$R" "$R/next.json.gz"` with an unused output name. Verify it with `restore` in a fresh directory using `--archive "$R/next.json.gz"`. The four-edit and triangle queues have separate receipts and must be saved separately. Commit checked increments on the research branch with their source pins, scope, outstanding cases and links. Keep independent review separate from computational replay.
