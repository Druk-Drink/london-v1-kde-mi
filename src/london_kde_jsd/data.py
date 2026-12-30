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
# 論文に矩形座標の明記がないため、「408 マス(500m)・500m 整列・V-2 がちょうど
# 64 発」を満たす矩形を全探索した結果（24 x 17 マス、候補 3 つはほぼ同一）から
# 代表を採用。厳密な原著矩形と平行移動 1 マス分ずれている可能性は留意。
REGION_C = RectRegion(532000, 544000, 171500, 180000, cell=500)


def load_impacts(weapon: str) -> np.ndarray:
    """着弾点の BNG 座標 (N, 2) を返す。weapon は 'V1' か 'V2'。"""
    path = DATA_DIR / f"{weapon}-impacts.csv"
    with open(path) as f:
        rows = list(csv.DictReader(f))
    return np.array([[float(r["easting"]), float(r["northing"])] for r in rows])
