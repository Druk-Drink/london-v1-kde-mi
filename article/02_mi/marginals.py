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


# --- 周辺和の度数分布 vs ポアソン期待（fig1_poisson と同様式・縦横2枚） ---
def marginal_poisson_fig(v, lam, n_bins_label, fname, title, xlab):
    ks = np.arange(0, int(v.max()) + 3)
    obs = np.array([(v == k).sum() for k in ks])
    exp = stats.poisson.pmf(ks, lam) * len(v)
    fig, ax = plt.subplots(figsize=(8, 4.2), dpi=200)
    ax.bar(ks, obs, 0.75, color=BAR, edgecolor="white", lw=0.5, zorder=2,
           label=f"観測（{n_bins_label}）")
    ax.plot(ks, exp, "o--", color=INK, ms=5, lw=1.4, zorder=3,
            label=f"ポアソン期待値 (λ={lam:.1f})")
    lo = max(0, int(v.min()) - 3)
    ax.set_xlim(lo - 0.7, ks[-1] + 0.7)
    ax.set_xlabel(xlab)
    ax.set_ylabel("本数")
    ax.set_title(title, fontsize=12, loc="left")
    ax.legend(frameon=False, fontsize=9)
    ax.spines[["top", "right"]].set_visible(False)
    ax.grid(axis="y", color="#E3E0D8", lw=0.7, zorder=0)
    fig.tight_layout()
    fig.savefig(OUT / fname, bbox_inches="tight")
    print("saved:", fname)


marginal_poisson_fig(
    col, n / 36, "東西方向の列 36本", "fig2_marginal_poisson_cols.png",
    "列合計（東西方向）の度数分布: 期待より散らばりが大きい",
    "列の合計ヒット数 k",
)
marginal_poisson_fig(
    row, n / 16, "南北方向の行 16本", "fig2_marginal_poisson_rows.png",
    "行合計（南北方向）の度数分布: ポアソンとおおむね整合",
    "行の合計ヒット数 k",
)

# 分散指数も出力（ポアソンなら1）
print(f"列の分散指数 var/mean = {col.var(ddof=1)/col.mean():.2f}")
print(f"行の分散指数 var/mean = {row.var(ddof=1)/row.mean():.2f}")
