"""Step 0: 人工データによる事前検出力評価（実験計画 v3 §3）。

実データを参照せず、N=64・102 km^2 のケースC条件で
KDE+JSD 法と Ripley L (MAD) の検出力を人工クラスターデータで測る。
"""

import numpy as np

from .core import RectRegion, jsd_bits, kde_on_grid, null_density_uniform
from .ripley import mad_test_uniform


def sample_thomas(
    region: RectRegion, n_total: int, n_parents: int, sigma: float, rng: np.random.Generator
) -> np.ndarray:
    """総点数固定の Thomas クラスター過程（親は領域内一様、子は等配分+ガウス散布）。"""
    parents = region.sample_uniform(n_parents, rng)
    idx = rng.integers(0, n_parents, n_total)
    pts = parents[idx] + rng.normal(0, sigma, (n_total, 2))
    # 領域外に出た子点は再サンプリング（切断）
    bad = ~region.contains(pts)
    while bad.any():
        pts[bad] = parents[idx[bad]] + rng.normal(0, sigma, (int(bad.sum()), 2))
        bad = ~region.contains(pts)
    return pts


def sample_hotspot(
    region: RectRegion,
    n_total: int,
    w: float,
    n_spots: int,
    radius: float,
    rng: np.random.Generator,
) -> np.ndarray:
    """割合 w をホットスポット（半径 radius の円内一様）、残りを背景一様に配置。"""
    n_hot = round(n_total * w)
    spots = region.sample_uniform(n_spots, rng)
    idx = rng.integers(0, n_spots, n_hot)
    rr = radius * np.sqrt(rng.uniform(0, 1, n_hot))
    th = rng.uniform(0, 2 * np.pi, n_hot)
    hot = spots[idx] + np.column_stack([rr * np.cos(th), rr * np.sin(th)])
    bad = ~region.contains(hot)
    while bad.any():
        m = int(bad.sum())
        rr = radius * np.sqrt(rng.uniform(0, 1, m))
        th = rng.uniform(0, 2 * np.pi, m)
        hot[bad] = spots[idx[bad]] + np.column_stack([rr * np.cos(th), rr * np.sin(th)])
        bad = ~region.contains(hot)
    bg = region.sample_uniform(n_total - n_hot, rng)
    return np.vstack([hot, bg])


def power_jsd(
    region: RectRegion,
    sampler,
    n_total: int,
    h: float,
    n_datasets: int,
    n_sim: int,
    rng: np.random.Generator,
    alpha: float = 0.05,
) -> float:
    """KDE+JSD 検定の検出力 Power = P(p < alpha)。

    p 値は本番 (mc_test_uniform) と同一の規則 (1+Σ𝕀(T_sim>=T)) / (n_sim+1) で
    計算する。帰無分布 t_sim は一様CSRでサンプラーに依存しないため全データ
    セットで共有するが、その分だけ推定誤差がデータセット間で相関するので、
    n_sim は十分大きく（>= 2000 推奨）取ること。
    """
    centers = region.centers()
    p_null = null_density_uniform(region, h)
    t_sim = np.sort(
        [
            jsd_bits(kde_on_grid(region.sample_uniform(n_total, rng), centers, h), p_null)
            for _ in range(n_sim)
        ]
    )
    hits = 0
    for _ in range(n_datasets):
        t = jsd_bits(kde_on_grid(sampler(rng), centers, h), p_null)
        n_ge = n_sim - int(np.searchsorted(t_sim, t, side="left"))
        p = (1 + n_ge) / (n_sim + 1)
        hits += int(p < alpha)
    return hits / n_datasets


def power_ripley(
    region: RectRegion,
    sampler,
    r_grid: np.ndarray,
    n_datasets: int,
    n_sim: int,
    rng: np.random.Generator,
    alpha: float = 0.05,
) -> float:
    """Ripley L (MAD) 検定の検出力。"""
    hits = 0
    for _ in range(n_datasets):
        res = mad_test_uniform(sampler(rng), region, r_grid, n_sim, rng)
        hits += int(res["p"] < alpha)
    return hits / n_datasets
