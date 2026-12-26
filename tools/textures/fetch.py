"""Downloads CC0 ground, rock and wall materials from Poly Haven. Usage: fetch.py OUT_DIR id [id ...]"""
import sys, os, json, urllib.request
from concurrent.futures import ThreadPoolExecutor
out = sys.argv[1]; H = {"User-Agent": "game-asset-fetch/1.0"}


def get(u): return urllib.request.urlopen(urllib.request.Request(u, headers=H), timeout=60).read()


def one(i):
    try:
        d = json.loads(get("https://api.polyhaven.com/files/" + i)); os.makedirs(f"{out}/{i}", exist_ok=True); got = []
        for k, n in (("Diffuse", "col"), ("diffuse", "col"), ("nor_gl", "nor"), ("Rough", "rough"), ("Displacement", "disp"), ("AO", "ao")):
            if k in d and "1k" in d[k]:
                u = d[k]["1k"].get("jpg", d[k]["1k"].get("png"))["url"]; p = f"{out}/{i}/{n}.{u.rsplit('.', 1)[1]}"
                if not os.path.exists(p): open(p, "wb").write(get(u))
                got.append(n)
        return i + ":" + ",".join(got)
    except Exception as e: return f"FAILED {i}: {e}"


with ThreadPoolExecutor(6) as ex:
    for r in ex.map(one, sys.argv[2:]): print(r, flush=True)
