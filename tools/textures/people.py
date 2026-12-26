"""Collects the skin, hair and eye pictures that the built characters use. Reads material names straight out of the GLB files."""
import sys, os, json, struct, glob
import numpy as np
from PIL import Image, ImageFilter
import cv2
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../.."); D = "/root/.config/blender/4.5/extensions/.user/user_default/mpfb/data"; O = os.path.join(R, "assets/textures/people"); os.makedirs(O, exist_ok=True); need = {}; big = set(sys.argv[1:])
for f in glob.glob(os.path.join(R, "assets/characters/**/*.glb"), recursive=True):
    b = open(f, "rb"); b.read(12); n, _ = struct.unpack("<II", b.read(8)); j = json.loads(b.read(n))
    for m in j.get("materials", []):
        p = m["name"].split(":")
        if p[0] == "skin": need[("skin", p[1])] = 1
        elif p[0] == "eye": need[("eye", p[1])] = 1
        elif p[0] in ("hair", "beard", "brows", "lashes") and len(p) > 2: need[(dict(hair="hair", beard="clothes", brows="eyebrows", lashes="eyelashes")[p[0]], p[2])] = 1


def opened(f):
    """Some community pictures carry damaged metadata that the usual reader refuses. The pixels are fine."""
    try: return Image.open(f)
    except Exception: a = cv2.imread(f, cv2.IMREAD_UNCHANGED); return Image.fromarray(cv2.cvtColor(a, cv2.COLOR_BGRA2RGBA if a.shape[2] == 4 else cv2.COLOR_BGR2RGB))


def bleed(im):
    """Push colour out under the transparent parts so mipmaps never pick up a halo."""
    a = np.array(im).astype(np.float32) / 255; c, w = a[..., :3] * a[..., 3:], a[..., 3:].copy(); out = c.copy(); ww = w.copy()
    for r in (2, 6, 18, 54):
        g = lambda x: np.array(Image.fromarray((np.clip(x, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(r))).astype(np.float32) / 255
        bc, bw = g(c), g(w[..., 0])[..., None]; k = (ww < 0.02) & (bw > 0.004); out = np.where(k, bc / np.maximum(bw, 1e-3), out); ww = np.maximum(ww, k * 1.0)
    rgb = np.where(w > 0.02, a[..., :3], out); rgb = np.where(ww < 0.02, (c.sum((0, 1)) / max(w.sum(), 1)), rgb); return Image.fromarray((np.clip(np.concatenate([rgb, w], -1), 0, 1) * 255).astype(np.uint8), "RGBA")


def aged(im, calm=0.0):
    """Old faces keep every line. Creases are deepened (mostly towards the dark side) on the head part of the sheet, and the stubble on the scalp turns grey."""
    a = np.asarray(im, np.float32) / 255; h, w = a.shape[:2]; q = w / 2048.0; l = a @ np.array([.30, .59, .11], np.float32); G = lambda x, s: cv2.GaussianBlur(x, (0, 0), s * q)
    a = a + (l[..., None] * np.array([1.12, .96, .84], np.float32) - a) * calm   # some of the sheets are far too orange
    y, x = np.mgrid[0:h, 0:w].astype(np.float32); x /= w; y /= h; st = lambda e0, e1, v: np.clip((v - e0) / (e1 - e0), 0, 1); head = st(.63, .66, x) * st(.17, .20, y) * st(.87, .84, y); hands = np.maximum(st(.78, .82, y) * st(.62, .58, x), 0)
    dark = ((G(l, 13) < .86 * np.median(l[(x > .80) & (x < .97) & (abs(y - .515) < .12)])) & (head > .5) & (x < .93)).astype(np.uint8); n, lab, stat, _ = cv2.connectedComponentsWithStats(dark); hair = G(np.isin(lab, [i for i in range(1, n) if stat[i, 4] > .004 * h * w]).astype(np.float32), 9) * st(.040, .054, np.minimum(np.hypot(x - .852, y - .372), np.hypot(x - .852, y - .660)))   # ears are not hair
    line = G(l, 1.6) - G(l, 7); fold = G(l, 6) - G(l, 30); k = np.minimum(line, 0) * 2.7 + np.maximum(line, 0) * 1.3 + np.minimum(fold, 0) * 1.7 + np.maximum(fold, 0) * .7
    a = a * (1 + (k / np.maximum(l, .3) * np.maximum(head, hands * .7) * (1 - hair))[..., None]); grey = (l * .75 + .30)[..., None] * np.array([1.0, .97, .93]); a = a + (grey - a) * (hair * .85)[..., None]
    return Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))


for k, n in need:
    if k == "skin":
        fs = [x for x in glob.glob(f"{D}/skins/{n}/*") if x.lower().endswith((".png", ".jpg", ".jpeg")) and not any(q in x.lower() for q in ("norm", "spec", "thumb", "bump"))]
        im = opened(sorted(fs, key=os.path.getsize)[-1]).convert("RGB"); old = n.startswith("old_"); s = 2048 if any(b in n for b in big) or old or n.startswith("middleage_caucasian") else 1024; im = im.resize((s, s), Image.LANCZOS); (aged(im, {"old_asian_male": .55, "old_asian_female": .25}.get(n, 0)) if old else im.filter(ImageFilter.MedianFilter(3))).save(f"{O}/skin_{n}.jpg", quality=92)
    elif k == "eye": Image.open(f"{D}/eyes/materials/{n}_eye.png").convert("RGB").resize((512, 512), Image.LANCZOS).save(f"{O}/eye_{n}.png")
    else:
        fs = glob.glob(f"{D}/{k}/**/{n}.*", recursive=True); fs = [x for x in fs if x.lower().endswith((".png", ".tga", ".jpg"))]
        if not fs: print("missing", k, n); continue
        im = opened(fs[0]).convert("RGBA"); s = min(1024 if k in ("hair", "clothes") else 256, max(im.size)); r = s / max(im.size); bleed(im.resize((max(4, int(im.size[0] * r)) // 4 * 4, max(4, int(im.size[1] * r)) // 4 * 4), Image.LANCZOS)).save(f"{O}/strand_{n}.png")
if not os.path.exists(f"{O}/teeth.png"):   # lips and cheeks keep the day off everything but the front teeth: teeth_shade.png says how much gets there
    f = sorted(glob.glob(f"{D}/teeth/teeth_base/*.png"), key=os.path.getsize); c = np.asarray(Image.open(f[-1]).convert("RGB").resize((256, 256), Image.LANCZOS), float); k = np.asarray(Image.open(os.path.join(R, "tools/textures/teeth_shade.png")).convert("L"), float)[..., None] / 255
    Image.fromarray(np.clip(c * k ** np.array([0.80, 1.05, 1.10]), 0, 255).astype("uint8")).save(f"{O}/teeth.png")
print(len(need), "pictures,", sum(os.path.getsize(x) for x in glob.glob(O + "/*")) // 1024, "KB")
