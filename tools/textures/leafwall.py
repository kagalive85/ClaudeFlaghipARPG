"""A clipped hedge seen close: thousands of small leaves laid over one another. Tiles. Channels: r light and dark, g and b slope, a depth.
Usage: leafwall.py   writes assets/textures/detail/leafwall.png"""
import numpy as np, cv2, os
S = 1024; r = np.random.default_rng(12); lum = np.full((S, S), 0.16, np.float32); nx = np.zeros((S, S), np.float32); ny = np.zeros((S, S), np.float32); dep = np.zeros((S, S), np.float32); N = 5200
for i in range(N):
    z = i / N; L = r.uniform(17, 30) * (0.9 + 0.25 * z); a = r.uniform(0, 2 * np.pi); cx, cy = r.uniform(0, S, 2); R = int(L + 2); y, x = np.mgrid[-R:R + 1, -R:R + 1].astype(np.float32); ca, sa = np.cos(a), np.sin(a)
    u = (x * ca + y * sa) / L; v = (-x * sa + y * ca) / L; w = 0.46 * np.clip(1 - np.abs(u) ** 2.2, 0, 1) ** 0.75 * (1 - 0.22 * u); q = v / np.maximum(w, 1e-3); m = (np.abs(u) < 1) & (np.abs(q) < 1); yy = (y.astype(int) + int(cy)) % S; xx = (x.astype(int) + int(cx)) % S
    # an outline of shade on the leaves below
    sh = (np.hypot(u * 0.94, v * 1.7) < 1.08) & ~m; lum[yy[sh], xx[sh]] *= 0.80
    b = r.uniform(0.50, 1.0) * (0.42 + 0.58 * z) * (0.80 + 0.20 * u) * (1 - 0.16 * np.abs(q) ** 3); rib = np.exp(-(v * L / 1.15) ** 2) * 0.20 * (np.abs(u) < 0.9); side = np.where(q > 0, 1.0, 0.86); t = r.uniform(-0.45, 0.45, 2); fold = np.sign(q) * 0.38 * np.minimum(1, np.abs(q) * 3) * 0.8
    lum[yy[m], xx[m]] = (b * side + rib * z)[m]; nx[yy[m], xx[m]] = (t[0] - sa * fold + ca * u * 0.25)[m]; ny[yy[m], xx[m]] = (t[1] + ca * fold + sa * u * 0.25)[m]; dep[yy[m], xx[m]] = 0.2 + 0.8 * z
A = np.stack([lum, nx * 0.5 + 0.5, ny * 0.5 + 0.5, dep], 2); A = cv2.resize(np.tile(A, (3, 3, 1)), (S * 3 // 2, S * 3 // 2), interpolation=cv2.INTER_AREA)[S // 2:S, S // 2:S]; print(A.shape, A.reshape(-1, 4).mean(0))
o = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../assets/textures/detail/leafwall.png"); cv2.imwrite(o, (np.clip(A[:, :, [2, 1, 0, 3]], 0, 1) * 255).astype(np.uint8)); cv2.imwrite("/opt/work/out/leafwall.jpg", (np.clip(A[:, :, 0], 0, 1) * 255).astype(np.uint8))
