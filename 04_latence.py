"""La tête tourne, l'image arrive en retard : le monde glisse. Prévoir, puis corriger au dernier moment."""
import numpy as np
r = np.random.default_rng(1); dt = .001; t = np.arange(0, 20, dt); w = np.zeros(len(t))
for d in np.arange(.5, 19, 1.3): k = (t > d) & (t < d + .45); w[k] += r.choice([-1, 1]) * r.uniform(60, 220) * np.sin(np.pi * (t[k] - d) / .45) ** 2          # des regards rapides, en degrés par seconde
a = np.cumsum(w) * dt; g = w + r.normal(0, 1, len(t))
def erreur(ret, prevoir=False, warp=0):
    n = int(ret / dt); i = np.arange(n + 5, len(t)); vu = a[i - n]
    if prevoir: vu = vu + g[i - n] * ret
    if warp: m = int(warp / dt); vu = a[i - m] + (g[i - m] * warp if prevoir else 0)                      # on retourne l'image finie, avec la dernière mesure
    e = abs(vu - a[i]); return np.sqrt((e ** 2).mean()), e.max()
print("retard entre la tête et l'écran        glissement du monde : typique, pire"); 
for n, k in (("100 ms, vieux casque", dict(ret=.1)), ("50 ms", dict(ret=.05)), ("20 ms", dict(ret=.02)), ("50 ms, avec prévision", dict(ret=.05, prevoir=True)), ("50 ms, image retournée 5 ms avant", dict(ret=.05, warp=.005)), ("les deux", dict(ret=.05, prevoir=True, warp=.005))): x, y = erreur(**k); print(f"  {n:38s}{x:6.2f}°{y:9.2f}°")
print("budget d'une image : " + ", ".join(f"{h} Hz → {1000 / h:.1f} ms" for h in (72, 90, 120)))
