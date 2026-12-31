"""②補足: 度数分布を保ったまま東に寄せた反例データの構成と検定（fig2_adversarial.png）。

実測532発のマスごと度数の多重集合 {0×237, 1×189, 2×115, 3×28, 4×6, 5×1} を
そのまま使い、ヒット数の多いマスを東から順に再配置する。
- χ²（度数分布）: 構成上、実測と完全に同一の値・p値になる
- KDE+JSD: 空間配置の違いを検出するか（B=10,000のモンテカルロ）
"""

import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from scipy import stats

from london_kde_jsd.core import jsd_bits, kde_on_grid, null_density_uniform
from london_kde_jsd.data import REGION_A, load_impacts

plt.rcParams["font.family"] = "Hiragino Sans"
OUT = Path(__file__).parent
INK = "#20242A"
B = 10_000
H = 500.0
rng = np.random.default_rng(19460722)

bng = load_impacts("V1")
pts = bng[REGION_A.contains(bng)]
n = len(pts)
ix = ((pts[:, 0] - REGION_A.xmin) // REGION_A.cell).astype(int)
iy = ((pts[:, 1] - REGION_A.ymin) // REGION_A.cell).astype(int)
counts = np.zeros((REGION_A.ny, REGION_A.nx), int)
np.add.at(counts, (iy, ix), 1)


def chi2_freq(c):
    """Clarke/Shaw流の度数分布χ²（6区分・λ推定・自由度4）。"""
    obs = np.array([(c == k).sum() for k in range(5)] + [(c >= 5).sum()])
    lam = c.sum() / c.size
    pmf = stats.poisson.pmf(np.arange(5), lam)
    exp = np.append(pmf, 1 - pmf.sum()) * c.size
    chi2 = float(((obs - exp) ** 2 / exp).sum())
    return chi2, float(stats.chi2.sf(chi2, 4))


# --- 反例の構成: 度数の多重集合を保ち、大きい値を東の列から詰める ---
values = np.sort(counts.ravel())[::-1]  # 大きい順
order = np.lexsort((rng.random(counts.size),
                    -np.tile(np.arange(REGION_A.nx), REGION_A.ny)))  # 東の列優先・列内はランダム
adv = np.empty(counts.size, int)
adv[order] = values
adv = adv.reshape(REGION_A.ny, REGION_A.nx)

# 多重集合が同一であることの検証
assert sorted(adv.ravel()) == sorted(counts.ravel())
chi_obs, p_obs = chi2_freq(counts)
chi_adv, p_adv = chi2_freq(adv)
assert abs(chi_obs - chi_adv) < 1e-12

# 反例の点群: 各マスに counts ぶんの点をマス内一様で生成
cell = REGION_A.cell
cy, cx = np.nonzero(adv)
adv_pts = []
for yy, xx in zip(cy, cx):
    k = adv[yy, xx]
    base = np.array([REGION_A.xmin + xx * cell, REGION_A.ymin + yy * cell])
    adv_pts.append(base + rng.uniform(0, cell, (k, 2)))
adv_pts = np.vstack(adv_pts)
assert len(adv_pts) == n

# --- JSD検定（実測・反例とも同一条件、帰無分布は共有） ---
centers = REGION_A.centers()
p_null = null_density_uniform(REGION_A, H)
t_obs = jsd_bits(kde_on_grid(pts, centers, H), p_null)
t_adv = jsd_bits(kde_on_grid(adv_pts, centers, H), p_null)
t_sim = np.sort([
    jsd_bits(kde_on_grid(REGION_A.sample_uniform(n, rng), centers, H), p_null)
    for _ in range(B)
])
def pval(t):
    return (1 + int((t_sim >= t).sum())) / (B + 1)

res = {
    "chi2": chi_obs, "p_chi2": p_obs,
    "jsd_obs": t_obs, "p_jsd_obs": pval(t_obs),
    "jsd_adv": t_adv, "p_jsd_adv": pval(t_adv),
    "B": B, "h": H,
}
json.dump(res, open(OUT / "adversarial_results.json", "w"), indent=2)
print(f"χ²: 実測 {chi_obs:.2f} (p={p_obs:.3f}) / 反例 {chi_adv:.2f} (p={p_adv:.3f}) → 同一")
print(f"JSD: 実測 T={t_obs:.4f} p={pval(t_obs):.4f} / 反例 T={t_adv:.4f} p={pval(t_adv):.6f}")

# --- 図 ---
vmax = counts.max()
fig, axes = plt.subplots(2, 1, figsize=(10, 6.2), dpi=200, layout="constrained")
fig.suptitle("度数分布（0が237マス, 1が189マス, …）は完全に同一。並べ方だけ変えると——",
             fontsize=12.5)
def fmt_p(p):
    return "p < 0.0001" if p <= 1 / (B + 1) + 1e-12 else f"p = {p:.4f}"

for ax, c, lab, pj in [
    (axes[0], counts, "実測の配置", res["p_jsd_obs"]),
    (axes[1], adv, "同じ度数を東に寄せた反例", res["p_jsd_adv"]),
]:
    im = ax.imshow(c, origin="lower", cmap="Blues", vmin=0, vmax=vmax, aspect="equal")
    ax.set_title(lab, fontsize=11, loc="left", fontweight="bold")
    ax.text(
        0.012, 0.95, f"χ²(度数) p = {p_obs:.2f}   JSD(位置) {fmt_p(pj)}",
        transform=ax.transAxes, fontsize=9.5, va="top", color="#20242A", zorder=5,
        bbox=dict(facecolor="white", alpha=0.9, edgecolor="none", boxstyle="round,pad=0.25"),
    )
    ax.set_xticks([]); ax.set_yticks([])
cbar = fig.colorbar(im, ax=axes, shrink=0.85, pad=0.015)
cbar.set_label("マスごとのヒット数", fontsize=9)
fig.savefig(OUT / "fig2_adversarial.png", bbox_inches="tight")
print("saved: fig2_adversarial.png")
