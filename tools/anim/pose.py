"""Move authoring: write key poses, get full body motion.

Author space is (right, up, forward) in metres, character at the origin facing forward. Feet are given in world space from
where the move starts and `adv` is how far the body has travelled, so planted feet never slide.
"""
import numpy as np
from glb import m2q, q2m, slerp
from rig import *

D2R = np.pi / 180


def av(r, u, f): return np.array([-r, u, f], float)  # author space to glTF space (left is +X)


def rx(a): c, s = np.cos(a), np.sin(a); return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])


def ry(a): c, s = np.cos(a), np.sin(a); return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])


def rz(a): c, s = np.cos(a), np.sin(a); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])


def euler(p, y, r): return ry(-y * D2R) @ rx(p * D2R) @ rz(r * D2R)  # pitch forward+, yaw right+, roll right+


def nrm(v): v = np.asarray(v, float); return v / (np.linalg.norm(v) + 1e-12)


def basis(d, ref):
    d = nrm(d); r = ref - d * (d @ ref)
    if np.linalg.norm(r) < 1e-4: r = np.cross(d, [0.3, 0.8, 0.5])
    r = nrm(r); return np.stack([d, r, np.cross(d, r)], 1)


REST = dict(hip=(0, -0.03, 0), hrot=(0, 0, 0), ch=(2, 0, 0), hd=(0, 0, 0), R=(0.24, -0.42, 0.10), L=(-0.24, -0.42, 0.10), W=None, E=None, WL=None, two=None, lf=(-0.13, 0, 0.02, -8), rf=(0.13, 0, -0.02, 8), adv=0.0, side=0.0, polR=(0.55, -0.75, -0.45), polL=(-0.55, -0.75, -0.45), ten=0.0, sh=(0, 0), toe=(0, 0))
# Fighting stance: left foot leads, weapon side back.
GUARD = dict(REST, hip=(0.0, -0.10, -0.02), hrot=(4, 24, 0), ch=(6, -6, 0), hd=(0, -14, 0), lf=(-0.15, 0, 0.24, -4), rf=(0.17, 0, -0.26, 42), R=(0.26, -0.34, 0.24), L=(-0.24, -0.26, 0.26))


class Solver:
    def __init__(self, t):
        self.t = t; self.B = {}
        for s in "lr":
            hd = nrm(t.P[f"middle_01_{s}"] - t.P[f"hand_{s}"]); side = t.P[f"index_01_{s}"] - t.P[f"pinky_01_{s}"]; self.B[s] = basis(hd, side)
        self.La = {s: (np.linalg.norm(t.P[f"lowerarm_{s}"] - t.P[f"upperarm_{s}"]), np.linalg.norm(t.P[f"hand_{s}"] - t.P[f"lowerarm_{s}"])) for s in "lr"}; self.Ll = {s: (np.linalg.norm(t.P[f"calf_{s}"] - t.P[f"thigh_{s}"]), np.linalg.norm(t.P[f"foot_{s}"] - t.P[f"calf_{s}"])) for s in "lr"}
        self.fr = {}
        for s in "lr":
            for a, b in ((f"upperarm_{s}", f"lowerarm_{s}"), (f"lowerarm_{s}", f"hand_{s}"), (f"thigh_{s}", f"calf_{s}"), (f"calf_{s}", f"foot_{s}")): self.fr[a] = basis(t.P[b] - t.P[a], np.array([0, 0, 1.0]))

    def ik(self, a, goal, l1, l2, pole):
        d = goal - a; L = np.linalg.norm(d); L2 = np.clip(L, abs(l1 - l2) + 0.02, (l1 + l2) * 0.992); u = d / max(L, 1e-9); goal = a + u * L2; x = (l1 * l1 - l2 * l2 + L2 * L2) / (2 * L2); h = np.sqrt(max(l1 * l1 - x * x, 0)); p = pole - u * (pole @ u); return a + u * x + nrm(p) * h, goal

    def limb(self, G, a, b, pa, pb, pc, hinge):
        """Point two limb bones, keeping the hinge plane consistent. hinge: direction the joint bends towards."""
        for bn, p0, p1 in ((a, pa, pb), (b, pb, pc)): G[bn] = basis(p1 - p0, hinge) @ self.fr[bn].T @ self.t.R[bn]

    def solve(self, k):
        t, G = self.t, {}; hr = euler(*k["hrot"]); G["pelvis"] = hr @ t.R["pelvis"]; hip = t.hip + av(*k["hip"]); P = {"pelvis": hip}; cp, cy, cr = k["ch"]; n = 3
        acc = hr
        for i, b in enumerate(("spine_01", "spine_02", "spine_03")): acc = acc @ euler(cp / n, cy / n, cr / n); G[b] = acc @ t.R[b]; P[b] = P[PAR[b]] + G[PAR[b]] @ t.off[b]
        hp, hy, hrl = k["hd"]; look = euler(hp + 2, hy, hrl); half = q2m(slerp(m2q(acc), m2q(look), 0.5)); G["neck_01"] = half @ t.R["neck_01"]; G["head"] = look @ t.R["head"]
        for b in ("neck_01", "head"): P[b] = P[PAR[b]] + G[PAR[b]] @ t.off[b]
        for i, s in enumerate("lr"): sh = k["sh"][i]; b = f"clavicle_{s}"; x = 1 if s == "l" else -1; G[b] = acc @ rz(x * sh * D2R) @ t.R[b]; P[b] = P["spine_03"] + G["spine_03"] @ t.off[b]; u = f"upperarm_{s}"; P[u] = P[b] + G[b] @ t.off[u]
        mid = (P["upperarm_l"] + P["upperarm_r"]) / 2; self.weapon(G, P, k, mid, acc)
        for s, f in (("l", k["lf"]), ("r", k["rf"])):
            i = 0 if s == "l" else 1; toe = k["toe"][i]; yaw = f[3] if len(f) > 3 else 0; ft = av(f[0] - k["side"], f[1], f[2] - k["adv"]); FR = ry(-yaw * D2R); piv = ft + FR @ np.array([0, t.P[f"ball_{s}"][1], 0.13]); FR2 = FR @ rx(toe * D2R); ank = np.array([0, t.P[f"foot_{s}"][1], 0]); goal = piv + FR2 @ (ank - np.array([0, t.P[f"ball_{s}"][1], 0.13])); a = P[f"thigh_{s}"] = hip + G["pelvis"] @ t.off[f"thigh_{s}"]
            pole = nrm(FR @ np.array([0.10 if s == "l" else -0.10, 0.12, 1.0]) + hr @ np.array([0, 0, 0.6])); kn, an = self.ik(a, goal, *self.Ll[s], pole); self.limb(G, f"thigh_{s}", f"calf_{s}", a, kn, an, pole); G[f"foot_{s}"] = FR2 @ t.R[f"foot_{s}"]; G[f"ball_{s}"] = (FR @ rx(max(0, toe) * 0.15 * D2R) if toe > 0 else FR2) @ t.R[f"ball_{s}"]
        return G, hip

    def hand_rot(self, s, W, E, tilt):
        """Global hand rotation holding a shaft along W with the knuckles towards E."""
        W = nrm(W); E = nrm(E - W * (E @ W)); c, si = np.cos(tilt), np.sin(tilt); side = c * W - si * E; d = si * W + c * E; return np.stack([d, side, np.cross(d, side)], 1) @ self.B[s].T

    def arm(self, G, P, s, grip, W, E, pole, tilt=0.45):
        t = self.t; a = P[f"upperarm_{s}"]
        if W is None:
            wrist = grip; el, wr = self.ik(a, wrist, *self.La[s], pole); d = nrm(wr - el); G[f"hand_{s}"] = basis(d, nrm(np.cross(d, np.cross(pole, d))) * -1 + np.array([0, 0.15, 0.55])) @ self.B[s].T @ t.R[f"hand_{s}"]
        else:
            for it in range(3):
                H = self.hand_rot(s, W, E, tilt); off = H @ self.B[s] @ np.array([0.085, 0.0, 0.028 if s == "l" else -0.028]); wrist = grip - off; el, wr = self.ik(a, wrist, *self.La[s], pole); d = nrm(wr - el); hd = H @ self.B[s][:, 0]; ang = np.arccos(np.clip(d @ hd, -1, 1))
                if ang < 1.15: break
                E = nrm(E * 0.55 + d * 0.75)
            G[f"hand_{s}"] = H @ t.R[f"hand_{s}"]
        hinge = nrm(np.cross(np.cross(wr - a, el - a), wr - a)) * -1 if np.linalg.norm(np.cross(wr - a, el - a)) > 1e-4 else -pole
        self.limb(G, f"upperarm_{s}", f"lowerarm_{s}", a, el, wr, hinge); fa = f"lowerarm_{s}"  # let the forearm share the twist of the hand
        d = nrm(wr - el); hs = G[f"hand_{s}"] @ t.R[f"hand_{s}"].T @ self.B[s][:, 1]; hb = basis(d, hs); cur = basis(d, hinge); q = slerp(m2q(cur), m2q(hb @ np.stack([[1, 0, 0], [0, 0, -1 if s == "r" else 1], [0, 1 if s == "r" else -1, 0]], 0)), 0.45); G[fa] = q2m(q) @ self.fr[fa].T @ t.R[fa]

    def weapon(self, G, P, k, mid, acc):
        gR, gL = mid + av(*k["R"]), mid + av(*k["L"]); W = None if k["W"] is None else nrm(av(*k["W"])); E = None if W is None else (nrm(av(*k["E"])) if k["E"] is not None else np.array([0, 0, 1.0])); pR, pL = nrm(acc @ av(*k["polR"])), nrm(acc @ av(*k["polL"]))
        self.arm(G, P, "r", gR, W, E, pR)
        if k["two"] is not None and W is not None:
            g2 = gR + W * k["two"]; e2 = nrm(g2 - P["upperarm_l"]); self.arm(G, P, "l", g2, W, nrm(e2 * 0.8 + E * 0.35), pL, 0.25)
        else: WL = None if k["WL"] is None else nrm(av(*k["WL"][:3])); self.arm(G, P, "l", gL, WL, None if WL is None else nrm(av(*k["WL"][3:])), pL)


VEC = ["hip", "hrot", "ch", "hd", "R", "L", "lf", "rf", "polR", "polL", "sh", "toe", "W", "E", "WL", "adv", "side", "two"]


def fill(keys, base):
    """Keys inherit anything they do not set from the previous key."""
    out, cur = [], dict(base)
    for t, k in keys: cur = dict(cur, ten=0.0, **{}) | k; out.append((t, cur))
    return out


def curve(T, V, ten, t):
    """Hermite through keys with per-key tension: 0 flows through, 1 stops dead."""
    V = np.asarray(V, float); n = len(T)
    if n == 1: return np.repeat(V[:1], len(t), 0)
    M = np.zeros_like(V)
    for i in range(n):
        a, b = max(i - 1, 0), min(i + 1, n - 1); M[i] = (V[b] - V[a]) / (T[b] - T[a]) * (1 - ten[i])
    M[0] = M[-1] = 0; k = np.clip(np.searchsorted(T, t, "right") - 1, 0, n - 2); h = (T[k + 1] - T[k])[:, None]; u = ((t - T[k])[:, None] / h).clip(0, 1); u2, u3 = u * u, u * u * u
    return (2 * u3 - 3 * u2 + 1) * V[k] + (u3 - 2 * u2 + u) * h * M[k] + (-2 * u3 + 3 * u2) * V[k + 1] + (u3 - u2) * h * M[k + 1]


def animate(sol, keys, base=GUARD, fps=30, loop=False, events=None):
    K = fill(keys, base); T = np.array([k[0] for k in K], float); n = int(round(T[-1] * fps)) + 1; t = np.linspace(0, T[-1], n); ten = [k[1]["ten"] for k in K]; S = {}
    for v in VEC:
        vals = [k[1][v] for k in K]
        if any(x is None for x in vals): S[v] = None if all(x is None for x in vals) else vals; continue
        A = np.array([np.atleast_1d(np.asarray(x, float)) if len(np.atleast_1d(x)) != 3 or v not in ("lf", "rf") else np.r_[x, 0.0] for x in vals]); S[v] = curve(T, A, ten, t)
    Gs, hips = [], []
    for f in range(n):
        k = {}
        for v in VEC:
            s = S[v]
            if s is None: k[v] = None
            elif isinstance(s, list): i = np.clip(np.searchsorted(T, t[f], "right") - 1, 0, len(T) - 1); k[v] = s[i]
            else: k[v] = float(s[f][0]) if v in ("adv", "side", "two") else tuple(s[f])
        G, hip = sol.solve(k); Gs.append(G); hips.append(hip - sol.t.hip)
    G = {b: np.array([g[b] for g in Gs]) for b in Gs[0]}; root = np.stack([S["side"][:, 0], np.zeros(n), S["adv"][:, 0]], 1) if S["adv"] is not None else np.zeros((n, 3)); return dict(G=G, hip=np.array(hips), fps=fps, dur=T[-1], root=root, events=events or {}, loop=loop)


# ---------------------------------------------------------------- swings
def arc(tilt, th, rad, c=(0.05, -0.06, 0.06)):
    """Point on a swing circle. th is measured from straight ahead, positive towards the finishing side. tilt 0 is a flat cut to the left, 90 a chop down."""
    a, T = th * D2R, tilt * D2R; S = np.array([-np.cos(T), -np.sin(T), 0]); F = np.array([0, 0, 1.0]); d = np.cos(a) * F + np.sin(a) * S; e = -np.sin(a) * F + np.cos(a) * S; return np.array(c) + d * rad, d, e


def swing(t1, t2, tilt, a0, a1, r0=0.34, rm=0.60, r1=0.50, lag0=-75, lag1=45, c0=(0.10, 0.02, 0.0), c1=(0.02, -0.08, 0.08), n=6, extra=None):
    """Keys for the fast part of a cut, t1 to t2. The blade trails the hand, then whips past it."""
    out = []
    for i in range(n):
        u = i / (n - 1); s = u * u * (3 - 2 * u) * 0.6 + u * 0.4; th = a0 + (a1 - a0) * s; rad = (r0 * (1 - u) + r1 * u) + (rm - (r0 + r1) / 2) * np.sin(np.pi * u) ** 1.0; lag = lag0 + (lag1 - lag0) * s; c = np.array(c0) * (1 - u) + np.array(c1) * u; p, _, e = arc(tilt, th, rad, c); _, w, e2 = arc(tilt, th + lag, 1.0, (0, 0, 0)); k = dict(R=tuple(p), W=tuple(w), E=tuple(e2))
        if extra: k.update(extra(u))
        out.append((t1 + (t2 - t1) * u, k))
    return out


def mix(a, b, u): return tuple(np.asarray(a, float) * (1 - u) + np.asarray(b, float) * u)
