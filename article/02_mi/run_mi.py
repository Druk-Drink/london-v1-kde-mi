"""② KDE+JSD（相互情報量）検定の本実行（ケースA: V-1 南ロンドン532発）。

主解析（計画v3 §3.2: h=500m, セル500m, B=10,000）:
 (1) 一様CSR帰無
 (2) トレンド調整帰無（過平滑KDE h_trend=3000m を強度とする非一様ポアソン、
     各反復でトレンドを再フィットするパラメトリック・ブートストラップ）
補助: 東西4分割カウントのχ²（トレンドの存在確認）、バンド幅感度 h∈{250,1000,2000}。

実行: uv run python article/02_mi/run_mi.py
出力: article/02_mi/results.json, fig2_kde_maps.png, fig2_null_dist.png
"""

import json
import time
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from scipy import stats

from london_kde_jsd.core import (
    RectRegion,
    jsd_bits,
    kde_on_grid,
    mc_test_uniform,
    null_density_uniform,
)
from london_kde_jsd.data import REGION_A, load_impacts

plt.rcParams["font.family"] = "Hiragino Sans"
OUT = Path(__file__).parent
B = 10_000
H = 500.0
H_TREND = 3000.0
SEED = 20260101

rng = np.random.default_rng(SEED)
v1 = load_impacts("V1")
obs = v1[REGION_A.contains(v1)]
n = len(obs)
assert n == 532
centers = REGION_A.centers()
results: dict = {"n": n, "B": B, "h": H, "cell": REGION_A.cell, "seed": SEED}

# ---------- (1) 一様CSR帰無（主解析） ----------
t0 = time.time()
res_u = mc_test_uniform(obs, REGION_A, h=H, n_sim=B, rng=rng)
results["uniform"] = {
    "t_obs": res_u["t_obs"],
    "p": res_u["p"],
    "null_median": res_u["null_median"],
    "null_q95": res_u["null_q95"],
}
print(f"(1) 一様CSR: T_obs={res_u['t_obs']:.5f}, p={res_u['p']:.4f} [{time.time()-t0:.0f}s]")


# ---------- (2) トレンド調整帰無（パラメトリック・ブートストラップ） ----------
def trend_density(points: np.ndarray) -> np.ndarray:
    """過平滑KDE（h_trend）による一次トレンド密度（グリッド上、総和1）。"""
    return kde_on_grid(points, centers, H_TREND)


def sample_from_density(p: np.ndarray, size: int, rg: np.random.Generator) -> np.ndarray:
    """グリッド密度 p からセルを選び、セル内一様で点を生成。"""
    idx = rg.choice(len(p), size=size, p=p)
    cell = REGION_A.cell
    return centers[idx] + rg.uniform(-cell / 2, cell / 2, (size, 2))


t0 = time.time()
trend_obs = trend_density(obs)
t_obs_trend = jsd_bits(kde_on_grid(obs, centers, H), trend_obs)
t_sim_trend = np.empty(B)
for b in range(B):
    sim = sample_from_density(trend_obs, n, rng)
    t_sim_trend[b] = jsd_bits(kde_on_grid(sim, centers, H), trend_density(sim))
p_trend = (1 + int((t_sim_trend >= t_obs_trend).sum())) / (B + 1)
results["trend_adjusted"] = {
    "t_obs": float(t_obs_trend),
    "p": float(p_trend),
    "null_median": float(np.median(t_sim_trend)),
    "null_q95": float(np.quantile(t_sim_trend, 0.95)),
    "h_trend": H_TREND,
}
print(f"(2) トレンド調整: T_obs={t_obs_trend:.5f}, p={p_trend:.4f} [{time.time()-t0:.0f}s]")

# ---------- 補助: トレンドの存在確認（東西4分割χ² と 分散指数） ----------
quarters = np.histogram(obs[:, 0], bins=4, range=(REGION_A.xmin, REGION_A.xmax))[0]
chi2_ew = float(((quarters - n / 4) ** 2 / (n / 4)).sum())
p_ew = float(stats.chi2.sf(chi2_ew, 3))
ix = ((obs[:, 0] - REGION_A.xmin) // REGION_A.cell).astype(int)
iy = ((obs[:, 1] - REGION_A.ymin) // REGION_A.cell).astype(int)
cnt = np.zeros((REGION_A.ny, REGION_A.nx), int)
np.add.at(cnt, (iy, ix), 1)
vmr = float(cnt.var(ddof=1) / cnt.mean())
results["aux"] = {"ew_quarters": quarters.tolist(), "chi2_ew": chi2_ew, "p_ew": p_ew, "vmr": vmr}
print(f"東西4分割 {quarters.tolist()} χ²={chi2_ew:.1f} p={p_ew:.2e}, 分散指数={vmr:.3f}")

# ---------- 感度分析: バンド幅（一様帰無, B=2,000） ----------
sens = {}
for h in [250.0, 1000.0, 2000.0]:
    r = mc_test_uniform(obs, REGION_A, h=h, n_sim=2000, rng=rng)
    sens[str(int(h))] = {"t_obs": r["t_obs"], "p": r["p"]}
    print(f"感度 h={h:.0f}: p={r['p']:.4f}")
results["sensitivity_h"] = sens

with open(OUT / "results.json", "w") as f:
    json.dump(results, f, indent=2, ensure_ascii=False)
print("saved: results.json")

# ---------- 図: KDE密度地図（実測 vs 一様期待 vs トレンド） ----------
p_obs = kde_on_grid(obs, centers, H).reshape(REGION_A.ny, REGION_A.nx)
p_null = null_density_uniform(REGION_A, H).reshape(REGION_A.ny, REGION_A.nx)
p_tr = trend_obs.reshape(REGION_A.ny, REGION_A.nx)
vmax = max(p_obs.max(), p_null.max(), p_tr.max())
fig, axes = plt.subplots(3, 1, figsize=(10, 7.6), dpi=200)
for ax, dat, title in [
    (axes[0], p_obs, "実測532発のKDE密度（h=500 m）"),
    (axes[1], p_null, "完全ランダムなら期待される密度（一様帰無）"),
    (axes[2], p_tr, "実測の大域トレンド成分（h=3,000 mの過平滑KDE）"),
]:
    im = ax.imshow(dat, origin="lower", cmap="Blues", vmin=0, vmax=vmax, aspect="equal")
    ax.set_title(title, fontsize=11, loc="left")
    ax.set_xticks([])
    ax.set_yticks([])
cbar = fig.colorbar(im, ax=axes, shrink=0.8, pad=0.015)
cbar.set_label("確率密度（セルごと, 正規化）", fontsize=9)
fig.savefig(OUT / "fig2_kde_maps.png", bbox_inches="tight")
print("saved: fig2_kde_maps.png")

# ---------- 図: 帰無分布とT_obs ----------
fig, axes = plt.subplots(1, 2, figsize=(10, 3.8), dpi=200)
for ax, t_sim, t_obs_v, p, title in [
    (axes[0], res_u["t_sim"], res_u["t_obs"], res_u["p"], "一様CSR帰無"),
    (axes[1], t_sim_trend, t_obs_trend, p_trend, "トレンド調整帰無"),
]:
    ax.hist(t_sim, bins=60, color="#A8C8E4", edgecolor="white", lw=0.3)
    ax.axvline(t_obs_v, color="#B3261E", lw=2)
    ax.text(
        t_obs_v, ax.get_ylim()[1] * 0.95, f" 実測 T={t_obs_v:.4f}\n p={p:.4f}",
        color="#B3261E", fontsize=9, va="top",
    )
    ax.set_title(f"{title}（シミュレーション{len(t_sim):,}回）", fontsize=11, loc="left")
    ax.set_xlabel("JSD [bit]")
    ax.set_ylabel("回数")
    ax.spines[["top", "right"]].set_visible(False)
fig.tight_layout()
fig.savefig(OUT / "fig2_null_dist.png", bbox_inches="tight")
print("saved: fig2_null_dist.png")
