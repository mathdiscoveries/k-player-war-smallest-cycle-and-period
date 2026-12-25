#!/usr/bin/env python3
"""Generate full-width exhaustive k=2 census figure for n=2..7 (figures/k2_census.png).

Canvas: 7.14in x 2.55in at 300 DPI (exact 2142 x 765 px), placed 1:1 full-width in figure*.
All counts computed directly by exact exhaustive search over all-active states.
"""

import itertools
from pathlib import Path
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

OUT_DIR = Path(__file__).resolve().parent
NAVY = "#1B4F72"
DARK_NAVY = "#163A54"
LIGHT_BLUE = "#B8CEE0"
GOLD = "#D49B1A"
SLATE = "#4A5568"
INK = "#1A1A1A"
GRID = "#E2E8F0"

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 8.5,
    "axes.edgecolor": SLATE,
    "axes.labelcolor": INK,
    "xtick.color": SLATE,
    "ytick.color": SLATE,
})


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


def census_k2(n):
    succ = {}
    for perm in itertools.permutations(range(1, n + 1)):
        for cut in range(1, n):
            st = (perm[:cut], perm[cut:])
            succ[st] = war_step(st)
    seen, cyc = {}, {}
    for start in succ:
        if start in seen:
            continue
        path, idx, cur = [], {}, start
        while cur in succ and cur not in seen:
            if cur in idx:
                loop = path[idx[cur]:]
                for node in loop:
                    cyc[node] = len(loop)
                break
            idx[cur] = len(path)
            path.append(cur)
            cur = succ[cur]
        for node in path:
            seen[node] = True
    return len(succ), len(cyc), sorted(set(cyc.values()))


def main():
    ns = list(range(2, 8))
    results = [census_k2(n) for n in ns]
    totals = [r[0] for r in results]
    counts = [r[1] for r in results]
    periods = [r[2] for r in results]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(7.14, 2.55), dpi=300)
    fig.subplots_adjust(left=0.095, right=0.985, bottom=0.195, top=0.865, wspace=0.31)

    # Panel (a): Cycle states and periods
    colors = [NAVY if c > 0 else SLATE for c in counts]
    ax1.bar(ns, counts, width=0.56, color=colors, zorder=3)
    for n, c, per in zip(ns, counts, periods):
        if per:
            lbl = f"{c}\n(p={per[0]})"
            weight = "bold"
            col = INK
        elif n == 6:
            lbl = "0\n(gap)"
            weight = "normal"
            col = SLATE
        else:
            lbl = "0"
            weight = "normal"
            col = INK
        ax1.text(n, c + 24, lbl, ha="center", va="bottom", fontsize=8.5,
                 fontweight=weight, color=col)

    ax1.axvline(4.5, color=GOLD, linewidth=1.3, linestyle="--", zorder=2)
    ax1.text(4.36, 780, "C(2) = 5", ha="right", va="center", fontsize=8.5,
             fontweight="bold", color=DARK_NAVY)

    ax1.set_xticks(ns)
    ax1.set_xlabel("deck size n", fontsize=8.8)
    ax1.set_ylabel("all-active cycle states", fontsize=8.8)
    ax1.set_ylim(0, 1080)
    ax1.tick_params(labelsize=8.5)
    ax1.grid(True, axis="y", color=GRID, linewidth=0.6, zorder=1)
    ax1.spines["top"].set_visible(False)
    ax1.spines["right"].set_visible(False)
    ax1.set_title("(a) Cycle states and periods (k = 2)", loc="left",
                  fontsize=9.0, fontweight="bold", color=DARK_NAVY, pad=6)

    # Panel (b): Total all-active states vs cycle states (log scale, plain tick labels)
    w = 0.32
    x_tot = [n - 0.19 for n in ns]
    x_cyc = [n + 0.19 for n in ns]
    ax2.bar(x_tot, totals, width=w, color=LIGHT_BLUE, edgecolor=NAVY,
            linewidth=0.7, label="All-active states", zorder=3)
    cyc_x_pos = [x for x, c in zip(x_cyc, counts) if c > 0]
    cyc_y_pos = [c for c in counts if c > 0]
    ax2.bar(cyc_x_pos, cyc_y_pos, width=w, color=NAVY, edgecolor=DARK_NAVY,
            linewidth=0.7, label="Cycle states", zorder=3)

    for x, tot in zip(x_tot, totals):
        ax2.text(x, tot * 1.28, f"{tot:,}", ha="center", va="bottom",
                 fontsize=8.5, color=DARK_NAVY)
    for x, c in zip(cyc_x_pos, cyc_y_pos):
        ax2.text(x + 0.14, c * 1.48, f"{c:,}", ha="center", va="bottom",
                 fontsize=8.5, fontweight="bold", color=NAVY)

    ax2.axvline(4.5, color=GOLD, linewidth=1.3, linestyle="--", zorder=2)
    ax2.set_yscale("log")
    ax2.set_ylim(1, 220000)
    ax2.set_yticks([1, 10, 100, 1000, 10000, 100000])
    ax2.set_yticklabels(["1", "10", "100", "1,000", "10,000", "100,000"])
    ax2.yaxis.set_minor_locator(plt.NullLocator())
    ax2.set_xticks(ns)
    ax2.set_xlim(1.35, 7.80)
    ax2.set_xlabel("deck size n", fontsize=8.8)
    ax2.set_ylabel("state count (log scale)", fontsize=8.8)
    ax2.tick_params(labelsize=8.5)
    ax2.grid(True, axis="y", color=GRID, linewidth=0.6, zorder=1)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)
    ax2.legend(loc="upper left", frameon=False, fontsize=8.5, handlelength=1.2)
    ax2.set_title("(b) State-space scale vs. cycle subset", loc="left",
                  fontsize=9.0, fontweight="bold", color=DARK_NAVY, pad=6)

    out_png = OUT_DIR / "k2_census.png"
    fig.savefig(out_png, dpi=300, facecolor="white")
    plt.close(fig)

    receipt = ["figure: k2_census.png", "canvas_in: 7.14 x 2.55 at 300 DPI (2142 x 765 px)"]
    for n, (tot, c, per) in zip(ns, results):
        receipt.append(f"k=2 n={n} total_all_active={tot} cycle_states={c} periods={per}")
    (OUT_DIR / "k2_census.out").write_text("\n".join(receipt) + "\n", encoding="utf-8")
    print("\n".join(receipt))


if __name__ == "__main__":
    main()
