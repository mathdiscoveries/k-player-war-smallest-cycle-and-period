#!/usr/bin/env python3
"""Generate Section 1 Discovery & Proof Architecture schematic (figures/discovery_architecture.png).

Canvas: 7.14in x 3.60in at 300 DPI, placed full-width in figure* (1:1 print scale).
Shows (i) what was found, (ii) how it was found, and (iii) how each part was proved.
All text >= 8.0pt at true print size; theorem/proposition/corollary labels match PDF numbering.
Uses a flat borderless Unsettled tag (never a clickable-looking outlined Open button pill).
"""

from pathlib import Path
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Rectangle

OUT_DIR = Path(__file__).resolve().parent
NAVY = "#1B4F72"
DARK_NAVY = "#163A54"
GOLD = "#D49B1A"
SLATE = "#4A5568"
INK = "#1A1A1A"
TINT = "#EDF3F7"
PANEL = "#F2F4F6"
RULE = "#A6BCCB"
AMBER_BG = "#FDF6E7"

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 8.0,
})


def box(ax, x, y, w, h, fc, ec=None, lw=0.8, radius=0.05):
    if ec is None:
        ax.add_patch(Rectangle((x, y), w, h, facecolor=fc, edgecolor="none"))
    else:
        ax.add_patch(FancyBboxPatch(
            (x, y), w, h, boxstyle=f"round,pad=0.0,rounding_size={radius}",
            facecolor=fc, edgecolor=ec, linewidth=lw,
        ))


def tag(ax, x, y, w, h, label, fc, fg):
    ax.add_patch(Rectangle((x, y), w, h, facecolor=fc, edgecolor="none"))
    ax.text(x + w / 2, y + h / 2, label, ha="center", va="center",
            fontsize=8.0, fontweight="bold", color=fg)


def main():
    W, H = 7.14, 3.60
    fig = plt.figure(figsize=(W, H), dpi=300)
    ax = fig.add_axes([0.0, 0.0, 1.0, 1.0])
    ax.set_xlim(0, W)
    ax.set_ylim(0, H)
    ax.axis("off")

    # Full-width columns in exact inches:
    # Col 1: [0.04, 2.60] (w = 2.56)
    # Gap:   0.18
    # Col 2: [2.78, 4.40] (w = 1.62)
    # Gap:   0.18
    # Col 3: [4.58, 7.10] (w = 2.52)
    c1x, c1w = 0.04, 2.56
    c2x, c2w = 2.78, 1.62
    c3x, c3w = 4.58, 2.52

    for hx, hw, title in [
        (c1x, c1w, "(i) What Was Found"),
        (c2x, c2w, "(ii) How It Was Found"),
        (c3x, c3w, "(iii) How Each Part Was Proved"),
    ]:
        box(ax, hx, H - 0.32, hw, 0.28, DARK_NAVY, ec=None)
        ax.text(hx + 0.08, H - 0.18, title, ha="left", va="center",
                fontsize=8.5, fontweight="bold", color="white")

    # 4 rows, height 0.64, gap 0.08 (y = 2.54, 1.82, 1.10, 0.38)
    rh = 0.64
    row_specs = [
        (2.54, "Pentagonal Minimum (Thm 1, Cor 4)",
         r"$C(k) = k(3k-1)/2$ cards for $k \geq 2$",
         [("Lean 4 Kernel", NAVY, "white", 1.12)],
         "2 of 2 exact\n(0 sorry, standard axioms)"),
        (1.82, "Rotating Family & Period (Thm 2, 5)",
         r"$s \in R_k$; $P(k) = \mathrm{lcm}(1,\dots,2k-1)$" + "\n" + r"Prop 3, 6: lengths & $\mathrm{lcm}$ identity",
         [("Lean 4 Kernel", NAVY, "white", 1.12)],
         "4 of 4 exact\n(place-time recurrence, Rotating.lean)"),
        (1.10, "Threshold Classification & Counts",
         r"Thm 7, Cor 8: $\Theta_k \to R_k$ (sort seats)" + "\n" + r"Thm 9: $U(k), L(k)$ exact counts",
         [("Lean 4 Kernel", NAVY, "white", 1.12)],
         "3 of 3 exact\n(class counts via free seat action)"),
        (0.38, "Survival Bound & All-Active Rule",
         r"Prop 10, Cor 11: $n \geq k(k+1)/2$" + "\n" + "Prop 12, 13: 5-card 2-active cycle",
         [("Lean 4 Kernel", NAVY, "white", 1.12)],
         "4 of 4 exact\n(Prop 12: exactly 2 active, period 6)"),
    ]

    for y, title, desc, pills, detail in row_specs:
        box(ax, c1x, y, c1w, rh, TINT, ec=RULE, lw=0.75)
        ax.text(c1x + 0.08, y + rh - 0.14, title, ha="left", va="center",
                fontsize=8.2, fontweight="bold", color=DARK_NAVY)
        ax.text(c1x + 0.08, y + 0.22, desc, ha="left", va="center",
                fontsize=8.0, color=INK, linespacing=1.22)

        box(ax, c3x, y, c3w, rh, "#FFFFFF", ec=RULE, lw=0.75)
        px = c3x + 0.08
        for lbl, fc, fg, pw in pills:
            tag(ax, px, y + rh - 0.25, pw, 0.20, lbl, fc, fg)
            px += pw + 0.08
        ax.text(c3x + 0.08, y + 0.19, detail, ha="left", va="center",
                fontsize=8.0, color=INK, linespacing=1.18)

        ymid = y + rh / 2
        ax.add_patch(FancyArrowPatch(
            (c1x + c1w + 0.01, ymid), (c2x - 0.01, ymid),
            arrowstyle="-|>", mutation_scale=8, color=SLATE, linewidth=0.75,
        ))
        ax.add_patch(FancyArrowPatch(
            (c2x + c2w + 0.01, ymid), (c3x - 0.01, ymid),
            arrowstyle="-|>", mutation_scale=8, color=NAVY, linewidth=0.80,
        ))

    # Col (ii): 3 discovery stages vertically stacked
    stages = [
        (2.38, 0.80, "1. Exhaustive Census",
         r"$k=2$ ($n \leq 7$), $k=3..6$" + "\n" + r"($n \leq 7$) & $R_3$ ($n=12$)"),
        (1.38, 0.80, "2. Proof Invariants",
         "Protected-max FIFO,\nplace-time recurrence"),
        (0.38, 0.80, "3. Verification Stack",
         "Exact integer replay;\nLean 4: 8/8 main, 13/13"),
    ]
    for y, sh, stitle, sdesc in stages:
        box(ax, c2x, y, c2w, sh, AMBER_BG, ec=GOLD, lw=0.85)
        ax.text(c2x + 0.08, y + sh - 0.16, stitle, ha="left", va="center",
                fontsize=8.2, fontweight="bold", color=DARK_NAVY)
        ax.text(c2x + 0.08, y + 0.27, sdesc, ha="left", va="center",
                fontsize=8.0, color=INK, linespacing=1.22)

    for y_top, y_bot in [(2.38, 2.19), (1.38, 1.19)]:
        ax.add_patch(FancyArrowPatch(
            (c2x + c2w / 2, y_top), (c2x + c2w / 2, y_bot),
            arrowstyle="-|>", mutation_scale=8, color=NAVY, linewidth=0.95,
        ))

    # Flat borderless Unsettled row at bottom (no outlined Open button!)
    box(ax, c1x, 0.03, W - 0.08, 0.29, PANEL, ec=None)
    tag(ax, c1x + 0.07, 0.075, 0.82, 0.20, "Unsettled", "#DFE5EC", SLATE)
    ax.text(c1x + 0.98, 0.175,
            r"Spectrum of $n > C(k)$ admitting cycles ($0$ at $k=2, n=6$) and non-threshold periods for $k \geq 3$.",
            ha="left", va="center", fontsize=8.0, color=INK)

    out_png = OUT_DIR / "discovery_architecture.png"
    fig.savefig(out_png, dpi=300, facecolor="white")
    plt.close(fig)

    receipt = [
        "figure: discovery_architecture.png",
        "canvas_in: 7.14 x 3.60 at 300 DPI (1:1 print scale, min_font_pt=8.0)",
        "main_results: 8 of 8 in pure-core Lean 4 kernel (exact)",
        "all_claims: 13 of 13 in pure-core Lean 4 kernel (exact)",
        "unsettled_row: flat borderless Unsettled tag (no outlined Open button)",
        "row2_lean_route: place-time recurrence (rot_shown_periodic_step, rot_shown_inj, rot_return_iff)",
        "row3_domain: Theta_k canonicalized to R_k by sorting seats",
    ]
    (OUT_DIR / "discovery_architecture.out").write_text("\n".join(receipt) + "\n", encoding="utf-8")
    print("\n".join(receipt))


if __name__ == "__main__":
    main()
