"""⓪ 記事フックの地図: ロンドンに落ちたV-2の着弾点を一発でわかるように可視化。

背景はBNG（EPSG:27700）軸に再投影した淡色OSM。距離・矩形が画面軸に正確に揃う。
- fig0_v2_map.png     : V-2着弾点のみ
- fig0_v2_map_aoi.png : ①のClarke検定領域（144 km²）の矩形を重ねた版

実行: uv run python article/00_map/make_map.py
"""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

from london_kde_jsd.basemap import bng_to_lonlat_affine, fetch_basemap_bng
from london_kde_jsd.data import REGION_A, load_impacts, load_impacts_lonlat

plt.rcParams["font.family"] = "Hiragino Sans"
OUT = Path(__file__).parent

V2_COLOR = "#B3261E"
INK = "#20242A"

v2 = load_impacts("V2")
to_ll = bng_to_lonlat_affine(load_impacts("V1"), load_impacts_lonlat("V1"))

pad = 1200
x0, y0 = v2.min(axis=0) - pad
x1, y1 = v2.max(axis=0) + pad
img = fetch_basemap_bng(x0, x1, y0, y1, to_ll, zoom=12)


def base_fig():
    fig, ax = plt.subplots(figsize=(10, 10 * (y1 - y0) / (x1 - x0)), dpi=200)
    ax.imshow(img, extent=[x0, x1, y0, y1], origin="upper")
    ax.scatter(
        v2[:, 0], v2[:, 1], s=46, c=V2_COLOR, edgecolors="white", linewidths=0.9,
        alpha=0.85, zorder=3,
    )
    ax.text(
        0.012, 0.976, "ロンドンに落ちた V-2 ロケット（1944–45）",
        transform=ax.transAxes, fontsize=15, fontweight="bold", color=INK, va="top",
        bbox=dict(facecolor="white", alpha=0.85, edgecolor="none", boxstyle="round,pad=0.35"),
    )
    ax.text(
        0.012, 0.915, f"着弾点 {len(v2)} 件（ロンドン・カウンティ議会の被害地図より）",
        transform=ax.transAxes, fontsize=10.5, color=INK, va="top",
        bbox=dict(facecolor="white", alpha=0.85, edgecolor="none", boxstyle="round,pad=0.3"),
    )
    # スケールバー（BNGはメートル座標なので 5 km をそのまま描ける）
    sx = x0 + (x1 - x0) * 0.04
    sy = y0 + (y1 - y0) * 0.05
    ax.plot([sx, sx + 5000], [sy, sy], color=INK, lw=3, solid_capstyle="butt")
    ax.text(sx, sy + (y1 - y0) * 0.012, "5 km", fontsize=10, color=INK)
    ax.text(
        0.998, 0.004,
        "地図: © OpenStreetMap contributors (ODbL) / "
        "着弾データ: Shaw & Shaw, Zenodo doi:10.5281/zenodo.14882695 (CC-BY 4.0)",
        transform=ax.transAxes, fontsize=7.5, color="#555", ha="right", va="bottom",
        bbox=dict(facecolor="white", alpha=0.8, edgecolor="none", boxstyle="round,pad=0.2"),
    )
    ax.set_xlim(x0, x1)
    ax.set_ylim(y0, y1)
    ax.set_axis_off()
    fig.tight_layout(pad=0.3)
    return fig, ax


fig, ax = base_fig()
fig.savefig(OUT / "fig0_v2_map.png", bbox_inches="tight")
print("saved: fig0_v2_map.png")
plt.close(fig)

# AOI入り版
fig, ax = base_fig()
rect = np.array(
    [
        [REGION_A.xmin, REGION_A.ymin],
        [REGION_A.xmax, REGION_A.ymin],
        [REGION_A.xmax, REGION_A.ymax],
        [REGION_A.xmin, REGION_A.ymax],
        [REGION_A.xmin, REGION_A.ymin],
    ]
)
ax.plot(rect[:, 0], rect[:, 1], color=INK, lw=2.2, ls=(0, (6, 3)), zorder=4)
ax.text(
    REGION_A.xmin + 300, REGION_A.ymax + 300,
    "①の検定領域（Clarke流・南ロンドン 144 km²）",
    fontsize=10.5, color=INK, fontweight="bold", va="bottom",
    bbox=dict(facecolor="white", alpha=0.85, edgecolor="none", boxstyle="round,pad=0.3"),
)
fig.savefig(OUT / "fig0_v2_map_aoi.png", bbox_inches="tight")
print("saved: fig0_v2_map_aoi.png")

# --- V-1 + V-2 両方入りの地図（BNG軸） ---
plt.close("all")
v1 = load_impacts("V1")
allpts = np.vstack([v1, v2])
ax0, ay0 = allpts.min(axis=0) - pad
ax1, ay1 = allpts.max(axis=0) + pad
img2 = fetch_basemap_bng(ax0, ax1, ay0, ay1, to_ll, zoom=12)

V1_COLOR = "#2B6CB0"  # 青（V-2の赤と色覚多様性でも区別できるペア）
fig, ax = plt.subplots(figsize=(10, 10 * (ay1 - ay0) / (ax1 - ax0)), dpi=200)
ax.imshow(img2, extent=[ax0, ax1, ay0, ay1], origin="upper")
ax.scatter(
    v1[:, 0], v1[:, 1], s=16, c=V1_COLOR, edgecolors="white", linewidths=0.4,
    alpha=0.75, zorder=3, label=f"V-1 飛行爆弾（{len(v1)} 件）",
)
ax.scatter(
    v2[:, 0], v2[:, 1], s=42, c=V2_COLOR, edgecolors="white", linewidths=0.9,
    alpha=0.9, zorder=4, label=f"V-2 ロケット（{len(v2)} 件）",
)
ax.text(
    0.012, 0.976, "ロンドンに落ちた V-1 / V-2（1944–45）",
    transform=ax.transAxes, fontsize=15, fontweight="bold", color=INK, va="top",
    bbox=dict(facecolor="white", alpha=0.85, edgecolor="none", boxstyle="round,pad=0.35"),
)
ax.legend(loc="upper right", fontsize=10, framealpha=1.0, edgecolor="#CCC")
sx = ax0 + (ax1 - ax0) * 0.04
sy = ay0 + (ay1 - ay0) * 0.05
ax.plot([sx, sx + 5000], [sy, sy], color=INK, lw=3, solid_capstyle="butt")
ax.text(sx, sy + (ay1 - ay0) * 0.012, "5 km", fontsize=10, color=INK)
ax.text(
    0.998, 0.004,
    "地図: © OpenStreetMap contributors (ODbL) / "
    "着弾データ: Shaw & Shaw, Zenodo doi:10.5281/zenodo.14882695 (CC-BY 4.0)",
    transform=ax.transAxes, fontsize=7.5, color="#555", ha="right", va="bottom",
    bbox=dict(facecolor="white", alpha=0.8, edgecolor="none", boxstyle="round,pad=0.2"),
)
ax.set_xlim(ax0, ax1)
ax.set_ylim(ay0, ay1)
ax.set_axis_off()
fig.tight_layout(pad=0.3)
fig.savefig(OUT / "fig0_v1v2_map.png", bbox_inches="tight")
print("saved: fig0_v1v2_map.png")

# --- V-1 + V-2 + AOI ---
rect = np.array(
    [
        [REGION_A.xmin, REGION_A.ymin],
        [REGION_A.xmax, REGION_A.ymin],
        [REGION_A.xmax, REGION_A.ymax],
        [REGION_A.xmin, REGION_A.ymax],
        [REGION_A.xmin, REGION_A.ymin],
    ]
)
ax.plot(rect[:, 0], rect[:, 1], color=INK, lw=2.4, ls=(0, (6, 3)), zorder=5)
ax.text(
    REGION_A.xmin + 300, REGION_A.ymax + 300,
    "①の検定領域（Clarke流・南ロンドン 144 km²）",
    fontsize=10.5, color=INK, fontweight="bold", va="bottom", zorder=6,
    bbox=dict(facecolor="white", alpha=0.88, edgecolor="none", boxstyle="round,pad=0.3"),
)
fig.savefig(OUT / "fig0_v1v2_map_aoi.png", bbox_inches="tight")
print("saved: fig0_v1v2_map_aoi.png")
