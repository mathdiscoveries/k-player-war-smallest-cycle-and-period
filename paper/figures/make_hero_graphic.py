#!/usr/bin/env python3
"""Generate 1:1 print-scale Page-1 hero graphic (figures/hero_graphic.png).

Canvas: 5.96in x 1.44in (aspect 4.14:1) at 300 DPI, placed at width=0.88\\linewidth
(= 5.96in, exact 1:1 print scale, 300 ppi in PDF).
All labels >= 8.5pt at true print size. Exact integer War simulation and exact lcm.
"""

import math
from pathlib import Path
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

OUT_DIR = Path(__file__).resolve().parent
NAVY = "#1B4F72"
DARK_NAVY = "#163A54"
GOLD = "#D49B1A"
GREEN = "#1E6B45"
SLATE = "#4A5568"
INK = "#1A1A1A"
GRID = "#E2E8F0"
AHEAD = "#CBD5E1"
FOLLOW = "#B8D4E8"
PLACE_BG = [NAVY, GOLD, GREEN]
PLACE_FG = ["#FFFFFF", "#1A1A1A", "#FFFFFF"]

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 8.5,
    "axes.edgecolor": SLATE,
    "axes.labelcolor": INK,
    "xtick.color": SLATE,
    "ytick.color": SLATE,
})


def pentagonal(k):
    q, r = divmod(k * (3 * k - 1), 2)
    assert r == 0
    return q


def period(k):
    return math.lcm(*range(1, 2 * k))


def place_layout(k):
    whole = list(range(k))
    return [whole] + [list(range(i, k)) + whole for i in range(1, k)]


def place_bands(k):
    bands, top = [], pentagonal(k)
    for j in range(k):
        bands.append(list(range(top, top - (k + j), -1)))
        top -= k + j
    return bands


def rotating_state(k):
    feed = [iter(b) for b in place_bands(k)]
    return tuple(tuple(next(feed[j]) for j in seat) for seat in place_layout(k))


def war_step(state):
    active = [i for i, p in enumerate(state) if p]
    if len(active) < 2:
        return state
    shown = [state[i][0] for i in active]
    winner = active[shown.index(max(shown))]
    trick = tuple(sorted(shown, reverse=True))
    out = [p[1:] for p in state]
    out[winner] = out[winner] + trick
    return tuple(out)


def draw_panel_a(ax):
    """Rotating queue at k=3, n=12 across t=0 and t=1."""
    k = 3
    s0 = rotating_state(k)
    s1 = war_step(s0)
    place = {}
    for pile, places in zip(s0, place_layout(k)):
        for c, j in zip(pile, places):
            place[c] = j

    for col, (t, st) in enumerate([(0, s0), (1, s1)]):
        x0 = col * 7.60
        shown = [p[0] for p in st]
        winner = shown.index(max(shown))
        ax.text(x0, 3.12, f"t={t} (P{winner} wins)", ha="left", va="bottom",
                fontsize=8.5, fontweight="bold", color=INK)
        for seat, pile in enumerate(st):
            y = 2 - seat
            if col == 0:
                ax.text(x0 - 0.30, y + 0.40, f"P{seat}", ha="right", va="center",
                        fontsize=8.5, color=SLATE)
            for idx, card in enumerate(pile):
                j = place[card]
                is_front = idx == 0
                ax.add_patch(Rectangle(
                    (x0 + idx * 1.12, y + 0.04), 1.02, 0.74,
                    facecolor=PLACE_BG[j],
                    edgecolor=INK if is_front else "white",
                    linewidth=1.3 if is_front else 0.7,
                ))
                ax.text(x0 + idx * 1.12 + 0.51, y + 0.41, str(card),
                        ha="center", va="center", fontsize=8.5,
                        color=PLACE_FG[j], fontweight="bold" if is_front else "normal")
            if seat == winner:
                ax.text(x0 + len(pile) * 1.12 + 0.14, y + 0.41, "*",
                        ha="left", va="center", fontsize=9.8, fontweight="bold",
                        color=DARK_NAVY)

    # Place legend
    for j in range(3):
        lx = j * 4.95
        ax.add_patch(Rectangle((lx, -0.84), 0.74, 0.48, facecolor=PLACE_BG[j],
                               edgecolor="white", linewidth=0.5))
        ax.text(lx + 0.96, -0.60, f"place {j}", ha="left", va="center",
                fontsize=8.5, color=INK)

    ax.set_xlim(-1.55, 13.95)
    ax.set_ylim(-1.02, 3.72)
    ax.axis("off")


def draw_panel_b(ax):
    """Pentagonal lower-bound count at equality for k=4, n=22."""
    k = 4
    for d in range(k):
        y = k - 1 - d
        ax.text(-0.24, y + 0.38, f"d={d}", ha="right", va="center",
                fontsize=8.5, color=SLATE)
        for x in range(d):
            ax.add_patch(Rectangle((x, y + 0.05), 0.88, 0.68,
                                   facecolor=AHEAD, edgecolor="white", linewidth=0.6))
        ax.add_patch(Rectangle((d, y + 0.05), 0.88, 0.68,
                               facecolor=NAVY, edgecolor=INK, linewidth=1.1))
        ax.text(d + 0.44, y + 0.39, "m", ha="center", va="center",
                fontsize=8.5, fontweight="bold", color="white")
        for x in range(d + 1, d + k):
            ax.add_patch(Rectangle((x, y + 0.05), 0.88, 0.68,
                                   facecolor=FOLLOW, edgecolor="white", linewidth=0.6))
        ax.text(d + k + 0.22, y + 0.38, f"{d + k}", ha="left", va="center",
                fontsize=8.5, fontweight="bold", color=INK)

    total = sum(d + k for d in range(k))
    assert total == pentagonal(k)
    ax.text(-1.60, -0.84, f"4+5+6+7 = {total} = C(4)", ha="left", va="center",
            fontsize=8.5, fontweight="bold", color=DARK_NAVY)
    ax.set_xlim(-1.75, 8.65)
    ax.set_ylim(-1.18, 4.18)
    ax.axis("off")


def draw_panel_c(ax):
    """Minimal period P(k) and deck size C(k) for k=2..12."""
    ks = list(range(2, 13))
    ps = [period(k) for k in ks]
    cs = [pentagonal(k) for k in ks]

    ax.plot(ks, ps, color=NAVY, linewidth=1.6, marker="o", markersize=3.4,
            label="P(k)")
    ax.plot(ks, cs, color=GOLD, linewidth=1.6, marker="s", markersize=3.1,
            label="C(k)")
    ax.set_yscale("log")
    ax.set_xticks([2, 4, 6, 8, 10, 12])
    ax.set_yticks([10, 10**4, 10**7, 10**10])
    ax.set_ylim(3, 6e10)
    ax.tick_params(axis="both", labelsize=8.5, pad=1.5)
    ax.grid(True, axis="y", color=GRID, linewidth=0.6)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.set_xlabel("players k", fontsize=8.5, labelpad=1.5)
    ax.annotate("P(7)=P(8)", xy=(7.6, period(7)), xytext=(6.2, 7.5e2),
                fontsize=8.5, color=DARK_NAVY,
                arrowprops={"arrowstyle": "-", "color": SLATE, "linewidth": 0.7})
    ax.legend(loc="upper left", frameon=False, fontsize=8.5, handlelength=1.2,
              borderpad=0.05, labelspacing=0.10)


def main():
    W, H = 5.96, 1.44
    fig = plt.figure(figsize=(W, H), dpi=300)

    # Explicit inch placement [left, bottom, width, height] normalized by (W, H)
    # Guarantees wide gap between panel titles and zero bottom clipping.
    ax_a = fig.add_axes([0.04 / W, 0.04 / H, 2.26 / W, 1.15 / H])
    ax_b = fig.add_axes([2.44 / W, 0.04 / H, 1.44 / W, 1.15 / H])
    ax_c = fig.add_axes([4.42 / W, 0.34 / H, 1.46 / W, 0.85 / H])

    draw_panel_a(ax_a)
    draw_panel_b(ax_b)
    draw_panel_c(ax_c)

    # Panel titles placed at explicit figure coordinates for guaranteed spacing
    ty = 1.31 / H
    fig.text(0.06 / W, ty, "(a) Rotating queue (k=3, n=12)", ha="left", va="center",
             fontsize=8.6, fontweight="bold", color=DARK_NAVY)
    fig.text(2.44 / W, ty, "(b) Pentagonal sum (k=4)", ha="left", va="center",
             fontsize=8.6, fontweight="bold", color=DARK_NAVY)
    fig.text(4.30 / W, ty, "(c) Period P(k) vs C(k)", ha="left", va="center",
             fontsize=8.6, fontweight="bold", color=DARK_NAVY)

    out_png = OUT_DIR / "hero_graphic.png"
    fig.savefig(out_png, dpi=300, facecolor="white")
    plt.close(fig)

    receipt = [
        "figure: hero_graphic.png",
        "canvas_in: 5.96 x 1.44 (aspect 4.14:1) at 300 DPI (placed 1:1 at 0.88\\linewidth)",
        "min_font_pt: 8.5 (titles 8.6pt)",
        f"panel_a: k=3 n={pentagonal(3)} s0={rotating_state(3)} s1={war_step(rotating_state(3))}",
        f"panel_b: k=4 C(4)={pentagonal(4)} pile_sizes=[4, 5, 6, 7]",
        f"panel_c: k=2..12 P(7)=P(8)={period(7)} P(12)={period(12)} C(12)={pentagonal(12)}",
    ]
    (OUT_DIR / "hero_graphic.out").write_text("\n".join(receipt) + "\n", encoding="utf-8")
    print("\n".join(receipt))


if __name__ == "__main__":
    main()
