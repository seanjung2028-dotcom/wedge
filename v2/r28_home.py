"""Round 28 (Sat Dec 5): the homepage hero gets the owner's four motion-blur photos (two football, two basketball),
crossfading slowly behind "Beyond the game." with a gentle drift in the direction of play. A dark wash from the left and
from the bottom keeps the type readable; the subjects sit on the right. With reduced motion, the first photo stays still.
Photos: brand/hero/hero1-4.webp (grayscale), served as assets/img/hero1-4.webp (build_site.py)."""
BLOBS = ['b7e1c0a4d5f611ee9a3c0242ac120011', 'b7e1c0a4d5f611ee9a3c0242ac120012', 'b7e1c0a4d5f611ee9a3c0242ac120013', 'b7e1c0a4d5f611ee9a3c0242ac120014']
OLD = '<img class="bx-hero-img" src="/_blob/b7e1c0a4d5f611ee9a3c0242ac120010" alt="" onerror="this.remove()">'
FP = ' fetchpriority="high"'
NEW = ''.join(f'<img class="bx-hero-img bx-hero-slide" src="/_blob/{b}" alt="" decoding="async"{FP if i == 0 else ""}>' for i, b in enumerate(BLOBS))
N, STEP = len(BLOBS), 7   # seconds each photo leads
CYCLE = N * STEP
CSS = f'''
/* ---------------- round 28: the hero photos, crossfading ---------------- */
.bx .bx-hero-media {{ background: #0A0A0A; overflow: hidden; }}
.bx .bx-hero-slide {{ opacity: 0; object-position: 66% 50%; filter: grayscale(1) contrast(1.06) brightness(.94); transform-origin: 70% 50%;
  animation: bxSlide {CYCLE}s linear infinite both; will-change: opacity, transform; }}
{''.join(f".bx .bx-hero-slide:nth-child({i + 1}) {{ animation-delay: {i * STEP - 1.4:.1f}s; }}" for i in range(N))}
@keyframes bxSlide {{
  0% {{ opacity: 0; transform: scale(1.07) translateX(1.2%); }}
  {100 / CYCLE * 1.4:.2f}% {{ opacity: 1; }}
  {100 / N:.2f}% {{ opacity: 1; }}
  {100 / N + 100 / CYCLE * 1.4:.2f}% {{ opacity: 0; transform: scale(1.0) translateX(-1.2%); }}
  100% {{ opacity: 0; transform: scale(1.0) translateX(-1.2%); }}
}}
/* the wash that keeps the type readable: from the left, where the words are, and up from the strip */
.bx .bx-hero-media::before {{ content: ''; position: absolute; inset: 0; z-index: 1; pointer-events: none;
  background: linear-gradient(90deg, rgba(10, 10, 10, .9) 0%, rgba(10, 10, 10, .66) 30%, rgba(10, 10, 10, .22) 58%, rgba(10, 10, 10, 0) 78%),
    linear-gradient(0deg, rgba(10, 10, 10, .9) 0%, rgba(10, 10, 10, .35) 22%, rgba(10, 10, 10, 0) 42%),
    linear-gradient(180deg, rgba(10, 10, 10, .55) 0%, rgba(10, 10, 10, 0) 16%); }}
.bx .bx-hero-media::after {{ z-index: 2; }}
@media (max-width: 760px) {{
  /* a phone shows the top of the hero as a wide photo window, so the player stays in frame; the words sit below on black */
  .bx .bx-hero-media {{ inset: 0 0 auto 0; height: 66%; overflow: hidden; }}
  .bx .bx-hero-slide {{ object-position: 80% 45%; }}
  .bx .bx-hero-media::before {{ background: linear-gradient(0deg, #0A0A0A 0%, rgba(10, 10, 10, .72) 22%, rgba(10, 10, 10, .12) 48%, rgba(10, 10, 10, 0) 70%, rgba(10, 10, 10, .45) 100%); }}
}}
/* Recent hits: a line that missed, shown plainly */
.bx .bx-rc li.bx-rc-miss b, .bx .bx-rc li.bx-rc-miss span, .bx .bx-rc li.bx-rc-miss em {{ color: #6B6B6B; }}
@media (prefers-reduced-motion: reduce) {{
  .bx .bx-hero-slide {{ animation: none; opacity: 0; transform: none; }}
  .bx .bx-hero-slide:first-child {{ opacity: 1; }}
}}
'''


def apply(s, js):
    assert s.count(OLD) == 1, 'r28: hero image not found'
    s = s.replace(OLD, NEW)
    k = s.rindex('</style>'); s = s[:k] + CSS + s[k:]
    return s, js
