import numpy as np; from marqueur import *
r = np.random.default_rng(2)
def essai(d, inc, n=40, **k):
    ep, er, vus = [], [], 0
    for _ in range(n):
        R, t = pose(d, inc + r.uniform(-1, 1), r.uniform(0, 360), r.uniform(-.05, .05) * d, r.uniform(-.05, .05) * d); x = trouver(photo(R, t, r=r, **k))
        if x and x[2] == 7: vus += 1; ep.append(np.linalg.norm(x[1] - t)); er.append(np.degrees(np.arccos(np.clip((np.trace(x[0].T @ R) - 1) / 2, -1, 1))))
    return f"vu {100 * vus / n:3.0f} %" + (f"   position ± {1000 * np.median(ep):5.1f} mm   angle ± {np.median(er):4.1f}°   pire angle {max(er):5.1f}°" if vus else "")
print("marqueur de 10 cm, caméra de 640 x 480"); [print(f"  à {d:3.1f} m, incliné de {i:2d}° : {essai(d, i)}") for d, i in ((.5, 30), (1, 30), (2, 30), (4, 30), (1, 0), (1, 60), (1, 80))]
print(f"  à 1 m, 30°, image floue      : {essai(1, 30, flou=3.)}"); print(f"  à 1 m, marqueur déclaré à 9 cm au lieu de 10 : distance lue {trouver(photo(*pose(1, 30)), .09)[1][2]:.2f} m")
