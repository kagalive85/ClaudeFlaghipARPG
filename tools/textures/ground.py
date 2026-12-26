"""Builds the painted ground material set of each region: five layers (base, litter, path, cliff, paving) as texture strips.
Photographic CC0 sources are pushed through a brush filter and re-coloured, so every region keeps its own palette."""
import sys, os, glob
from tilekit import *
from scipy import ndimage as nd
P = "/opt/assets/raw/ph"; O = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../assets/textures/ground"); os.makedirs(O, exist_ok=True); S = 1024


def img(i, k, mode="RGB"):
    f = glob.glob(f"{P}/{i}/{k}.*")
    return np.array(Image.open(f[0]).convert(mode).resize((S, S), Image.LANCZOS)).astype(np.float32) / 255 if f else None


def kuwahara(a, r=4, q=9):
    """Smoothed Kuwahara: flat strokes, crisp borders."""
    l = a.mean(-1) if a.ndim == 3 else a; w = 2 * r + 1; m = nd.uniform_filter(l, w, mode="wrap"); v = np.maximum(nd.uniform_filter(l * l, w, mode="wrap") - m * m, 0); mc = np.stack([nd.uniform_filter(a[..., i], w, mode="wrap") for i in range(a.shape[-1])], -1) if a.ndim == 3 else m[..., None]; num, den = 0, 0
    for dy, dx in ((-r, -r), (-r, r), (r, -r), (r, r), (0, r), (0, -r), (r, 0), (-r, 0)): vv = np.roll(v, (dy, dx), (0, 1)); k = (1 / (1e-4 + vv * 400)) ** (q / 4); num = num + np.roll(mc, (dy, dx), (0, 1)) * k[..., None]; den = den + k[..., None]
    return num / den


def layer(src, tint, contrast=1.0, satur=1.0, paint=0.65, nstr=1.0, scale=1):
    """tint is the colour the layer should average to."""
    c = img(src, "col"); n = img(src, "nor"); h = img(src, "disp", "L"); h = norm01(c.mean(-1)) if h is None else norm01(h)
    if scale != 1: f = lambda x: np.tile(np.array(Image.fromarray((x * 255).astype(np.uint8)).resize((S // scale, S // scale), Image.LANCZOS)).astype(np.float32) / 255, (scale, scale) + ((1,) if x.ndim == 3 else ())); c, n, h = f(c), f(n), f(h)
    k = kuwahara(c, 4); c = c * (1 - paint) + k * paint; t = np.array([int(tint[i:i + 2], 16) / 255 for i in (0, 2, 4)]); m = c.mean((0, 1)); g = c.mean(-1, keepdims=True); hue = g + (c - m * (g / m.mean())) * satur; r = np.clip(hue / hue.mean((0, 1)), 0.02, 6) ** contrast; r /= r.mean((0, 1)); return np.clip(t * r, 0, 1), 0.5 + (n[..., :2] - 0.5) * nstr, h


def made(h, a, b, nstr, mix=None):
    """A layer from a procedural height: colour a in the hollows, b on top."""
    h = norm01(h); m = h if mix is None else mix; A, B = [np.array([int(x[i:i + 2], 16) / 255 for i in (0, 2, 4)]) for x in (a, b)]; n = normal(h, nstr); return np.clip(A + (B - A) * m[..., None], 0, 1), n[..., :2] * 0.5 + 0.5, h


def ice(a="5f9fc4", b="d6eef8"): c1, c2, i = cells(S, 6, 5); e = np.minimum(1, (c2 - c1) * 5); cr = np.exp(-(np.abs(fbm(S, 6, 2, 60, 1.5)) / 0.035) ** 2); return made(0.5 * e + 0.25 * i + 0.25 * norm01(fbm(S, 7, 2, 40)) + 0.5 * cr, a, b, 5, np.clip(0.25 + 0.35 * norm01(fbm(S, 8, 2, 30)) + 0.6 * cr + 0.25 * (1 - e), 0, 1))


def glass(): h = 0.6 * norm01(band(S, 9, 7, 0.5)) + 0.4 * norm01(fbm(S, 10, 2, 20)); c1, c2, i = cells(S, 9, 11); cr = np.exp(-((c2 - c1) / 0.05) ** 2); return made(h - 0.35 * cr, "1f7f86", "b8efe0", 9, np.clip(norm01(h) * 0.75 + 0.5 * cr * 0.5, 0, 1))


def petals(base, a, b):
    """Fallen petals over a dark bed."""
    c, n, h = base; r = np.random.default_rng(3); im = Image.fromarray((c * 255).astype(np.uint8)); hh = Image.fromarray((h * 90).astype(np.uint8)); from PIL import ImageDraw
    for i in range(1500):
        w, l, an = 7 + 9 * r.random(), 13 + 14 * r.random(), r.random() * 360; q = r.random(); A, B = [np.array([int(x[k:k + 2], 16) for k in (0, 2, 4)]) for x in (a, b)]; col = (A + (B - A) * q) * (0.7 + 0.5 * r.random()); t = Image.new("RGBA", (64, 64)); d = ImageDraw.Draw(t); d.ellipse((32 - l, 32 - w, 32 + l, 32 + w), fill=tuple(int(min(255, v)) for v in col) + (255,)); d.line((32 - l, 32, 32 + l, 32), fill=tuple(int(v * 0.7) for v in col) + (255,)); t = t.rotate(an, resample=Image.BICUBIC); x, y = int(r.random() * S), int(r.random() * S)
        for ox in (-S, 0, S):
            for oy in (-S, 0, S):
                if -64 < x + ox < S and -64 < y + oy < S: im.paste(t, (x + ox, y + oy), t); hh.paste(int(110 + 145 * i / 1500), (x + ox, y + oy), t)
    h = np.array(hh).astype(np.float32) / 255; return np.array(im).astype(np.float32) / 255, normal(nd.gaussian_filter(h, 0.8, mode="wrap"), 6)[..., :2] * 0.5 + 0.5, h


SETS = {
    "amberwold": lambda: [layer("leafy_grass", "8d7a34", 1.1, 1.1), layer("forest_leaves_02", "a4521c", 1.15, 1.25), layer("forest_ground_04", "7d6040", 1.1, 1.0, scale=1), layer("rock_face_03", "6f625a", 1.15, 0.7, nstr=1.3), layer("cobblestone_floor_04", "8b7f6c", 1.05, 0.8)],
    "waiting": lambda: [layer("snow_02", "c3d3e6", 0.8, 0.5, nstr=1.4), layer("snow_field_aerial", "9fb6d4", 0.7, 0.8), layer("snow_floor", "8fa3bd", 0.9, 0.5), layer("marble_cliff_05", "56697f", 1.25, 0.7, nstr=1.4), ice()],
    "overbloom": lambda: [layer("aerial_grass_rock", "4f7a2c", 1.0, 0.9), petals(layer("mud_forest", "3d3a22", 1.1, 0.9), "c2418c", "f3a6cf"), layer("mud_forest", "54452c", 1.1, 1.0), layer("mossy_rock", "4b5f46", 1.2, 1.0, nstr=1.3), layer("roots", "5b5136", 1.2, 0.9, nstr=1.5)],
    "glassnoon": lambda: [layer("coast_sand_01", "e2bd80", 0.8, 0.7), layer("dry_ground_01", "d49d5e", 0.9, 0.6), layer("gravelly_sand", "c99a62", 0.9, 0.7), layer("marble_cliff_02", "c87f4c", 1.1, 0.9, nstr=1.3), glass()],
    "stillwater": lambda: [layer("dense_sand", "aaa6a0", 0.8, 0.35), layer("burned_ground_01", "86837f", 0.7, 0.4), layer("coast_sand_03", "b9b4ac", 0.8, 0.35), layer("lichen_rock", "6b6f79", 1.0, 0.45, nstr=1.2), layer("rock_wall_08", "8a8c92", 0.9, 0.4)],
    "evergold": lambda: [layer("leafy_grass", "a88a2e", 1.0, 1.0), layer("forest_leaves_04", "c0761e", 1.1, 1.2), layer("marble_01", "d9c08a", 0.9, 0.7), layer("rock_face_03", "9a7f55", 1.1, 0.8), layer("marble_01", "eadcb4", 1.0, 0.6)],
}
if __name__ == "__main__":
    for r in sys.argv[1:] or SETS:
        L = SETS[r](); col = np.vstack([x[0] for x in L]); nrm = np.vstack([np.dstack([x[1], norm01(x[2])]) for x in L]); Image.fromarray((col * 255).astype(np.uint8)).save(f"{O}/{r}_col.jpg", quality=93); Image.fromarray((np.clip(nrm, 0, 1) * 255).astype(np.uint8)).save(f"{O}/{r}_nrm.jpg", quality=94)
        for k in ("col", "nrm"):
            f = f"{O}/{r}_{k}.jpg.import"
            if not os.path.exists(f): open(f, "w").write('[remap]\n\nimporter="2d_array_texture"\ntype="CompressedTexture2DArray"\n\n[deps]\n\nsource_file="res://assets/textures/ground/%s_%s.jpg"\n\n[params]\n\ncompress/mode=2\ncompress/high_quality=true\ncompress/lossy_quality=0.7\ncompress/hdr_compression=1\ncompress/channel_pack=0\nmipmaps/generate=true\nmipmaps/limit=-1\nslices/horizontal=1\nslices/vertical=5\n' % (r, k))
        print(r, "done")
