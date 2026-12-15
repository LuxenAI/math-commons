# Exact retrieval URLs for the primary sources

These are the URLs behind `primary-quotes.md`. That file is pinned by hash in MANUSCRIPT.md §8, so it is not edited. Both objects are in arXiv's public bulk-data bucket on Google Cloud Storage. They were retrieved on 2026-12-15 with plain `curl`, and both returned HTTP 200.

| paper | URL | bytes | sha256 |
|---|---|---|---|
| Brenti, arXiv:2410.09897v1 | https://storage.googleapis.com/arxiv-dataset/arxiv/arxiv/pdf/2410/2410.09897v1.pdf | 254,982 | b2057e1d98f5d0c0c89816bf9d63276e23f99c05fabb21f069f77583861db10b |
| Mao, arXiv:2608.29224v1 | https://storage.googleapis.com/arxiv-dataset/arxiv/arxiv/pdf/2608/2608.29224v1.pdf | 342,410 | 737c884ecdde26c39d18d974a2904a6c68bd36ca273b4065590f056cf2e62e2f |

Locations of the quotes:
- Brenti: printed page 10, §2. The TP definition is on page 9. Conjecture 2.12 and 2.13 and reference [25] are in the reference list.
- Mao: Theorem 1.1 and Remark 1.2 are in §1. Theorem 2.5 is in §2.1. Theorem 4.1 is in §4.
