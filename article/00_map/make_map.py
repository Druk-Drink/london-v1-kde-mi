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

# --- ランドマーク吹き出し版（コミュニケーション用: ロンドンを想起させる） ---
# photos/bigben.jpg, photos/londonbridge.jpg があれば埋め込み、無ければ枠のみ。
from matplotlib.offsetbox import (  # noqa: E402
    AnnotationBbox,
    OffsetImage,
    TextArea,
    VPacker,
)
from PIL import Image as PILImage  # noqa: E402

# lon/lat -> BNG の逆アフィン（to_ll と同じ点群から逆向きにフィット）
_v1ll = load_impacts_lonlat("V1")
_v1bng = load_impacts("V1")
_A = np.c_[_v1ll, np.ones(len(_v1ll))]
_coef_inv, *_ = np.linalg.lstsq(_A, _v1bng, rcond=None)


def lonlat_to_bng(lon, lat):
    return np.array([lon, lat, 1.0]) @ _coef_inv


LANDMARKS = [
    # (名称, lon, lat, 写真ファイル, クレジット, 吹き出し位置[軸割合])
    ("ビッグベン", -0.1246, 51.5007, "photos/bigben.jpg",
     "© Lisboaff (Wikimedia Commons, CC BY-SA 3.0)", (0.16, 0.42)),
    ("タワーブリッジ", -0.0754, 51.5055, "photos/towerbridge.jpg",
     "© Diliff (Wikimedia Commons, CC BY-SA 3.0)", (0.50, 0.82)),
]

fig, ax = plt.subplots(figsize=(10, 10 * (ay1 - ay0) / (ax1 - ax0)), dpi=200)
ax.imshow(img2, extent=[ax0, ax1, ay0, ay1], origin="upper")
ax.scatter(v1[:, 0], v1[:, 1], s=16, c=V1_COLOR, edgecolors="white", linewidths=0.4,
           alpha=0.75, zorder=3, label=f"V-1 飛行爆弾（{len(v1)} 件）")
ax.scatter(v2[:, 0], v2[:, 1], s=42, c=V2_COLOR, edgecolors="white", linewidths=0.9,
           alpha=0.9, zorder=4, label=f"V-2 ロケット（{len(v2)} 件）")

for name, lon, lat, photo, credit, (fx, fy) in LANDMARKS:
    bx, by = lonlat_to_bng(lon, lat)
    # 目印（黒縁の金色スター）
    ax.scatter([bx], [by], s=230, marker="*", c="#F2B705", edgecolors="#20242A",
               linewidths=1.2, zorder=6)
    # 吹き出し先の座標（軸割合 → データ座標）
    tx = ax0 + (ax1 - ax0) * fx
    ty = ay0 + (ay1 - ay0) * fy
    photo_path = OUT / photo
    if photo_path.exists():
        im = PILImage.open(photo_path).convert("RGB")
        im.thumbnail((300, 300))
        # 名称は写真の中（下部に半透明の黒帯 + 白文字）
        from matplotlib import font_manager as _fm
        from PIL import ImageDraw, ImageFont
        fpath = _fm.findfont("Hiragino Sans")
        fnt = ImageFont.truetype(fpath, size=max(13, im.width // 22))
        draw = ImageDraw.Draw(im, "RGBA")
        tb = draw.textbbox((0, 0), name, font=fnt)
        th = tb[3] - tb[1]
        band_h = th + 14
        draw.rectangle([(0, im.height - band_h), (im.width, im.height)],
                       fill=(20, 22, 26, 150))
        draw.text(((im.width - (tb[2] - tb[0])) / 2, im.height - band_h + 6 - tb[1]),
                  name, font=fnt, fill=(255, 255, 255, 255))
        img_box = OffsetImage(np.asarray(im), zoom=0.62)
    else:
        img_box = TextArea(f"📷 {name}\n（写真を後で挿入）", textprops=dict(fontsize=9))
    # 白地はライセンス1行だけ（小さく）
    credit_box = TextArea(credit, textprops=dict(fontsize=5.5, color="#555"))
    box = VPacker(children=[img_box, credit_box], align="center", pad=0, sep=2)
    ab = AnnotationBbox(
        box, (bx, by), xybox=(tx, ty), xycoords="data", boxcoords="data",
        frameon=True, pad=0.15,
        bboxprops=dict(edgecolor="#20242A", facecolor="white", lw=1.2),
        arrowprops=dict(arrowstyle="-", color="#20242A", lw=1.4,
                        shrinkA=4, shrinkB=10),
        zorder=7,
    )
    ax.add_artist(ab)

ax.text(0.012, 0.976, "ロンドンに落ちた V-1 / V-2（1944–45）",
        transform=ax.transAxes, fontsize=15, fontweight="bold", color=INK, va="top",
        bbox=dict(facecolor="white", alpha=0.85, edgecolor="none", boxstyle="round,pad=0.35"))
ax.legend(loc="upper right", fontsize=10, framealpha=1.0, edgecolor="#CCC")
sx = ax0 + (ax1 - ax0) * 0.04
sy = ay0 + (ay1 - ay0) * 0.05
ax.plot([sx, sx + 5000], [sy, sy], color=INK, lw=3, solid_capstyle="butt")
ax.text(sx, sy + (ay1 - ay0) * 0.012, "5 km", fontsize=10, color=INK)
ax.text(0.998, 0.004,
        "地図: © OpenStreetMap contributors (ODbL) / "
        "着弾データ: Shaw & Shaw, Zenodo doi:10.5281/zenodo.14882695 (CC-BY 4.0)\n"
        "写真: Tower Bridge © Diliff, Big Ben © Lisboaff "
        "(Wikimedia Commons, CC BY-SA 3.0)",
        transform=ax.transAxes, fontsize=7.5, color="#555", ha="right", va="bottom",
        bbox=dict(facecolor="white", alpha=0.8, edgecolor="none", boxstyle="round,pad=0.2"))
ax.set_xlim(ax0, ax1)
ax.set_ylim(ay0, ay1)
ax.set_axis_off()
fig.tight_layout(pad=0.3)
# 注釈マーカー: 密集=紫、空白=緑（データの青/赤と被らない色）
PE = [__import__("matplotlib.patheffects", fromlist=["w"]).withStroke(linewidth=5, foreground="white")]
th = np.linspace(0, 2 * np.pi, 120)

def spot(cx2, cy2, r, color, label, tx, ty, anchor="ne"):
    # 塗りつぶし半透明 + 白縁取り付きの太い実線で強調
    ax.fill(cx2 + r * np.cos(th), cy2 + r * np.sin(th), color=color, alpha=0.22, zorder=5)
    ax.plot(cx2 + r * np.cos(th), cy2 + r * np.sin(th), color="white", lw=6.5, zorder=6)
    ax.plot(cx2 + r * np.cos(th), cy2 + r * np.sin(th), color=color, lw=3.2, zorder=7)
    sx2 = 1 if "e" in anchor else -1
    sy2 = 1 if "n" in anchor else -1
    ax.annotate(
        label, xy=(cx2 + r * 0.72 * sx2, cy2 + r * 0.72 * sy2), xytext=(tx, ty),
        fontsize=10.5, fontweight="bold", color=color, ha="left",
        va="bottom" if sy2 > 0 else "top", zorder=8,
        arrowprops=dict(arrowstyle="-", color=color, lw=2.4, path_effects=PE),
        bbox=dict(facecolor="white", alpha=0.95, edgecolor=color, lw=0.8,
                  boxstyle="round,pad=0.3"),
    )

spot(537810.0, 177330.0, 500, "#8E44AD",
     "グリニッジ駅周辺（半径300 mに6発・後述）", 537810 + 2600, 177330 + 2400, "ne")
spot(533500.0, 178750.0, 500, "#1E8E5A",
     "オールド・ケント・ロード周辺（半径500 mに0発・後述）", 533500 - 9500, 178750 - 5200, "sw")
fig.savefig(OUT / "fig0_v1v2_map_landmarks.png", bbox_inches="tight")
print("saved: fig0_v1v2_map_landmarks.png")
