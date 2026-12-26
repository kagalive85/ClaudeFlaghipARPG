"""The score. All music is by Scott Buckley (www.scottbuckley.com.au), CC BY 4.0; tracks are only re-encoded, never altered.
Measures loudness, finds where a battle piece really begins, writes assets/audio/music/*.ogg and the "music" half of data/sounds.json.
Run: music.py [--measure-only]"""
import sys, os, json, subprocess, re, numpy as np
from concurrent.futures import ThreadPoolExecutor
SRC = "/opt/assets/raw/music/sb/mp3/"; HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(HERE + "/../.."); OUT = ROOT + "/assets/audio/music/"; M = HERE + "/measured.json"
# place or moment: (tracks, level against speech and effects, fight pool or None, seconds of quiet between tracks, plays once)
T = {
 "title":          (["memories-of-stone"], -7, None, 6, 0),
 "amberwold":      (["echoes-of-home", "amberlight", "path-through-the-mountains", "into-the-wilds"], -11, "wild", 28, 0),
 "ashgrove":       (["home-was-you", "the-long-way-home", "solstice", "homeward"], -11, "wild", 20, 0),
 "stillwater":     (["undertow", "penumbra"], -10, "grim", 14, 0),
 "waiting":        (["the-long-dark", "snowfall", "first-snow", "aurora"], -11, "cold", 28, 0),
 "overbloom":      (["reawakening", "cicadas", "wildflowers"], -11, "wild", 26, 0),
 "glassnoon":      (["ride-the-wind", "beyond-these-walls", "shadows-and-dust"], -11, "war", 26, 0),
 "evergold":       (["golden-hour", "passage-of-time", "castles-in-the-sky"], -10, "war", 18, 0),
 "dungeon_oak":    (["the-old-ones", "precipice"], -10, "grim", 14, 0),
 "dungeon_barrow": (["incantation", "descent"], -10, "grim", 14, 0),
 "dungeon_ice":    (["i-walk-with-ghosts", "celestial"], -10, "cold", 14, 0),
 "dungeon_bloom":  (["soul-searcher", "hour-of-the-witch"], -10, "grim", 14, 0),
 "dungeon_sun":    (["the-illusionist", "decoherence"], -10, "war", 14, 0),
 "prologue_story": (["chronicle"], -11, None, 4, 0),
 "fireside":       (["midvinter"], -13, None, 6, 0),
 "fireside_last":  (["in-this-moment"], -12, None, 6, 0),
 "rite":           (["hymn"], -9, None, 4, 0),
 "ysmere":         (["a-dragons-lullaby-2023"], -11, None, 4, 0),
 "ysmere_grief":   (["unraveling"], -9, None, 4, 0),
 "lucan_theme":    (["confessions"], -11, None, 4, 0),
 "wren_theme":     (["the-legend-of-kvothe"], -12, None, 4, 0),
 "wren_theme_old": (["moonlight"], -12, None, 4, 0),
 "wren_farewell":  (["tears-in-rain"], -8, None, 4, 0),
 "vigil":          (["hiraeth"], -10, None, 4, 0),
 "spring":         (["hymn-to-the-dawn"], -7, None, 4, 0),
 "autumn_ending":  (["last-and-first-light"], -7, None, 4, 0),
 "boss_lucan":     (["fate-and-fortune", "desperation"], -6, None, 0, 0),
 "boss_hern":      (["balefire"], -6, None, 0, 0),
 "boss_orrin":     (["winter-waltz"], -5, None, 0, 0),
 "boss_maelis":    (["maleficus"], -6, None, 0, 0),
 "boss_halcyon":   (["sentinel", "victor-lux"], -6, None, 0, 0),
 "boss_ysmere":    (["the-summoning", "eyes-in-the-void"], -5, None, 0, 0),
 "boss_beast":     (["juggernaut", "primal-carnage"], -6, None, 0, 0),
 "boss_death":     (["march-of-midnight", "the-black-waltz"], -5, None, 0, 0),
 "arena":          (["song-of-the-forge", "terminus", "uprising"], -7, None, 0, 0),
}
FIGHT = {"wild": (["soldier-of-fortune", "hunted", "the-encounter"], -7), "grim": (["the-fury", "the-endurance"], -7), "cold": (["the-endurance", "jade", "hunted"], -7), "war": (["goliath", "legionnaire-2022", "crusader", "oblivion-overture"], -7)}
def measure(n):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", SRC + n + ".mp3", "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True, text=True).stderr; s = r[r.rindex("Summary"):]
    I = float(re.search(r"I:\s+(-?[\d.]+)", s)[1]); P = float(re.search(r"Peak:\s+(-?[\d.]+)", s)[1]); L = [(float(a), float(b)) for a, b in re.findall(r"t:\s*([\d.]+)\s.*?S:\s*(-?[\d.]+)", r)]
    t = np.array([a for a, _ in L]); v = np.array([b for _, b in L]); top = np.percentile(v, 90); k = np.where(v > top - 5)[0]; cue = float(t[k[0]] - 2.6) if len(k) else 0.0     # the short-term window is three seconds long
    q = np.where(v > -60)[0]; a = float(max(0.0, t[q[0]] - 3.0)) if len(q) else 0.0; b = float(t[q[-1]]) if len(q) else float(t[-1]); return n, dict(lufs=I, peak=P, cue=round(max(0.0, cue), 2), start=round(a, 2), end=round(b, 2), secs=round(float(t[-1]), 1), shape=[round(float(x), 1) for x in np.interp(np.linspace(0, t[-1], 24), t, v)])
def main():
    used = sorted({n for x in T.values() for n in x[0]} | {n for x in FIGHT.values() for n in x[0]}); D = json.load(open(M)) if os.path.exists(M) else {}; todo = [n for n in used if n not in D]
    with ThreadPoolExecutor(3) as X:
        for n, r in X.map(measure, todo): D[n] = r
    json.dump(D, open(M, "w"), indent=0); tot = sum(D[n]["secs"] for n in used) / 60; print(len(used), "tracks,", round(tot), "minutes")
    for n in used: d = D[n]; print("%-28s %5.1f LUFS  peak %5.1f  cue %6.1f  of %5.0f   %s" % (n, d["lufs"], d["peak"], d["cue"], d["secs"], "".join(" .:-=+*#%@"[int(np.clip((x + 45) / 36 * 9, 0, 9))] for x in d["shape"])))
    if "--measure-only" in sys.argv: return
    os.makedirs(OUT, exist_ok=True)
    def enc(n):
        o = OUT + n + ".ogg"
        if not os.path.exists(o): subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(D[n]["start"]), "-i", SRC + n + ".mp3", "-t", str(D[n]["end"] - D[n]["start"] + 1.5), "-map", "0:a", "-map_metadata", "-1", "-ar", "44100", "-c:a", "libvorbis", "-q:a", "3.6", o])
    with ThreadPoolExecutor(3) as X: list(X.map(enc, used))
    J = ROOT + "/data/sounds.json"; S = json.load(open(J)) if os.path.exists(J) else {"sfx": {}, "music": {}}
    g = lambda n: round(-16.0 - D[n]["lufs"], 1); cue = lambda n: round(max(0.0, D[n]["cue"] - D[n]["start"]), 2)
    S["tracks"] = {n: {"g": g(n), "cue": cue(n), "secs": round(D[n]["end"] - D[n]["start"] + 1.5, 1)} for n in used}; S["fights"] = {k: {"f": v[0], "v": v[1]} for k, v in FIGHT.items()}
    S["music"] = {k: {"f": f, "v": v, "fight": w or "", "gap": q, "boss": k.startswith("boss_") or k == "arena"} for k, (f, v, w, q, o) in T.items()}
    json.dump(S, open(J, "w"), indent=0, separators=(",", ":")); print("written", sum(os.path.getsize(OUT + n + ".ogg") for n in used) >> 20, "MB")
if __name__ == "__main__": main()
