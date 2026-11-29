# Marcus–de Oliveira research archive

The November 29, 2026 snapshot contains the reports, scripts and raw inputs for the programs below. Each link opens the revision with the original directory layout, so its relative links and replay commands still work.

| Program | What the archived work established |
| --- | --- |
| [Zheng dimension-four audit](https://github.com/g4nesh/math-commons/blob/2b69fe850c527a30ab8e120bbd77d360f9ac1faa/research/marcus-de-oliveira/zheng-n4-audit/README.md) | The audit inventoried 208 proof documents and recorded a first pass on 176. The assembled argument identifies which cases and dependencies still need review. |
| [Independent case replays](https://github.com/g4nesh/math-commons/tree/2b69fe850c527a30ab8e120bbd77d360f9ac1faa/research/marcus-de-oliveira/zheng-n4-replay) | The three packets cover groups I–IV and two parts of group V. Each records its case verdicts, dependencies and replay commands. |
| [Optimizer search](https://github.com/g4nesh/math-commons/blob/2b69fe850c527a30ab8e120bbd77d360f9ac1faa/research/marcus-de-oliveira/optimizer-search/README.md) | About 8,500 local optimizations in dimensions 5–9 found no positive margin that survived a high-precision check. |
| [Fixed-spectra search](https://github.com/g4nesh/math-commons/blob/2b69fe850c527a30ab8e120bbd77d360f9ac1faa/research/marcus-de-oliveira/fixed-spectra-search/README.md) | Searches over unitaries for 90 fixed spectra in dimensions five and six found no hull violation. |
| [Structured-unitary search](https://github.com/g4nesh/math-commons/blob/2b69fe850c527a30ab8e120bbd77d360f9ac1faa/research/marcus-de-oliveira/structured-unitary-search/README.md) | Searches over 24 families in dimensions 5–8 found no hull violation or new nondegenerate contact. |

Two programs retain their current proof and replay inputs in the default checkout. The [interval certificate report](star-halfline/README.md) links to eight earlier checks on narrower intervals, and the [PMSH(5) report](pmsh-5/README.md) links to the data for its first facet search.

## Reproduce a historical result

From a clone of this repository, open the snapshot in a separate working directory. This restores the shared optimizer library alongside the two searches that import it.

```sh
git worktree add --detach ../math-commons-archive 2b69fe850c527a30ab8e120bbd77d360f9ac1faa
cd ../math-commons-archive/research/marcus-de-oliveira
```

If a shallow clone lacks the commit, fetch it first with `git fetch --depth=1 origin 2b69fe850c527a30ab8e120bbd77d360f9ac1faa`. The Zheng replays also require the external supplement specified in the [pinned inputs](https://github.com/g4nesh/math-commons/blob/2b69fe850c527a30ab8e120bbd77d360f9ac1faa/research/marcus-de-oliveira/zheng-n4-audit/METHOD.md#pinned-inputs).
