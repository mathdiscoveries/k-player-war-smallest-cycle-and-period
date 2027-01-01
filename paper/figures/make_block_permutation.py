#!/usr/bin/env python3
"""Generate block permutation Phi figure for k=3 and k=4 (figures/block_permutation.png).

Canvas: 6.90in x 3.45in at 300 DPI, placed full-width in figure*.
All cycles computed directly by simulating T^k on the rotating state.
"""

import math
from pathlib import Path
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, FancyArrowPatch

OUT_DIR = Path(__file__).resolve().parent
NAVY = "#1B4F72"
DARK_NAVY = "#163A54"
GOLD = "#D49B1A"
GREEN = "#1E6B45"
TEAL = "#2A7B88"
SLATE = "#4A5568"
INK = "#1A1A1A"
PLACE_COLS = [NAVY, GOLD, GREEN, TEAL]
PLACE_FG = ["white", INK, "white", "white"]

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 8.0,
})


def pentagonal(k):
    q, r = divmod(k * (3 * k - 1), 2)
    assert r == 0
    return q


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


def cycles_by_place(k):
    start = rotating_state(k)
    cur = start
    for _ in range(k):
        cur = war_step(cur)
    where = {}
    for seat, pile in enumerate(cur):
        for idx, card in enumerate(pile):
            where[card] = (seat, idx)
    phi = {}
    for seat, pile in enumerate(start):
        for idx, card in enumerate(pile):
            phi[(seat, idx)] = where[card]
    layout = place_layout(k)
    seen, out = set(), {j: [] for j in range(k)}
    for slot in sorted(phi):
        if slot in seen:
            continue
        cyc, node = [], slot
        while node not in seen:
            seen.add(node)
            cyc.append(node)
            node = phi[node]
        out[layout[slot[0]][slot[1]]].append(cyc)
    return out


def main():
    fig, axes = plt.subplots(2, 1, figsize=(6.90, 3.45), dpi=300)
    receipt = ["figure: block_permutation.png", "canvas_in: 6.90 x 3.45 at 300 DPI"]

    for ax, k in zip(axes, (3, 4)):
        cyc = cycles_by_place(k)
        x = 0.0
        for j in range(k):
            g = math.gcd(k, j)
            want_len = (k + j) // g
            assert len(cyc[j]) == g and all(len(c) == want_len for c in cyc[j])
            ax.text(x, 1.56, f"place {j} ({k + j} slots)", ha="left", va="bottom",
                    fontsize=8.0, fontweight="bold", color=DARK_NAVY)
            for c in cyc[j]:
                m = len(c)
                r = 0.22 + 0.078 * m
                cx = x + r + 0.16
                cy_center = 0.62
                for idx_in_c, (seat, _slot_idx) in enumerate(c):
                    ang = math.pi * 0.5 - 2 * math.pi * idx_in_c / m
                    px = cx + r * math.cos(ang)
                    py = cy_center + r * math.sin(ang)
                    ax.add_patch(Circle((px, py), 0.155, facecolor=PLACE_COLS[j],
                                        edgecolor="white", linewidth=0.7, zorder=3))
                    ax.text(px, py, str(seat), ha="center", va="center",
                            fontsize=7.2, fontweight="bold", color=PLACE_FG[j], zorder=4)
                    if m > 1:
                        ang2 = math.pi * 0.5 - 2 * math.pi * (idx_in_c + 1) / m
                        qx = cx + r * math.cos(ang2)
                        qy = cy_center + r * math.sin(ang2)
                        ax.add_patch(FancyArrowPatch(
                            (px, py), (qx, qy),
                            connectionstyle="arc3,rad=-0.22",
                            arrowstyle="-|>", mutation_scale=7,
                            color=SLATE, linewidth=0.8, shrinkA=5.5, shrinkB=5.5, zorder=2,
                        ))
                ax.text(cx, cy_center - r - 0.34, f"len {m}", ha="center", va="top",
                        fontsize=7.8, color=SLATE)
                x = cx + r + 0.30
            x += 0.95 if k == 3 else 0.56

        lens = sorted({len(c) for v in cyc.values() for c in v})
        order = math.lcm(*lens)
        per = k * order
        assert per == math.lcm(*range(1, 2 * k))
        parts = ", ".join(str(v) for v in lens)
        ax.text(0.0, -0.78,
                rf"$k = {k}$: lengths $({parts})$; period $= {k} \cdot \mathrm{{lcm}}({parts}) = {per}$",
                ha="left", va="center", fontsize=8.2, color=INK)
        ax.set_xlim(-0.20, 12.4)
        ax.set_ylim(-1.02, 1.94)
        ax.set_aspect("equal")
        ax.set_anchor("W")
        ax.axis("off")
        ax.set_title(rf"$k = {k}, n = {pentagonal(k)}$: slot permutation $\Phi$ of one ${k}$-turn block",
                     loc="left", fontsize=8.8, fontweight="bold", color=DARK_NAVY, pad=2)
        receipt.append(f"k={k} n={pentagonal(k)} lengths={lens} period={per}")

    fig.tight_layout(h_pad=0.6)
    out_png = OUT_DIR / "block_permutation.png"
    fig.savefig(out_png, dpi=300, facecolor="white", bbox_inches="tight", pad_inches=0.05)
    plt.close(fig)

    (OUT_DIR / "block_permutation.out").write_text("\n".join(receipt) + "\n", encoding="utf-8")
    print("\n".join(receipt))


if __name__ == "__main__":
    main()
