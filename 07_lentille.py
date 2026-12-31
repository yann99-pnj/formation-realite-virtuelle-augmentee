"""La lentille du casque déforme l'image. On la déforme donc à l'envers, d'avance."""
import numpy as np; from PIL import Image, ImageDraw
K1, K2 = .22, .10
def lentille(r): return r * (1 + K1 * r ** 2 + K2 * r ** 4)      # ce que fait le verre : il écarte les bords
def inverse(y):
    x = np.array(y, float)
    for _ in range(12): x = x - (lentille(x) - y) / (1 + 3 * K1 * x ** 2 + 5 * K2 * x ** 4)      # Newton
    return x
def grille(f, n=300):
    I = Image.new("RGB", (n * 2, n * 2), "white"); d = ImageDraw.Draw(I)
    for k in np.linspace(-.9, .9, 10):
        for s in (0, 1): u = np.linspace(-.9, .9, 80); p = np.c_[u, np.full(80, k)] if s else np.c_[np.full(80, k), u]; r = np.hypot(*p.T); q = p * (f(r) / np.maximum(r, 1e-9))[:, None]; d.line([tuple(v) for v in (q * .68 + 1) * n], fill=(11, 95, 140) if s else (190, 80, 20), width=5)
    return I.resize((n, n), Image.LANCZOS)
if __name__ == "__main__":
    W = Image.new("RGB", (920, 300), "white"); [W.paste(grille(f), (i * 310, 0)) for i, f in enumerate((lentille, inverse, lambda r: lentille(inverse(r))))]; W.quantize(32).save("lentille.png")
    R = np.linspace(0, .95, 20); print(f"écart restant après correction : {np.abs(lentille(inverse(R)) - R).max():.1e}"); print("au bord, un pixel de l'écran couvre", f"{(lentille(.9) - lentille(.89)) / (lentille(.01)):.2f}", "fois plus d'angle qu'au centre : c'est moins net")
    for n, k in (("rouge", .985), ("vert", 1.), ("bleu", 1.018)): print(f"  {n:5s} : le verre grossit {k:.3f} fois ; sans correction par couleur, décalage au bord de {abs(k - 1) * lentille(.8) * 1000:4.1f} pixels sur 1000")
