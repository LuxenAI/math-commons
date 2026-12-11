# Working on one unresolved four-edit template

Choose one label from the [remaining-template export](four-frontier-coverage.md) and record its length, shape, phases and intended receipt path in the shared assignment. The shape fixes positions up to affine equivalence. The phase string fixes all four ordered changes. Separate contributors can use distinct labels without repeating the same exact search.

From the extension directory on Linux or macOS:

~~~sh
c++ -O3 -std=c++17 four-frontier-join.cpp -o /tmp/tlp-four-join
python3 -IB four-frontier-coverage.py --p 53 --export /tmp/four-edit-53-open.json
python3 -IB four-frontier-worker.py /tmp/tlp-four-join 53 0.1.10.13 0032 --output /tmp/four-edit-example.json
python3 -IB four-frontier-worker.py /tmp/tlp-four-join 53 0.1.10.13 0032 --output /tmp/four-edit-example.json --replay
~~~

The sample label illustrates the syntax. Select an unclaimed label from the current export before running production. The worker runs one solver process at a time. It uses rank estimates to choose a partition and pins an extra free digit when a partition exceeds the limits. It searches all three digit values before certifying the parent branch. A memory-cap error triggers further subdivision; other solver errors propagate.

The output path has a checksum-protected companion ending in `.work.json`. Each completed leaf and chosen subdivision is saved atomically. If interrupted, repeat the same command with the same executable to resume. An incomplete leaf is recomputed from its start. Concurrent writers to one path are rejected by an operating-system lock. The final JSON contains a complete exclusion tree or explicit ternary word strings that pass an independent integer check. The separate replay uses the published partition masks and re-executes each exclusion leaf. A passing witness is checked directly from both strings at every lag.

For a brief positive control, substitute length 5, shape `0123` and phases `0143`. Its words are `02112` and `11202`. For a checkpoint/subdivision control, use length 11, shape `0123`, phases `0033` and add `--max-left 2 --max-right 2`. Publish a completed JSON and its replay output through the assigned research workflow. Keep the local lock and in-progress checkpoint out of the published receipt.
