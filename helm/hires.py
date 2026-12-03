"""Helmets for sharp screens (Thu Dec 3). The helmets are cut from a small reference photo, so the published 320 px images were
blurry where the Research banner shows them at up to 230 CSS px (460-690 screen pixels). This upscales each finished helmet in
helm/out/ to 720 px: Lanczos on premultiplied colour, the edge colours refilled from the helmet's own interior (no light fringe
from the photo's old background), an unsharp mask, and a firmer silhouette. Writes helm/out_hi/<TEAM>.webp, which the site uses.
A sharper source photo would still beat this; drop it in as helm/ref.png and rebuild the helmets."""
import sys, glob, os, cv2, numpy as np
from PIL import Image
W = '/home/claude/wedger/'
Wt, AMT, RAD = 720, .6, 1.6
def hires(src, dst):
    A = np.asarray(Image.open(src).convert('RGBA')).astype(np.float32) / 255
    h, w = A.shape[:2]; Ht = round(h * Wt / w)
    al = A[..., 3]; pm = A[..., :3] * al[..., None]
    up_pm = cv2.resize(pm, (Wt, Ht), interpolation=cv2.INTER_LANCZOS4)
    up_al = cv2.resize(al, (Wt, Ht), interpolation=cv2.INTER_LANCZOS4).clip(0, 1)
    rgb = (up_pm / np.maximum(up_al[..., None], 1e-4)).clip(0, 1)
    inner = up_al > .92
    band = (up_al > .01) & ~inner                                         # the soft edge: refill its colour from inside the helmet
    rgb8 = (rgb * 255).astype(np.uint8)
    fill = cv2.inpaint(rgb8, (band | (up_al <= .01)).astype(np.uint8) * 255, 4, cv2.INPAINT_TELEA).astype(np.float32) / 255
    rgb = np.where(inner[..., None], rgb, fill)
    rgb = (rgb + AMT * (rgb - cv2.GaussianBlur(rgb, (0, 0), RAD))).clip(0, 1)
    t = ((up_al - .3) / .6).clip(0, 1); a2 = t * t * (3 - 2 * t)         # firmer silhouette
    Image.fromarray((np.dstack([rgb, a2]) * 255 + .5).astype(np.uint8), 'RGBA').save(dst, 'WEBP', quality=90, method=6)
if __name__ == '__main__':
    os.makedirs(W + 'helm/out_hi', exist_ok=True)
    fs = sorted(glob.glob(W + 'helm/out/*.webp'))
    for f in fs: hires(f, W + 'helm/out_hi/' + os.path.basename(f))
    print('helmets', len(fs), '->', Wt, 'px')
