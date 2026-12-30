"""記事図版用の淡色ベースマップ（OSMタイルを彩度落とし加工）。

matplotlib には Web メルカトル（EPSG:3857）座標系で渡す。
タイルは data/cache/ にキャッシュし、OSM タイルポリシーに配慮して逐次取得する。
出典表記は「© OpenStreetMap contributors (ODbL)」を図内に必ず入れること。
"""

import io
import math
import time
import urllib.request
from pathlib import Path

import numpy as np
from PIL import Image, ImageEnhance

CACHE = Path(__file__).resolve().parents[2] / "data" / "cache"
UA = "london-kde-jsd-article/0.1 (contact: sakai@mierune.co.jp)"
R_EARTH = 6378137.0


def lonlat_to_merc(lon, lat):
    """WGS84 → Web メルカトル [m]。"""
    x = np.radians(np.asarray(lon)) * R_EARTH
    y = np.arcsinh(np.tan(np.radians(np.asarray(lat)))) * R_EARTH
    return x, y


def _tile(z: int, x: int, y: int) -> Image.Image:
    CACHE.mkdir(parents=True, exist_ok=True)
    f = CACHE / f"osm_{z}_{x}_{y}.png"
    if not f.exists():
        req = urllib.request.Request(
            f"https://tile.openstreetmap.org/{z}/{x}/{y}.png", headers={"User-Agent": UA}
        )
        f.write_bytes(urllib.request.urlopen(req).read())
        time.sleep(0.05)
    return Image.open(io.BytesIO(f.read_bytes())).convert("RGB")


def fetch_basemap(
    lon0: float, lat0: float, lon1: float, lat1: float, zoom: int, saturation: float = 0.12
) -> tuple[np.ndarray, tuple[float, float, float, float]]:
    """bbox を覆う淡色ベースマップ画像と EPSG:3857 の extent (x0,x1,y0,y1) を返す。"""
    n = 2**zoom

    def t(lon, lat):
        return (
            (lon + 180) / 360 * n,
            (1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * n,
        )

    tx0, ty1 = t(lon0, lat0)
    tx1, ty0 = t(lon1, lat1)
    ix0, ix1, iy0, iy1 = int(tx0), int(tx1), int(ty0), int(ty1)
    img = Image.new("RGB", ((ix1 - ix0 + 1) * 256, (iy1 - iy0 + 1) * 256))
    for x in range(ix0, ix1 + 1):
        for y in range(iy0, iy1 + 1):
            img.paste(_tile(zoom, x, y), ((x - ix0) * 256, (y - iy0) * 256))
    img = img.crop(
        (
            round((tx0 - ix0) * 256),
            round((ty0 - iy0) * 256),
            round((tx1 - ix0) * 256),
            round((ty1 - iy0) * 256),
        )
    )
    # 淡色化の前に水域（OSM標準の水色 ≈ #AAD3DF）のマスクを取り、後で塗り戻す
    src = np.asarray(img, dtype=np.int16)
    water_ref = np.array([170, 211, 223], dtype=np.int16)
    water = (np.abs(src - water_ref) < 18).all(axis=2)

    img = ImageEnhance.Color(img).enhance(saturation)
    img = ImageEnhance.Brightness(img).enhance(1.15)
    img = ImageEnhance.Contrast(img).enhance(0.85)
    out = np.asarray(img).copy()
    out[water] = (168, 214, 232)  # テムズ等の水域だけ明るい水色に
    x0, y0 = lonlat_to_merc(lon0, lat0)
    x1, y1 = lonlat_to_merc(lon1, lat1)
    return out, (float(x0), float(x1), float(y0), float(y1))


def bng_to_lonlat_affine(bng: np.ndarray, lonlat: np.ndarray):
    """データ自身の (BNG, lon/lat) ペアからローカルなアフィン変換を最小二乗で得る。

    ロンドン程度の範囲なら残差は十数m以下で、図版用途には十分。
    返り値は f(points_bng) -> lonlat 配列の関数。
    """
    a = np.c_[bng, np.ones(len(bng))]
    coef, *_ = np.linalg.lstsq(a, lonlat, rcond=None)

    def f(pts: np.ndarray) -> np.ndarray:
        return np.c_[pts, np.ones(len(pts))] @ coef

    return f


def fetch_basemap_bng(
    x0: float,
    x1: float,
    y0: float,
    y1: float,
    to_lonlat,
    zoom: int,
    px_per_m: float = 0.1,
    saturation: float = 0.12,
) -> np.ndarray:
    """BNG軸に揃えたベースマップ画像を返す（矩形AOIが画面の縦横に平行になる）。

    メルカトルのタイルモザイクを、BNG格子の各ピクセル位置で逆引きサンプリング
    （最近傍）してワープする。extent は (x0, x1, y0, y1) をそのまま使うこと。
    to_lonlat は BNG (N,2) -> lon/lat (N,2) の変換関数。
    """
    # 必要な lon/lat 範囲を四隅＋余白から決める
    corners = np.array([[x0, y0], [x1, y0], [x1, y1], [x0, y1]], float)
    ll = to_lonlat(corners)
    pad = 0.004
    lon0, lat0 = ll[:, 0].min() - pad, ll[:, 1].min() - pad
    lon1, lat1 = ll[:, 0].max() + pad, ll[:, 1].max() + pad
    src, ext = fetch_basemap(lon0, lat0, lon1, lat1, zoom, saturation)
    sh, sw = src.shape[:2]

    w = round((x1 - x0) * px_per_m)
    h = round((y1 - y0) * px_per_m)
    gx = x0 + (np.arange(w) + 0.5) / px_per_m
    gy = y1 - (np.arange(h) + 0.5) / px_per_m  # 上から下
    gxx, gyy = np.meshgrid(gx, gy)
    pts = np.column_stack([gxx.ravel(), gyy.ravel()])
    pll = to_lonlat(pts)
    mx, my = lonlat_to_merc(pll[:, 0], pll[:, 1])
    col = ((mx - ext[0]) / (ext[1] - ext[0]) * sw).astype(int).clip(0, sw - 1)
    row = ((ext[3] - my) / (ext[3] - ext[2]) * sh).astype(int).clip(0, sh - 1)
    return src[row, col].reshape(h, w, 3)
