"""Ce que voit un œil dans un casque : relief et netteté."""
import math
EIP = 63.                                                # écart entre les yeux, en mm (moyenne ; de 54 à 74 selon les personnes)
print("distance   les yeux convergent de   différence visible si l'on recule de")
for d in (.3, .5, 1, 2, 5, 20): a = 2 * math.atan(EIP / 2000 / d); s = math.radians(20 / 3600); print(f"  {d:4.1f} m          {math.degrees(a):5.2f}°                 {1000 * s * d * d / (EIP / 1000):7.1f} mm")       # acuité stéréo d'environ 20 secondes d'arc
print("\npixels par degré : l'œil en distingue environ 60")
for n, px, ch in (("casque de 2016", 1080, 100), ("casque courant", 2064, 104), ("casque haut de gamme", 3660, 100), ("écran de bureau à 60 cm", 1920, 47)): print(f"  {n:26s}{px / ch:5.0f}   une lettre lisible fait au moins {5 * 60 / (px / ch) * 1.6 / 60:.1f}° , soit {1000 * math.tan(math.radians(5 * 60 / (px / ch) * 1.6 / 60)) * 2:.0f} mm à 2 m")
