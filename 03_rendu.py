"""Du monde aux deux écrans : chaque œil a sa caméra. Rendu écrit à la main."""
import numpy as np; from PIL import Image, ImageDraw
def vue(oeil, vers, haut=(0, 1, 0)): z = np.array(oeil, float) - vers; z /= np.linalg.norm(z); x = np.cross(haut, z); x /= np.linalg.norm(x); y = np.cross(z, x); M = np.eye(4); M[:3, :3] = x, y, z; M[:3, 3] = -M[:3, :3] @ oeil; return M
def projection(ch, pres=.05, loin=100., rapport=1.): f = 1 / np.tan(np.radians(ch) / 2); return np.array([[f / rapport, 0, 0, 0], [0, f, 0, 0], [0, 0, (loin + pres) / (pres - loin), 2 * loin * pres / (pres - loin)], [0, 0, -1, 0]])
def boite(c, t, coul): c, t = np.array(c), np.array(t) / 2; S = np.array([[x, y, z] for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]) * t + c; return [(S[list(q)], coul) for q in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3))]
def scene():
    F = []
    for i in range(-4, 5):
        for j in range(-6, 3): F.append((np.array([[i, 0, j], [i + 1, 0, j], [i + 1, 0, j + 1], [i, 0, j + 1]]) * .5, (214, 222, 229) if (i + j) % 2 else (188, 199, 209)))
    for b in (((0, .35, -1.5), (.7, .7, .5), (120, 132, 143)), ((0, .95, -1.5), (.14, .5, .14), (235, 120, 50)), ((.22, 1.2, -1.42), (.55, .12, .12), (235, 120, 50)), ((.5, 1.02, -1.36), (.06, .3, .06), (60, 66, 72)), ((-.55, .5, -.9), (.16, .16, .16), (40, 140, 190))): F += boite(*b)
    return F
def dessiner(V, P, n=440, s=2):
    I = Image.new("RGB", (n * s, n * s), (238, 243, 247)); d = ImageDraw.Draw(I); A = []
    for f, c in scene():
        p = np.c_[f, np.ones(4)] @ V.T
        if (p[:, 2] > -.06).any(): continue
        k = np.cross(p[1, :3] - p[0, :3], p[2, :3] - p[0, :3]); k /= np.linalg.norm(k); q = p @ P.T; q = q[:, :2] / q[:, 3:]; A.append((p[:, 2].mean() - (f[:, 1].max() < .01) * 9, [tuple(((x + 1) * n * s / 2, (1 - y) * n * s / 2)) for x, y in q], tuple(int(v * (.62 + .38 * abs(k[2]))) for v in c)))
    for _, q, c in sorted(A, key=lambda a: a[0]): d.polygon(q, fill=c)
    return I.resize((n, n), Image.LANCZOS)
if __name__ == "__main__":
    e = np.array([.1, 1.45, .4]); dr = np.array([1., 0, 0]); P = projection(75); L = []
    for x in (-.0315, .0315): o = e + dr * x; L.append(dessiner(vue(o, o + [0, -.32, -1]), P))
    W = Image.new("RGB", (900, 440), "white"); W.paste(L[0], (0, 0)); W.paste(L[1], (460, 0)); W.quantize(64).save("stereo.png")
    print("décalage d'un même point entre les deux images de 440 pixels"); 
    for n, p in (("cube bleu, à 1,6 m", (-.55, .5, -.9)), ("robot, à 2 m", (0, .95, -1.5)), ("mur, à 10 m", (0, 1.4, -9.6))):
        u = [(lambda q: (q[0] / q[3] + 1) * 220)(P @ vue(e + dr * x, e + dr * x + [0, -.32, -1]) @ np.r_[p, 1]) for x in (-.0315, .0315)]; print(f"  {n:22s}{u[0] - u[1]:5.1f} pixels")
