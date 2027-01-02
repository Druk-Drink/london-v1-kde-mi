"""① Clarke (1946) の再現: 南ロンドン144 km²のV-1クアドラット検定。

- fig1_aoi_map.png   : AOI矩形と500mグリッド・V-1着弾点の地図（論文に無い地図を補う）
- fig1_grid_counts.png: マスごとのヒット数ヒートマップ（一様乱数との見た目比較つき）
- fig1_poisson.png    : 観測度数 vs ポアソン期待度数
- table.md            : 度数表とχ²検定の結果

実行: uv run python article/01_clarke/clarke.py
"""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Rectangle
from scipy import stats

from london_kde_jsd.basemap import bng_to_lonlat_affine, fetch_basemap_bng
from london_kde_jsd.data import REGION_A, load_impacts, load_impacts_lonlat

OUT = Path(__file__).parent
plt.rcParams["font.family"] = "Hiragino Sans"

V1_COLOR = "#B3261E"
INK = "#20242A"
SEQ_CMAP = "Blues"  # 度数＝量 → 単色ランプ

bng = load_impacts("V1")
ll = load_impacts_lonlat("V1")
to_ll = bng_to_lonlat_affine(bng, ll)

inside = REGION_A.contains(bng)
pts = bng[inside]
n = len(pts)
assert n == 532, n

# --- クアドラット集計（500m x 500m, 36 x 16 = 576マス） ---
ix = ((pts[:, 0] - REGION_A.xmin) // REGION_A.cell).astype(int)
iy = ((pts[:, 1] - REGION_A.ymin) // REGION_A.cell).astype(int)
counts = np.zeros((REGION_A.ny, REGION_A.nx), int)
np.add.at(counts, (iy, ix), 1)
m = counts.size
lam = n / m

# 度数表（0,1,2,3,4,5以上）と χ²（Clarke/Shaw と同じ区切り）
kmax = 5
obs_freq = np.array([(counts == k).sum() for k in range(kmax)] + [(counts >= kmax).sum()])
pmf = stats.poisson.pmf(np.arange(kmax), lam)
exp_freq = np.append(pmf, 1 - pmf.sum()) * m
# Shaw らの再現に合わせ 6 区分（0..4, 5以上）・自由度 = 6 - 1 - 1(λ推定) = 4。
# この設定で χ²=6.20, p=0.185 となり Shaw の p=0.18 と一致する。
# （教科書的には期待度数 <5 の尾部は併合するが、ここは原著再現を優先。
#   4以上を併合すると p=0.105 になり結論は変わらない。）
chi2 = ((obs_freq - exp_freq) ** 2 / exp_freq).sum()
dof = len(obs_freq) - 1 - 1
pval = stats.chi2.sf(chi2, dof)
print(f"N={n}, M={m}, λ={lam:.3f}, χ²={chi2:.2f}, dof={dof}, p={pval:.3f}")

with open(OUT / "table.md", "w") as f:
    f.write("| マス内のヒット数 k | 期待マス数（ポアソン） | 観測マス数 |\n|---:|---:|---:|\n")
    labels = ["0", "1", "2", "3", "4", "5以上"]
    for lab, e, o in zip(labels, exp_freq, obs_freq):
        f.write(f"| {lab} | {e:.2f} | {o} |\n")
    f.write(f"\nN={n}発, M={m}マス, λ={lam:.3f}。")
    f.write(f"χ²={chi2:.2f}（6区分・λ推定込み, 自由度{dof}）, p={pval:.3f}\n")

# --- 図1: AOIの地図 ---
rect_bng = np.array(
    [
        [REGION_A.xmin, REGION_A.ymin],
        [REGION_A.xmax, REGION_A.ymin],
        [REGION_A.xmax, REGION_A.ymax],
        [REGION_A.xmin, REGION_A.ymax],
        [REGION_A.xmin, REGION_A.ymin],
    ]
)
# 背景をBNGに再投影し、矩形が画面の縦横に揃うようにする
mx0, mx1 = REGION_A.xmin - 2000, REGION_A.xmax + 2000
my0, my1 = REGION_A.ymin - 1600, REGION_A.ymax + 1600
img = fetch_basemap_bng(mx0, mx1, my0, my1, to_ll, zoom=12)

fig, ax = plt.subplots(figsize=(10, 6), dpi=200)
ax.imshow(img, extent=[mx0, mx1, my0, my1], origin="upper")
out = ~inside
ax.scatter(bng[out, 0], bng[out, 1], s=14, c="#A9C6E8", edgecolors="white", linewidths=0.3,
           alpha=0.85, zorder=2, label="V-1（領域外・対象外）")
ax.scatter(
    pts[:, 0], pts[:, 1], s=18, c="#2B6CB0", edgecolors="white", linewidths=0.4, alpha=0.9,
    zorder=3, label="V-1（検定対象 532 発）",
)
# 0.5 km x 0.5 km のマス目（36 x 16 = 576個）
for gx in np.arange(REGION_A.xmin, REGION_A.xmax + 1, REGION_A.cell):
    ax.plot([gx, gx], [REGION_A.ymin, REGION_A.ymax], color=INK, lw=0.4, alpha=0.45, zorder=4)
for gy in np.arange(REGION_A.ymin, REGION_A.ymax + 1, REGION_A.cell):
    ax.plot([REGION_A.xmin, REGION_A.xmax], [gy, gy], color=INK, lw=0.4, alpha=0.45, zorder=4)
ax.plot(rect_bng[:, 0], rect_bng[:, 1], color=INK, lw=2, ls=(0, (6, 3)), zorder=5)
ax.text(
    0.012, 0.97, "Clarke流の検定対象領域（南ロンドン 144 km² を 0.5 km 四方の 576 マスに分割）",
    transform=ax.transAxes, fontsize=12, fontweight="bold", color=INK, va="top",
    bbox=dict(facecolor="white", alpha=0.85, edgecolor="none", boxstyle="round,pad=0.35"),
)
ax.legend(loc="lower left", fontsize=9, framealpha=1.0, edgecolor="#CCC")
ax.text(
    0.998, 0.004,
    "地図: © OpenStreetMap contributors (ODbL) / データ: Shaw & Shaw, Zenodo (CC-BY 4.0)",
    transform=ax.transAxes, fontsize=7, color="#555", ha="right", va="bottom",
    bbox=dict(facecolor="white", alpha=0.8, edgecolor="none", boxstyle="round,pad=0.2"),
)
ax.set_xlim(mx0, mx1)
ax.set_ylim(my0, my1)
ax.set_axis_off()
fig.tight_layout(pad=0.3)
fig.savefig(OUT / "fig1_aoi_map.png", bbox_inches="tight")
print("saved: fig1_aoi_map.png")

# --- 図2: ポアソン点過程のデモ（10x10=100マスに100発を一様ランダム、10回） ---
# ランダム系は赤、実測系は青、という配色ルールで統一する
rng = np.random.default_rng(1946)
sims = []
for _ in range(10):
    pts_r = rng.uniform(0, 10, (100, 2)).astype(int)
    rc = np.zeros((10, 10), int)
    np.add.at(rc, (pts_r[:, 1], pts_r[:, 0]), 1)
    sims.append(rc)

vmax = max(c.max() for c in sims)
fig, axes = plt.subplots(2, 5, figsize=(10, 4.6), dpi=200, layout="constrained")
fig.suptitle("100マスに100発、完全ランダムにばらまく（10回繰り返し）", fontsize=13)
for i, (ax, c) in enumerate(zip(axes.ravel(), sims), 1):
    im = ax.imshow(c, origin="lower", cmap="Reds", vmin=0, vmax=vmax, aspect="equal")
    ax.set_title(f"{i}回目", fontsize=9.5, loc="left")
    ax.set_xticks([])
    ax.set_yticks([])
cbar = fig.colorbar(im, ax=axes, shrink=0.8, pad=0.01)
cbar.set_label("マスごとのヒット数", fontsize=9)
fig.savefig(OUT / "fig1_grid_counts.png", bbox_inches="tight")
print("saved: fig1_grid_counts.png")

# --- 図2b: 10回それぞれの度数分布 + Poisson(1) 理論線 ---
kmax_sim = max(c.max() for c in sims)
ks_sim = np.arange(0, kmax_sim + 1)
fig, ax = plt.subplots(figsize=(8, 4.4), dpi=200)
for idx, c in enumerate(sims):
    freq = np.array([(c == k).sum() for k in ks_sim])
    ax.plot(ks_sim, freq, color="#E08A80", lw=1.2, alpha=0.8, zorder=2,
            label="シミュレーション各回" if idx == 0 else None)
theo = stats.poisson.pmf(ks_sim, 1.0) * 100
ax.plot(ks_sim, theo, "o--", color="#B3261E", ms=7, lw=2, zorder=3,
        label="ポアソン分布 Poisson(λ=1) × 100マス")
ax.set_xticks(ks_sim)
ax.set_xlabel("マス内のヒット数 k")
ax.set_ylabel("マス数")
ax.set_title("10回ぶんの度数分布はバラつくが、どれも同じ形のまわりに散る", fontsize=12, loc="left")
ax.legend(frameon=False, fontsize=10)
ax.spines[["top", "right"]].set_visible(False)
ax.grid(axis="y", color="#E3E0D8", lw=0.7, zorder=0)
fig.tight_layout()
fig.savefig(OUT / "fig1_sim_poisson.png", bbox_inches="tight")
print("saved: fig1_sim_poisson.png")

# --- 図3: 観測度数 vs ポアソン期待 ---
fig, ax = plt.subplots(figsize=(8, 4.6), dpi=200)
ks = np.arange(6)
width = 0.6
ax.bar(
    ks, obs_freq, width, color="#4A90C4", label="観測マス数", zorder=2,
    edgecolor="#2B5F8A", linewidth=0.8,
)
ax.plot(ks, exp_freq, "o--", color="#B3261E", ms=7, lw=1.5, label=f"ポアソン期待値 (λ={lam:.3f})", zorder=3)
for k, o in zip(ks, obs_freq):
    ax.text(k, o + 4, str(int(o)), ha="center", fontsize=9, color=INK)
ax.set_xticks(ks, ["0", "1", "2", "3", "4", "5+"])
ax.set_xlabel("マス内のV-1ヒット数 k")
ax.set_ylabel("マス数")
ax.set_title(f"観測度数はポアソン分布とよく一致する（χ² p = {pval:.2f}）", fontsize=12, loc="left")
ax.legend(frameon=False, fontsize=10)
ax.spines[["top", "right"]].set_visible(False)
ax.grid(axis="y", color="#E3E0D8", lw=0.7, zorder=0)
fig.tight_layout()
fig.savefig(OUT / "fig1_poisson.png", bbox_inches="tight")
print("saved: fig1_poisson.png")

# --- 図1b: 地図上のマスごとヒット数（背景が見える半透明コロプレス） ---
from matplotlib.colors import BoundaryNorm, ListedColormap
from matplotlib.cm import ScalarMappable

fig, ax = plt.subplots(figsize=(10, 6), dpi=200)
ax.imshow(img, extent=[mx0, mx1, my0, my1], origin="upper")
# 0は塗らず、1..5+ を Blues の段階色（半透明）で
base = plt.get_cmap("Blues")
levels = [1, 2, 3, 4, 5, 6]
colors = [base(0.25 + 0.15 * i) for i in range(5)]
cmap = ListedColormap([(r, g, b, 0.62) for r, g, b, _ in colors])
norm = BoundaryNorm(levels, cmap.N)
masked = np.ma.masked_equal(counts, 0)
ax.imshow(
    masked, origin="lower", cmap=cmap, norm=norm,
    extent=[REGION_A.xmin, REGION_A.xmax, REGION_A.ymin, REGION_A.ymax],
    aspect="equal", zorder=3, interpolation="nearest",
)
for gx in np.arange(REGION_A.xmin, REGION_A.xmax + 1, REGION_A.cell):
    ax.plot([gx, gx], [REGION_A.ymin, REGION_A.ymax], color=INK, lw=0.4, alpha=0.4, zorder=4)
for gy in np.arange(REGION_A.ymin, REGION_A.ymax + 1, REGION_A.cell):
    ax.plot([REGION_A.xmin, REGION_A.xmax], [gy, gy], color=INK, lw=0.4, alpha=0.4, zorder=4)
ax.plot(rect_bng[:, 0], rect_bng[:, 1], color=INK, lw=2, ls=(0, (6, 3)), zorder=5)
ax.text(
    0.012, 0.97, "マスごとのV-1ヒット数（532発を576マスで集計）",
    transform=ax.transAxes, fontsize=12, fontweight="bold", color=INK, va="top",
    bbox=dict(facecolor="white", alpha=0.85, edgecolor="none", boxstyle="round,pad=0.35"),
)
sm = ScalarMappable(cmap=ListedColormap(colors), norm=norm)
cbar = fig.colorbar(sm, ax=ax, shrink=0.75, pad=0.01, ticks=[1.5, 2.5, 3.5, 4.5, 5.5])
cbar.ax.set_yticklabels(["1", "2", "3", "4", "5+"])
cbar.set_label("ヒット数（0のマスは塗りなし）", fontsize=9)
ax.text(
    0.998, 0.004,
    "地図: © OpenStreetMap contributors (ODbL) / データ: Shaw & Shaw, Zenodo (CC-BY 4.0)",
    transform=ax.transAxes, fontsize=7, color="#555", ha="right", va="bottom",
    bbox=dict(facecolor="white", alpha=0.8, edgecolor="none", boxstyle="round,pad=0.2"),
)
ax.set_xlim(mx0, mx1)
ax.set_ylim(my0, my1)
ax.set_axis_off()
fig.tight_layout(pad=0.3)
fig.savefig(OUT / "fig1_aoi_counts_map.png", bbox_inches="tight")
print("saved: fig1_aoi_counts_map.png")

# --- 図3b: 観測度数のみ（ポアソン期待値なし） ---
fig, ax = plt.subplots(figsize=(8, 4.2), dpi=200)
ax.bar(ks, obs_freq, 0.6, color="#4A90C4", zorder=2, edgecolor="#2B5F8A", linewidth=0.8)
for k, o in zip(ks, obs_freq):
    ax.text(k, o + 4, str(int(o)), ha="center", fontsize=9, color=INK)
ax.set_xticks(ks, ["0", "1", "2", "3", "4", "5+"])
ax.set_xlabel("マス内のV-1ヒット数 k")
ax.set_ylabel("マス数")
ax.set_title("観測された度数分布（532発・576マス）", fontsize=12, loc="left")
ax.spines[["top", "right"]].set_visible(False)
ax.grid(axis="y", color="#E3E0D8", lw=0.7, zorder=0)
fig.tight_layout()
fig.savefig(OUT / "fig1_freq_obs.png", bbox_inches="tight")
print("saved: fig1_freq_obs.png")

# --- 図4: χ²分布（自由度4）と観測値の位置 ---
from scipy.stats import chi2 as chi2_dist

x = np.linspace(0, 18, 400)
pdf_c = chi2_dist.pdf(x, 4)
fig, ax = plt.subplots(figsize=(8, 4.0), dpi=200)
ax.plot(x, pdf_c, color=INK, lw=1.8, zorder=3)
mask = x >= chi2
ax.fill_between(x[mask], pdf_c[mask], color="#4A90C4", alpha=0.55, zorder=2,
                label=f"χ²が{chi2:.2f}以上になる確率 = {pval:.2f}")
ax.axvline(chi2, color="#B3261E", lw=2, zorder=4)
ax.text(chi2 + 0.25, chi2_dist.pdf(chi2, 4) + 0.02, f"観測値 χ² = {chi2:.2f}",
        color="#B3261E", fontsize=10.5, fontweight="bold")
ax.set_xlabel("χ² 値")
ax.set_ylabel("確率密度")
ax.set_title("ランダムならχ²値はこの分布に従う（χ²分布・自由度4）", fontsize=12, loc="left")
ax.legend(frameon=False, fontsize=10, loc="upper right")
ax.set_xlim(0, 18)
ax.set_ylim(bottom=0)
ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
fig.savefig(OUT / "fig1_chi2_dist.png", bbox_inches="tight")
print("saved: fig1_chi2_dist.png")
