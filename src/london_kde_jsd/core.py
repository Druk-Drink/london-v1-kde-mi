"""KDE + JSD 検定のコア実装（実験計画 v3 §1, §4）。

座標はすべて British National Grid (EPSG:27700) のメートル単位を前提とする。
"""

from dataclasses import dataclass

import numpy as np

EPS = 1e-12


@dataclass(frozen=True)
class RectRegion:
    """長方形領域とグリッド定義。"""

    xmin: float
    xmax: float
    ymin: float
    ymax: float
    cell: float  # セル幅 [m]

    @property
    def nx(self) -> int:
        return round((self.xmax - self.xmin) / self.cell)

    @property
    def ny(self) -> int:
        return round((self.ymax - self.ymin) / self.cell)

    def centers(self) -> np.ndarray:
        """セル中心座標 (M, 2)。"""
        xs = self.xmin + (np.arange(self.nx) + 0.5) * self.cell
        ys = self.ymin + (np.arange(self.ny) + 0.5) * self.cell
        gx, gy = np.meshgrid(xs, ys)
        return np.column_stack([gx.ravel(), gy.ravel()])

    def quadrature(self, sub: int = 4) -> np.ndarray:
        """帰無密度の畳み込み用の等間隔求積点 (M*sub^2, 2)。"""
        xs = self.xmin + (np.arange(self.nx * sub) + 0.5) * self.cell / sub
        ys = self.ymin + (np.arange(self.ny * sub) + 0.5) * self.cell / sub
        gx, gy = np.meshgrid(xs, ys)
        return np.column_stack([gx.ravel(), gy.ravel()])

    def contains(self, pts: np.ndarray) -> np.ndarray:
        return (
            (pts[:, 0] >= self.xmin)
            & (pts[:, 0] < self.xmax)
            & (pts[:, 1] >= self.ymin)
            & (pts[:, 1] < self.ymax)
        )

    def sample_uniform(self, n: int, rng: np.random.Generator) -> np.ndarray:
        x = rng.uniform(self.xmin, self.xmax, n)
        y = rng.uniform(self.ymin, self.ymax, n)
        return np.column_stack([x, y])

    @property
    def area_km2(self) -> float:
        return (self.xmax - self.xmin) * (self.ymax - self.ymin) / 1e6


def kde_on_grid(
    points: np.ndarray,
    centers: np.ndarray,
    h: float,
    weights: np.ndarray | None = None,
    chunk: int = 1024,
) -> np.ndarray:
    """ガウシアンKDEをセル中心で評価し、領域内総和1に正規化した確率ベクトルを返す。

    仕様(v3 ステップ3)どおり「正規化 → ε加算 → 再正規化」の順で処理する。
    セル側をチャンク分割して全対距離を計算し、M×N 中間配列のメモリを
    chunk×N に抑える（250mセル感度分析・ケースB全域でも破綻しない）。
    weights は GMM 帰無密度など非一様重みの求積点に使う。
    """
    dens = np.empty(len(centers))
    for i in range(0, len(centers), chunk):
        d2 = ((centers[i : i + chunk, None, :] - points[None, :, :]) ** 2).sum(axis=2)
        k = np.exp(-d2 / (2 * h * h))
        dens[i : i + chunk] = k @ weights if weights is not None else k.sum(axis=1)
    p = dens / dens.sum()
    p = p + EPS
    return p / p.sum()


def null_density_uniform(region: RectRegion, h: float, sub: int = 4) -> np.ndarray:
    """一様強度を同一カーネルで離散畳み込みした期待KDE密度（v3 ステップ2）。

    求積点（領域内一様・等重み）を「点群」としてKDEに通すことが、
    一様強度関数とカーネルの領域内切断畳み込みの数値積分に相当する。
    """
    quad = region.quadrature(sub)
    return kde_on_grid(quad, region.centers(), h)


def null_density_from_points(
    sample_points: np.ndarray, region: RectRegion, h: float
) -> np.ndarray:
    """任意の強度モデルからの大標本を畳み込んで帰無密度を作る（GMM等に使用）。"""
    return kde_on_grid(sample_points, region.centers(), h)


def jsd_bits(p: np.ndarray, q: np.ndarray) -> float:
    """2確率ベクトル間のジェンセン・シャノン・ダイバージェンス [bit]。"""
    m = 0.5 * (p + q)
    kl = lambda a, b: float(np.sum(a * np.log2(a / b)))  # noqa: E731
    return max(0.0, 0.5 * kl(p, m) + 0.5 * kl(q, m))


def mc_test_uniform(
    obs_points: np.ndarray,
    region: RectRegion,
    h: float,
    n_sim: int,
    rng: np.random.Generator,
    sub: int = 4,
) -> dict:
    """単純帰無仮説（一様CSR）のモンテカルロ検定（v3 ステップ5(a)）。"""
    centers = region.centers()
    p_null = null_density_uniform(region, h, sub)
    n = len(obs_points)
    t_obs = jsd_bits(kde_on_grid(obs_points, centers, h), p_null)
    t_sim = np.empty(n_sim)
    for b in range(n_sim):
        sim = region.sample_uniform(n, rng)
        t_sim[b] = jsd_bits(kde_on_grid(sim, centers, h), p_null)
    p = (1 + int((t_sim >= t_obs).sum())) / (n_sim + 1)
    return {
        "t_obs": t_obs,
        "t_sim": t_sim,
        "p": p,
        "null_median": float(np.median(t_sim)),
        "null_q95": float(np.quantile(t_sim, 0.95)),
        "n": n,
        "h": h,
        "cell": region.cell,
        "n_sim": n_sim,
    }
