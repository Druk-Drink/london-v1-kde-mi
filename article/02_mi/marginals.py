"""②補足: 列・行の周辺和に対するχ²検定の図（fig2_marginals.png）。

中央: マスごとのヒット数。上: 列合計（東西方向36本）。右: 行合計（南北16本）。
"""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from scipy import stats

from london_kde_jsd.data import REGION_A, load_impacts

plt.rcParams["font.family"] = "Hiragino Sans"
OUT = Path(__file__).parent
INK = "#20242A"
BAR = "#4A90C4"

bng = load_impacts("V1")
pts = bng[REGION_A.contains(bng)]
ix = ((pts[:, 0] - REGION_A.xmin) // 500).astype(int)
iy = ((pts[:, 1] - REGION_A.ymin) // 500).astype(int)
c = np.zeros((16, 36), int)
np.add.at(c, (iy, ix), 1)
n = int(c.sum())
col = c.sum(axis=0)
row = c.sum(axis=1)


def chi2_p(v):
    e = n / len(v)
    chi2 = float(((v - e) ** 2 / e).sum())
    return chi2, stats.chi2.sf(chi2, len(v) - 1)


chi_c, p_c = chi2_p(col)
chi_r, p_r = chi2_p(row)

fig = plt.figure(figsize=(10, 5.6), dpi=200)
gs = fig.add_gridspec(
    2, 2, width_ratios=[4, 1.15], height_ratios=[1.15, 2.2],
    hspace=0.08, wspace=0.06, left=0.06, right=0.97, top=0.88, bottom=0.07,
)
ax_top = fig.add_subplot(gs[0, 0])
ax_main = fig.add_subplot(gs[1, 0], sharex=ax_top)
ax_right = fig.add_subplot(gs[1, 1], sharey=ax_main)

# 中央: ヒートマップ
ax_main.imshow(c, origin="lower", cmap="Blues", vmin=0, vmax=c.max(),
               aspect="auto", extent=[0, 36, 0, 16])
ax_main.set_xticks([])
ax_main.set_yticks([])
ax_main.set_xlabel("西 ←　マスごとのヒット数（36 × 16 = 576マス）　→ 東", fontsize=10)

# 上: 列合計（東西方向）
ax_top.bar(np.arange(36) + 0.5, col, width=0.88, color=BAR, edgecolor="white", lw=0.4)
e_col = n / 36
ax_top.axhline(e_col, color=INK, lw=1.4, ls=(0, (5, 3)))
ax_top.text(35.7, e_col + 1.2, f"一様なら {e_col:.1f} 発/列", ha="right", fontsize=8.5, color=INK)
ax_top.set_title(
    f"列ごとの合計（東西方向）: χ² p = {p_c:.3f} → 一様性を棄却",
    fontsize=11, loc="left", color="#B3261E", fontweight="bold",
)
ax_top.set_xlim(0, 36)
ax_top.tick_params(labelbottom=False, labelsize=8)
ax_top.spines[["top", "right"]].set_visible(False)

# 右: 行合計（南北方向）
ax_right.barh(np.arange(16) + 0.5, row, height=0.88, color=BAR, edgecolor="white", lw=0.4)
e_row = n / 16
ax_right.axvline(e_row, color=INK, lw=1.4, ls=(0, (5, 3)))
ax_right.text(e_row + 1.5, 15.6, f"一様なら\n{e_row:.1f} 発/行", fontsize=8.5, color=INK, va="top")
ax_right.set_title(
    f"行ごとの合計（南北方向）\nχ² p = {p_r:.2f} → 棄却できない",
    fontsize=10.5, loc="left", color=INK,
)
ax_right.set_ylim(0, 16)
ax_right.tick_params(labelleft=False, labelsize=8)
ax_right.spines[["top", "right"]].set_visible(False)

fig.suptitle(
    "同じ532発・同じχ²でも「集計の向き」を変えると東西の偏りが見える",
    fontsize=13, x=0.06, ha="left",
)
fig.savefig(OUT / "fig2_marginals.png", bbox_inches="tight")
print(f"saved: fig2_marginals.png (col p={p_c:.4f}, row p={p_r:.4f})")
