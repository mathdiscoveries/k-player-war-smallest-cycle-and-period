# The Smallest War Cycle Keeping k >= 2 Players Active Has k(3k-1)/2 Cards

Pure core Lean 4 (`v4.35.0`, zero Mathlib imports) formalization packaged for the Palomar Registry.

- **Author / Maintainer:** Tyler B. Hughes
- **Companion page:** https://mathdiscoveries.org/results/k-player-war-smallest-cycle-and-period
- **Repository:** https://github.com/mathdiscoveries/k-player-war-smallest-cycle-and-period
- **License:** Apache-2.0

## Scope and Coverage

This package formalizes the deterministic k-player War all-active cycling threshold `C(k) = k(3k-1)/2`, the rotating family `R_k`, the exact minimal labeled period `P(k) = lcm(1, ..., 2k-1)`, the complete threshold classification up to seat permutation, and the exact unlabeled and labeled threshold cycle counts `U(k)` and `L(k)` in pure core Lean 4 (zero Mathlib imports; zero `sorry` and zero `native_decide` in `Solution.lean` and the `KPlayerWarSmallestCycleAndPeriod` library outside `Challenge.lean`, which holds the 13 intentional Palomar Comparator `sorry` placeholders; standard axioms `{propext, Classical.choice, Quot.sound}` only).

- **Main results:** 8 of 8 in pure-core Lean 4 (100%).
- **Abstract claims:** 8 of 8 in pure-core Lean 4 (100%).
- **All 13 numbered companion-paper results (8 main + 5 secondary):** 13 of 13 compared at exact statement fidelity in pure-core Lean 4 (100%).
- **Outside this package:** The companion paper's increasing-putback minimum ($k(k+1)/2$) and Barnes-function comparison are separate written proofs outside the decreasing-putback Lean formalization.

### Compared Theorems (`comparator.json` / `Challenge.lean` / `Solution.lean`)

1. `pentagonal_lower_bound` (Thm. 1, exact)
2. `rotating_on_all_active_cycle` (Thm. 2, exact)
3. `rotating_pile_lengths` (Prop. 3, exact)
4. `minimum_deck_size` (Cor. 4, exact)
5. `rotating_minimal_period` (Thm. 5, exact)
6. `lcm_upTo_eq_lcm_upper_half` (Prop. 6, exact)
7. `threshold_cycle_is_rotating` (Thm. 7, exact)
8. `threshold_cycle_minimal_period` (Cor. 8, exact)
9. `threshold_cycle_count` (Thm. 9, exact)
10. `pigeonhole_sorted_sizes` (Prop. 10, exact)
11. `pigeonhole_deck_size` (Cor. 11, exact)
12. `five_card_cycle_without_all_active` (Prop. 12, exact)
13. `three_player_five_card_example` (Prop. 13, exact)

## Build and Verification

```bash
lake build
lake build KPlayerWarSmallestCycleAndPeriod.Verify KPlayerWarSmallestCycleAndPeriod.Sanity
lake comparator --inadvisably-no-sandbox --config comparator.json
```

## Prior Work and Antecedents

- **Michael Z. Spivey**, *"Cycles in War"* (`doi:10.1515/INTEG.2010.102`) — Integers 10 (2010), #G02, 747-764 (read in full). Theorem 3 proves that two-player War cannot cycle with four or fewer cards and that the smallest deck size that can cycle is five, i.e. C(2) = 5; pentagonal_lower_bound (Theorem 1) and minimum_deck_size (Corollary 4) independently prove this k = 2 case, and rotating_on_all_active_cycle (Theorem 2) and rotating_pile_lengths (Proposition 3) cover its k = 2 instance. Lemma 2 (each player holds a category-A card in any cycling distribution) is the two-player protected-card lemma; the k-player protected-maximum-card argument adapts it to k >= 2 players. Section 4 remarks, without proof, that cycling distributions of this kind exist for more than two players; rotating_on_all_active_cycle (Theorem 2) proves one such family for every k >= 2. Jointly with Spivey Theorem 6 and Okwor (2026, Theorems 5.1-5.2), Spivey's results recover the k = 2 instances of threshold_cycle_is_rotating (Theorem 7), threshold_cycle_minimal_period (Corollary 8), and threshold_cycle_count (Theorem 9).
- **Daniel Okwor**, *"Endless Games of War: Counting the Deals That Never End"* (`doi:10.5281/zenodo.23397151`) — Zenodo preprint v4 (2026; read in full). Proves two-player odd-n cycle lengths (Theorem 5.1) and exact odd-n cycle counts (Theorem 5.2, including U(2) = 2 at k = 2, n = 5); rotating_minimal_period, threshold_cycle_is_rotating, threshold_cycle_minimal_period, and threshold_cycle_count independently prove the k = 2, n = 5 special case.
- **Evgeny Lakshtanov and Vera Roshchina**, *"On Finiteness in the Card Game of War"* (`doi:10.4169/amer.math.monthly.119.04.318`) — Amer. Math. Monthly 119 (2012), no. 4, 318-323 (arXiv:1007.1371v3 read in full). Studies finiteness of two-player War under randomized putback order.
- **Christian Rolando**, *"The smallest deck admitting an infinite game of three-player War with three active players"* (`https://doi.org/10.5281/zenodo.24710463`, v3.0.0, 2026-12-01; v2.0.0, 2026-11-29, `https://doi.org/10.5281/zenodo.24662282`; concept DOI `https://doi.org/10.5281/zenodo.24662281`; both versions read in full) — Remark 5 (v2) / Remark 6 (v3) exhibits the same 12-card period-60 ordered piles `((12, 9, 5), (8, 4, 11, 7, 3), (2, 10, 6, 1))` as Section 2.3 of the companion paper; Corollary 2 (v3) independently proves that `n = 12` is the minimum deck size for an unrestricted all-active three-player cycle (the `k = 3` case of `pentagonal_lower_bound` / `minimum_deck_size`), while Theorem 1 proves `n = 20` is the minimum under a round-robin deal.
- **C. Davis**, *"Standard three-player War deals that cycle"* (`https://github.com/1337isnot1337/solved-conjectures/blob/main/results/spivey-multiplayer-war/PROOF.md`, unrefereed note in repository `solved-conjectures`, November 2026; read in full) — Gives a 23-card round-robin three-player deal (pile sizes 8, 8, 7) under decreasing-rank pickup that cycles with period 90, addressing Spivey's Question 5 for `k = 3`; background for the round-robin deal question, which this formalization does not treat.
- **A. Adjei, N. Krishnan, and E. Mossel**, *"Multiplayer Games of War"* (`arXiv:2409.05201`, 2026; `arXiv:2409.05201v4` read in full) — Studies randomized multiplayer War models equivalent to sticky random walks on the simplex; does not treat deterministic fixed-order cycles.
- **Tanya Khovanova and A. Pathak**, *"Combinatorial Aspects of the Card Game War"* (`arXiv:2202.00473`; Australas. J. Combin. 91 (2025), no. 2, 301–325; `arXiv:2202.00473` read in full) — Analyzes terminating two-player single-use War games and their win-loss posets.
- **M. Bhatia, B. Chin, N. Mani, and E. Mossel**, *"When Will (Game) Wars End?"* (`doi:10.1080/00029890.2025.2572283`, `arXiv:2302.03535v2`; Amer. Math. Monthly 133 (2026), no. 1, 35–46; `arXiv:2302.03535v2` read in full, published journal PDF not compared) — Shows expected termination time of order `n^2` for several randomized two-player War variants and lists multiplayer extensions as open.
- **Jonathan Weed**, *"Multinational War is Hard"* (`arXiv:1503.00141v3`, 2015; read in full) — Studies strategic perfect-information multiplayer War with chosen putback orders and proves PSPACE-hardness for forcing a win and PSPACE-completeness for bounded survival.

## Provenance and Review Status

Generated and checked by AI systems. No human mathematician has yet refereed the proof. Independent mechanical Lean checking and automated editorial review are performed through the Palomar submission pipeline.

Note: Checksums printed in the paper or companion dossier identify the audited source files as of that document's build. `READER_CHECKSUMS.json` maps each shipped file whose bytes differ from those digests to the copy supplied here: `reader_sha256` is the digest of the shipped file in this repository, `source_sha256` is the pre-export source digest before reader-copy edits, and `dossier_sha256` records the pre-edit dossier digest for Lean files whose comments changed after the dossier was built while their Lean code stayed identical. Verification receipts and fidelity manifests (`receipt.json`, `fidelity.json`) are reissued on recertification and do not carry `dossier_sha256` entries in `READER_CHECKSUMS.json` (and appear there only when reader-copy sanitization modifies them), so their digests can differ from the printed ones.
