"""Particle shapes and ground marks, drawn from formulas. Output: assets/textures/fx/*.png (white shapes with alpha unless the shape needs its own shading)."""
import os, numpy as np
from PIL import Image, ImageDraw, ImageFilter
O = os.path.join(os.path.dirname(__file__), "..", "..", "assets", "textures", "fx"); os.makedirs(O, exist_ok=True)
R = np.random.default_rng(7)


def grid(s): a = (np.arange(s) + 0.5) / s * 2 - 1; return np.meshgrid(a, a)
def ss(a, b, x): t = np.clip((x - a) / (b - a + 1e-9), 0, 1); return t * t * (3 - 2 * t)


def noise(s, f, oct=5, seed=0):
    r = np.random.default_rng(seed); out = np.zeros((s, s)); amp = 1.0; tot = 0
    for o in range(oct):
        n = max(2, int(f * 2 ** o)); g = r.random((n, n)); g = np.pad(g, ((0, 1), (0, 1)), mode="wrap"); x = np.arange(s) / s * n; i = x.astype(int); t = x - i; t = t * t * (3 - 2 * t); a = g[np.ix_(i, i)]; b = g[np.ix_(i, i + 1)]; c = g[np.ix_(i + 1, i)]; d = g[np.ix_(i + 1, i + 1)]; out += amp * ((a * (1 - t) + b * t).T * (1 - t) + (c * (1 - t) + d * t).T * t).T if False else amp * ((a * (1 - t)[None] + b * t[None]) * (1 - t)[:, None] + (c * (1 - t)[None] + d * t[None]) * t[:, None]); tot += amp; amp *= 0.5
    return out / tot


def save(n, a, l=None): a = np.clip(a, 0, 1); l = np.ones_like(a) if l is None else np.clip(l, 0, 1); Image.fromarray((np.stack([l, l, l, a], -1) * 255).astype(np.uint8)).save(f"{O}/{n}.png")


def leaf_shape(kind, S=256):
    """A leaf with a stem and veins, tip upwards. Oak has rounded lobes, maple has points."""
    B = S * 4; c = B / 2; q = lambda x, y: (c + x * B * 0.47, c - y * B * 0.47); im = Image.new("L", (B, B), 0); d = ImageDraw.Draw(im); v = Image.new("L", (B, B), 0); e = ImageDraw.Draw(v); line = lambda x0, y0, x1, y1, w, f=255: e.line([q(x0, y0), q(x1, y1)], fill=f, width=int(w * B))
    if kind == "maple":
        H = [(0, 1.0), (.055, .86), (.115, .74), (.20, .77), (.27, .81), (.235, .66), (.20, .50), (.19, .36), (.27, .44), (.40, .60), (.455, .50), (.60, .535), (.79, .57), (.735, .44), (.70, .335), (.80, .27), (.90, .235), (.74, .13), (.58, .03), (.42, -.07), (.445, -.16), (.50, -.27), (.35, -.255), (.18, -.25), (.03, -.27)]; dy = -.10
        P = H + [(-x, y) for x, y in H[::-1]]; d.polygon([q(x, y + dy) for x, y in P], fill=255); d.line([q(0, -.2 + dy), q(.035, -.55 + dy), q(.10, -.86 + dy)], fill=255, width=int(.014 * B), joint="curve"); o = (0, -.20 + dy)
        for x, y, w in ((0, .92, .012), (.66, .47, .010), (.42, -.22, .007)):
            for g in ((1, -1) if x else (1,)):
                line(*o, x * g, y + dy, w)
                for t in (.38, .58, .76): bx, by = o[0] + (x * g - o[0]) * t, o[1] + (y + dy - o[1]) * t; ang = np.arctan2(y + dy - o[1], x * g - o[0]); ln = .24 * (1 - t) * np.hypot(x, y + .2) + .04; [line(bx, by, bx + np.cos(ang + k) * ln, by + np.sin(ang + k) * ln, .005, 170) for k in (.75, -.75)]
    else:
        def lobe(x, y, a, b, r): t = np.linspace(0, 2 * np.pi, 60); X, Y = np.cos(t) * a, np.sin(t) * b; d.polygon([q(x + m * np.cos(r) - n * np.sin(r), y + m * np.sin(r) + n * np.cos(r)) for m, n in zip(X, Y)], fill=255)
        lobe(0, .10, .13, .72, 0); lobe(0, .78, .17, .19, 0); d.line([q(0, -.55), q(.01, -.75), q(.05, -.97)], fill=255, width=int(.016 * B), joint="curve"); line(0, -.9, 0, .9, .013)
        for y, k in ((-.36, .62), (-.08, .98), (.24, 1.12), (.53, .86)):
            for g in (1, -1): off = .05 * g; lobe(g * .21 * k, y + off + .10 * k, .27 * k, .115 + .02 * k, g * .62); line(0, y + off - .06, g * .38 * k, y + off + .24 * k, .007, 200)
    a = np.array(im.filter(ImageFilter.GaussianBlur(3)).resize((S, S), Image.LANCZOS)) / 255.0; v = np.array(v.filter(ImageFilter.GaussianBlur(3)).resize((S, S), Image.LANCZOS)) / 255.0; return a, 0.70 + 0.25 * noise(S, 6, 4, 3) + 0.24 * v


u, v = grid(256); r = np.hypot(u, v); th = np.arctan2(v, u)
save("dot", np.clip(1 - r, 0, 1) ** 2.2)
save("star", np.clip(np.maximum(np.clip(1 - np.abs(u) * (10 + 30 * np.abs(v)), 0, 1) * np.clip(1 - np.abs(v), 0, 1) ** 1.5, np.clip(1 - np.abs(v) * (10 + 30 * np.abs(u)), 0, 1) * np.clip(1 - np.abs(u), 0, 1) ** 1.5) + np.clip(1 - r * 3.2, 0, 1) ** 1.6 + 0.35 * np.clip(1 - r, 0, 1) ** 3, 0, 1))
rays = np.clip(0.5 + 0.5 * np.cos(th * 9 + 2 * np.sin(th * 4)), 0, 1) ** 6 + 0.6 * np.clip(0.5 + 0.5 * np.cos(th * 17 + 1.0), 0, 1) ** 10
save("rays", np.clip(rays * np.clip(1 - r, 0, 1) ** 1.3 + np.clip(1 - r * 2.6, 0, 1) ** 2, 0, 1))
save("spark", np.clip(np.clip(1 - np.abs(u) * 8 * (1 + 2.5 * ss(-1, 1, -v)), 0, 1) ** 1.2 * np.clip(1 - np.abs(v), 0, 1), 0, 1))
save("streak", np.clip(1 - np.abs(u) * 12, 0, 1) * ss(1, 0.2, np.abs(v)))
a, l = leaf_shape("oak"); save("leaf", a, l); a, l = leaf_shape("maple"); save("maple", a, l)
w = 0.60 * np.sqrt(np.clip(1 - v * v, 0, 1)) * (0.62 + 0.42 * -v); notch = ss(0.10, 0.16, np.hypot(u, v + 1.0)); save("petal", ss(0, 0.03, w - np.abs(u)) * notch, 0.80 + 0.16 * noise(256, 5, 3, 4) - 0.14 * v)
flake = np.zeros((256, 256))
for k in range(3): q = th + k * np.pi / 3; x = r * np.cos(q); y = r * np.sin(q); flake = np.maximum(flake, ss(0.045, 0.02, np.abs(y)) * (np.abs(x) < 0.92)); [flake := np.maximum(flake, ss(0.035, 0.015, np.abs(np.abs(y) - (np.abs(x) - p) * 0.9)) * (np.abs(x) > p) * (np.abs(x) < p + 0.24)) for p in (0.35, 0.58)]
save("flake", np.maximum(flake, np.clip(1 - r * 1.2, 0, 1) ** 2 * 0.35))
for i in range(3): n = noise(256, 3, 6, 20 + i); lump = ss(1.0, 0.15, r + (n - 0.5) * 1.5); save(["smoke", "smoke2", "smoke3"][i], lump * 0.9 * ss(1.0, 0.62, r), 0.62 + 0.55 * noise(256, 4, 5, 30 + i) - 0.18 * v)
fl = noise(256, 4, 5, 41); wid = 0.62 * (1 - ss(-1.0, 0.9, -v)) ** 0.8 + 0.02; save("flame", ss(0.0, 0.42, wid - np.abs(u + (fl - 0.5) * 0.7 * (1 - v) * 0.6) + (fl - 0.5) * 0.35) * ss(0.98, 0.35, np.hypot(u * 1.3, np.maximum(v - 0.1, 0))) * ss(-1, -0.6, v))
save("ring", ss(0.16, 0.0, np.abs(r - 0.80)) + 0.25 * ss(0.4, 0.0, np.abs(r - 0.7)) * (r < 0.8))
arc = ss(0.30, 0.0, np.abs(r - 0.78 + 0.10 * np.abs(th) / np.pi)) * ss(2.3, 0.6, np.abs(th)); save("slash", arc * (0.7 + 0.5 * noise(256, 8, 3, 9)))
sh = Image.new("L", (512, 512), 0); d = ImageDraw.Draw(sh); d.polygon([(256, 10), (340, 250), (290, 500), (190, 330)], fill=255); s2 = np.array(sh.filter(ImageFilter.GaussianBlur(2)).resize((256, 256), Image.LANCZOS)) / 255.0; save("shard", s2, 0.6 + 0.4 * (u > 0.0) + 0.2 * noise(256, 4, 3, 8))
save("feather", ss(0.0, 0.05, 0.22 * np.sin(np.clip(v * 0.5 + 0.5, 0, 1) * np.pi) ** 0.7 - np.abs(u - 0.08 * v * v)) * (0.75 + 0.25 * np.sin((v + np.abs(u) * 1.6) * 60)), 0.85 + 0.15 * ss(0.01, 0.03, np.abs(u - 0.08 * v * v)))
drop = ss(0.0, 0.10, 0.34 * np.sqrt(np.clip(1 - (v - 0.35) ** 2 / 0.36, 0, 1)) * ss(-1.0, 0.4, v) - np.abs(u)); save("drop", drop, 0.7 + 0.5 * ss(0.3, 0.0, np.hypot(u + 0.1, v - 0.2)))
note = ss(0.24, 0.18, np.hypot((u + 0.18), (v - 0.55) * 1.35)); note = np.maximum(note, (np.abs(u - 0.03) < 0.045) * (v > -0.7) * (v < 0.55)); note = np.maximum(note, ss(0.12, 0.05, np.abs(v + 0.62 - (u - 0.03) * 1.2)) * (u > 0.03) * (u < 0.42)); save("note", note.astype(float))

S = 1024; U, V = grid(S); Q = np.hypot(U, V); T = np.arctan2(V, U)


def cracks():
    im = Image.new("L", (S, S), 0); d = ImageDraw.Draw(im); g = np.random.default_rng(5)
    def run(x, y, a, w, n):
        for _ in range(n):
            a += g.normal(0, 0.28); L = g.uniform(14, 34); x2 = x + np.cos(a) * L; y2 = y + np.sin(a) * L; d.line([(x, y), (x2, y2)], fill=255, width=max(1, int(w))); x, y = x2, y2; w *= 0.93
            if g.random() < 0.22 and w > 2: run(x, y, a + g.choice([-1, 1]) * g.uniform(0.5, 1.1), w * 0.6, int(n * 0.45))
    for k in range(11): run(S / 2, S / 2, k / 11 * 2 * np.pi + g.normal(0, 0.15), g.uniform(9, 17), int(g.uniform(14, 21)))
    a = np.array(im.filter(ImageFilter.GaussianBlur(1.2))) / 255.0; b = np.array(im.filter(ImageFilter.GaussianBlur(11))) / 255.0; Image.fromarray((np.stack([a, np.clip(b * 2.2, 0, 1), ss(1, 0.2, Q), np.clip(np.maximum(a, b * 1.4) * ss(1.0, 0.8, Q), 0, 1)], -1) * 255).astype(np.uint8)).save(f"{O}/crack.png")


def rune(name, seed, spokes, letters):
    """A magic circle: rings, spokes, moon phases and invented harvest letters."""
    k = 2; im = Image.new("L", (S * k, S * k), 0); d = ImageDraw.Draw(im); c = S * k / 2; g = np.random.default_rng(seed)
    def ring(r, w): d.ellipse([c - r * c, c - r * c, c + r * c, c + r * c], outline=255, width=int(w * k))
    for r_, w in [(0.97, 7), (0.93, 3), (0.76, 4), (0.72, 2), (0.36, 4), (0.32, 2)]: ring(r_, w)
    for i in range(spokes):
        a = i / spokes * 2 * np.pi; p = lambda r_, da=0: (c + np.cos(a + da) * r_ * c, c + np.sin(a + da) * r_ * c); d.line([p(0.36), p(0.72)], fill=255, width=4 * k); d.line([p(0.36, 0), p(0.72, 2 * np.pi / spokes * 2)], fill=200, width=2 * k); x, y = p(0.54, np.pi / spokes); q = 0.045 * c; d.ellipse([x - q, y - q, x + q, y + q], outline=255, width=3 * k); ph = (i / spokes - 0.5) * 2 * q; d.ellipse([x - q + ph, y - q, x + q + ph, y + q], fill=120)
    for i in range(letters):
        a = i / letters * 2 * np.pi; ux, uy = np.cos(a), np.sin(a); tx, ty = -uy, ux; pt = lambda s, h: (c + (ux * (0.79 + 0.11 * h) + tx * s * 0.035) * c, c + (uy * (0.79 + 0.11 * h) + ty * s * 0.035) * c); pts = [pt(g.choice([-1, 0, 1]), h) for h in (0, 0.35, 0.65, 1.0)]; d.line([pt(0, 0), pt(0, 1)], fill=255, width=4 * k); d.line([pts[1], pt(g.choice([-1, 1]), 0.8)], fill=255, width=4 * k)
        if g.random() < 0.6: d.line([pt(-1, g.uniform(0.2, 0.8)), pt(1, g.uniform(0.2, 0.8))], fill=255, width=3 * k)
    a = np.array(im.resize((S, S), Image.LANCZOS)) / 255.0; b = np.array(im.filter(ImageFilter.GaussianBlur(18)).resize((S, S), Image.LANCZOS)) / 255.0; Image.fromarray((np.stack([a, np.clip(b * 1.8, 0, 1), np.ones((S, S)), np.clip(a + b * 0.9, 0, 1)], -1) * 255).astype(np.uint8)).save(f"{O}/{name}.png")


cracks(); rune("rune", 3, 12, 40); rune("rune2", 9, 7, 28)
n = noise(S, 4, 6, 77); sc = ss(0.95, 0.25, Q + (n - 0.5) * 0.7); Image.fromarray((np.stack([n, sc, n, sc], -1) * 255).astype(np.uint8)).resize((512, 512)).save(f"{O}/scorch.png")
web = np.maximum.reduce([ss(0.012, 0.004, np.abs(np.sin(T * 7)) * Q / 7), ss(0.010, 0.004, np.abs(((Q * (1 + 0.10 * np.cos(T * 14))) * 9) % 1 - 0.5) / 9)]) * (Q < 0.96); Image.fromarray((np.stack([np.ones((S, S))] * 3 + [np.clip(web, 0, 1)], -1) * 255).astype(np.uint8)).resize((512, 512), Image.LANCZOS).save(f"{O}/web.png")
print(len(os.listdir(O)), "shapes")
