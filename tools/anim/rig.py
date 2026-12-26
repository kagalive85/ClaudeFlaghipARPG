"""Our own skeleton: rest pose, body bone list, forward kinematics and file output."""
import os, json
import numpy as np
from glb import Glb, q2m, m2q

HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, "..", ".."))
BODY = ["pelvis", "spine_01", "spine_02", "spine_03", "neck_01", "head", "clavicle_l", "upperarm_l", "lowerarm_l", "hand_l", "clavicle_r", "upperarm_r", "lowerarm_r", "hand_r", "thigh_l", "calf_l", "foot_l", "ball_l", "thigh_r", "calf_r", "foot_r", "ball_r"]
FINGERS = [f"{f}_0{k}_{s}" for s in "lr" for f in ("index", "middle", "ring", "pinky", "thumb") for k in (1, 2, 3)]
PAR = dict(pelvis="Root", spine_01="pelvis", spine_02="spine_01", spine_03="spine_02", neck_01="spine_03", head="neck_01")
for s in "lr": PAR.update({f"clavicle_{s}": "spine_03", f"upperarm_{s}": f"clavicle_{s}", f"lowerarm_{s}": f"upperarm_{s}", f"hand_{s}": f"lowerarm_{s}", f"thigh_{s}": "pelvis", f"calf_{s}": f"thigh_{s}", f"foot_{s}": f"calf_{s}", f"ball_{s}": f"foot_{s}"})
for s in "lr":
    for f in ("index", "middle", "ring", "pinky", "thumb"):
        for k in (1, 2, 3): PAR[f"{f}_0{k}_{s}"] = f"hand_{s}" if k == 1 else f"{f}_0{k - 1}_{s}"


class Target:
    def __init__(self, path=None):
        g = Glb(path or os.path.join(REPO, "assets", "characters", "hollis.glb")); self.rest = g.rest; self.P = {b: g.rest[b][0] for b in g.rest}; self.R = {b: g.rest[b][1] for b in g.rest}
        self.off = {b: self.R[PAR[b]].T @ (self.P[b] - self.P[PAR[b]]) for b in PAR if b in self.P}
        self.leg = np.linalg.norm(self.P["thigh_l"] - self.P["calf_l"]) + np.linalg.norm(self.P["calf_l"] - self.P["foot_l"]); self.hip = self.P["pelvis"]

    def local(self, G):
        """Global rotations {bone:(f,3,3)} to local ones, parents outside the dict stay at rest."""
        n = len(next(iter(G.values()))); out = {}
        for b in G:
            p = PAR[b]; Gp = G[p] if p in G else np.repeat(self.R[p][None], n, 0); out[b] = np.swapaxes(Gp, -1, -2) @ G[b]
        return out

    def fk(self, G, hip):
        """Joint positions from global rotations. hip: (f,3)."""
        n = len(hip); P = {"pelvis": hip}
        for b in BODY[1:] + [x for x in FINGERS if x in G]: P[b] = P[PAR[b]] + np.einsum("fij,j->fi", G[PAR[b]], self.off[b])
        return P


def pack(path, clips):
    """clips: {name: dict(fps, loop, hip (f,3) offset from rest, rot {bone: (f,4) local quats}, events)}. JSON header plus raw float32."""
    head, blob, o = {}, [], 0
    for n, c in clips.items():  # hip offsets go out in the Root bone's own space
        f = len(c["hip"]); A = np.concatenate([c["hip"]] + [c["rot"][b] for b in c["rot"]], 1).astype(np.float32); head[n] = dict(fps=c["fps"], frames=f, loop=bool(c.get("loop")), bones=list(c["rot"]), offset=o, events=c.get("events", {})); blob.append(A.ravel()); o += A.size
    os.makedirs(os.path.dirname(path), exist_ok=True); open(path + ".json", "w").write(json.dumps(head)); np.concatenate(blob).tofile(path + ".bin"); print("packed", len(clips), "clips", round(o * 4 / 1e6, 1), "MB")
