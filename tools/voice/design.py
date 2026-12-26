"""Step 1: invent every voice. Generates several candidate reference clips per character and tone, in batches.
Usage: design.py OUT_DIR [batch]"""
import json, os, sys, time, torch, numpy as np, soundfile as sf
torch.set_num_threads(4)
from qwen_tts import Qwen3TTSModel
HERE = os.path.dirname(os.path.abspath(__file__)); V = json.load(open(os.path.join(HERE, "voices.json"))); OUT = sys.argv[1]; B = int(sys.argv[2]) if len(sys.argv) > 2 else 8
os.makedirs(OUT, exist_ok=True)
TONE = {"soft": ("It's all right. You don't have to say anything. Just sit here with me for a while, and listen to the rain. There's nowhere else that either of us needs to be.", " Speaking very softly, slowly and tenderly, close to tears, almost whispering."),
        "strong": ("No. Don't you turn away from me! You knew. All this time you knew, and you stood there and said nothing! How could you stand there, and say nothing at all?", " Speaking with fierce, raw intensity, voice raised in anger and pain.")}
jobs = []
for who, v in V.items():
    n = 3 if v["tones"] >= 2 else 2
    for tone in ["base", "soft", "strong"][:v["tones"]]:
        for k in range(n):
            text, extra = (v["ref"], " Natural, expressive storytelling delivery, clean studio recording.") if tone == "base" else TONE[tone]
            p = os.path.join(OUT, f"{who}_{tone}_{k}.wav")
            if not os.path.exists(p): jobs.append((p, text, v["desc"] + extra))
jobs.sort(key=lambda j: len(j[1])); print(len(jobs), "clips to design", flush=True)
if jobs:
    t0 = time.time(); m = Qwen3TTSModel.from_pretrained("Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign", device_map="cpu", dtype=torch.bfloat16); print("loaded", round(time.time() - t0), flush=True); tot = 0
    for i in range(0, len(jobs), B):
        b = jobs[i:i + B]; t = time.time(); torch.manual_seed(1000 + i)
        w, sr = m.generate_voice_design(text=[x[1] for x in b], language=["English"] * len(b), instruct=[x[2] for x in b], max_new_tokens=300)
        for x, a in zip(b, w): sf.write(x[0], a, sr); tot += len(a) / sr
        d = sum(len(a) for a in w) / sr; print(f"{i + len(b)}/{len(jobs)}  {time.time() - t:.0f}s for {d:.0f}s audio  rtf {(time.time() - t) / d:.2f}", flush=True)
    print("DONE", round(time.time() - t0), "s for", round(tot), "s of audio", flush=True)
