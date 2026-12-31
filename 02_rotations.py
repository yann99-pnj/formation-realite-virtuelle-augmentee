"""Trois angles, une matrice, un quaternion : qui se comporte bien ?"""
import numpy as np
def mul(a, b): w, v, x, u = a[0], a[1:], b[0], b[1:]; return np.r_[w * x - v @ u, w * u + x * v + np.cross(v, u)]
def axe(n, deg): n = np.array(n, float); n /= np.linalg.norm(n); t = np.radians(deg) / 2; return np.r_[np.cos(t), np.sin(t) * n]
def tourner(q, p): return mul(mul(q, np.r_[0, p]), q * [1, -1, -1, -1])[1:]
def euler(l, t, r): return mul(mul(axe([0, 1, 0], l), axe([1, 0, 0], t)), axe([0, 0, 1], r))       # lacet, tangage, roulis
def ecart(a, b): return 2 * np.degrees(np.arccos(min(1, abs(a @ b))))
def slerp(a, b, u):
    c = a @ b; b = b * np.sign(c); w = np.arccos(min(1, abs(c))); return a if w < 1e-9 else (np.sin((1 - u) * w) * a + np.sin(u * w) * b) / np.sin(w)       # le plus court chemin, à vitesse constante
if __name__ == "__main__":
    print("deux réglages d'angles, tête presque au zénith :"); [print(f"  tangage {t}° : lacet +10° ou roulis -10° donnent des orientations écartées de {ecart(euler(10, t, 0), euler(0, t, -10)):5.2f}°") for t in (0, 45, 80, 90)]
    a, b = euler(0, 80, 0), euler(170, 80, 170); D = lambda f: np.array([ecart(f(i / 200), f((i + 1) / 200)) for i in range(200)]); E, S = D(lambda u: euler(170 * u, 80, 170 * u)), D(lambda u: slerp(a, b, u)); print(f"\ndeux regards presque identiques, vers le plafond : par les angles {E.sum():.0f}° parcourus, par slerp {S.sum():.0f}°")
    q = np.array([1., 0, 0, 0]); M = np.eye(3); r = np.random.default_rng(0)
    for _ in range(100000): w = r.normal(0, .02, 3); n = np.linalg.norm(w); q = mul(q, np.r_[np.cos(n / 2), np.sin(n / 2) * w / n]).astype(np.float32).astype(float); K = np.array([[0, -w[2], w[1]], [w[2], 0, -w[0]], [-w[1], w[0], 0]]); M = (M @ (np.eye(3) + K + K @ K / 2)).astype(np.float32).astype(float)
    print(f"\naprès 100 000 petites rotations sans correction : longueur du quaternion {np.linalg.norm(q):.4f} (une division suffit), déterminant de la matrice {np.linalg.det(M):.4f} (elle n'est plus une rotation)")
