"""Projet 1 : un bras de robot posé sur une feuille de papier, en réalité augmentée. Aucune caméra : la vidéo est fabriquée, donc la vérité est connue."""
import cv2, numpy as np; from marqueur import *
r = np.random.default_rng(5); C = .10
def bureau():
    y, x = np.mgrid[0:480, 0:640]; b = np.stack([x * 0 + 120 + 8 * np.sin(y / 9 + 3 * np.sin(x / 90)), x * 0 + 158 + 9 * np.sin(y / 9 + 3 * np.sin(x / 90)), x * 0 + 188 + 9 * np.sin(y / 9 + 3 * np.sin(x / 90))], -1); return np.clip(b, 0, 255).astype(np.uint8)
FOND = bureau()
def boite(c, t, R=np.eye(3), o=np.zeros(3)): S = np.array([[x, y, z] for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]) * np.array(t) / 2 + c; S = S @ R.T + o; return [S[list(q)] for q in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3))]
def rot(a, axe): return cv2.Rodrigues(np.array(axe, float) * a)[0]
def bras(q):
    """Trois articulations. z sort de la feuille."""
    F = [(f, (150, 140, 130)) for f in boite((0, 0, .008), (.07, .07, .016))]; R = rot(q[0], (0, 0, 1)); o = np.array([0, 0, .016]); F += [(f, (90, 90, 95)) for f in boite((0, 0, .015), (.035, .035, .03), R, o)]; o = o + [0, 0, .03]
    R = R @ rot(q[1], (0, 1, 0)); F += [(f, (50, 130, 240)) for f in boite((0, 0, .04), (.018, .022, .08), R, o)]; o = o + R @ [0, 0, .08]; R = R @ rot(q[2], (0, 1, 0)); F += [(f, (60, 170, 250)) for f in boite((0, 0, .032), (.014, .018, .064), R, o)]; o = o + R @ [0, 0, .064]; return F + [(f, (70, 70, 75)) for f in boite((0, 0, .008), (.026, .01, .016), R, o)]
def incruster(I, R, t, q):
    J = I.copy(); L = []
    for f, c in bras(q): p = f @ R.T + t; n = np.cross(p[1] - p[0], p[2] - p[0]); n /= np.linalg.norm(n) + 1e-12; L.append((p[:, 2].mean(), projeter(f, R, t), tuple(int(v * (.55 + .45 * abs(n @ [.4, -.7, -.6]))) for v in c)))
    for _, p, c in sorted(L, key=lambda a: -a[0]): cv2.fillConvexPoly(J, np.round(p * 16).astype(np.int32), c, cv2.LINE_AA, 4)
    return J
class Lisseur:
    """Filtre « 1 euro » : fort quand rien ne bouge, léger quand ça va vite."""
    def __init__(s, mini=1., beta=20., dt=1 / 30): s.m, s.b, s.dt, s.x, s.d = mini, beta, dt, None, 0.
    def __call__(s, x):
        if s.x is None: s.x = x; return x
        k = lambda f: 1 / (1 + 1 / (2 * np.pi * f * s.dt)); s.d = s.d + k(1.) * ((x - s.x) / s.dt - s.d); s.x = s.x + k(s.m + s.b * np.linalg.norm(s.d)) * (x - s.x); return s.x
def camera(i): u = i / 30; mv = 0 if u < 3 else np.sin((u - 3) * 1.4); return pose(.42 + .06 * mv, 38 + 10 * mv, 20 + 25 * mv, .04 * mv, .02)
if __name__ == "__main__":
    lt, ln = Lisseur(), Lisseur(1., 3.); B, S, vus, im = [], [], 0, []
    for i in range(210):
        R, t = camera(i); cache = 100 <= i < 106; I = photo(R, t, C, bruit=5., r=r, fond=FOND)
        if cache: cv2.rectangle(I, (250, 170), (420, 330), (150, 175, 215), -1)
        x = trouver(I, C); q = (.8 * np.sin(i / 20), .5 + .3 * np.sin(i / 13), .9 + .4 * np.sin(i / 17))
        if x: vus += 1; Rm, tm = x[0], x[1]; ts = lt(tm); n = ln(Rm.reshape(9)).reshape(3, 3); U, _, V = np.linalg.svd(n); Rs = U @ V        # la moyenne de deux rotations n'en est pas une : on la remet d'équerre
        bout = np.array([[0, 0, .15]]); B.append((projeter(bout, Rm, tm) - projeter(bout, R, t))[0]); S.append((projeter(bout, Rs, ts) - projeter(bout, R, t))[0])
        if i in (20, 150): im.append(incruster(I, Rs, ts, q))
    B, S = np.array(B), np.array(S); trem = lambda E: np.sqrt((np.diff(E[:88], axis=0) ** 2).sum(1).mean()); ret = lambda E: np.sqrt((E[110:] ** 2).sum(1).mean()); print(f"marqueur trouvé sur {vus} images de 210 (caché pendant 6)"); print(f"haut du bras virtuel, caméra immobile : tremblement brut {trem(B):.2f} pixel, lissé {trem(S):.2f}"); print(f"caméra en mouvement : écart brut {ret(B):.2f} pixels, lissé {ret(S):.2f}"); cv2.imwrite("ra.jpg", np.hstack([im[0][60:460, 90:590], np.full((400, 14, 3), 255, np.uint8), im[1][60:460, 90:590]]), [cv2.IMWRITE_JPEG_QUALITY, 88])
