"""Listens to every clip in a folder and writes down what it heard. hear.py DIR OUT.json   (skips clips already heard)"""
import sys, os, glob, json, wave
import numpy as np
from faster_whisper import WhisperModel
D, O = sys.argv[1:3]; J = json.load(open(O)) if os.path.exists(O) else {}; m = WhisperModel("small.en", device="cpu", compute_type="int8", cpu_threads=4); fs = [f for f in sorted(glob.glob(D + "/*.wav")) if os.path.basename(f)[:-4] not in J or J[os.path.basename(f)[:-4]]["t"] < os.path.getmtime(f)]
def load(f):
    """16-bit mono wav to 16 kHz float."""
    w = wave.open(f); a = np.frombuffer(w.readframes(w.getnframes()), "<i2").astype(np.float32) / 32768; a = a[::w.getnchannels()]; r = w.getframerate(); k = np.ones(5) / 5; a = np.convolve(a, k, "same") if r > 20000 else a; return np.interp(np.arange(0, len(a), r / 16000), np.arange(len(a)), a).astype(np.float32)


for n, f in enumerate(fs):
    s, i = m.transcribe(load(f), language="en", beam_size=2, vad_filter=False, condition_on_previous_text=False); J[os.path.basename(f)[:-4]] = dict(text=" ".join(x.text.strip() for x in s), dur=round(i.duration, 2), t=os.path.getmtime(f))
    if n % 40 == 39: json.dump(J, open(O, "w")); print(n + 1, "/", len(fs), flush=True)
json.dump(J, open(O, "w")); print("heard", len(fs), flush=True)
