"""Composes buildings, walls, camps and ruins out of kit pieces. Each function appends one building to land.houses."""
import math, random


def rot(x, z, a): c, s = math.cos(math.radians(a)), math.sin(math.radians(a)); return x * c + z * s, -x * s + z * c


class B:
    """A list of pieces in building space. +z is the front."""

    def __init__(s, seed=0): s.p, s.r = [], random.Random(seed)

    def add(s, k, x, y, z, yaw=0, sc=None): s.p.append([k, round(x, 2), round(y, 2), round(z, 2), round(yaw, 1)] + ([sc] if sc else [])); return s

    def wall(s, side, i, W, L, y, kind, out=0.0):
        """side 0 front(+z) 1 right(+x) 2 back 3 left; i-th two metre bay."""
        if side in (0, 2): u = -W / 2 + 1 + 2 * i; x, z = (u, L / 2 + out) if side == 0 else (-u, -L / 2 - out)
        else: u = -L / 2 + 1 + 2 * i; x, z = (W / 2 + out, -u) if side == 1 else (-W / 2 - out, u)
        yaw = (0, 90, 180, -90)[side]
        for k in ([kind] if isinstance(kind, str) else kind): dx = 0; k, dx = (k if isinstance(k, tuple) else (k, 0)); ox, oz = rot(dx, 0, yaw); s.add("village/" + k, x + ox, y, z + oz, yaw)


DOOR = {"round": lambda m: [f"Wall_{m}_Door_Round", "DoorFrame_Round_" + ("Brick" if m != "Plaster" else "WoodDark"), ("Door_%s_Round", -0.51)], "flat": lambda m: [f"Wall_{m}_Door_Flat", "DoorFrame_Flat_" + ("Brick" if m != "Plaster" else "WoodDark"), ("Door_%s_Flat", -0.51)]}


def house(land, x, z, yaw=0, w=6, l=8, floors=2, seed=1, name=None, door_side=0, ground="UnevenBrick", upper="Plaster", ruin=0.0, group=None, chimney=True, level=True, lights=True, tower=False, roof=True):
    b = B(seed); r = b.r; h = 3.0; nx, nz = w // 2, l // 2; y = 0.0; b.add("village/Floor_WoodDark", 0, -5, 0)
    for f in range(floors):
        mat = ground if f == 0 else upper; dbay = (nx if door_side in (0, 2) else nz) // 2
        for side in range(4):
            n = nx if side in (0, 2) else nz
            for i in range(n):
                if ruin and r.random() < ruin * (0.35 + 0.55 * f): continue
                q = r.random()
                if f == 0 and side == door_side and i == dbay: k = [(a if isinstance(a, str) else (a[0] % r.choice((1, 2, 4, 8)), a[1])) for a in DOOR[r.choice(("round", "flat"))](mat)]; k = k[:2] if ruin > 0.2 else k
                elif q < 0.52: t = r.choice(("Wide_Round", "Wide_Flat", "Thin_Round")); wn = {"Wide_Round": "Window_Wide_Round1", "Wide_Flat": "Window_Wide_Flat1", "Thin_Round": "Window_Thin_Round1"}[t]; k = [f"Wall_{mat}_Window_{t}"] + ([] if ruin > 0.3 else [wn] + ([f"WindowShutters_{t}_{'Open' if r.random() < 0.8 else 'Closed'}"] if r.random() < 0.6 else []))
                else: k = [f"Wall_{mat}_Straight" if mat != "Plaster" or q < 0.75 else "Wall_Plaster_WoodGrid"]
                b.wall(side, i, w, l, y, k)
                if not ruin and r.random() < 0.10: b.wall(side, i, w, l, y + 2.6, [r.choice(("Prop_Vine1", "Prop_Vine2", "Prop_Vine4"))], out=0.10)
        for cx, cz, a in ((w / 2, l / 2, 0), (w / 2, -l / 2, 90), (-w / 2, -l / 2, 180), (-w / 2, l / 2, 270)):
            if not (ruin and r.random() < ruin * 0.4 * f): b.add("village/Corner_ExteriorWide_" + ("Brick" if f == 0 and mat != "Plaster" else "Wood"), cx, y, cz, a)
        y += h
        if f < floors - 1 or ruin:
            for i in range(nx):
                for j in range(nz):
                    if ruin and (f == floors - 1 or r.random() < ruin): continue
                    b.add("village/Floor_WoodDark", -w / 2 + 1 + 2 * i, y, -l / 2 + 1 + 2 * j)
    if roof and not ruin:
        if tower: b.add("village/Roof_Tower_RoundTiles", 0, y, 0, 0, round(w / 4 * 1.02, 2))
        else:
            b.add(f"village/Roof_RoundTiles_{w}x{l}", 0, y, 0); b.add(f"village/Roof_Front_Brick{w}", 0, y, l / 2, 0); b.add(f"village/Roof_Front_Brick{w}", 0, y, -l / 2, 180)
            if w >= 6 and r.random() < 0.6: sd = r.choice((1, -1)); b.add("village/Roof_Dormer_RoundTile", sd * w * 0.27, y + w * 0.21, r.choice((-1, 0, 1)) * l * 0.18, 0 if sd > 0 else 180)
            if chimney: b.add("village/Prop_Chimney", r.choice((1, -1)) * w * 0.27, y + (1.6 if w == 4 else 2.4), -l * 0.26); land.marks.setdefault("_smoke", []).append([round(v, 1) for v in (*[a + c for a, c in zip((x, z), rot(b.p[-1][1], b.p[-1][3], yaw))], y + (5.0 if w == 4 else 5.8))])
            if floors > 1 and r.random() < 0.4:
                for i in range(nx): b.add("village/Balcony_Simple_Straight", -w / 2 + 1 + 2 * i, h, l / 2 + 0.0, 0)
    if level: land.flat(x, z, 0, fall=9, square=(w / 2 + 1.2, l / 2 + 1.2), yaw=yaw)
    land.clear(x, z, max(w, l) * 0.62 + 1.5); H = dict(x=round(x, 2), z=round(z, 2), r=yaw, w=w, l=l, p=b.p)
    if group: H["g"] = group
    if name: H["name"] = name
    if lights and not ruin: H["lit"] = 1
    land.houses.append(H); dx, dz = {0: (0, l / 2 + 1.6), 1: (w / 2 + 1.6, 0), 2: (0, -l / 2 - 1.6), 3: (-w / 2 - 1.6, 0)}[door_side]; X, Z = rot(dx, dz, yaw)
    if not ruin and hasattr(land, "trod"):   # out of the door itself, which need not be in the middle of its wall
        u = -(w if door_side in (0, 2) else l) / 2 + 1 + 2 * ((nx if door_side in (0, 2) else nz) // 2); q = {0: (u, l / 2), 1: (w / 2, -u), 2: (-u, -l / 2), 3: (-w / 2, u)}[door_side]; e = {0: (0, 1), 1: (1, 0), 2: (0, -1), 3: (-1, 0)}[door_side]
        a, b = rot(*q, yaw); c, d = rot(*e, yaw); land.trod(x + a, z + b, c, d)
    if name: land.mark("door_" + name, x + X, z + Z, yaw + (0, 90, 180, -90)[door_side])
    return H


def bays(H, what="", side=None):
    """Ground-floor wall bays of a house, two metres wide each: (x, z, yaw), yaw looking away from the wall. what: part of the piece's name, such as Straight, Window, Door."""
    out = []
    for k, x, y, z, a, *_ in H["p"]:
        if y == 0 and k.startswith("village/Wall_") and what in k and (side is None or side == round(a / 90) % 4): X, Z = rot(x, z, H["r"]); out.append((H["x"] + X, H["z"] + Z, (H["r"] + a) % 360))
    return out


def against(land, model, bay, gap=0.14, **kw):
    """Stands something with its back to a wall bay."""
    x, z, a = bay; land.put(model, x + math.sin(math.radians(a)) * gap, z + math.cos(math.radians(a)) * gap, a, block=1.2, **kw)


def plot(land, model, x, z, yaw=0, r=2.1):
    """A bed of a kitchen garden, with bare soil round it."""
    land.flat(x, z, 0, fall=3, square=(2.2, 1.6), yaw=yaw); land.clear(x, z, r + 0.5); land.yard(x, z, r * 0.8, 1.6, 0.9); land.put(model, x, z, yaw, block=2)


def fence(land, pts, kind="village/Prop_WoodenFence_Extension1", step=2.0, gaps=(), closed=False):
    P = list(pts) + ([pts[0]] if closed else [])
    for (ax, az), (bx, bz) in zip(P, P[1:]):
        d = math.hypot(bx - ax, bz - az); n = max(1, round(d / step)); a = math.degrees(math.atan2(-(bz - az), bx - ax))
        for i in range(n):
            t = (i + 0.5) / n; x, z = ax + (bx - ax) * t, az + (bz - az) * t
            if any(math.hypot(x - g[0], z - g[1]) < g[2] for g in gaps): continue
            land.put(kind, x, z, a, d / n / step)


def ring(n, r, x=0, z=0, a0=0, face=True): return [(x + r * math.sin(math.radians(a0 + i * 360 / n)), z + r * math.cos(math.radians(a0 + i * 360 / n)), a0 + i * 360 / n + (180 if face else 0)) for i in range(n)]


def camp(land, id, x, z, r, foes, level, tier="camp", chest=None, fire=True, tents=0, **kw):
    """A fighting ground: foes wait here, and it clears for good once they are ended (elites) or returns (camp)."""
    land.zones.append(dict(id=id, x=x, z=z, r=r, foes=foes, lv=level, tier=tier, **kw)); land.clear(x, z, r * 0.55)
    if fire: land.put("make/campfire", x, z)
    rr = random.Random(id)
    for i in range(tents): a = i * 360 / max(tents, 1) + rr.random() * 30; X, Z = rot(0, r * 0.72, a); land.put("make/tent", x + X, z + Z, a + 180, 1.0, block=3)
    if chest: X, Z = rot(0, r * 0.5, rr.random() * 360); land.put("play/chest", x + X, z + Z, rr.random() * 360, id=id + "_chest", loot=chest)


def clutter(land, x, z, r, kinds, n, seed=0):
    rr = random.Random(seed)
    for i in range(n): a, d = rr.random() * 360, r * math.sqrt(rr.random()); X, Z = rot(0, d, a); land.put(rr.choice(kinds), x + X, z + Z, rr.random() * 360, 0.9 + 0.2 * rr.random(), block=0.8)
