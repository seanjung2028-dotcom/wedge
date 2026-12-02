"""Helmets v2 (Wed Dec 2, Jason's note: every team its own helmet in its own colors). The published helmets came in pairs that
looked alike (Atlanta and Pittsburgh, Carolina and Las Vegas, the navy teams). This recolors one base helmet (Kansas City's, a red
shell with a white facemask, so the shell and the facemask separate cleanly) into each team's shell and facemask colors, keeping
the photo's shading and highlights. Writes helm/v2/<TEAM>.webp; COLORS below is the source of truth (no two teams share a pair)."""
import numpy as np, colorsys
from PIL import Image
W = '/home/claude/wedger/'
COLORS = {  # team: (shell, facemask)
    'ARI': ('#F1F2F3', '#111111'), 'ATL': ('#1A1C1F', '#A71930'), 'BAL': ('#241773', '#9E7C0C'), 'BUF': ('#F1F2F3', '#C60C30'),
    'CAR': ('#A5ACAF', '#0085CA'), 'CHI': ('#0B162A', '#0B162A'), 'CIN': ('#FB4F14', '#111111'), 'CLE': ('#FF3C00', '#E9EAEC'),
    'DAL': ('#9AA6B2', '#A5ACAF'), 'DEN': ('#0A2343', '#FB4F14'), 'DET': ('#0076B6', '#B0B7BC'), 'GB': ('#FFB612', '#203731'),
    'HOU': ('#03202F', '#A71930'), 'IND': ('#F1F2F3', '#002C5F'), 'JAX': ('#006778', '#D7A22A'), 'KC': ('#E31837', '#E9EAEC'),
    'LV': ('#A5ACAF', '#111111'), 'LAC': ('#0080C6', '#FFC20E'), 'LAR': ('#003594', '#FFC20E'), 'MIA': ('#F1F2F3', '#008E97'),
    'MIN': ('#4F2683', '#111111'), 'NE': ('#B0B7BC', '#002244'), 'NO': ('#C9B37E', '#101820'), 'NYG': ('#0B2265', '#9DA3AA'),
    'NYJ': ('#125740', '#E9EAEC'), 'PHI': ('#004C54', '#A5ACAF'), 'PIT': ('#101820', '#FFB612'), 'SF': ('#B3995D', '#AA0000'),
    'SEA': ('#002244', '#69BE28'), 'TB': ('#4A4540', '#111111'), 'TEN': ('#0C2340', '#4B92DB'), 'WSH': ('#5A1414', '#FFB612'),
}
assert len(set(COLORS.values())) == len(COLORS), 'two teams share a helmet'
base = Image.open(W + 'helm/base_KC.webp')   # the published Kansas City helmet before this round.convert('RGBA')
A = np.asarray(base).astype(float) / 255; rgb, al = A[..., :3], A[..., 3]
r, g, b = rgb[..., 0], rgb[..., 1], rgb[..., 2]
mx, mn = rgb.max(-1), rgb.min(-1); sat = np.where(mx > 0, (mx - mn) / (mx + 1e-9), 0)
hue = np.vectorize(lambda R, G, B: colorsys.rgb_to_hsv(R, G, B)[0])(r, g, b)
lum = rgb @ np.array([.2126, .7152, .0722])
H, Wd = lum.shape; yy, xx = np.mgrid[0:H, 0:Wd] / np.array([H, Wd])[:, None, None]
from scipy import ndimage as ndi
shell = (sat > .35) & ((hue < .06) | (hue > .93)) & (al > .2)                     # the red shell
shell = ndi.binary_fill_holes(ndi.binary_closing(shell, iterations=6)) & (al > .2)   # with the glossy highlights inside it
mask = (sat < .16) & (lum > .55) & (xx > .48) & (yy > .3) & (al > .2)                        # the white facemask (right half)
shell = shell & ~mask
def hx(h): return np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)]) / 255
ref_s = np.median(lum[shell & (sat > .35)]); ref_m = np.median(lum[mask])
def paint(out, sel, target, ref):
    t = hx(target); tl = t @ np.array([.2126, .7152, .0722])
    k = lum[sel] / max(ref, 1e-3)                                                   # the photo's shading, relative to the base color
    base_c = t[None, :] * np.clip(k, 0, 1.0)[:, None]
    hi = np.clip((k - 1.0) * .32, 0, .8)[:, None]                                  # highlights brighter than the base color go part way to white
    dark = tl < .12
    if dark: base_c = base_c + (np.clip(k, 0, 1.2)[:, None] - .55).clip(0) * .22      # very dark shells keep a little sheen
    out[sel] = np.clip(base_c + hi * (1 - base_c), 0, 1)
for team, (sh, fm) in COLORS.items():
    out = rgb.copy()
    paint(out, shell, sh, ref_s); paint(out, mask, fm, ref_m)
    im = Image.fromarray((np.dstack([out, al]) * 255).round().astype(np.uint8), 'RGBA')
    im.save(W + f'helm/v2/{team}.webp', 'WEBP', quality=88, method=6)
print('shell px', int(shell.sum()), 'mask px', int(mask.sum()), 'teams', len(COLORS))
