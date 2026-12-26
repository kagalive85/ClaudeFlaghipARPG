"""Moves CC0 clips from three different skeletons onto ours by matching anatomical frames."""
import sys, re, os
import numpy as np
from glb import Glb, q2m, m2q, slerp
from rig import *

A = "/opt/assets/raw/"; SRC = dict(u1=A + "ual1/Animation Library[Standard]/Godot/AnimationLibrary_Godot_Standard.glb", u2=A + "ual2/Universal Animation Library 2 [Standard]/Unreal-Godot/UAL2_Standard.glb",
                                   k="/home/user/kaykit-game-assets/kaykit-character-pack-skeletons-1.0/addons/kaykit_character_pack_skeletons/Characters/gltf/Skeleton_Warrior.glb")
FWD, UP = np.array([0, 0, 1.0]), np.array([0, 1.0, 0])


def map_u1():
    m = dict(pelvis="DEF-hips", spine_01="DEF-spine.001", spine_02="DEF-spine.002", spine_03="DEF-spine.003", neck_01="DEF-neck", head="DEF-head")
    for s, S in (("l", "L"), ("r", "R")):
        m.update({f"clavicle_{s}": f"DEF-shoulder.{S}", f"upperarm_{s}": f"DEF-upper_arm.{S}", f"lowerarm_{s}": f"DEF-forearm.{S}", f"hand_{s}": f"DEF-hand.{S}", f"thigh_{s}": f"DEF-thigh.{S}", f"calf_{s}": f"DEF-shin.{S}", f"foot_{s}": f"DEF-foot.{S}", f"ball_{s}": f"DEF-toe.{S}"})
        for f in ("index", "middle", "ring", "pinky"):
            for k in (1, 2, 3): m[f"{f}_0{k}_{s}"] = f"DEF-f_{f}.0{k}.{S}"
        for k in (1, 2, 3): m[f"thumb_0{k}_{s}"] = f"DEF-thumb.0{k}.{S}"
    return m


def map_u2(): return {b: ("Head" if b == "head" else b) for b in BODY + FINGERS}


def map_k():
    m = dict(pelvis="hips", spine_01="spine", spine_02="spine", spine_03="chest", neck_01="chest", head="head")
    for s in "lr": m.update({f"clavicle_{s}": "chest", f"upperarm_{s}": f"upperarm.{s}", f"lowerarm_{s}": f"lowerarm.{s}", f"hand_{s}": f"hand.{s}", f"thigh_{s}": f"upperleg.{s}", f"calf_{s}": f"lowerleg.{s}", f"foot_{s}": f"foot.{s}", f"ball_{s}": f"toes.{s}"})
    return m


MAPS = dict(u1=map_u1(), u2=map_u2(), k=map_k())


def frame(d, ref):
    d = d / np.linalg.norm(d); r = ref - d * (d @ ref); r /= np.linalg.norm(r); return np.stack([d, r, np.cross(d, r)], 1)


def frames(rest, name):
    """Anatomical rest frames for every bone whose direction should be matched. name: our bone -> that rig's joint."""
    P = lambda b: rest[name[b]][0]; F = {}
    for s in "lr":
        F[f"upperarm_{s}"] = frame(P(f"lowerarm_{s}") - P(f"upperarm_{s}"), FWD); F[f"lowerarm_{s}"] = frame(P(f"hand_{s}") - P(f"lowerarm_{s}"), FWD); F[f"thigh_{s}"] = frame(P(f"calf_{s}") - P(f"thigh_{s}"), FWD); F[f"calf_{s}"] = frame(P(f"foot_{s}") - P(f"calf_{s}"), FWD)
        if f"middle_01_{s}" in name:
            hd = P(f"middle_01_{s}") - P(f"hand_{s}"); side = P(f"index_01_{s}") - P(f"pinky_01_{s}"); F[f"hand_{s}"] = frame(hd, side); nrm = F[f"hand_{s}"][:, 2]
            for f in ("index", "middle", "ring", "pinky", "thumb"):
                for k in (1, 2): F[f"{f}_0{k}_{s}"] = frame(P(f"{f}_0{k + 1}_{s}") - P(f"{f}_0{k}_{s}"), nrm)
                F[f"{f}_03_{s}"] = F[f"{f}_02_{s}"]
        else: F[f"hand_{s}"] = frame(P(f"hand_{s}") - P(f"lowerarm_{s}"), FWD)
    return F


class Retarget:
    def __init__(self, tgt): self.t = tgt; self.g = {k: Glb(p) for k, p in SRC.items()}; self.FT = frames(tgt.rest, {b: b for b in BODY + FINGERS}); self.FS = {k: frames(self.g[k].rest, MAPS[k]) for k in SRC}; self.cache = {}

    def clip(self, src, name, fps=30, fingers=False):
        g, m, FS, FT, t = self.g[src], MAPS[src], self.FS[src], self.FT, self.t; S, dur = g.sample(name, fps); n = len(next(iter(S.values()))[0]); G = {}
        D = {}
        for b in BODY + (FINGERS if fingers and src != "k" else []): j = m[b]; D[b] = S[j][1] @ g.rest[j][1].T
        if src == "k":
            Q = {b: m2q(D[b]) for b in ("pelvis", "spine_02", "spine_03", "head")}; D["spine_01"] = q2m(slerp(Q["pelvis"], Q["spine_02"], 0.5)); D["neck_01"] = q2m(slerp(Q["spine_03"], Q["head"], 0.5))
        for b in D:
            if b in FT and b in FS:
                f = FT[b]
                if src == "k" and b.startswith("hand_"): f = frame(t.P["middle_01_" + b[-1]] - t.P[b], FWD) if False else frames_hand(t, b[-1])
                G[b] = D[b] @ FS[b] @ f.T @ t.R[b]
            else: G[b] = D[b] @ t.R[b]
        hj = m["pelvis"]; lg = np.linalg.norm(g.rest[m["thigh_l"]][0] - g.rest[m["calf_l"]][0]) + np.linalg.norm(g.rest[m["calf_l"]][0] - g.rest[m["foot_l"]][0]); hip = (S[hj][0] - g.rest[hj][0]) * (t.leg / lg)
        rt = S["root"][0] - S["root"][0][:1] if "root" in S else np.zeros((n, 3)); return dict(G=G, hip=hip, root=rt * (t.leg / lg), fps=fps, dur=dur)


def frames_hand(t, s): return frame(t.P[f"hand_{s}"] - t.P[f"lowerarm_{s}"], FWD)


def ground(t, c, strict=False):
    """Shift the pelvis so the lowest foot joint rests at its proper height."""
    P = t.fk(c["G"], c["hip"] + t.hip); low = np.min([P[f"foot_{s}"][:, 1] - t.P[f"foot_{s}"][1] for s in "lr"] + [P[f"ball_{s}"][:, 1] - t.P[f"ball_{s}"][1] for s in "lr"], 0); return low


def finish(t, c, bones=BODY, loop=False, events=None, fix="auto"):
    low = ground(t, c)
    if fix == "auto": c["hip"][:, 1] -= np.median(low) if loop else np.percentile(low, 20)
    L = t.local({b: c["G"][b] for b in bones if b in c["G"]}); rot = {}
    for b, M in L.items():
        q = m2q(M)
        for i in range(1, len(q)):
            if q[i] @ q[i - 1] < 0: q[i] = -q[i]
        rot[b] = q
    return dict(fps=c["fps"], loop=loop, hip=c["hip"] @ t.R["Root"], rot=rot, events=events or {})


def sheet(t, items, path, cols=6, cell=190):
    """Stick figure contact sheet, front and side, for checking clips by eye."""
    from PIL import Image, ImageDraw
    rows = len(items); im = Image.new("RGB", (cols * cell, rows * cell), (24, 26, 32)); d = ImageDraw.Draw(im); links = [(b, PAR[b]) for b in BODY if b != "pelvis"]
    for r, (nm, c) in enumerate(items):
        P = t.fk(c["G"], c["hip"] + t.hip); n = len(c["hip"])
        for k in range(cols):
            f = int(round(k / (cols - 1) * (n - 1))); a = 0.7; ox, oy = k * cell + cell / 2, (r + 1) * cell - 18; sc = cell / 2.35
            pr = lambda v: (ox + (v[0] * np.cos(a) - v[2] * np.sin(a)) * -sc * -1, oy - v[1] * sc)
            for b, p in links: col = (255, 170, 90) if b.endswith("_l") else (110, 190, 255) if b.endswith("_r") else (235, 235, 235); d.line([pr(P[b][f]), pr(P[p][f])], fill=col, width=3)
            for s in "lr":
                e = P["hand_" + s][f] + c["G"]["hand_" + s][f] @ t.R["hand_" + s].T @ (t.P["middle_02_" + s] - t.P["hand_" + s]); d.line([pr(P["hand_" + s][f]), pr(e)], fill=(255, 255, 120), width=2)
            h = P["head"][f] + c["G"]["head"][f] @ t.R["head"].T @ np.array([0, 0.10, 0.0]); x, y = pr(h); d.ellipse([x - 7, y - 9, x + 7, y + 9], outline=(235, 235, 235)); d.line([(ox - 60, oy), (ox + 60, oy)], fill=(70, 74, 84))
        d.text((6, r * cell + 4), nm, fill=(180, 220, 180))
    im.save(path, quality=88)


if __name__ == "__main__":
    t = Target(sys.argv[1]); R = Retarget(t); test = [("u1", "Idle_Loop"), ("u1", "Jog_Fwd_Loop"), ("u2", "Sword_Regular_Combo"), ("u2", "Idle_Lantern_Loop"), ("k", "2H_Melee_Attack_Chop"), ("k", "Dodge_Left"), ("k", "Running_Strafe_Left")]
    sheet(t, [(a + ":" + b, (lambda c: (c["hip"].__setitem__((slice(None), 1), c["hip"][:, 1] - np.median(ground(t, c))), c)[1])(R.clip(a, b))) for a, b in test], sys.argv[2]); print("ok")
