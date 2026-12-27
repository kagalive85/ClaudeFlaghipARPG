"""The shadows of passing clouds: one soft tile, 900 m across in the game. Run: python tools/world/clouds.py"""
import os, numpy as np
from PIL import Image
from scipy import ndimage as nd
N = 256; r = np.random.default_rng(21); g = np.arange(N) / N; X, Y = np.meshgrid(g, g)

def layer(f, x, y):
    """Gradient noise that closes on itself after one tile."""
    a = r.random((f, f)) * 2 * np.pi; G = np.stack([np.cos(a), np.sin(a)], -1); x, y = x * f, y * f; i, j = np.floor(x).astype(int), np.floor(y).astype(int); u, v = x - i, y - j; s = lambda t: t * t * t * (t * (t * 6 - 15) + 10)
    d = lambda a, b: (G[(j + b) % f, (i + a) % f] * np.stack([u - a, v - b], -1)).sum(-1); return (d(0, 0) * (1 - s(u)) + d(1, 0) * s(u)) * (1 - s(v)) + (d(0, 1) * (1 - s(u)) + d(1, 1) * s(u)) * s(v)

wx, wy = layer(4, X, Y) * 0.09, layer(4, X, Y) * 0.09; h = nd.gaussian_filter(sum(layer(f, (X + wx) % 1.0, (Y + wy) % 1.0) * a for f, a in ((4, 1.0), (9, 0.50), (19, 0.24), (37, 0.10))), 2.2, mode="wrap")
rank = np.argsort(np.argsort(h.ravel())).reshape(h.shape) / h.size                # every height equally common, so the shader's threshold is simply the share of clear sky
Image.fromarray((rank * 255 + 0.5).astype(np.uint8)).save(os.path.join(os.path.dirname(__file__), "../../assets/textures/clouds.png")); print("clouds.png", N)
