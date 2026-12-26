"""Short cries and efforts in each character's own voice: many takes, cries.py keeps the best. Usage: cries_record.py PROMPTS.pt OUTDIR"""
import json, os, sys, time, torch, numpy as np, soundfile as sf
torch.set_num_threads(4); from qwen_tts import Qwen3TTSModel
OUT = sys.argv[2]; os.makedirs(OUT, exist_ok=True)
E = ["Hah!", "Hngh!", "Hyah!", "Hup!", "Rrah!", "Huh!"]; H = ["Agh!", "Ugh!", "Nngh!", "Ah!", "Oof!", "Argh!"]; D = ["Aaah...", "Uuuhh...", "Nnnh... ah."]; R = ["Raaaah!", "Haaaaah!"]
W = {"hollis": (E, H, D, R, 3), "wren": (E[:4], H, D[:2], [], 3), "lucan": (E, H, D, R, 2), "orrin": (E[:4], H[:4], D, R, 2), "maelis": (E[:4], H[:4], D, R, 2), "halcyon": (E, H[:4], D, R, 2), "ysmere": (E[:4], H[:4], D, R, 2), "hern": (E[:4], H[:4], D, R, 2)}
P, _ = torch.load(sys.argv[1], weights_only=False); J = []
for who, (e, h, d, r, n) in W.items():
    for kind, L in (("effort", e), ("hurt", h), ("die", d), ("roar", r)):
        for t in L:
            for k in range(n):
                f = "%s/%s_%s_%s_%d.wav" % (OUT, who, kind, "".join(c for c in t.lower() if c.isalpha()), k)
                if not os.path.exists(f): J.append((f, who, t))
print(len(J), "takes", flush=True); m = Qwen3TTSModel.from_pretrained("Qwen/Qwen3-TTS-12Hz-1.7B-Base", device_map="cpu", dtype=torch.bfloat16); t0 = time.time()
for i in range(0, len(J), 16):
    b = J[i:i + 16]; torch.manual_seed(100 + i); pr = [P.get((w, "strong"), P[(w, "base")]) for _, w, _ in b]; w, sr = m.generate_voice_clone(text=[t for _, _, t in b], language=["English"] * len(b), voice_clone_prompt=pr, max_new_tokens=36)
    for (f, _, _), a in zip(b, w): sf.write(f, a, sr)
    print(i + len(b), "/", len(J), "%.0fs" % (time.time() - t0), flush=True)
print("DONE")
