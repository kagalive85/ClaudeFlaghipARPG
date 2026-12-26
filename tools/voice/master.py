"""Step 3: trims, shapes and levels every recorded line, and draws the mouth movement from the sound.
Usage: master.py LINES_DIR [who…]   writes assets/voice/<who>/<id>.ogg and assets/voice/<who>/lips.json"""
import sys, os, json, collections, numpy as np, soundfile as sf
from concurrent.futures import ProcessPoolExecutor
os.environ.setdefault("OMP_NUM_THREADS", "1"); HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.join(ROOT, "tools", "audio"))
from lines import all_lines
import scipy.signal as S
from bench import speed, SR, hp, lp, bell, shift, verb, tube, lay, pad, level, soft, dbl

# Who sounds like what. The room itself (hall, cave, open air) is added by the game.
def death(y): d = lp(shift(y, -12), 900); return verb(lay((bell(bell(shift(y, -0.7), 110, 3.5), 2600, -2.0), 0), (d, -15)), 2.2, 0.16, 3600)
def regent(y): return verb(bell(y, 160, 1.5), 1.4, 0.10, 5000)
def helmet(y): return tube(y, mix=0.28)
def stone(y): e = verb(hp(y, 260), 2.8, 0.55, 4200); return lp(e, 5600)
def faint(y): return verb(hp(y, 220), 2.4, 0.34, 5200)
WHO = {"death": death, "hern": regent, "orrin": regent, "maelis": regent, "halcyon": regent, "ysmere": regent, "legionary": helmet, "spearman": helmet, "gilded": helmet, "elspeth": faint, "lingerer": lambda y: verb(bell(y, 300, 2), 0.7, 0.10)}
LEVEL = {"soft": -20.5, "base": -19.0, "strong": -18.0}

def lufs(y):
    """Loudness after ITU-R BS.1770, mono."""
    b = S.sosfilt(np.concatenate([S.butter(2, 60, "high", fs=SR, output="sos")]), y); b = b + 0.58 * S.sosfilt(S.butter(1, 1700, "high", fs=SR, output="sos"), b); n = int(0.4 * SR); h = n // 4
    if len(b) < n: return 10 * np.log10((b ** 2).mean() + 1e-12) - 0.69
    p = np.array([(b[i:i + n] ** 2).mean() for i in range(0, len(b) - n + 1, h)]) + 1e-12; L = -0.69 + 10 * np.log10(p); p = p[L > -70]
    if not len(p): return -70.0
    g = -0.69 + 10 * np.log10(p.mean()) - 10; p = p[-0.69 + 10 * np.log10(p) > g]; return float(-0.69 + 10 * np.log10(p.mean()))

def cut(y):
    """Silence off both ends; a stray click or breath after a long gap goes too."""
    e = level(y, 0.02); t = e.max() * dbl(-38); on = np.flatnonzero(e > t)
    if not len(on): return y
    a, b = on[0], on[-1]; gap = int(1.3 * SR); w = e[a:b] > t; q = np.flatnonzero(np.diff(np.concatenate([[1], w.astype(int), [1]]))); 
    for s, z in zip(q[::2], q[1::2]):
        if z - s > gap and (b - a - z) < 0.35 * SR: b = a + s; break
    a = max(0, a - int(0.05 * SR)); b = min(len(y), b + int(0.16 * SR)); o = y[a:b].copy(); f = int(0.012 * SR); o[:f] *= np.linspace(0, 1, f); f = int(0.1 * SR); o[-f:] *= np.linspace(1, 0, f); return o

def even(y):
    """A gentle hand on the fader: loud words down a little, quiet ones up."""
    e = level(y, 0.12); d = 20 * np.log10(e + 1e-5); r = np.percentile(d[d > d.max() - 30], 60); g = np.clip((r - d) * 0.35, -5, 4); g[d < d.max() - 32] = 0; g = lp(g, 6, 1); return (y * 10 ** (g / 20)).astype(np.float32)

def mouth(y):
    """25 pairs of digits a second: how far open, how round."""
    n = SR // 25; k = max(1, int(np.ceil(len(y) / n))); z = pad(y, k * n + 2048); w = np.hanning(2048); fr = np.fft.rfftfreq(2048, 1 / SR); o = []; r = []; s = []
    for i in range(k):
        X = np.abs(np.fft.rfft(z[i * n:i * n + 2048] * w)); v = (fr > 180) & (fr < 1000); a = X[v].sum(); u = (fr > 1000) & (fr < 2600); b = X[u].sum(); c = X[(fr > 3500)].sum(); o.append(np.sqrt((X[(fr > 180) & (fr < 2600)] ** 2).sum())); r.append(a / (a + 1.25 * b + 1e-9)); s.append(c / (a + b + c + 1e-9))
    o = np.array(o); o = np.clip(o / (np.percentile(o, 92) + 1e-9), 0, 1) ** 0.62; o *= 1 - 0.75 * np.clip((np.array(s) - 0.35) * 3, 0, 1); q = np.clip((np.array(r) - 0.62) * 3.2, 0, 1); o[o < 0.12] = 0
    o = np.maximum(o, 0.55 * np.concatenate([[0], o[:-1]])); q = np.convolve(np.pad(q, 1, "edge"), [0.25, 0.5, 0.25], "valid"); return "".join("%d%d" % (min(9, round(a * 9)), min(9, round(b * 9))) for a, b in zip(o, q))

def one(a):
    x, src = a; f = "%s/%s.wav" % (src, x["id"])
    if not os.path.exists(f): return None
    y, r = sf.read(f, dtype="float32", always_2d=True); y = y.mean(1); y = S.resample_poly(y, SR // np.gcd(SR, r), r // np.gcd(SR, r)).astype(np.float32) if r != SR else y
    y = hp(cut(y), 70); y = even(y); m = mouth(y); y = speed(y, 1.7) if x["who"] == "elspeth" else y; fx = stone if x["file"].startswith("60_") and x["who"] not in ("hollis", "wren") else WHO.get(x["who"]); y = fx(y) if fx else y
    y = soft(y * dbl(LEVEL[x["style"]] - lufs(y)), 0.92); d = "%s/assets/voice/%s" % (ROOT, x["who"]); os.makedirs(d, exist_ok=True); z = S.resample_poly(y, 32000 // np.gcd(SR, 32000), SR // np.gcd(SR, 32000)); z = np.clip(z, -0.98, 0.98).astype(np.float32)
    with sf.SoundFile("%s/%s.ogg" % (d, x["id"]), "w", 32000, 1, format="OGG", subtype="VORBIS") as o:
        for k in range(0, len(z), 8192): o.write(z[k:k + 8192])
    return x["who"], x["id"], m, round(len(y) / SR, 2)

if __name__ == "__main__":
    src = sys.argv[1]; who = set(sys.argv[2:]); L = [x for x in all_lines() if not who or x["who"] in who]; lips = collections.defaultdict(dict); lost = []; secs = 0
    with ProcessPoolExecutor(int(os.environ.get("CPU", "3"))) as ex:
        for x, q in zip(L, ex.map(one, [(x, src) for x in L], chunksize=8)):
            if q is None: lost.append(x["id"]); continue
            lips[q[0]][q[1]] = q[2]; secs += q[3]
    for w, d in lips.items():
        p = "%s/assets/voice/%s/lips.json" % (ROOT, w); json.dump(d, open(p, "w"), separators=(",", ":"))
        for f in os.listdir(os.path.dirname(p)):
            if f.endswith(".ogg") and f[:-4] not in d: os.remove(os.path.join(os.path.dirname(p), f))
    print("mastered", len(L) - len(lost), "lines,", round(secs / 60, 1), "minutes; not recorded yet:", len(lost))
