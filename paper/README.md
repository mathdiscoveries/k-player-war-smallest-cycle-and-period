# Programs of the paper

These are the programs of the paper, with the files they read and write. The Lean proofs are in the folder above and do not use them.

| Program | What it does | Named in | Time |
| --- | --- | --- | --- |
| `paper/compute.py` | Hermetic exact replay for Draft 4 of the k-player War manuscript. | Sections 1, 7 | 4 s |
| `paper/figures/make_block_permutation.py` | Generate block permutation Phi figure for k=3 and k=4 (figures/block_permutation.png). | not named in the text | 2 s |
| `paper/figures/make_discovery_architecture.py` | Generate Section 1 Discovery & Proof Architecture schematic (figures/discovery_architecture.png). | not named in the text | 1 s |
| `paper/figures/make_hero_graphic.py` | Generate 1:1 print-scale Page-1 hero graphic (figures/hero_graphic.png). | not named in the text | 1 s |
| `paper/figures/make_k2_census.py` | Generate full-width exhaustive k=2 census figure for n=2..7 (figures/k2_census.png). | not named in the text | 1 s |
| `paper/ouropen_emit.py` | Record computed values for the paper. | not named in the text | used by `compute.py` |

## How to run

Start Python programs with `python3` from the directory containing the program.
The timed programs ran in a fresh copy without their recorded output. They ended without an error and gave the recorded text files here again byte for byte. The `numbers.json` that they gave is the copy here, not the original that Checksums names beside it. Pictures were not compared: they, their file sizes and their checksums depend on the drawing library.
The timed runs used Python 3.11.2.
The Python import scan found matplotlib.

A folder that the paper names is here inside `paper/`: `lean-inputs/` is `paper/lean-inputs/`.

## Copies with changes

Programs supplied with changes:

- `compute.py`: a copy; the checksums that it expects are those of the copies here. SHA-256 of the original: `34df6ccf91991f3564ef681f3bc561b83fe81d58b3587c4a10410460232abead`; of this copy: `add99f929f46b63674313528fde482f71f5065c59bf78e437603f6792a7211eb`.

These files belong to the edition 2027-01-01-v8 of the paper.
<!-- One edition, two numbers: readers count the editions that were published, the folder below is numbered by draft. -->
<!-- edition folder 2027-01-01-v7 -->

## Checksums

`SHA256SUMS` covers the files in this folder and its subfolders except this `README.md` and `SHA256SUMS` itself. Check them here with `shasum -a 256 -c SHA256SUMS`. These files are copies that differ from the originals the paper was built with:

- `lean-inputs/lean-fidelity.json`: the record as the Lean package here holds it. SHA-256 of the original: `786fa385c8c4444d024338cd6b0a18472ebaf6de40e27cc734a8d5fdcf174a8b`; of this copy: `300a3cbffdfae0e0cdba281b5057d5c80f662e6fe64fcd83bfdd8c07d475dee1`.
- `lean-inputs/lean-receipt.json`: the record as the Lean package here holds it. SHA-256 of the original: `6b2a9121d79c49daedae815d6cda3722c23bc0816289f70547d034c4fdf367ee`; of this copy: `1e7a15d3379cb7fcd7cf3b4b7cf768a000d17a072a67b344548681472eaba4f6`.
- `numbers.json`: the name of the file format is neutral and notes of the build are left out. SHA-256 of the original: `c2acdfdec657adada2c27bdba49ecd2660a140b2fd5970af7f038e2c399a8657`; of this copy: `92fa4bb248b41a284208f08cb0a4b2aa62035a316133934cd9a9aa92fd19c36d`.
- `ouropen_emit.py`: internal names in comments and messages are neutral, and the output always goes beside the script. Also, the description explains local file access. SHA-256 of the original: `f5a947a8a647e84e2a21dee47c8337de977d36fbbb3e87255c241f7c8753f99d`; of this copy: `e46084afd6a7709245362cf87a8d4a1d521dc233348d2c63a7a5fe151cdf1d5c`.
