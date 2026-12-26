"""Draws the game's icon: one lit candle-lantern and a spade in a ring of the four seasons. Writes assets/ui/icon.png and tools/build/icon.ico."""
import os, sys, numpy as np
from PIL import Image, ImageDraw, ImageFilter
R = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")); N = 1024; K = 2; W = N * K
def layer(): i = Image.new("RGBA", (W, W), (0, 0, 0, 0)); return i, ImageDraw.Draw(i)
def P(*a): return [(x * W, y * W) for x, y in a]
yy, xx = np.mgrid[0:W, 0:W] / W; d = np.hypot(xx - .5, yy - .5); rng = np.random.default_rng(4)
def noise(o=5):
    n = np.zeros((W, W), np.float32)
    for k in range(o): s = 4 * 2 ** k; a = Image.fromarray((rng.random((s, s)) * 255).astype(np.uint8)).resize((W, W), Image.BICUBIC); n += np.asarray(a, np.float32) / 255 / 2 ** k
    return (n - n.min()) / (n.max() - n.min())
n1 = noise(); warm = np.clip(1 - np.hypot(xx - .5, (yy - .56) * 1.05) / .46, 0, 1) ** 1.25
bg = np.stack([26 + 214 * warm + 26 * n1, 20 + 128 * warm ** 1.25 + 15 * n1, 26 + 42 * warm ** 1.7 + 9 * n1], -1)
A = np.clip((.478 - d) * W / 2.5, 0, 1); im = Image.fromarray(np.dstack([np.clip(bg, 0, 255), A * 255]).astype(np.uint8), "RGBA")
# hills
for y0, c, s in [(.66, (92, 46, 26), 1), (.735, (54, 28, 24), 2), (.81, (24, 15, 18), 3)]:
    l, g = layer(); x = np.linspace(0, 1, 260); y = y0 + .028 * np.sin(x * 7 * s ** .5 + s * 2) + .018 * np.sin(x * 17 + s * 5); g.polygon([(0, W)] + [(a * W, b * W) for a, b in zip(x, y)] + [(W, W)], fill=c + (255,)); im.alpha_composite(l)
# spade, planted
def ink(draw, c=(16, 11, 13, 255), glow=(255, 196, 96), gr=0.006):
    l, g = layer(); draw(g, c); rim = l.split()[3].filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(W * gr)); h = Image.new("RGBA", (W, W), glow + (0,)); h.putalpha(rim.point(lambda v: int(v * .85))); im.alpha_composite(h); im.alpha_composite(l)
def spade(g, c):
    def r(x, y): a = -.20; X = x - .335; Y = y - .8; return (.335 + X * np.cos(a) - Y * np.sin(a), .8 + X * np.sin(a) + Y * np.cos(a))
    g.polygon(P(r(.321, .30), r(.349, .30), r(.351, .74), r(.319, .74)), fill=c); g.polygon(P(r(.262, .272), r(.408, .272), r(.404, .306), r(.266, .306)), fill=c)
    g.polygon(P(r(.255, .665), r(.415, .665), r(.418, .80), r(.392, .87), r(.335, .915), r(.278, .87), r(.252, .80)), fill=c)
ink(spade)
def lamp(g, c):
    g.arc([.50 * W, .245 * W, .70 * W, .46 * W], 180, 360, fill=c, width=int(.016 * W)); g.polygon(P((.505, .40), (.60, .325), (.695, .40)), fill=c); g.rectangle([.492 * W, .395 * W, .708 * W, .428 * W], fill=c); g.rectangle([.485 * W, .69 * W, .715 * W, .735 * W], fill=c)
    for x in (.503, .679): g.rectangle([x * W, .42 * W, (x + .018) * W, .70 * W], fill=c)
    for x in (.541, .652): g.rectangle([x * W, .42 * W, (x + .008) * W, .70 * W], fill=c)
l, g = layer(); g.rectangle([.505 * W, .42 * W, .695 * W, .70 * W], fill=(255, 176, 66, 235)); im.alpha_composite(l.filter(ImageFilter.GaussianBlur(3)))
f = np.exp(-((xx - .6) / .16) ** 2 - ((yy - .565) / .2) ** 2); im.alpha_composite(Image.fromarray(np.dstack([np.full((W, W), 255), np.full((W, W), 214), np.full((W, W), 128), np.clip(f * 210, 0, 255) * (A > 0)]).astype(np.uint8), "RGBA"))
l, g = layer(); g.polygon([((.6 + r * np.sin(t) * (1 - .55 * max(0, -np.cos(t)))) * W, (.545 + .085 * np.cos(t) - (.03 if np.cos(t) < -.9 else 0)) * W) for t in np.linspace(0, 2 * np.pi, 60) for r in [.036]], fill=(255, 250, 224, 255)); g.rectangle([.583 * W, .63 * W, .617 * W, .695 * W], fill=(255, 236, 200, 255)); im.alpha_composite(l.filter(ImageFilter.GaussianBlur(W * .003)))
ink(lamp)
im.putalpha(Image.fromarray(np.minimum(np.asarray(im.split()[3], np.float32), A * 255).astype(np.uint8)))
# the ring of the year
l, g = layer(); c = W / 2; SEA = [(206, 120, 40), (120, 172, 224), (226, 138, 164), (240, 198, 84)]
for r, w, col in [(.482, .034, (30, 19, 14)), (.476, .006, (222, 172, 84)), (.446, .004, (222, 172, 84))]: g.ellipse([c - r * W, c - r * W, c + r * W, c + r * W], outline=col + (255,), width=int(w * W))
for k, col in enumerate(SEA):
    a = -np.pi / 2 + k * np.pi / 2; x, y = c + np.cos(a) * .463 * W, c + np.sin(a) * .463 * W; q = .034 * W; g.ellipse([x - q, y - q, x + q, y + q], fill=(30, 19, 14, 255), outline=(222, 172, 84, 255), width=int(.006 * W)); q *= .52; g.ellipse([x - q, y - q, x + q, y + q], fill=col + (255,))
im.alpha_composite(l); m = im.split()[3]; im = im.resize((N, N), Image.LANCZOS); os.makedirs(R + "/assets/ui", exist_ok=True); im.resize((512, 512), Image.LANCZOS).save(R + "/assets/ui/icon.png")
im.save(R + "/tools/build/icon.ico", sizes=[(s, s) for s in (16, 24, 32, 48, 64, 128, 256)]); print("icon done")
