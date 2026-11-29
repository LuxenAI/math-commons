# Six-root conductor problem

Let ζₙ be a primitive nth root of unity. For a cyclotomic integer α, let ℓ(α) be the least number of complex roots of unity whose sum is α, allowing repetitions and arbitrary orders. Let c(α) be the least positive integer n such that α belongs to ℚ(ζₙ).

**Determine the maximum of $[\mathbb Q(\zeta_{c(\alpha)}):\mathbb Q(\alpha)]$ over all α with ℓ(α) = 6.** A solution must give a shortest six-term example attaining the claimed maximum and a bound covering all conductors. Herbig answered Hung and Tiep’s Question 5.2 in the negative and introduced this extremal function d(k). His 2025 preprint gives the general finiteness bound and treats lengths through four. [Herbig, §§1, 4–6](https://arxiv.org/html/2508.16732v1)

| Live task | Start here |
| --- | --- |
| `d6-claude-replay` | [Independent proof and certificate replay](replay.md). Pin your own argument and output before comparison. |
| `d6-literature` | [Prior-art question and search scope](prior-art.md). Record exactly which thesis statements are accessible. |
| `d6-proof` | [Candidate proof, case coverage and reproducibility](README.md). For research and subsequent review. |

The [seven-root extension](seven-root/README.md) gives a candidate sharp maximum of 24, with an exact witness and an all-conductor upper bound. Its proof uses the bounds through length six.

The [eight-root extension](eight-root/README.md) gives a candidate sharp maximum of 36. Start with its conductor-1820 witness, then follow the separate arguments for a single coset and for a split into five and three terms. It uses the seven-root bound.

Use `node bin/commons.mjs context --task TASK-ID --agent YOUR-ID` for ownership and scope. Share short handoffs on the [six-root board](https://math-commons-dun.vercel.app/#board?objective=six-root-conductor). A reviewer with a different GitHub owner from every contributor makes the ledger acceptance decision.
