# Lean receipt inputs for compute.py

`compute.py` runs in a sandbox that allows reads only inside the paper
directory (no `../` paths). These six files are byte-identical copies of
the committed Lean receipt files of the finding.

| Copy | Source under `findings/k-player-war-smallest-cycle-and-period/lean/` | SHA-256 (pinned in `compute.py`) |
|---|---|---|
| `lean-receipt.json` | `KPlayerWarSmallestCycleAndPeriod/receipt.json` | `6b2a9121d79c49daedae815d6cda3722c23bc0816289f70547d034c4fdf367ee` |
| `lean-fidelity.json` | `KPlayerWarSmallestCycleAndPeriod/fidelity.json` | `786fa385c8c4444d024338cd6b0a18472ebaf6de40e27cc734a8d5fdcf174a8b` |
| `lean-axioms.txt` | `KPlayerWarSmallestCycleAndPeriod/axioms.out` | `baa593e263f0a088cdd42e442c95213fca38724b7cfbe625290c6e08704c1574` |
| `Verify.lean.txt` | `KPlayerWarSmallestCycleAndPeriod/Verify.lean` | `94f30a600b2a263e67e0dd9dad382a5424cb4c6f8bac8c9b292a274a8efe193d` |
| `Sanity.lean.txt` | `KPlayerWarSmallestCycleAndPeriod/Sanity.lean` | `470dc3f2e333bd38c8e9c6c03ffac5424b7d704be41ba39b137a538f2d28aed1` |
| `lean-toolchain.txt` | `lean-toolchain` | `ca5f1f601d34c49079e38d7e7041eb0f2a9c227fbc1df0f404820069a052330c` |

## What `compute.py` verifies

- Every one of the six copies against the SHA-256 digest pinned in
  `compute.py` (`PINNED_SHA256`), independently of the fields inside the copied
  receipt; any edit to a copy fails the build.
- Consistency of the copies with each other: receipt status `PASS`, the axiom
  output digest and the `Verify.lean` and `Sanity.lean` digests recorded in the
  receipt, and the shared `sources_sha256` of the receipt and the fidelity
  record.
- The axiom output itself: one `#print axioms` entry per `Verify.lean`
  declaration, and only `propext`, `Quot.sound` and `Classical.choice`.
- The sanity counts, by parsing `Sanity.lean.txt` directly: theorems named
  `*_nonvacuous` are non-vacuity witnesses (each must name a verified
  declaration), theorems with a `not_` name component are planted-mutant
  (negative) tests, and the rest are affirmative tests. The parsed counts must
  equal the receipt's counts, and the parsed counts are the ones printed.
- The coverage counts (main and total exact claims), the blind audit verdict
  and the footgun sign-off count, read from the pinned fidelity record.
- The checker archive ships reader copies of `lean-receipt.json` and
  `lean-fidelity.json` with reviewer metadata removed and their pins updated.
  There the auditor rows, the flagged-footgun list and the comment-only
  certification record are absent, so `compute.py` checks the receipt's
  strict fidelity summary, the justified sign-offs and the pinned base source
  digest (`LEAN_BASE_SOURCES_SHA256`) instead.

## What `compute.py` does not verify

It does not run Lean. The kernel check of the proofs (a `lake build` of the
library, `#print axioms` for every audited public declaration, the source-hash
binding) is the outer Lean build check, whose receipt these files copy.

Refresh: copy the six files again after any Lean receipt change and update
`PINNED_SHA256` in `compute.py`; until then `compute.py` fails closed.
