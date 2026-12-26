"""Listens to every take of every cry and ranks them. Usage: cries.py TAKES_DIR   writes tools/audio/cries.json: {who: {kind: [file, best first]}}"""
import sys, os, json, glob, collections, numpy as np, soundfile as sf
sys.path.insert(0, "/opt/work"); import clapper
D = sys.argv[1]; HERE = os.path.dirname(os.path.abspath(__file__)); MAN = {"hollis", "lucan", "orrin", "halcyon", "hern"}
SAY = {"effort": "a {} grunting with effort in a fight", "hurt": "a {} crying out in pain", "die": "a {} groaning and dying", "roar": "a {} shouting a battle cry"}; BAD = ["a person talking", "a person saying words", "noise", "silence", "music"]
LEN = {"effort": (0.14, 0.95), "hurt": (0.14, 1.1), "die": (0.45, 2.6), "roar": (0.45, 2.6)}
F = sorted(glob.glob(D + "/*.wav")); keep = []
for f in F:
    y, r = sf.read(f); y = y if y.ndim == 1 else y.mean(1); m = np.abs(y).max(); on = np.flatnonzero(np.abs(y) > m * 0.05); who, kind = os.path.basename(f).split("_")[:2]; d = (on[-1] - on[0]) / r if len(on) else 0; a, b = LEN[kind]
    if m > 0.05 and a <= d <= b: keep.append((f, who, kind, d))
S = clapper.audio([k[0] for k in keep]); Q = {}; out = collections.defaultdict(lambda: collections.defaultdict(list)); B = clapper.text(BAD)
for (f, who, kind, d), e in zip(keep, S):
    t = SAY[kind].format("man" if who in MAN else "woman")
    if t not in Q: Q[t] = clapper.text([t])[0]
    out[who][kind].append((round(float(e @ Q[t] - 0.6 * (B @ e).max()), 3), os.path.basename(f), round(d, 2)))
for w in out:
    for k in out[w]: out[w][k].sort(reverse=True); print(w, k, len(out[w][k]), out[w][k][:4])
json.dump({w: {k: [x[1] for x in v[:8]] for k, v in d.items()} for w, d in out.items()}, open(os.path.join(HERE, "..", "audio", "cries.json"), "w"), indent=0)
