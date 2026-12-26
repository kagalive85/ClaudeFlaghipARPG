"""Second half of tests/hemfit.gd: how many leg points stick out through the cloth, how far, and where.   python3 tests/hemfit.py DIR [clips]"""
import sys, glob, os, numpy as np, numba as nb


@nb.njit(parallel=True, cache=True)
def cross(P, A, V, E1, E2, C, R):
    """For every leg point that no cloth covers: the distance to the cloth it came through, between it and the bone (0: none)."""
    out = np.zeros(len(P), np.float32)
    for i in nb.prange(len(P)):
        o = A[i]; d = P[i] - o; ln = np.sqrt((d * d).sum()); far = 1 + .6 / max(ln, 1e-4); m = o + d * (far * .5); best = 2.0; under = False
        for t in range(len(V)):
            if (C[t, 0] - m[0]) ** 2 + (C[t, 1] - m[1]) ** 2 + (C[t, 2] - m[2]) ** 2 > (R[t] + ln * far * .5) ** 2: continue
            e1, e2 = E1[t], E2[t]; hx = d[1] * e2[2] - d[2] * e2[1]; hy = d[2] * e2[0] - d[0] * e2[2]; hz = d[0] * e2[1] - d[1] * e2[0]; a = e1[0] * hx + e1[1] * hy + e1[2] * hz
            if abs(a) < 1e-12: continue
            s0, s1, s2 = o[0] - V[t, 0], o[1] - V[t, 1], o[2] - V[t, 2]; u = (s0 * hx + s1 * hy + s2 * hz) / a
            if u < 0 or u > 1: continue
            q0, q1, q2 = s1 * e1[2] - s2 * e1[1], s2 * e1[0] - s0 * e1[2], s0 * e1[1] - s1 * e1[0]; v = (d[0] * q0 + d[1] * q1 + d[2] * q2) / a
            if v < 0 or u + v > 1: continue
            w = (e2[0] * q0 + e2[1] * q1 + e2[2] * q2) / a
            if 0 < w < 1 and w < best: best = w
            if 1 <= w < far: under = True; break
        if best < 1 and not under: out[i] = (1 - best) * ln
    return out


clips = sys.argv[2].split(",") if len(sys.argv) > 2 else []
for f in sorted(glob.glob(sys.argv[1] + "/*.bin")):
    b = open(f, "rb").read(); nl, nc, nt = np.frombuffer(b, "<i4", 3); o = 12; T = np.frombuffer(b, "<i4", nt, o).reshape(-1, 3); o += nt * 4; shots = int(np.frombuffer(b, "<i4", 1, o)[0]); o += 4; S = []
    for k in range(shots):
        P = np.frombuffer(b, "<f4", nl * 3, o).reshape(-1, 3); o += nl * 12; A = np.frombuffer(b, "<f4", nl * 3, o).reshape(-1, 3); o += nl * 12; C = np.frombuffer(b, "<f4", nc * 3, o).reshape(-1, 3); o += nc * 12; V = C[T[:, 0]]; E1, E2 = C[T[:, 1]] - V, C[T[:, 2]] - V; ce = C[T].mean(1); S.append((P, cross(P, A, V, E1, E2, ce, np.sqrt(((C[T] - ce[:, None]) ** 2).sum(2)).max(1))))
    names = b[o:].decode().split("\n"); n = max(1, len(clips)); per = shots // n; row = "FIT %-20s" % os.path.basename(f)[:-4]
    for c in range(n):
        q = S[c * per:(c + 1) * per]; w = max(range(len(q)), key=lambda i: np.sort(q[i][1])[-20:].mean()); P, d = q[w]; i = int(d.argmax()); bad = max((x[1] > .004).mean() for x in q)
        row += "  %s %4.1f cm %4.1f%% (%s, height %.2f, %d deg, shot %d)" % (clips[c] if clips else "", np.sort(d)[-20:].mean() * 100, bad * 100, names[i].split(":")[0], P[i, 1], np.degrees(np.arctan2(P[i, 0], P[i, 2])), w)
    print(row)
