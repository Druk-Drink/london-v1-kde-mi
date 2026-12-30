"""コアロジックの回帰テスト（解析値との照合と検定の較正）。"""

import numpy as np
import pytest

from london_kde_jsd.core import (
    EPS,
    RectRegion,
    jsd_bits,
    kde_on_grid,
    mc_test_uniform,
    null_density_uniform,
)
from london_kde_jsd.ripley import k_function, mad_test_uniform

REGION = RectRegion(0, 6000, 0, 4000, cell=500)


def test_jsd_identities():
    p = np.array([0.2, 0.3, 0.5])
    assert jsd_bits(p, p) == 0.0
    # 台が直交する分布のJSDは 1 bit
    a = np.array([0.5, 0.5, EPS, EPS])
    b = np.array([EPS, EPS, 0.5, 0.5])
    assert jsd_bits(a / a.sum(), b / b.sum()) == pytest.approx(1.0, abs=1e-9)


def test_kde_normalization_and_weights():
    rng = np.random.default_rng(0)
    pts = REGION.sample_uniform(100, rng)
    centers = REGION.centers()
    p = kde_on_grid(pts, centers, h=500)
    assert p.sum() == pytest.approx(1.0)
    assert (p > 0).all()
    # 等重みを明示しても同じ結果
    w = np.full(100, 1.0)
    assert np.allclose(p, kde_on_grid(pts, centers, h=500, weights=w))
    # チャンク分割の境界で結果が変わらない
    assert np.allclose(p, kde_on_grid(pts, centers, h=500, chunk=7))


def test_null_density_converges_to_uniform_for_small_h():
    # h がセル幅より十分小さければ帰無密度はほぼ一様
    p = null_density_uniform(REGION, h=50, sub=4)
    assert np.allclose(p, 1 / len(p), rtol=1e-3)


def test_k_function_csr_expectation():
    rng = np.random.default_rng(1)
    r_grid = np.array([500.0, 1000.0])
    ratios = []
    for _ in range(100):
        pts = REGION.sample_uniform(200, rng)
        ratios.append(k_function(pts, REGION, r_grid) / (np.pi * r_grid**2))
    assert np.mean(ratios, axis=0) == pytest.approx([1.0, 1.0], abs=0.03)


def test_jsd_test_calibration():
    # 一様データに対する p 値がほぼ一様分布に従う（size が名目を大きく超えない）
    rng = np.random.default_rng(2)
    ps = []
    for _ in range(100):
        pts = REGION.sample_uniform(80, rng)
        ps.append(mc_test_uniform(pts, REGION, h=500, n_sim=199, rng=rng)["p"])
    ps = np.array(ps)
    assert abs(ps.mean() - 0.5) < 0.1
    assert (ps < 0.05).mean() <= 0.12  # 100回・B=199 の揺らぎ込みの緩い上限


def test_mad_test_calibration():
    rng = np.random.default_rng(3)
    r_grid = np.arange(200, 1501, 100)
    ps = [
        mad_test_uniform(REGION.sample_uniform(60, rng), REGION, r_grid, 99, rng)["p"]
        for _ in range(60)
    ]
    ps = np.array(ps)
    assert abs(ps.mean() - 0.5) < 0.15
    assert (ps < 0.05).mean() <= 0.15
