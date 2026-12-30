"""Ripley K/L 関数ベースライン（実験計画 v3 §5）。

長方形領域に対する並進（translation）エッジ補正付き K 関数と、
MAD（最大絶対偏差）グローバル検定を実装する。
"""

import numpy as np

from .core import RectRegion


def k_function(points: np.ndarray, region: RectRegion, r_grid: np.ndarray) -> np.ndarray:
    """並進エッジ補正付き Ripley K。r_grid の各距離での推定値を返す。"""
    n = len(points)
    w = region.xmax - region.xmin
    hgt = region.ymax - region.ymin
    area = w * hgt
    dx = np.abs(points[:, 0, None] - points[None, :, 0])
    dy = np.abs(points[:, 1, None] - points[None, :, 1])
    d = np.hypot(dx, dy)
    iu = np.triu_indices(n, k=1)
    d, dx, dy = d[iu], dx[iu], dy[iu]
    # 並進補正の重み: 1 / ((W-|dx|)(H-|dy|)) * 面積（対ごと、両方向で2倍）
    wt = area / ((w - dx) * (hgt - dy))
    lam = n / area
    k = np.array([(wt[d <= r]).sum() for r in r_grid])
    return 2.0 * k / (lam * n)


def l_minus_r(points: np.ndarray, region: RectRegion, r_grid: np.ndarray) -> np.ndarray:
    return np.sqrt(k_function(points, region, r_grid) / np.pi) - r_grid


def mad_test_uniform(
    obs_points: np.ndarray,
    region: RectRegion,
    r_grid: np.ndarray,
    n_sim: int,
    rng: np.random.Generator,
) -> dict:
    """一様CSRに対する L(r)-r の MAD グローバル検定。"""
    n = len(obs_points)
    l_obs = l_minus_r(obs_points, region, r_grid)
    l_sims = np.empty((n_sim, len(r_grid)))
    for b in range(n_sim):
        l_sims[b] = l_minus_r(region.sample_uniform(n, rng), region, r_grid)
    # 交換可能性を保つため、各模擬系列の偏差は自分を除いた平均（leave-one-out）
    # から測る。観測側は全模擬の平均から測る（自分を含まない点で対称になる）。
    total = l_sims.sum(axis=0)
    center = total / n_sim
    t_obs = float(np.max(np.abs(l_obs - center)))
    loo = (total[None, :] - l_sims) / (n_sim - 1)
    t_sim = np.max(np.abs(l_sims - loo), axis=1)
    p = (1 + int((t_sim >= t_obs).sum())) / (n_sim + 1)
    return {
        "p": p,
        "t_obs": t_obs,
        "l_obs": l_obs,
        "l_env_lo": np.quantile(l_sims, 0.025, axis=0),
        "l_env_hi": np.quantile(l_sims, 0.975, axis=0),
        "l_center": center,
        "r_grid": r_grid,
        "peak_r": float(r_grid[int(np.argmax(l_obs - center))]),
        "n_sim": n_sim,
    }
