"""Tileable procedural texture helpers. Everything is periodic because the noise is shaped in the frequency domain."""
import numpy as np
from PIL import Image


def spectrum(n, seed, fn):
    """White noise shaped by fn(fx, fy) amplitude, normalised to zero mean and unit deviation."""
    r = np.random.default_rng(seed); w = np.fft.fft2(r.standard_normal((n, n))); f = np.fft.fftfreq(n) * n; X, Y = np.meshgrid(f, f); a = np.fft.ifft2(w * fn(X, Y)).real; a -= a.mean(); return a / (a.std() + 1e-9)


def fbm(n, seed, lo=2, hi=64, p=1.6):
    def f(x, y): r = np.hypot(x, y); return np.where((r >= lo * 0.5), 1 / np.maximum(r, 1) ** p, 0) * np.exp(-(r / hi) ** 2)
    return spectrum(n, seed, f)


def band(n, seed, k, w=0.35): return spectrum(n, seed, lambda x, y: np.exp(-((np.hypot(x, y) - k) / (k * w)) ** 2))


def streak(n, seed, kx, ky, angle=0.0):
    """Anisotropic noise: blurry along the streak, sharp across."""
    c, s = np.cos(angle), np.sin(angle); return spectrum(n, seed, lambda x, y: np.exp(-((x * c + y * s) / kx) ** 2 - ((-x * s + y * c) / ky) ** 2))


def cells(n, k, seed, jitter=0.9):
    """Periodic Voronoi. Returns nearest distance, second distance, cell id value; distances in cell units."""
    r = np.random.default_rng(seed); g = np.arange(k); P = np.stack(np.meshgrid(g, g), -1) + 0.5 + (r.random((k, k, 2)) - 0.5) * jitter; idv = r.random((k, k)); c = (np.arange(n) + 0.5) / n * k; X, Y = np.meshgrid(c, c); ix, iy = X.astype(int), Y.astype(int); d1 = np.full((n, n), 9.0); d2 = np.full((n, n), 9.0); ident = np.zeros((n, n))
    for dy in range(-2, 3):
        for dx in range(-2, 3):
            jx, jy = (ix + dx) % k, (iy + dy) % k; q = P[jy, jx]; px, py = q[..., 0] + (ix + dx - jx), q[..., 1] + (iy + dy - jy); d = np.hypot(X - px, Y - py); near = d < d1; d2 = np.where(near, d1, np.minimum(d2, d)); ident = np.where(near, idv[jy, jx], ident); d1 = np.where(near, d, d1)
    return d1, d2, ident


def blur(a, s):
    n = a.shape[0]; f = np.fft.fftfreq(n); X, Y = np.meshgrid(f, f); return np.fft.ifft2(np.fft.fft2(a) * np.exp(-2 * (np.pi * s) ** 2 * (X ** 2 + Y ** 2))).real


def norm01(a, lo=1, hi=99): l, h = np.percentile(a, [lo, hi]); return np.clip((a - l) / (h - l + 1e-9), 0, 1)


def normal(h, strength):
    """OpenGL-style normal (green up) from a height field."""
    dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * 0.5 * strength; dy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * 0.5 * strength; z = np.ones_like(h); l = np.sqrt(dx * dx + dy * dy + 1); return np.stack([-dx / l, dy / l, z / l], -1)


def pack_detail(path, h, strength, cavity=None, rough=None):
    """RG normal, B cavity (0.5 neutral), A roughness shift (0.5 neutral)."""
    N = normal(h, strength); c = norm01(h) if cavity is None else cavity; r = np.full_like(h, 0.5) if rough is None else rough; Image.fromarray((np.clip(np.stack([N[..., 0] * 0.5 + 0.5, N[..., 1] * 0.5 + 0.5, c, r], -1), 0, 1) * 255 + 0.5).astype(np.uint8), "RGBA").save(path)


def smooth(a, b, x): x = np.clip((x - a) / (b - a), 0, 1); return x * x * (3 - 2 * x)
