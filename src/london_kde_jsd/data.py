"""Zenodo データセット（Shaw & Shaw, CC-BY 4.0）の読み込みと実験領域定義。"""

import csv
from pathlib import Path

import numpy as np

from .core import RectRegion

DATA_DIR = Path(__file__).resolve().parents[2] / "data"

# ケースA/B(V-1) とケースC(V-2) の南ロンドン長方形領域。
# easting/northing は原著者の補足解析 (supplementary.html) の定義に従う。
# ケースA: 18 km x 8 km = 144 km^2, 500 m グリッドで 576 マス。
REGION_A = RectRegion(525000, 543000, 172000, 180000, cell=500)
# ケースC: 面積 102 km^2・408 マス・64 発 (Shaw 2019 Fig.4 / 2025 訂正版)。
# 論文に矩形座標の明記がないため全探索で同定した矩形（24 x 17 マス）。
# この矩形のクアドラット度数 (356,41,10,1,0,0) は Shaw Fig.4 の表と完全一致
# しており、原著矩形（少なくともクアドラット同値な矩形）と考えてよい。
# ただし選定が観測データ依存（post-hoc）である点は消えないため、主解析の
# 報告時は ±1 マス平行移動の感度分析（p 値が反転しうることを確認済み）を
# 必ず併記すること。
REGION_C = RectRegion(532000, 544000, 171500, 180000, cell=500)


def load_impacts_lonlat(weapon: str) -> np.ndarray:
    """着弾点の WGS84 経度緯度 (N, 2) を返す。weapon は 'V1' か 'V2'。"""
    path = DATA_DIR / f"{weapon}-impacts.csv"
    with open(path) as f:
        rows = list(csv.DictReader(f))
    return np.array([[float(r["lon"]), float(r["lat"])] for r in rows])


def load_impacts(weapon: str) -> np.ndarray:
    """着弾点の BNG 座標 (N, 2) を返す。weapon は 'V1' か 'V2'。"""
    path = DATA_DIR / f"{weapon}-impacts.csv"
    with open(path) as f:
        rows = list(csv.DictReader(f))
    return np.array([[float(r["easting"]), float(r["northing"])] for r in rows])
