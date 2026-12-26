"""The sound workbench: reading clips, cutting, bending, layering and measuring. Everything is mono float at 44.1 kHz unless it says stereo."""
import os, json, functools, numpy as np, soundfile as sf, scipy.signal as S
SR = 44100; RAW = "/opt/assets/raw/sfx/fsd/wav/"; HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(HERE + "/../../assets/audio")
PICKS = json.load(open(HERE + "/picks.json")) if os.path.exists(HERE + "/picks.json") else {}
USED = {}; rng = np.random.default_rng(7)
def dbl(x): return 10.0 ** (x / 20.0)
def t(d): return np.arange(int(d * SR)) / SR

@functools.lru_cache(maxsize=400)
def _read(i):
    y, r = sf.read(RAW + i + ".wav", dtype="float32", always_2d=True); y = y.mean(1) - y.mean()
    if r != SR: import math; g = math.gcd(r, SR); y = S.resample_poly(y, SR // g, r // g)
    m = np.abs(y).max(); y = y / m if m > 0 else y; y.setflags(write=False); return y.astype(np.float32)
def clip(i): USED[str(i)] = 1; return _read(str(i)).copy()
def pick(name, k=0, skip=()):
    """The k-th best clip for a want."""
    L = [x[1] for x in PICKS[name] if x[1] not in skip]; return clip(L[k % len(L)])

# ---------------------------------------------------------------- cutting
def level(y, w=0.005):
    n = max(1, int(w * SR)); return np.sqrt(S.fftconvolve(y ** 2, np.ones(n) / n, "same").clip(1e-12))
def trim(y, db=-42.0, pre=0.004, post=0.03):
    e = level(y); k = np.where(e > e.max() * dbl(db))[0]
    if len(k) == 0: return y
    return y[max(0, k[0] - int(pre * SR)): k[-1] + int(post * SR)]
def events(y, gap=0.14, db=-24.0, hold=0.5, pre=0.006, least=0.03):
    """Single sounds cut out of a longer recording: steps, knocks, clashes. Loudest-first order is not kept; they come in time order."""
    e = level(y, 0.008); on = e > np.percentile(e, 99.7) * dbl(db); k = np.where(on)[0]; out = []
    if len(k) == 0: return [y]
    st = k[0]; last = k[0]; spans = []
    for i in k[1:]:
        if i - last > gap * SR: spans.append((st, last)); st = i
        last = i
    spans.append((st, last))
    for a, b in spans:
        b = min(b + int(0.05 * SR), a + int(hold * SR), len(y)); a = max(0, a - int(pre * SR))
        if b - a > least * SR: out.append(fade(y[a:b].copy(), 0.002, min(0.08, (b - a) / SR * 0.35)))
    return out or [y]
def event(name, k, gap=0.14, db=-24.0, hold=0.6, clips=6, least=0.04, skip=()):
    """The k-th single sound over all good clips for a want, best clips first."""
    P = []; q = 0
    for c in range(min(clips, len([x for x in PICKS[name] if x[1] not in skip]))):
        E = events(pick(name, c, skip), gap, db, hold, least=least); E = sorted(E, key=lambda x: -np.abs(x).max())[:8]; P.append(E)
    order = [E[r] for r in range(8) for E in P if len(E) > r]; return order[k % len(order)].copy()
def part(y, a, d): return y[int(a * SR): int((a + d) * SR)].copy()
def loudest(y, d):
    """The strongest stretch of this length."""
    n = int(d * SR)
    if len(y) <= n: return y.copy()
    c = np.cumsum(np.concatenate([[0], y.astype(np.float64) ** 2])); k = int(np.argmax(c[n:] - c[:-n])); return y[k:k + n].copy()

# ---------------------------------------------------------------- shaping
def fade(y, i=0.005, o=0.05):
    y = y.astype(np.float32).copy(); a = min(int(i * SR), len(y)); b = min(int(o * SR), len(y))
    if a > 0: y[:a] *= np.linspace(0, 1, a) ** 1.5
    if b > 0: y[-b:] *= np.linspace(1, 0, b) ** 1.5
    return y
def env(y, P):
    """P: [(seconds, level)…]"""
    x = np.arange(len(y)) / SR; return y * np.interp(x, [p[0] for p in P], [p[1] for p in P])
def decay(y, half): return y * 0.5 ** (np.arange(len(y)) / SR / half)
def filt(y, kind, hz, order=2):
    hz = np.clip(np.atleast_1d(hz), 12, SR * 0.49); return S.sosfilt(S.butter(order, hz if len(hz) > 1 else hz[0], kind, fs=SR, output="sos"), y).astype(np.float32)
def lp(y, hz, o=2): return filt(y, "low", hz, o)
def hp(y, hz, o=2): return filt(y, "high", hz, o)
def bp(y, a, b, o=2): return filt(y, "band", [a, b], o)
def bell(y, hz, db, q=1.0):
    A = dbl(db / 2); w = 2 * np.pi * hz / SR; al = np.sin(w) / (2 * q); b = [1 + al * A, -2 * np.cos(w), 1 - al * A]; a = [1 + al / A, -2 * np.cos(w), 1 - al / A]; return S.lfilter(np.array(b) / a[0], np.array(a) / a[0], y).astype(np.float32)
def speed(y, semis):
    """Tape speed: pitch and length change together."""
    k = 2.0 ** (semis / 12.0); x = np.arange(0, len(y) - 1, k); return np.interp(x, np.arange(len(y)), lp(y, SR * 0.45 / k) if k > 1.05 else y).astype(np.float32)
def shift(y, semis, stretch=1.0):
    """Pitch without length, then length without pitch."""
    import librosa
    n = 1024 if len(y) < SR * 0.4 else 2048
    if abs(semis) > 0.01: y = librosa.effects.pitch_shift(y, sr=SR, n_steps=semis, n_fft=n)
    if abs(stretch - 1) > 0.01: y = librosa.effects.time_stretch(y, rate=1.0 / stretch, n_fft=n)
    return y.astype(np.float32)
def warp(y, a, b):
    """Tape speed that glides from a to b semitones."""
    n = len(y); k = 2.0 ** (np.linspace(a, b, n) / 12.0); x = np.cumsum(k); x = x[x < n - 1]; return np.interp(x, np.arange(n), y).astype(np.float32)
def drive(y, k=2.0): m = np.abs(y).max() + 1e-9; return (np.tanh(y / m * k) / np.tanh(k) * m).astype(np.float32)
def punchy(y, k=1.6, ms=18.0):
    """Lift the first moment of a sound against its tail."""
    f = level(y, 0.002); s = level(y, 0.05); g = np.clip((f / (s + 1e-6)), 0.4, 2.5) ** (k - 1.0); return (y * lp(g, 200, 1)).astype(np.float32)
def back(y): return y[::-1].copy()
def pad(y, n): return np.pad(y, (0, max(0, n - len(y))))
def lay(*L):
    """Layers: (sound, decibels, delay in seconds)."""
    n = max(int((x[2] if len(x) > 2 else 0) * SR) + len(x[0]) for x in L); o = np.zeros(n, np.float32)
    for x in L: a = int((x[2] if len(x) > 2 else 0) * SR); y = x[0]; m = np.abs(y).max(); o[a:a + len(y)] += (y / m if m > 0 else y) * dbl(x[1])
    return o
def grains(y, d, rate=20.0, size=0.08, semis=(-3, 3), env_=None):
    """A cloud made of small pieces of a sound."""
    n = int(d * SR); o = np.zeros(n + SR, np.float32); w = int(size * SR); L = max(1, len(y) - w - 1); q = 0.0
    while q < d:
        a = rng.integers(0, L); g = speed(y[a:a + w], rng.uniform(*semis)) * 1.0; g = g * np.hanning(len(g)); k = env_(q / d) if env_ else 1.0; i = int(q * SR); o[i:i + len(g)] += g * k * rng.uniform(0.5, 1.0); q += rng.exponential(1.0 / rate)
    return o[:n]
_ir = {}
def ir(secs, damp=4500.0, pre=0.012, seed=1):
    k = (secs, damp, pre, seed)
    if k not in _ir:
        r = np.random.default_rng(seed); n = int(secs * 1.3 * SR); e = r.standard_normal(n).astype(np.float32) * 10 ** (-3.0 * np.arange(n) / SR / secs); a = lp(e, damp); b = lp(e, damp * 0.28); m = np.clip(np.arange(n) / SR / secs * 1.4, 0, 1); y = a * (1 - m) + b * m * 1.6
        for _ in range(9): q = int(r.uniform(0.006, 0.07) * SR); y[q] += r.uniform(-1, 1) * 9.0
        _ir[k] = np.concatenate([np.zeros(int(pre * SR), np.float32), y / np.sqrt((y ** 2).sum())]).astype(np.float32)
    return _ir[k]
def verb(y, secs=1.2, mix=0.25, damp=4500.0, pre=0.012, seed=1):
    w = S.fftconvolve(y, ir(secs, damp, pre, seed)); o = pad(y, len(w)) * (1 - mix * 0.5) + w * mix * 1.6; return trim(o, -58, 0.0, 0.05).astype(np.float32)
def wide(y, secs=1.6, mix=0.3, damp=5000.0):
    """Stereo from mono by two different rooms."""
    a = verb(y, secs, mix, damp, seed=1); b = verb(y, secs, mix, damp, seed=2); n = max(len(a), len(b)); return np.stack([pad(a, n), pad(b, n)], 1)
def tube(y, hz=(420, 1150, 2300), ring=0.012, mix=0.5):
    """As if spoken inside a helmet."""
    o = y * (1 - mix)
    for f in hz: d = int(SR / f); a = np.zeros(d + 1); a[0] = 1; a[-1] = -0.72; o = o + S.lfilter([1.0], a, y) * mix * 0.28
    return o.astype(np.float32)
def chorus(y, cents=14, ms=17):
    x = np.arange(len(y)); o = y.copy()
    for f, p in ((0.7, 0.0), (1.1, 2.0)): q = x - (ms / 1000 * SR) * (1.0 + 0.35 * np.sin(2 * np.pi * f * x / SR + p)); o = o + np.interp(q, x, y, left=0) * 0.6
    return (o / 1.6).astype(np.float32)

# ---------------------------------------------------------------- made from nothing
def sine(f0, d, f1=None, half=None, curve=1.0):
    x = t(d); f = f0 * (f1 / f0) ** ((x / d) ** curve) if f1 else np.full(len(x), float(f0)); y = np.sin(2 * np.pi * np.cumsum(f) / SR); return (decay(y, half) if half else y).astype(np.float32)
def noise(d, a=None, b=None, seed=None):
    y = (np.random.default_rng(seed) if seed is not None else rng).standard_normal(int(d * SR)).astype(np.float32); return bp(y, a, b) if a and b else hp(y, a) if a else lp(y, b) if b else y
def sweep(d, P, q=1.2, seed=None):
    """Noise through a moving window. P: [(0..1, hertz, level)…]"""
    y = noise(d, seed=seed); n = len(y); o = np.zeros(n, np.float32); w = 1024; h = w // 4; win = np.hanning(w); f = np.fft.rfftfreq(w, 1 / SR)
    for i in range(0, n - w, h): k = i / n; c = np.exp(np.interp(k, [p[0] for p in P], np.log([p[1] for p in P]))); g = np.interp(k, [p[0] for p in P], [p[2] for p in P]); m = np.exp(-0.5 * (np.log2(np.maximum(f, 1) / c) * q * 1.6) ** 2); o[i:i + w] += np.fft.irfft(np.fft.rfft(y[i:i + w] * win) * m, w) * win * g
    return o / (np.abs(o).max() + 1e-9)
def thump(f0=130, f1=42, d=0.28, half=0.06): return fade(sine(f0, d, f1, half, 0.45), 0.001, 0.05)
def modal(f, d=2.0, P=((1, 1, 1.0), (2.76, .5, .6), (5.4, .3, .35), (8.9, .15, .2)), half=0.5, seed=None):
    """A struck bar, bell or glass: partials (ratio, level, how long it lasts)."""
    r = np.random.default_rng(seed) if seed is not None else rng; x = t(d); o = np.zeros(len(x))
    for k, a, h in P:
        if f * k < SR * 0.45: o += a * np.sin(2 * np.pi * f * k * x + r.uniform(0, 6)) * 0.5 ** (x / (half * h))
    return fade(o.astype(np.float32), 0.001, 0.05)
def note(n):
    """'d4' -> hertz"""
    k = {"c": 0, "d": 2, "e": 4, "f": 5, "g": 7, "a": 9, "b": 11}[n[0]]; s = n[1:]; 
    if s[0] in "#b": k += 1 if s[0] == "#" else -1; s = s[1:]
    return 440.0 * 2 ** ((k - 9 + (int(s) - 4) * 12) / 12)
def pitch_of(y):
    """The strongest steady pitch of a ringing sound."""
    n = min(len(y), SR * 2); a = y[int(0.04 * SR):n]; a = a * np.hanning(len(a)); F = np.abs(np.fft.rfft(a, SR * 4)); f = np.fft.rfftfreq(SR * 4, 1 / SR); m = (f > 60) & (f < 4000); return float(f[m][np.argmax(F[m])])
def tuned(y, n):
    """Tape-speed a ringing sound to a note (within an octave of where it is)."""
    k = 12 * np.log2(note(n) / pitch_of(y)); k = (k + 6) % 12 - 6; return speed(y, k)

# ---------------------------------------------------------------- writing
def loud(y):
    """Perceived level of the strongest 120 ms, roughly weighted like the ear."""
    m = y.mean(1) if y.ndim > 1 else y; z = hp(m, 120, 1); z = z + 0.7 * hp(z, 1800, 1); return 20 * np.log10(level(pad(z, int(.13 * SR)), 0.12).max() + 1e-9)
def soft(y, top=0.94):
    """Round off peaks instead of cutting them."""
    a = np.abs(y); k = a > top * 0.7; o = y.copy(); s = top * 0.3; o[k] = np.sign(y[k]) * (top * 0.7 + s * np.tanh((a[k] - top * 0.7) / s)); return o
def finish(y, target=-15.0, i=0.001, o=0.02):
    if y.ndim == 1: y = fade(trim(y, -56, 0.002, 0.02), i, o); y = hp(y, 26)
    y = y * dbl(target - loud(y)); m = np.abs(y).max(); return soft(y * min(1.0, 1.9 / m) if m > 1.9 else y)
def save(path, y, q=5.0):
    p = os.path.join(ROOT, path + ".ogg"); os.makedirs(os.path.dirname(p), exist_ok=True); y = np.clip(y, -0.99, 0.99).astype(np.float32)
    with sf.SoundFile(p, "w", SR, 1 if y.ndim == 1 else y.shape[1], format="OGG", subtype="VORBIS") as f:
        for k in range(0, len(y), 8192): f.write(y[k:k + 8192])     # libsndfile falls over when given minutes at once
    return p
def loopable(y, x=1.5):
    """The end melts into the beginning, so it can go round for ever. Works on stereo too."""
    n = int(x * SR); a = y[:n]; b = y[-n:]; w = np.sqrt(np.linspace(0, 1, n)); w = w[:, None] if y.ndim > 1 else w; o = y[:-n].copy(); o[:n] = a * w + b * w[::-1]; return o
