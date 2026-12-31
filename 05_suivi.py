"""Où est le casque ? Une centrale inertielle rapide, une caméra lente, et leur mariage."""
import numpy as np
r = np.random.default_rng(3); dt, T = .002, 20; t = np.arange(0, T, dt); x = .3 * np.sin(1.1 * t) + .1 * np.sin(3.7 * t); acc = np.gradient(np.gradient(x, dt), dt); mes = acc + .05 + r.normal(0, .1, len(t))             # biais de 0,05 m/s²
def suivre(cam=30, sigma=.003, perte=None, imu=True):
    X = np.zeros(3); P = np.diag([1e-4, 1e-2, .01]); F = np.array([[1, dt, -dt * dt / 2], [0, 1, -dt], [0, 0, 1]]); B = np.array([dt * dt / 2, dt, 0]); Q = np.outer(B, B) * .15 ** 2 + np.diag([0, 0, 1e-9]); E = []; pas = int(1 / cam / dt) if cam else 10 ** 9; der = 0.
    for i in range(len(t)):
        if imu: X = F @ X + B * mes[i]; P = F @ P @ F.T + Q
        if i % pas == 0 and cam and not (perte and perte[0] < t[i] < perte[1]):
            z = x[i] + r.normal(0, sigma)
            if imu: K = P[:, 0] / (P[0, 0] + sigma ** 2); X = X + K * (z - X[0]); P = P - np.outer(K, P[0])        # Kalman : position, vitesse, biais
            else: X[0] = z
        E.append(abs(X[0] - x[i]) * 1000)
    return np.array(E)
for n, k in (("inertielle seule", dict(cam=0)), ("caméra seule, 30 images/s", dict(imu=False)), ("les deux", {})): e = suivre(**k); print(f"{n:32s} erreur après 1 s {e[480:520].mean():8.1f} mm   à la fin {e[-500:].mean():9.1f} mm")
e = suivre(perte=(10, 11)); f = suivre(perte=(10, 13)); print(f"caméra masquée 1 s : l'erreur monte à {e[4900:5600].max():.0f} mm ; masquée 3 s : {f[4900:6600].max():.0f} mm")
