"""Splits the one big pack Godot writes into a small one beside the program and several content packs, none larger than LIMIT.
Usage: split.py FULL.pck OUTDIR   writes OUTDIR/TheLongAutumn.pck and OUTDIR/content/*.pck"""
import struct, sys, os, json, hashlib, collections
LIMIT = int(os.environ.get("LIMIT", "88")) * 1000 * 1000
def u32(f): return struct.unpack("<I", f.read(4))[0]
def read(path):
    f = open(path, "rb"); assert f.read(4) == b"GDPC"; head = struct.unpack("<5I", f.read(20)); base, at = struct.unpack("<2Q", f.read(16)); f.seek(at); L = []
    for _ in range(u32(f)):
        n = u32(f); p = f.read(n).rstrip(b"\0").decode(); off, size = struct.unpack("<2Q", f.read(16)); md = f.read(16); L.append((p, base + off, size, md, u32(f)))
    return f, head, L
def write(path, head, src, L, extra={}):
    os.makedirs(os.path.dirname(path), exist_ok=True); f = open(path, "wb"); f.write(b"GDPC" + struct.pack("<5I", *head) + struct.pack("<2Q", 112, 0) + b"\0" * 72); assert f.tell() == 112; D = []
    for p, off, size, md, fl in L:
        if p in extra: continue
        o = f.tell() - 112; src.seek(off); left = size
        while left: b = src.read(min(left, 1 << 22)); f.write(b); left -= len(b)
        f.write(b"\0" * (-f.tell() % 16)); D.append((p, o, size, md, fl))
    for p, b in extra.items(): o = f.tell() - 112; f.write(b); f.write(b"\0" * (-f.tell() % 16)); D.append((p, o, len(b), hashlib.md5(b).digest(), 0))
    at = f.tell(); D.sort(); f.write(struct.pack("<I", len(D)))
    for p, o, size, md, fl in D: q = p.encode(); q += b"\0" * (-len(q) % 4); f.write(struct.pack("<I", len(q)) + q + struct.pack("<2Q", o, size) + md + struct.pack("<I", fl))
    f.seek(32); f.write(struct.pack("<Q", at)); f.close(); return os.path.getsize(path)
def kind(p, home):
    """Which shelf a file belongs on; None stays with the program."""
    s = home.get(p, p)
    if s.startswith("assets/audio/music"): return "music"
    if s.startswith("assets/voice"): return "voices"
    if s.startswith("assets/audio"): return "sounds"
    if s.startswith("assets/characters"): return "people"
    if s.startswith("assets/world"): return "world"
    if s.startswith("assets/textures/ground"): return "ground"
    if s.startswith("assets/textures/") and s.count("/") > 2: return "surfaces"      # the loose ones there are needed before any pack is open
    if s.startswith(("assets/models", "assets/kits")): return "things"
    if s.startswith("assets/ui/paint"): return "paintings"
    if s.startswith("assets/anim"): return "people"
if __name__ == "__main__":
    src, head, L = read(sys.argv[1]); out = sys.argv[2]; home = {}
    # Imported files carry hashed names: their .import notes say where they belong.
    for p, off, size, md, fl in L:
        if p.endswith(".import"):
            src.seek(off); t = src.read(size).decode("utf8", "replace")
            for l in t.splitlines():
                if l.startswith("path") and '"res://' in l: home[l.split('"res://')[1].split('"')[0]] = p[:-7]
        if p.endswith(".remap"):
            src.seek(off); t = src.read(size).decode("utf8", "replace")
            if '"res://' in t: home[t.split('"res://')[1].split('"')[0]] = p[:-6]
    G = collections.defaultdict(list); main = []
    for e in L: k = kind(e[0], home) if not e[0].endswith((".import", ".remap")) else None; (G[k] if k else main).append(e)
    packs = []
    for k in ["world", "ground", "surfaces", "people", "things", "paintings", "sounds", "voices", "music"]:
        cur = []; size = 0; n = 1; E = sorted(G[k], key=lambda e: home.get(e[0], e[0])); tot = sum(e[2] for e in E); many = tot > LIMIT
        for i, e in enumerate(E):
            if size + e[2] > LIMIT and cur: packs.append(("%s_%d.pck" % (k, n), cur)); n += 1; cur = []; size = 0
            cur.append(e); size += e[2]
        if cur: packs.append(("%s_%d.pck" % (k, n) if many else k + ".pck", cur))
    for n, E in packs: print("%-16s %5d files %6.1f MB" % (n, len(E), write(os.path.join(out, "content", n), head, src, E) / 1e6))
    print("%-16s %5d files %6.1f MB" % ("program", len(main), write(os.path.join(out, "TheLongAutumn.pck"), head, src, main, {"data/packs.json": json.dumps([n for n, _ in packs]).encode()}) / 1e6))
