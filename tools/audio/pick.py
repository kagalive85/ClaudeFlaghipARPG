"""Chooses the raw material: for every line in want.py weigh the public-domain clips and keep the best. Run: pick.py [names…]"""
import sys, re, os, json, pickle, subprocess, numpy as np, soundfile as sf
sys.path.insert(0, "/opt/work"); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import clapper; from want import W
R = "/opt/assets/raw/sfx/fsd/"; A = pickle.load(open(R + "index.pkl", "rb")); OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "picks.json")
P = json.load(open(OUT)) if os.path.exists(OUT) else {}
E = pickle.load(open(R + "clap.pkl", "rb")) if os.path.exists(R + "clap.pkl") else {}
# Chosen by hand after a first round of listening: these come first. And some things nobody wants to hear in here.
FIRST = {"dig": ["386145"], "page": ["211246"], "bookshut": ["320456"], "feet_sand": ["74924", "335181", "238360"], "feet_grass": ["335176", "362249", "426315", "48248", "319206", "155920", "411148"], "f_hurt": ["204606", "180005", "169931", "207779", "218410", "232263", "333396", "333402", "338197", "343878"]}
NEVER = re.compile(r"\bsex|orgasm|fart|burp|toilet|retch|vomit|sneeze|sniff|puk(e|ing)|belch|chainsaw|cash register|laugh.*heart", re.I)
names = sys.argv[1:] or list(W); H = {}
for n in names:
    q, l, say, many, cap = W[n]; h = []
    for k, v in A.items():
        t = v["title"].lower(); g = " ".join(v["tags"]).lower(); s = 2 * bool(re.search(q, t)) + bool(re.search(q, g))
        if s and (not l or re.search(l, v["labels"])): h.append((-s, k))
    H[n] = FIRST.get(n, []) + [k for _, k in sorted(h)[:many] if not NEVER.search(A[k]["title"]) and k not in FIRST.get(n, [])]
ids = sorted({k for v in H.values() for k in v}); print(len(names), "wants,", len(ids), "clips")
for i in range(0, len(ids), 200): print(subprocess.run([sys.executable, "-I", "/opt/work/fsd_get.py", *ids[i:i + 200]], capture_output=True, text=True).stdout.strip(), flush=True)
def length(f):
    try: q = sf.info(f); return q.frames / q.samplerate
    except Exception: return 0
todo = [k for k in ids if k not in E and length(R + "wav/" + k + ".wav") > 0.05]
for i in range(0, len(todo), 48):
    b = sorted(todo[i:i + 48], key=lambda k: length(R + "wav/" + k + ".wav")); e = clapper.audio([R + "wav/" + k + ".wav" for k in b], 10.0, 8); E.update(dict(zip(b, e))); print("  heard", i + len(b), "/", len(todo), flush=True)
    pickle.dump(E, open(R + "clap.pkl", "wb"))
T = clapper.text([W[n][2] for n in names])
for n, t in zip(names, T):
    cap = W[n][4]; r = []
    for k in H[n]:
        if k not in E: continue
        f = R + "wav/" + k + ".wav"; d = length(f); y, sr = sf.read(f, dtype="float32", always_2d=True); y = y.mean(1); m = np.abs(y).max()
        if m < 0.01: continue
        w = max(1, int(0.02 * sr)); q = y[:len(y) // w * w].reshape(-1, w) if len(y) >= w else y.reshape(1, -1); p = np.sqrt((q ** 2).mean(1) + 1e-12); quiet = 20 * np.log10(np.percentile(p, 8) / p.max()); clip = float((np.abs(y) > 0.985 * m).mean())
        s = float(E[k] @ t); r.append((round(float(s) - 0.05 * (d > cap * 1.5) - min(clip * 6, 0.1) + 0.0006 * min(0, -quiet - 60), 3), k, round(d, 1), round(quiet), A[k]["title"][:40], A[k]["by"][:18]))
    f = FIRST.get(n, []); P[n] = sorted(r, key=lambda x: (x[1] not in f, -x[0]))[:12]; print("%-10s" % n, " ; ".join("%s %.2f %ss %s" % (x[1], x[0], x[2], x[4][:22]) for x in P[n][:4]))
json.dump(P, open(OUT, "w"), indent=0, default=float)
