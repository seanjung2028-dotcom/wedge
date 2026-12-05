"""brand/folder/brushed.webp (Sat Dec 5): an original brushed-silver texture in the style of the owner's reference: light silver,
fine horizontal brush lines, and broad soft vertical bands of light, as on a sheet of brushed steel.
python3 brushed_gen.py 1800 1500 out.png"""
import numpy as np, sys
from scipy.ndimage import gaussian_filter
from PIL import Image
W, H, out = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
rng = np.random.default_rng(12)
x = np.linspace(0, 1, W)[None, :]; y = np.linspace(0, 1, H)[:, None]
# broad light: a bright band right of centre, a soft one at the left, darker valleys between; a gentle top-to-bottom falloff
xs = x - 0.06 * (y - 0.5)          # the bands lean a little, as light does across a real sheet
band = (0.11 * np.exp(-((xs - 0.63) / 0.09) ** 2) + 0.07 * np.exp(-((xs - 0.18) / 0.12) ** 2) - 0.06 * np.exp(-((xs - 0.43) / 0.11) ** 2)
        - 0.07 * np.exp(-((xs - 0.92) / 0.08) ** 2) - 0.03 * np.exp(-((xs - 0.02) / 0.06) ** 2))
band = band + 0.02 * np.sin(y * 3.1 + x * 2.0) - 0.03 * y
# the brush: long horizontal streaks at several widths, plus a fine grain
def streaks(sy, sx, amp):
    f = gaussian_filter(rng.standard_normal((H, W)), (sy, sx), mode='wrap'); return amp * f / f.std()
brush = streaks(0.5, 45, 0.016) + streaks(0.9, 120, 0.010) + streaks(0.4, 10, 0.014) + streaks(2.5, 300, 0.006)
L = 0.79 + band + brush
L = np.clip(L, 0, 1)
img = np.stack([L * 0.992, L * 0.996, L * 1.0], -1)
Image.fromarray((img * 255).round().astype(np.uint8)).save(out)
