"""Projet 3 : piloter un robot lointain avec sa main. Échelle, embrayage, tremblement, retard et mur."""
import numpy as np
def main(but, T, r, dt=.01): t = np.arange(0, T, dt); u = np.clip(t / (T * .7), 0, 1); return t, but * (10 * u ** 3 - 15 * u ** 4 + 6 * u ** 5) + .0006 * np.sin(2 * np.pi * 9 * t + r.uniform(0, 6)) + r.normal(0, .0004, len(t))      # un geste, plus le tremblement naturel, vers 9 Hz
class Teleop:
    def __init__(s, echelle=.5, coupure=2., vmax=.5, bornes=(-.4, .4)): s.k, s.fc, s.v, s.b = echelle, coupure, vmax, bornes; s.robot = s.lisse = 0.; s.ancre = None
    def pas(s, main, gachette, dt=.01):
        """Gâchette lâchée : le robot ne bouge plus et la main se replace. C'est l'embrayage."""
        if not gachette: s.ancre = None; return s.robot
        if s.ancre is None: s.ancre = (main, s.robot); s.lisse = main
        a = 1 - np.exp(-2 * np.pi * s.fc * dt); s.lisse += a * (main - s.lisse); vise = np.clip(s.ancre[1] + s.k * (s.lisse - s.ancre[0]), *s.b); s.robot += np.clip(vise - s.robot, -s.v * dt, s.v * dt); return s.robot
r = np.random.default_rng(0)
t, m = main(.2, 4, r); print("tremblement transmis au robot, en mm (main immobile, dernière seconde)")
for n, k, f in (("directe, 1 pour 1", 1., 1e3), ("échelle 0,3", .3, 1e3), ("échelle 0,3 et filtre à 2 Hz", .3, 2.)): o = Teleop(k, f); x = np.array([o.pas(v, True) for v in m]); print(f"  {n:32s}{1000 * x[-100:].std():5.2f}")
o = Teleop(.5); x = 0; p = 0.; G = []
for _ in range(4):                                       # quatre gestes de 20 cm, main ramenée entre deux
    for v in main(.2, 1.5, r)[1]: p = o.pas(v, True)
    G.append(p)
    for v in np.linspace(.2, 0, 60): o.pas(v, False)
print("embrayage, quatre gestes de 20 cm à l'échelle 0,5 :", " → ".join(f"{100 * g:.0f}" for g in G), "cm (butée logicielle à 40)")
def viser(retard, strategie, but=.15, tol=.005, dt=.01):
    """L'opérateur voit le robot avec du retard et corrige sa main."""
    n = int(retard / dt); h = [0.] * (n + 1); x = 0.; dep = 0.; ok = 0; pause = 0.
    for i in range(6000):
        vu = h[-1 - n]
        if strategie == "continue": x += np.clip(2.2 * (but - vu), -.25, .25) * dt
        elif strategie == "bouger puis attendre":
            if pause <= 0: cible = x + .85 * (but - vu); phase = True; pause = retard + .35 + abs(cible - x) / .2
            x += np.clip(cible - x, -.2 * dt, .2 * dt); pause -= dt
        h.append(x); dep = max(dep, x - but); ok = ok + 1 if abs(x - but) < tol else 0
        if ok * dt > max(.5, retard + .3): return i * dt, dep
    return None, dep
print("\natteindre un point à 15 cm, à 5 mm près      continue            bouger puis attendre")
for R in (.05, .3, .6, 1., 2.): a, b = viser(R, "continue"), viser(R, "bouger puis attendre"); f = lambda z: (f"{z[0]:5.1f} s" if z[0] else "  jamais") + f", dépasse {1000 * z[1]:3.0f} mm"; print(f"  retard {R:4.2f} s                     {f(a):26s} {f(b)}")
