"""Step 2: chooses the best reference per character and tone, then records every line in the script.
Usage: record.py REFS REFS_HEARD.json OUT [batch] [LINES_HEARD.json]   With the last file, lines that were misheard are recorded again."""
import json, os, sys, time, re, difflib, torch, numpy as np, soundfile as sf
torch.set_num_threads(4); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from qwen_tts import Qwen3TTSModel
from lines import all_lines
import design_text as D
REFS, HEARD, OUT = sys.argv[1:4]; B = int(sys.argv[4]) if len(sys.argv) > 4 else 12; os.makedirs(OUT, exist_ok=True); H = json.load(open(HEARD))
SAME = {"elspeth": "wren"}   # the girl in the whisperstones grew up to be Wren; master.py makes her younger
def norm(t): return re.sub(r"[^a-z0-9 ]", "", t.lower().replace("-", " ")).split()
def like(a, b): return difflib.SequenceMatcher(None, " ".join(norm(a)), " ".join(norm(b))).ratio()
if __name__ == "__main__":
    L = all_lines(); old = json.load(open(sys.argv[5])) if len(sys.argv) > 5 else {}; redo = {x["id"] for x in L if x["id"] in old and like(old[x["id"]]["text"], x["text"]) < 0.80} if old else set()
    m = Qwen3TTSModel.from_pretrained("Qwen/Qwen3-TTS-12Hz-1.7B-Base", device_map="cpu", dtype=torch.bfloat16); P = {}; pick = {}; F = os.path.join(os.path.dirname(REFS.rstrip("/")), "prompts.pt")
    if os.path.exists(F): P, pick = torch.load(F, weights_only=False)
    else:
        for who, v in D.V.items():
            base = None
            for tone in ["base", "soft", "strong"][:v["tones"]]:
                c = []
                for k in range(3):
                    f = f"{REFS}/{who}_{tone}_{k}.wav"
                    if os.path.exists(f):
                        t = D.text(who, tone); s = like(H[f"{who}_{tone}_{k}"]["text"], t); it = m.create_voice_clone_prompt(ref_audio=f, ref_text=t)[0]; e = it.ref_spk_embedding.float(); e = e / e.norm(); c.append((s, it, e, k))
                if tone == "base": sc = [s + 0.4 * float(np.mean([float(e @ o[2]) for o in c])) for s, _, e, _ in c]
                else: sc = [s + 1.2 * float(e @ base) for s, _, e, _ in c]
                b = int(np.argmax(sc)); P[(who, tone)] = c[b][1]; pick[f"{who}_{tone}"] = [c[b][3], round(sc[b], 3), round(float(c[b][2] @ base), 3) if tone != "base" else 1]
                if tone == "base": base = c[b][2]
        torch.save((P, pick), F)
    print(pick, flush=True); G = lambda x: 0 if x["file"][0] in "01234" else 1
    jobs = [x for x in L if not os.path.exists(f"{OUT}/{x['id']}.wav") or x["id"] in redo]; jobs.sort(key=lambda x: (G(x), len(x["text"]))); print(len(jobs), "lines to record,", len(redo), "again", flush=True); t0 = time.time(); tot = 0
    for i in range(0, len(jobs), B):
        b = jobs[i:i + B]; t = time.time(); torch.manual_seed(7 + i + (int(time.time()) if redo else 0)); pr = [P.get((SAME.get(x["who"], x["who"]), x["style"])) or P[(SAME.get(x["who"], x["who"]), "base")] for x in b]
        w, sr = m.generate_voice_clone(text=[x["text"] for x in b], language=["English"] * len(b), voice_clone_prompt=pr, max_new_tokens=int(max(len(x["text"].split()) for x in b) * 9 + 50))
        for x, a in zip(b, w): sf.write(f"{OUT}/{x['id']}.wav", a, sr); tot += len(a) / sr
        print(f"{i + len(b)}/{len(jobs)} {time.time() - t0:.0f}s made {tot:.0f}s", flush=True)
    print("DONE", flush=True)
