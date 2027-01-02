"""規則的・ランダム・クラスターの3パターン比較図（fig1_three_patterns.png）。

同じ100発・同じ10x10=100マス。上段=点配置、下段=マス度数分布 vs Poisson(1)。
"""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from scipy import stats

plt.rcParams["font.family"] = "Hiragino Sans"
OUT = Path(__file__).parent
INK = "#20242A"
SIM = "#E08A80"   # シミュレーション点・棒（赤系・薄）
THEO = "#B3261E"  # 理論線（赤系・濃）
rng = np.random.default_rng(19440613)

N = 100


def regular():
    gx, gy = np.meshgrid(np.arange(10) + 0.5, np.arange(10) + 0.5)
    pts = np.column_stack([gx.ravel(), gy.ravel()])
    return np.clip(pts + rng.normal(0, 0.16, pts.shape), 0, 9.999)


def random_uniform():
    return rng.uniform(0, 10, (N, 2))


def clustered():
    parents = rng.uniform(0, 10, (5, 2))
    idx = rng.integers(0, 5, N)
    pts = parents[idx] + rng.normal(0, 0.6, (N, 2))
    bad = (pts < 0).any(1) | (pts >= 10).any(1)
    while bad.any():
        pts[bad] = parents[idx[bad]] + rng.normal(0, 0.6, (int(bad.sum()), 2))
        bad = (pts < 0).any(1) | (pts >= 10).any(1)
    return pts


cases = [
    ("ランダム（一様ポアソン点過程）", random_uniform()),
    ("規則的（均等に配置）", regular()),
    ("クラスター（狙い撃ち的）", clustered()),
]

fig, axes = plt.subplots(2, 3, figsize=(10, 6.6), dpi=200, layout="constrained",
                         height_ratios=[1.5, 1])
kmax = 7
ks = np.arange(kmax + 1)
theo = stats.poisson.pmf(ks, 1.0) * 100

for col, (name, pts) in enumerate(cases):
    ax = axes[0, col]
    for g in range(11):
        ax.axhline(g, color="#CCC", lw=0.5, zorder=1)
        ax.axvline(g, color="#CCC", lw=0.5, zorder=1)
    ax.scatter(pts[:, 0], pts[:, 1], s=14, c=SIM, edgecolors="#B3261E",
               linewidths=0.5, zorder=3)
    ax.set_title(name, fontsize=11, fontweight="bold", loc="center")
    ax.set_xlim(0, 10); ax.set_ylim(0, 10)
    ax.set_aspect("equal")
    ax.set_xticks([]); ax.set_yticks([])

    c = np.zeros((10, 10), int)
    ij = pts.astype(int)
    np.add.at(c, (ij[:, 1], ij[:, 0]), 1)
    freq = np.array([(c == k).sum() for k in ks])
    vmr = c.var(ddof=1) / c.mean()
    ax2 = axes[1, col]
    ax2.bar(ks, freq, 0.7, color=SIM, edgecolor="#B3261E", linewidth=0.6, zorder=2)
    ax2.plot(ks, theo, "o--", color=THEO, ms=4.5, lw=1.6, zorder=3,
             label="Poisson(1)" if col == 0 else None)
    ax2.set_xticks(ks)
    ax2.set_ylim(0, 100)
    ax2.set_xlabel("マス内のヒット数 k", fontsize=9)
    if col == 0:
        ax2.set_ylabel("マス数", fontsize=9)
        ax2.legend(frameon=False, fontsize=9)
    ax2.text(0.97, 0.92, f"分散/平均 = {vmr:.2f}", transform=ax2.transAxes,
             ha="right", va="top", fontsize=9, color=INK)
    ax2.spines[["top", "right"]].set_visible(False)
    ax2.grid(axis="y", color="#E3E0D8", lw=0.6, zorder=0)

fig.suptitle("同じ100発・同じ100マスでも、落ち方のメカニズムで度数分布の形が変わる", fontsize=12.5)

# 左列（ランダム）を枠で囲んで主役を明示
fig.canvas.draw()
from matplotlib.patches import FancyBboxPatch
b_top = axes[0, 0].get_position()
b_bot = axes[1, 0].get_position()
x0 = min(b_top.x0, b_bot.x0) - 0.012
x1 = max(b_top.x1, b_bot.x1) + 0.012
y0 = b_bot.y0 - 0.075
y1 = b_top.y1 + 0.045
fig.add_artist(FancyBboxPatch(
    (x0, y0), x1 - x0, y1 - y0, transform=fig.transFigure,
    boxstyle="round,pad=0.004", fill=False, edgecolor=THEO, linewidth=2.2, zorder=10,
))
fig.text((x0 + x1) / 2, y0 - 0.012, "本記事で扱う「ランダム」", transform=fig.transFigure,
         fontsize=11, fontweight="bold", color=THEO, ha="center", va="top")
fig.savefig(OUT / "fig1_three_patterns.png", bbox_inches="tight")
print("saved: fig1_three_patterns.png")
