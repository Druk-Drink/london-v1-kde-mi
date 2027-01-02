"""⓪補足: 「同じ場所の近くに何発も」の実例 — グリニッジ駅周辺のズームアップ地図。

半径300 m以内にV-1が6発（V1.383, 497-502の一部）。LCC地図 p.162。
出力: fig0_cluster_zoom.png
"""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

from london_kde_jsd.basemap import bng_to_lonlat_affine, fetch_basemap_bng
from london_kde_jsd.data import load_impacts, load_impacts_lonlat

plt.rcParams["font.family"] = "Hiragino Sans"
OUT = Path(__file__).parent
INK = "#20242A"
V1_COLOR = "#2B6CB0"

v1 = load_impacts("V1")
to_ll = bng_to_lonlat_affine(v1, load_impacts_lonlat("V1"))

# グリニッジ駅クラスターの中心（V1.498付近, BNG）
cx, cy = 537810.0, 177330.0
R = 800  # 表示半径 [m]
x0, x1, y0, y1 = cx - R, cx + R, cy - R * 0.72, cy + R * 0.72
img = fetch_basemap_bng(x0, x1, y0, y1, to_ll, zoom=16, px_per_m=0.6)

m = (v1[:, 0] >= x0) & (v1[:, 0] < x1) & (v1[:, 1] >= y0) & (v1[:, 1] < y1)
pts = v1[m]

fig, ax = plt.subplots(figsize=(10, 10 * (y1 - y0) / (x1 - x0)), dpi=200)
ax.imshow(img, extent=[x0, x1, y0, y1], origin="upper")
ax.scatter(
    pts[:, 0], pts[:, 1], s=180, c=V1_COLOR, edgecolors="white", linewidths=1.6,
    alpha=0.9, zorder=3,
)
# 半径300m円（クラスターの目安）
th = np.linspace(0, 2 * np.pi, 200)
ax.fill(cx + 300 * np.cos(th), cy + 300 * np.sin(th), color="#8E44AD", alpha=0.12, zorder=3)
ax.plot(cx + 300 * np.cos(th), cy + 300 * np.sin(th), color="white", lw=5, zorder=4)
ax.plot(cx + 300 * np.cos(th), cy + 300 * np.sin(th), color="#8E44AD", lw=2.6, zorder=5)
ax.text(cx, cy + 320, "半径 300 m に 6 発", color="#8E44AD", fontsize=12,
        fontweight="bold", ha="center", va="bottom", zorder=5,
        bbox=dict(facecolor="white", alpha=0.88, edgecolor="none", boxstyle="round,pad=0.3"))
ax.text(
    0.012, 0.97, "グリニッジ駅周辺に落ちたV-1",
    transform=ax.transAxes, fontsize=14, fontweight="bold", color=INK, va="top",
    bbox=dict(facecolor="white", alpha=0.88, edgecolor="none", boxstyle="round,pad=0.35"),
)
# スケールバー 200 m
sx, sy = x0 + (x1 - x0) * 0.04, y0 + (y1 - y0) * 0.06
ax.plot([sx, sx + 200], [sy, sy], color=INK, lw=3, solid_capstyle="butt")
ax.text(sx, sy + (y1 - y0) * 0.015, "200 m", fontsize=10, color=INK)
ax.text(
    0.998, 0.004,
    "地図: © OpenStreetMap contributors (ODbL) / データ: Shaw & Shaw, Zenodo (CC-BY 4.0)",
    transform=ax.transAxes, fontsize=7.5, color="#555", ha="right", va="bottom",
    bbox=dict(facecolor="white", alpha=0.8, edgecolor="none", boxstyle="round,pad=0.2"),
)
ax.set_xlim(x0, x1); ax.set_ylim(y0, y1); ax.set_axis_off()
fig.tight_layout(pad=0.3)
fig.savefig(OUT / "fig0_cluster_zoom.png", bbox_inches="tight")
print(f"saved: fig0_cluster_zoom.png（表示範囲内 {m.sum()} 発）")


# --- 対照: ほぼ同じ市街地なのにV-1が1発もない空白地帯（同じ縮尺） ---
# 検定領域内でV-1から最も遠い地点（最近傍808m）: サウス・バーモンジー周辺
ex, ey = 533500.0, 178750.0
x0e, x1e, y0e, y1e = ex - R, ex + R, ey - R * 0.72, ey + R * 0.72
img2 = fetch_basemap_bng(x0e, x1e, y0e, y1e, to_ll, zoom=16, px_per_m=0.6)
m2 = (v1[:, 0] >= x0e) & (v1[:, 0] < x1e) & (v1[:, 1] >= y0e) & (v1[:, 1] < y1e)
pts2 = v1[m2]

fig, ax = plt.subplots(figsize=(10, 10 * (y1e - y0e) / (x1e - x0e)), dpi=200)
ax.imshow(img2, extent=[x0e, x1e, y0e, y1e], origin="upper")
if len(pts2):
    ax.scatter(pts2[:, 0], pts2[:, 1], s=180, c=V1_COLOR, edgecolors="white",
               linewidths=1.6, alpha=0.9, zorder=3)
th = np.linspace(0, 2 * np.pi, 200)
ax.fill(ex + 500 * np.cos(th), ey + 500 * np.sin(th), color="#1E8E5A", alpha=0.12, zorder=3)
ax.plot(ex + 500 * np.cos(th), ey + 500 * np.sin(th), color="white", lw=5, zorder=4)
ax.plot(ex + 500 * np.cos(th), ey + 500 * np.sin(th), color="#1E8E5A", lw=2.6, zorder=5)
ax.text(ex, ey, "半径 500 m に 0 発", color="#1E8E5A", fontsize=13,
        fontweight="bold", ha="center", va="center", zorder=5,
        bbox=dict(facecolor="white", alpha=0.9, edgecolor="none", boxstyle="round,pad=0.35"))
ax.text(
    0.012, 0.97, "オールド・ケント・ロード周辺（グリニッジの西 約4 km）",
    transform=ax.transAxes, fontsize=14, fontweight="bold", color=INK, va="top",
    bbox=dict(facecolor="white", alpha=0.88, edgecolor="none", boxstyle="round,pad=0.35"),
)
sx, sy = x0e + (x1e - x0e) * 0.04, y0e + (y1e - y0e) * 0.06
ax.plot([sx, sx + 200], [sy, sy], color=INK, lw=3, solid_capstyle="butt")
ax.text(sx, sy + (y1e - y0e) * 0.015, "200 m", fontsize=10, color=INK)
ax.text(
    0.998, 0.004,
    "地図: © OpenStreetMap contributors (ODbL) / データ: Shaw & Shaw, Zenodo (CC-BY 4.0)",
    transform=ax.transAxes, fontsize=7.5, color="#555", ha="right", va="bottom",
    bbox=dict(facecolor="white", alpha=0.8, edgecolor="none", boxstyle="round,pad=0.2"),
)
ax.set_xlim(x0e, x1e); ax.set_ylim(y0e, y1e); ax.set_axis_off()
fig.tight_layout(pad=0.3)
fig.savefig(OUT / "fig0_empty_zoom.png", bbox_inches="tight")
print(f"saved: fig0_empty_zoom.png（表示範囲内 {m2.sum()} 発）")
