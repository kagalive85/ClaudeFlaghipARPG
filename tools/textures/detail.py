"""Close-up surface detail for clothing, leather, metal and skin. Each file: RG normal, B cavity, A roughness."""
import os, sys
from tilekit import *
N = 512; OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../assets/textures/detail"); os.makedirs(OUT, exist_ok=True)
u = (np.arange(N) + 0.5) / N; X, Y = np.meshgrid(u, u)


def weave(k, twill, slub, fuzz, seed):
    """Interlaced threads: k threads across, twill 0 plain or 1 diagonal, slub thread irregularity, fuzz loose fibre."""
    wob = fbm(N, seed, 2, 20, 1.2) * 0.10; x, y = X * k + wob, Y * k + np.roll(wob, 91, 0); ix, iy = np.floor(x).astype(int), np.floor(y).astype(int); fx, fy = x - ix - 0.5, y - iy - 0.5; r = np.random.default_rng(seed); tw = 1 + slub * (r.random(k) - 0.5); th = 1 + slub * (r.random(k) - 0.5)
    over = ((ix + iy) % 4 < 2) if twill else ((ix + iy) % 2 == 0); per = 4 if twill else 2; ph = ((ix + y) % per if False else 0)
    warp = np.sqrt(np.clip(1 - (fx / (0.52 * tw[ix % k])) ** 2, 0, 1)); weft = np.sqrt(np.clip(1 - (fy / (0.52 * th[iy % k])) ** 2, 0, 1)); cw = np.cos(fy * np.pi) ** 0.5 if not twill else 1.0; cf = np.cos(fx * np.pi) ** 0.5 if not twill else 1.0
    h = np.where(over, np.maximum(warp * (0.65 + 0.35 * cw), weft * 0.35), np.maximum(weft * (0.65 + 0.35 * cf), warp * 0.35)); fib = streak(N, seed + 5, 200, 26) * over + streak(N, seed + 6, 26, 200) * (~over); return blur(h, 0.7) + 0.06 * fib + fuzz * band(N, seed + 9, 110, 0.6)


h = weave(64, 1, 0.5, 0.10, 3); pack_detail(f"{OUT}/wool.png", h + 0.10 * fbm(N, 4, 3, 40), 3.2, norm01(h) * 0.7 + 0.3 * norm01(fbm(N, 8, 2, 30)), 0.55 + 0.1 * norm01(h))
h = weave(80, 0, 0.9, 0.05, 11); pack_detail(f"{OUT}/linen.png", h, 2.6, norm01(h) * 0.75 + 0.25 * norm01(fbm(N, 12, 2, 24)), 0.5 + 0.1 * norm01(h))
d1, d2, cid = cells(N, 40, 21); e1, e2, _ = cells(N, 90, 22); crease = np.minimum(1, (d2 - d1) * 3.4); fine = np.minimum(1, (e2 - e1) * 3); fold = 1 - smooth(0.0, 0.5, np.abs(fbm(N, 25, 2, 14, 1.3))); h = blur(crease, 1.0) * 0.7 + blur(fine, 0.7) * 0.28 + 0.12 * cid - 0.55 * fold
pack_detail(f"{OUT}/leather.png", h, 3.0, np.clip(norm01(h) * 0.85 + 0.15, 0, 1), np.clip(0.62 - 0.30 * norm01(h) + 0.1 * norm01(fbm(N, 28, 2, 12)), 0, 1))
h = 0.5 * streak(N, 31, 60, 8, 0.4) + 0.5 * streak(N, 32, 60, 8, 2.0) + 0.5 * streak(N, 33, 60, 8, 1.2) + 0.6 * fbm(N, 34, 4, 90, 1.0); pack_detail(f"{OUT}/felt.png", h, 0.55, norm01(h) * 0.6 + 0.2, 0.55 + 0.1 * norm01(h))
f1, f2, _ = cells(N, 14, 41, 1.0); ham = -np.exp(-(f1 / 0.42) ** 2) + 0.4 * f1; scr = np.zeros((N, N))
for i in range(5): scr += np.maximum(0, streak(N, 50 + i, 230, 5, 0.3 + i * 0.65) - 2.0)
h = blur(ham, 2.5) * 0.9 - 0.22 * np.minimum(scr, 1.5) + 0.05 * fbm(N, 47, 6, 120, 0.8); pack_detail(f"{OUT}/metal.png", h, 4.0, np.clip(0.78 - 0.4 * np.minimum(scr, 1) + 0.2 * norm01(ham), 0, 1), np.clip(0.42 + 0.25 * norm01(fbm(N, 48, 2, 60, 1.1)) + 0.25 * np.minimum(scr, 1), 0, 1))
g1, g2, _ = cells(N, 10, 61, 0.95); k1, k2, _ = cells(N, 34, 62, 0.95); vein = np.exp(-((g2 - g1) / 0.07) ** 2) * 1.0 + np.exp(-((k2 - k1) / 0.10) ** 2) * 0.42; h = blur(vein, 1.0) + 0.10 * fbm(N, 63, 4, 60); pack_detail(f"{OUT}/leaf.png", h, 3.6, np.clip(0.55 + 0.45 * norm01(vein), 0, 1), np.clip(0.5 - 0.2 * norm01(vein) + 0.12 * norm01(fbm(N, 64, 2, 40)), 0, 1))
p1, p2, _ = cells(N, 96, 71, 1.0); wr = np.minimum(1, (p2 - p1) * 2.4); h = blur(wr, 0.9) * 0.6 - 0.35 * np.exp(-(p1 / 0.16) ** 2) + 0.18 * fbm(N, 72, 6, 90, 1.0); pack_detail(f"{OUT}/skin.png", h, 1.7, norm01(h), np.clip(0.46 + 0.22 * norm01(fbm(N, 73, 3, 60)), 0, 1))
h = streak(N, 81, 7, 70, 0.0) * 0.8 + streak(N, 82, 16, 120, 0.12) * 0.5 + streak(N, 83, 16, 120, -0.12) * 0.5; pack_detail(f"{OUT}/fur.png", h, 1.7, norm01(h), np.full((N, N), 0.6))
b = streak(N, 91, 5, 60, 0.0); c1, c2, _ = cells(N, 12, 92); h = np.abs(b) * -0.6 + 0.4 * np.minimum(1, (c2 - c1) * 2) + 0.3 * streak(N, 93, 20, 180, 0.0); pack_detail(f"{OUT}/wood.png", blur(h, 0.8), 2.6, norm01(h), 0.55 + 0.15 * norm01(h))
q1, q2, qi = cells(N, 7, 101, 1.0); h = qi * 0.6 + 0.8 * np.minimum(1, (q2 - q1) * 6) + 0.16 * fbm(N, 102, 3, 70, 1.0); pack_detail(f"{OUT}/ice.png", h, 1.6, norm01(h), np.clip(0.35 + 0.3 * norm01(fbm(N, 103, 2, 40)), 0, 1))
h = fbm(N, 111, 3, 128, 1.05) + 0.4 * np.abs(fbm(N, 112, 4, 60, 1.2)); pack_detail(f"{OUT}/stone.png", h, 1.4, norm01(h), 0.5 + 0.2 * norm01(h))
def clods(k, seed, edge): a1, a2, ai = cells(N, k, seed, 1.0); return (0.35 + 0.65 * ai) * np.sqrt(np.clip(1 - (a1 / 0.62) ** 2, 0, 1)) * np.minimum(1, (a2 - a1) * edge)
h = clods(9, 121, 5) + 0.62 * clods(22, 122, 5) + 0.40 * clods(52, 123, 4) + 0.10 * fbm(N, 124, 8, 120, 0.9); pack_detail(f"{OUT}/soil.png", blur(h, 0.8), 4.2, np.clip(norm01(blur(h, 1.0)), 0, 1), 0.62 + 0.2 * norm01(fbm(N, 125, 3, 40)))
print(sorted(os.listdir(OUT)))
# Shared noise: R soft clouds, G brush strokes, B fine grain, A cells.
M = 512; br = np.zeros((M, M))
for i, a in enumerate((0.3, 1.1, 1.9, 2.7)): br = np.where(fbm(M, 200 + i, 2, 10, 1.2) > br * 0.3, streak(M, 210 + i, 9, 46, a), br)
c1, c2, _ = cells(M, 16, 220); Image.fromarray((np.stack([norm01(fbm(M, 201, 2, 64, 1.7)), norm01(br), norm01(fbm(M, 203, 16, 220, 0.6)), norm01(c1)], -1) * 255).astype(np.uint8), "RGBA").save(f"{OUT}/../noise.png")
