# How brand/folder/chrome.webp was made (Sat Dec 5): SCALE_W=1380 CALM=0.15 python3 chrome_gen.py 1800 1500 5 out.png "40,0.55,0.19,0.9,0.1,1.2"
"""An original liquid-chrome texture in the style of the owner's reference (neutral silver, deep black folds, hot white highlights,
long flowing waves running across): a warped height field, its normals, and a studio environment reflected off it."""
import numpy as np, sys
from scipy.ndimage import gaussian_filter, map_coordinates
from PIL import Image

W, H = int(sys.argv[1]) if len(sys.argv) > 1 else 1600, int(sys.argv[2]) if len(sys.argv) > 2 else 1200
seed = int(sys.argv[3]) if len(sys.argv) > 3 else 7
KK, T1, W1, T2, W2, T3 = [float(x) for x in (sys.argv[5].split(',') if len(sys.argv) > 5 else '30,0.62,0.16,0.95,0.12,1.15'.split(','))]
rng = np.random.default_rng(seed)
yy, xx = np.mgrid[0:H, 0:W].astype(np.float64)
s = W / float(__import__("os").environ.get("SCALE_W", "1600"))

def field(sig_x, sig_y, amp=1.0):
    f = gaussian_filter(rng.standard_normal((H, W)), (sig_y * s, sig_x * s), mode='wrap')
    return amp * f / (f.std() + 1e-9)

# domain warp: big slow swirls, then a finer one, stretched along the flow
wx = field(260, 170, 110 * s) + field(90, 60, 26 * s)
wy = field(240, 160, 70 * s) + field(80, 50, 18 * s)
X, Y = xx + wx, yy + wy
# the flow: long diagonal waves (folds) + a few large swells, sampled through the warp
ang = np.deg2rad(-14)
u = X * np.cos(ang) - Y * np.sin(ang); v = X * np.sin(ang) + Y * np.cos(ang)
base = field(420, 210, 1.0)
h = (1.0 * np.sin(v / (82 * s) + 2.0 * map_coordinates(base, [Y % H, X % W], order=1, mode='wrap'))
     + 0.42 * np.sin(v / (31 * s) + 1.4 * map_coordinates(field(300, 140), [Y % H, X % W], order=1, mode='wrap'))
     + 1.1 * map_coordinates(field(260, 150), [Y % H, X % W], order=1, mode='wrap'))
h = gaussian_filter(h, 3.0 * s)
# a calmer band along the top (where the folder's title sits): the same metal in long, gentle swells
CALM = float(__import__('os').environ.get('CALM', '0'))
if CALM > 0:
    m = np.clip(1 - (yy / H - CALM) / 0.12, 0, 1); m = m * m * (3 - 2 * m)
    h = h * (1 - 0.75 * m) + gaussian_filter(h, 22 * s) * 0.75 * m
k = KK
gy, gx = np.gradient(h)
nx, ny, nz = -gx * k, -gy * k, np.ones_like(h)
n = np.sqrt(nx * nx + ny * ny + nz * nz); nx, ny, nz = nx / n, ny / n, nz / n
t = np.arccos(np.clip(nz, -1, 1)); ph = np.arctan2(ny, nx)
# chrome bands by tilt: flat faces mirror the bright studio ceiling, the turn of a fold goes black, the far side catches a rim
key = np.cos(ph - np.deg2rad(-135))           # light from the top left
L = 0.60 + 0.26 * key * np.sin(t) + 0.08 * np.cos(2 * ph) * np.sin(t) + 0.10 * (1 - yy / H)
L -= 0.92 * np.exp(-((t - T1) / W1) ** 2) * (0.62 + 0.38 * -key)
L += 0.55 * np.exp(-((t - T2) / W2) ** 2) * (0.55 + 0.45 * key)
L -= 0.70 * np.clip((t - T3) / 0.3, 0, 1)
# reflected softboxes: a broad glow and a hot core
lx, ly, lz = -0.45, -0.55, 0.70; ln = (lx * lx + ly * ly + lz * lz) ** .5; lx, ly, lz = lx / ln, ly / ln, lz / ln
rx, ry, rz = 2 * nz * nx, 2 * nz * ny, 2 * nz * nz - 1
rl = np.clip(rx * lx + ry * ly + rz * lz, 0, 1)
L += 0.45 * rl ** 14 + 1.0 * rl ** 140
L = np.clip(L, 0, 1.25); L = np.clip(L / 1.05, 0, 1)
L = gaussian_filter(L, 0.6 * s)
# silver with cool shadows: black-blue in the deepest folds, neutral mids, near-white highlights
ramp = np.array([[0.0, 10, 12, 17], [0.35, 92, 96, 104], [0.6, 168, 171, 176], [1.0, 252, 252, 253]])
img = np.stack([np.interp(L, ramp[:, 0], ramp[:, c]) for c in (1, 2, 3)], -1) / 255
Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8)).save(sys.argv[4] if len(sys.argv) > 4 else 'chrome.png')
