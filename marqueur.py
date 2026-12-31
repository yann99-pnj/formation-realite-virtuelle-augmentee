"""Une fausse caméra, un vrai détecteur : fabriquer une vue d'un marqueur ArUco, puis retrouver sa position."""
import cv2, numpy as np
K = np.array([[620., 0, 320], [0, 620, 240], [0, 0, 1]]); DICO = cv2.aruco.getPredefinedDictionary(cv2.aruco.DICT_4X4_50); DET = cv2.aruco.ArucoDetector(DICO); DET.setDetectorParameters((lambda p: (setattr(p, "cornerRefinementMethod", cv2.aruco.CORNER_REFINE_SUBPIX), p)[1])(cv2.aruco.DetectorParameters()))
def coins(c): return np.array([[-c, c, 0], [c, c, 0], [c, -c, 0], [-c, -c, 0]], np.float32) / 2
def pose(d, inc=0., tour=0., x=0., y=0.): R = cv2.Rodrigues(np.radians([180. , 0, 0]))[0]; return cv2.Rodrigues(np.radians([inc, 0, 0]))[0] @ R @ cv2.Rodrigues(np.radians([0, 0, tour]))[0], np.array([x, y, d])
def projeter(P, R, t): q = (R @ np.atleast_2d(P).T).T + t; return (q[:, :2] / q[:, 2:]) @ K[:2, :2].T + K[:2, 2]
def photo(R, t, cote=.1, ident=7, bruit=4., flou=0., r=np.random.default_rng(0), fond=None):
    s = 2; m = cv2.copyMakeBorder(cv2.aruco.generateImageMarker(DICO, ident, 240), 40, 40, 40, 40, cv2.BORDER_CONSTANT, value=255); g = cote / 2 * 320 / 240; Q = np.array([[-g, g, 0], [g, g, 0], [g, -g, 0], [-g, -g, 0]]); H = cv2.getPerspectiveTransform(np.float32([[0, 0], [320, 0], [320, 320], [0, 320]]), np.float32(projeter(Q, R, t) * s)); I = cv2.warpPerspective(m, H, (640 * s, 480 * s), flags=cv2.INTER_AREA if t[2] < .4 else cv2.INTER_LINEAR, borderValue=150 if fond is None else 0)
    if fond is not None: M = cv2.warpPerspective(np.full_like(m, 255), H, (640 * s, 480 * s)); F = cv2.resize(fond, (640 * s, 480 * s)); I = np.where(M[..., None] > 127, I[..., None], F).astype(np.uint8)
    I = cv2.resize(I, (640, 480), interpolation=cv2.INTER_AREA); I = cv2.GaussianBlur(I, (0, 0), flou) if flou else I; return np.clip(I + r.normal(0, bruit, I.shape), 0, 255).astype(np.uint8)
def trouver(I, cote=.1):
    c, ids, _ = DET.detectMarkers(I)
    if ids is None: return None
    ok, rv, tv = cv2.solvePnP(coins(cote), np.reshape(c[0], (4, 2)), K, None, flags=cv2.SOLVEPNP_IPPE_SQUARE); return cv2.Rodrigues(rv)[0], tv.ravel(), int(ids.ravel()[0]), np.reshape(c[0], (4, 2))
