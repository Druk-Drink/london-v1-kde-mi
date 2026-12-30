"""実装のスモークテスト: 小さい反復数でケースA/Cと較正を確認する。

較正チェック: 一様データを「実測」としたとき p 値が一様分布に近いこと
（ここでは簡易に、数回の繰り返しで p が極端に偏らないことのみ確認）。
"""

import time

import numpy as np

from london_kde_jsd.core import mc_test_uniform
from london_kde_jsd.data import REGION_A, REGION_C, load_impacts
from london_kde_jsd.ripley import mad_test_uniform

rng = np.random.default_rng(42)

v1 = load_impacts("V1")
v2 = load_impacts("V2")
a_pts = v1[REGION_A.contains(v1)]
c_pts = v2[REGION_C.contains(v2)]
print(f"ケースA領域内 V-1: {len(a_pts)} 発（期待: 約532）, 面積 {REGION_A.area_km2:.0f} km2")
print(f"ケースC領域内 V-2: {len(c_pts)} 発（期待: 約64）, 面積 {REGION_C.area_km2:.0f} km2")

t0 = time.time()
res_a = mc_test_uniform(a_pts, REGION_A, h=500, n_sim=499, rng=rng)
print(f"[JSD] ケースA: T_obs={res_a['t_obs']:.5f} bit, p={res_a['p']:.3f} "
      f"(null中央値 {res_a['null_median']:.5f}) {time.time()-t0:.1f}s")

t0 = time.time()
res_c = mc_test_uniform(c_pts, REGION_C, h=500, n_sim=499, rng=rng)
print(f"[JSD] ケースC: T_obs={res_c['t_obs']:.5f} bit, p={res_c['p']:.3f} "
      f"(null中央値 {res_c['null_median']:.5f}) {time.time()-t0:.1f}s")

# 較正チェック: 一様データを実測扱いにしたときの p 値
ps = []
for _ in range(5):
    fake = REGION_A.sample_uniform(len(a_pts), rng)
    ps.append(mc_test_uniform(fake, REGION_A, h=500, n_sim=199, rng=rng)["p"])
print(f"較正チェック（一様データ5回の p 値）: {[round(p, 2) for p in ps]}")

r_grid = np.arange(100, 3001, 100)
t0 = time.time()
rip_c = mad_test_uniform(c_pts, REGION_C, r_grid, n_sim=499, rng=rng)
print(f"[Ripley L/MAD] ケースC: p={rip_c['p']:.3f}, ピーク距離 {rip_c['peak_r']:.0f} m "
      f"{time.time()-t0:.1f}s")
