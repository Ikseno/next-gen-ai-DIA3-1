# TD2 / reviews — cross-review between pairs

Each pair's work is reviewed by the two other pairs, with **at least two reviewers per review**, who read the code, re-run it and check the figures against the TD 1 traces:

| Reviewed pair → | A (vote) | B (wrong consensus) | C (routing rule) |
|---|---|---|---|
| reviewed by A | — | [`../B-consensus/review-B-by-A.md`](../B-consensus/review-B-by-A.md) | [`../C-routing/review-C-by-A.md`](../C-routing/review-C-by-A.md) |
| reviewed by B | [`../A-quorum/review-A-by-B.md`](../A-quorum/review-A-by-B.md) | — | [`../C-routing/review-C-by-B.md`](../C-routing/review-C-by-B.md) |
| reviewed by C | [`../A-quorum/review-A-by-C.md`](../A-quorum/review-A-by-C.md) | [`../B-consensus/review-B-by-C.md`](../B-consensus/review-B-by-C.md) | — |

Pairs: **A** Alexandre, Maya (`vote_k_sur_n`, 2-of-3 vs 3-of-5) · **B** Yasmine, Marc, Mohamed (wrong consensus C08 and C09) · **C** Dorian, Raphaël (routing rule, simulator).

Each review states: reviewers, files reviewed, what was re-run and its result, what is correct, issues found (with file and line or cell), questions to the authors, and the authors' answer.
