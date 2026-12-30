"""⓪ 記事フックの地図: ロンドンに落ちたV-2の着弾点を一発でわかるように可視化。

実行: uv run python article/00_map/make_map.py
出力: article/00_map/fig0_v2_map.png
"""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
plt.rcParams["font.family"] = "Hiragino Sans"

from london_kde_jsd.basemap import fetch_basemap, lonlat_to_merc
from london_kde_jsd.data import load_impacts_lonlat

OUT = Path(__file__).parent

V2_COLOR = "#B3261E"  # 深い赤（淡色地図上で唯一の強い色として立たせる）
INK = "#20242A"

ll = load_impacts_lonlat("V2")
pad = 0.015
lon0, lat0 = ll.min(axis=0) - pad
lon1, lat1 = ll.max(axis=0) + pad

img, extent = fetch_basemap(lon0, lat0, lon1, lat1, zoom=12)
x, y = lonlat_to_merc(ll[:, 0], ll[:, 1])

fig, ax = plt.subplots(figsize=(10, 7.6), dpi=200)
ax.imshow(img, extent=[extent[0], extent[1], extent[2], extent[3]], origin="upper")

# 着弾点: 小さな塗り円 + 白縁。重なりが見えるよう半透明。
ax.scatter(x, y, s=46, c=V2_COLOR, edgecolors="white", linewidths=0.9, alpha=0.85, zorder=3)

# タイトル・注釈は図内に最小限（Qiitaでは本文が補う）
ax.text(
    0.012, 0.976,
    "ロンドンに落ちた V-2 ロケット（1944–45）",
    transform=ax.transAxes, fontsize=15, fontweight="bold", color=INK, va="top",
    bbox=dict(facecolor="white", alpha=0.85, edgecolor="none", boxstyle="round,pad=0.35"),
)
ax.text(
    0.012, 0.912,
    f"着弾点 {len(ll)} 件（ロンドン・カウンティ議会の被害地図より）",
    transform=ax.transAxes, fontsize=10.5, color=INK, va="top",
    bbox=dict(facecolor="white", alpha=0.85, edgecolor="none", boxstyle="round,pad=0.3"),
)

# スケールバー (5 km)
sb_x = extent[0] + (extent[1] - extent[0]) * 0.04
sb_y = extent[2] + (extent[3] - extent[2]) * 0.05
# メルカトルの距離歪み補正（ロンドン緯度 ~51.5°）
scale = 1 / np.cos(np.radians(51.5))
ax.plot([sb_x, sb_x + 5000 * scale], [sb_y, sb_y], color=INK, lw=3, solid_capstyle="butt")
ax.text(sb_x, sb_y + (extent[3] - extent[2]) * 0.012, "5 km", fontsize=10, color=INK)

# 出典表記
ax.text(
    0.998, 0.004,
    "地図: © OpenStreetMap contributors (ODbL) / "
    "着弾データ: Shaw & Shaw, Zenodo doi:10.5281/zenodo.14882695 (CC-BY 4.0)",
    transform=ax.transAxes, fontsize=7.5, color="#555", ha="right", va="bottom",
    bbox=dict(facecolor="white", alpha=0.8, edgecolor="none", boxstyle="round,pad=0.2"),
)

ax.set_xlim(extent[0], extent[1])
ax.set_ylim(extent[2], extent[3])
ax.set_axis_off()
fig.tight_layout(pad=0.3)
fig.savefig(OUT / "fig0_v2_map.png", bbox_inches="tight")
print("saved:", OUT / "fig0_v2_map.png")
