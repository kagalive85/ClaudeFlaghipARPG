"""Builds the whole human animation library: retargeted CC0 clips plus our own moves. Usage: build_clips.py OUT_PREFIX"""
import sys, json, os
import numpy as np
from retarget import *
from pose import *
import hero_moves

# our name: (source, clip, loop, trim start, trim end, options)
CLIPS = {
    "idle": ("u1", "Idle_Loop", 1), "walk": ("u1", "Walk_Loop", 1), "walk_formal": ("u1", "Walk_Formal_Loop", 1), "jog": ("u1", "Jog_Fwd_Loop", 1), "sprint": ("u1", "Sprint_Loop", 1), "walk_back": ("k", "Walking_Backwards", 1),
    "strafe_l": ("k", "Running_Strafe_Left", 1), "strafe_r": ("k", "Running_Strafe_Right", 1), "crouch_idle": ("u1", "Crouch_Idle_Loop", 1), "crouch_walk": ("u1", "Crouch_Fwd_Loop", 1), "walk_carry": ("u2", "Walk_Carry_Loop", 1),
    "jump_start": ("u1", "Jump_Start", 0), "jump_loop": ("u1", "Jump_Loop", 1), "jump_land": ("u1", "Jump_Land", 0), "leap_start": ("u2", "NinjaJump_Start", 0), "leap_loop": ("u2", "NinjaJump_Idle_Loop", 1), "leap_land": ("u2", "NinjaJump_Land", 0),
    "roll": ("u1", "Roll", 0), "dodge_f": ("k", "Dodge_Forward", 0), "dodge_b": ("k", "Dodge_Backward", 0), "dodge_l": ("k", "Dodge_Left", 0), "dodge_r": ("k", "Dodge_Right", 0), "slide": ("u2", "Slide_Loop", 1), "climb": ("u2", "ClimbUp_1m_RM", 0), "swim": ("u1", "Swim_Fwd_Loop", 1), "swim_idle": ("u1", "Swim_Idle_Loop", 1),
    "idle_lantern": ("u2", "Idle_Lantern_Loop", 1), "idle_torch": ("u1", "Idle_Torch_Loop", 1), "talk": ("u1", "Idle_Talking_Loop", 1), "fold_arms": ("u2", "Idle_FoldArms_Loop", 1), "shake_head": ("u2", "Idle_No_Loop", 1), "nod": ("u2", "Yes", 0), "lean_rail": ("u2", "Idle_Rail_Loop", 1), "call_out": ("u2", "Idle_Rail_Call", 0),
    "sit_chair": ("u1", "Sitting_Idle_Loop", 1), "sit_talk": ("u1", "Sitting_Talking_Loop", 1), "sit_down": ("u1", "Sitting_Enter", 0), "sit_up": ("u1", "Sitting_Exit", 0), "sit_ground": ("k", "Sit_Floor_Idle", 1), "ground_up": ("k", "Sit_Floor_StandUp", 0), "lie": ("k", "Lie_Idle", 1), "lie_up": ("k", "Lie_StandUp", 0), "lie_to_idle": ("u2", "LayToIdle", 0),
    "dance": ("u1", "Dance_Loop", 1), "cheer": ("k", "Cheer", 0), "work_kneel": ("u1", "Fixing_Kneeling", 1), "plant": ("u2", "Farm_PlantSeed", 0), "water": ("u2", "Farm_Watering", 1), "harvest": ("u2", "Farm_Harvest", 0), "chop_wood": ("u2", "TreeChopping_Loop", 1), "drink": ("u2", "Consume", 0), "open_chest": ("u2", "Chest_Open", 0), "pick_up": ("u1", "PickUp_Table", 0), "interact": ("u1", "Interact", 0), "push": ("u1", "Push_Loop", 1), "throw": ("u2", "OverhandThrow", 0), "use": ("k", "Use_Item", 0),
    "punch_1": ("u1", "Punch_Jab", 0), "punch_2": ("u1", "Punch_Cross", 0), "punch_3": ("u2", "Melee_Hook", 0), "slash_a": ("u2", "Sword_Regular_A", 0), "slash_b": ("u2", "Sword_Regular_B", 0), "slash_c": ("u2", "Sword_Regular_C", 0), "slash_one": ("u1", "Sword_Attack", 0), "block": ("u2", "Sword_Block", 0),
    "shield_idle": ("u2", "Idle_Shield_Loop", 1), "shield_bash": ("u2", "Shield_OneShot", 0), "shield_dash": ("u2", "Shield_Dash_RM", 0), "shield_break": ("u2", "Idle_Shield_Break", 0), "sword_rush": ("u2", "Sword_Dash_RM", 0),
    "chop_1h": ("k", "1H_Melee_Attack_Chop", 0), "slice_1h": ("k", "1H_Melee_Attack_Slice_Diagonal", 0), "sweep_1h": ("k", "1H_Melee_Attack_Slice_Horizontal", 0), "stab_1h": ("k", "1H_Melee_Attack_Stab", 0), "jump_chop": ("k", "1H_Melee_Attack_Jump_Chop", 0), "chop_2h": ("k", "2H_Melee_Attack_Chop", 0), "slice_2h": ("k", "2H_Melee_Attack_Slice", 0), "spin_2h": ("k", "2H_Melee_Attack_Spin", 0), "stab_2h": ("k", "2H_Melee_Attack_Stab", 0), "whirl": ("k", "2H_Melee_Attack_Spinning", 1), "kick": ("k", "Unarmed_Melee_Attack_Kick", 0), "dual_chop": ("k", "Dualwield_Melee_Attack_Chop", 0), "dual_slice": ("k", "Dualwield_Melee_Attack_Slice", 0),
    "spell_shoot": ("u1", "Spell_Simple_Shoot", 0), "spell_idle": ("u1", "Spell_Simple_Idle_Loop", 1), "spell_long": ("k", "Spellcast_Long", 0), "spell_raise": ("k", "Spellcast_Raise", 0), "spell_cast": ("k", "Spellcast_Shoot", 0), "summon": ("k", "Spellcast_Summon", 0), "taunt": ("k", "Taunt", 0), "taunt_long": ("k", "Taunt_Longer", 0),
    "flinch_a": ("u1", "Hit_Chest", 0), "flinch_b": ("u1", "Hit_Head", 0), "flinch_c": ("k", "Hit_B", 0), "knockback": ("u2", "Hit_Knockback", 0), "death_a": ("u1", "Death01", 0), "death_b": ("u1", "Death01", 0),
    "shamble_idle": ("u2", "Zombie_Idle_Loop", 1), "shamble": ("u2", "Zombie_Walk_Fwd_Loop", 1), "scratch": ("u2", "Zombie_Scratch", 0), "awaken": ("k", "Skeletons_Awaken_Floor", 0), "awaken_stand": ("k", "Skeletons_Awaken_Standing", 0), "rise": ("k", "Spawn_Ground", 0), "dead_walk": ("k", "Walking_D_Skeletons", 1),
}
GAIT = ["walk", "walk_formal", "jog", "sprint", "walk_back", "strafe_l", "strafe_r", "crouch_walk", "walk_carry", "shamble", "dead_walk", "charge"]


def gait(t, c, fps=30, n=30):
    """Resample a cycle to exactly one second with the left heel striking at zero, so any two gaits blend in step. Returns the stride length in metres."""
    P = t.fk(c["G"], c["hip"]); a = P["ball_l"] - P["pelvis"]; low = P["ball_l"][:, 1]; f = a[:, 2] if np.ptp(a[:, 2]) > np.ptp(a[:, 0]) else a[:, 0] * np.sign(np.ptp(a[:, 0])); m = len(f) - 1; k = int(np.argmax(np.convolve(np.r_[f[:m][-2:], f[:m], f[:m][:2]], np.ones(5) / 5, "valid")))
    v = np.diff(np.r_[f[:m], f[0]]) * c["fps"]; down = low[:m] < low.min() + 0.035; stride = float(np.median(np.abs(v[down]))) * m / c["fps"]; src = (k + np.arange(n + 1) / n * m) % m; i0 = np.floor(src).astype(int); w = src - i0; i1 = (i0 + 1) % m
    G = {b: slerpm(R[i0], R[i1], w) for b, R in c["G"].items()}; hip = c["hip"][i0] * (1 - w[:, None]) + c["hip"][i1] * w[:, None]; hip[:, [0, 2]] -= hip[:-1, [0, 2]].mean(0); c.update(G=G, hip=hip, root=np.zeros((n + 1, 3)), fps=n, dur=1.0); return stride


def slerpm(A, B, w):
    qa, qb = m2q(A), m2q(B); d = (qa * qb).sum(-1, keepdims=True); qb = np.where(d < 0, -qb, qb); q = qa * (1 - w[:, None]) + qb * w[:, None]; return q2m(q / np.linalg.norm(q, axis=-1, keepdims=True))


AIRBORNE = {"jump_start", "jump_loop", "leap_start", "leap_loop", "swim", "swim_idle", "lie", "lie_up", "lie_to_idle", "death_a", "death_b", "death_c", "knockback", "roll", "awaken", "rise", "sit_chair", "sit_talk", "sit_down", "sit_up", "sit_ground", "ground_up", "climb", "slide", "jump_chop"}

# The skeleton pack is made for figures with very short legs: on ours its jumps go two and a half times too high, and bodies that
# lay on a huge head hover. Heights are put right here: "hop" keeps the feet's own arc at a human size, "flat" keeps the body on the ground,
# "grave" may start under the earth.
HEIGHT = {"awaken": "hop", "awaken_stand": "hop", "taunt": "hop", "taunt_long": "hop", "jump_chop": "hop", "rise": "grave", "ground_up": "flat", "lie_up": "late"}
MIRROR = {"death_b"}
THICK = dict(head=.10, pelvis=.12, spine_01=.12, spine_03=.13, calf_l=.06, calf_r=.06, foot_l=.08, foot_r=.08, ball_l=.02, ball_r=.02, hand_l=.04, hand_r=.04, lowerarm_l=.04, lowerarm_r=.04, upperarm_l=.06, upperarm_r=.06)


def under(t, c): P = t.fk(c["G"], c["hip"] + t.hip); return np.min([P[b][:, 1] - k for b, k in THICK.items()], 0)


def settle(t, c, how):
    low = under(t, c); n = len(low); w = np.ones(n)
    if how == "late": k = int(np.argmin(low)); w = np.clip((np.arange(n) - k * .8) / max(k * .2, 1), 0, 1)
    want = dict(hop=np.where(low > 0, low * .42, 0), flat=np.zeros(n), late=np.zeros(n), grave=np.where(low > 0, low * .42, np.maximum(low, -1.1)))[how]; d = (want - low) * w
    for _ in range(2): d = np.convolve(np.r_[d[:1], d, d[-1:]], [.25, .5, .25], "valid")
    c["hip"][:, 1] += d


# How much of a run's bounce is kept. The library's runners throw their hips up a quarter of a metre with every step.
BOUNCE = {"jog": .42, "sprint": .75, "strafe_l": .40, "strafe_r": .40}
LIFT = {"jog": .62, "sprint": .80, "strafe_l": .50, "strafe_r": .50}   # and of how high the feet fly


def turn(a, b):
    """Smallest rotation taking direction a to direction b, frame by frame."""
    a = a / np.linalg.norm(a, axis=1, keepdims=True); b = b / np.linalg.norm(b, axis=1, keepdims=True); v = np.cross(a, b); c = (a * b).sum(1); K = np.zeros((len(a), 3, 3)); K[:, 0, 1], K[:, 0, 2], K[:, 1, 0], K[:, 1, 2], K[:, 2, 0], K[:, 2, 1] = -v[:, 2], v[:, 1], v[:, 2], -v[:, 0], -v[:, 1], v[:, 0]
    return np.eye(3)[None] + K + (K @ K) / np.maximum(1 + c, 1e-6)[:, None, None]


def plant(t, c, loop, keep=1.0):
    """Lift feet that sink into the ground and bend the knee to suit. keep: how much of the feet's height in the air stays."""
    P = t.fk(c["G"], c["hip"] + t.hip)
    for s in "lr":
        y = np.minimum(P["ball_" + s][:, 1] - t.P["ball_" + s][1], P["foot_" + s][:, 1] - t.P["foot_" + s][1] + .015); up = np.maximum(y, 0) * keep - y
        if abs(up).max() < .004: continue
        up = np.maximum(up, np.convolve(np.r_[up[-2:-1], up, up[1:2]] if loop else np.r_[up[:1], up, up[-1:]], [.25, .5, .25], "valid")); a, k, e = P["thigh_" + s], P["calf_" + s], P["foot_" + s]; g = e + np.stack([0 * up, up, 0 * up], 1); l1, l2 = np.linalg.norm(k - a, axis=1), np.linalg.norm(e - k, axis=1); d = g - a; L = np.linalg.norm(d, axis=1); u = d / L[:, None]; L = np.clip(L, abs(l1 - l2) + .02, (l1 + l2) * .9995)
        x = (l1 ** 2 - l2 ** 2 + L ** 2) / (2 * L); h = np.sqrt(np.maximum(l1 ** 2 - x ** 2, 0)); pole = k - a; pole = pole - u * (pole * u).sum(1, keepdims=True); fw = c["G"]["pelvis"] @ t.R["pelvis"].T @ np.array([0, 0, 1.0]); fw = fw - u * (fw * u).sum(1, keepdims=True); pole = pole + fw * .02; pole /= np.linalg.norm(pole, axis=1, keepdims=True); k2 = a + u * x[:, None] + pole * h[:, None]
        c["G"]["thigh_" + s] = turn(k - a, k2 - a) @ c["G"]["thigh_" + s]; c["G"]["calf_" + s] = turn(e - k, g - k2) @ c["G"]["calf_" + s]


def mirrored(t, c):
    """The same movement seen in a mirror: left and right change places."""
    M = np.diag([-1.0, 1, 1]); sw = lambda b: b[:-2] + ("_r" if b.endswith("_l") else "_l") if b[-2:] in ("_l", "_r") else b
    c["G"] = {sw(b): M @ (G @ t.R[b].T) @ M @ t.R[sw(b)] for b, G in c["G"].items()}; c["hip"][:, 0] *= -1; c["root"][:, 0] *= -1


if __name__ == "__main__":
    out = sys.argv[1]; tgt = sys.argv[2] if len(sys.argv) > 2 else None; t = Target(tgt); R = Retarget(t); S = Solver(t); clips, meta = {}, {}
    for n, (src, cn, loop) in CLIPS.items():
        c = R.clip(src, cn); low = ground(t, c); c["hip"][:, 1] -= (np.median(low) if loop else np.percentile(low, 25)) if n not in AIRBORNE else 0.0 if n in ("awaken", "rise") else min(0.0, low.min())
        if n in MIRROR: mirrored(t, c)
        if n in HEIGHT: settle(t, c, HEIGHT[n])
        fwd = c["root"][:, 2].copy(); drift = c["hip"][:, [0, 2]].copy()
        if n not in ("death_a", "death_b", "death_c", "roll") and not loop and abs(drift[-1, 1] - drift[0, 1]) > 0.25: k = np.linspace(0, 1, len(drift)); fwd += drift[:, 1] - drift[0, 1]; c["hip"][:, 2] -= drift[:, 1] - drift[0, 1]
        if n.startswith("dodge"): sm = c["hip"][:, [0, 2]] - c["hip"][:1, [0, 2]]; c["hip"][:, 0] -= sm[:, 0]; c["hip"][:, 2] -= sm[:, 1]
        if n == "roll": z = c["hip"][:, 2]; c["hip"][:, 2] -= np.linspace(z[0], z[-1], len(z))
        if n in BOUNCE: low = ground(t, c); c["hip"][:, 1] -= np.percentile(low, 8); y = c["hip"][:, 1]; c["hip"][:, 1] = y.min() + (y - y.min()) * BOUNCE[n]; c["hip"][:, 1] += (y.max() - y.min()) * (1 - BOUNCE[n]) * .36
        st = gait(t, c) if n in GAIT else 0; fwd = fwd if not st else fwd[:1] * 0
        if n not in AIRBORNE or n in HEIGHT: plant(t, c, bool(loop), LIFT.get(n, 1.0))
        clips[n] = finish(t, c, loop=bool(loop), fix=None); meta[n] = dict(**({"stride": round(st, 3)} if st else {}), len=round(c["dur"], 4), loop=bool(loop), adv=[round(float(x), 4) for x in fwd] if abs(fwd).max() > 0.05 else [])
    for n, m in hero_moves.MOVES.items():
        c = animate(S, m["keys"], m["base"], m["fps"]); st = gait(t, c) if n in GAIT else 0; clips[n] = finish(t, c, loop=m["loop"], fix=None); a = c["root"][:, 2]; meta[n] = dict(len=round(float(c["dur"]), 4), loop=m["loop"], adv=[round(float(x), 4) for x in a] if abs(a).max() > 0.01 else [], ev=m["ev"], **({"stride": round(st, 3)} if st else {}))
    # Hand shapes, sampled from the CC0 library: fingers only, same for every body.
    hands = {}; g = R.clip("u1", "Sword_Idle", fingers=True); r = R.clip("u1", "Idle_Loop", fingers=True); p = R.clip("u1", "Punch_Jab", fingers=True); sp = R.clip("u1", "Spell_Simple_Idle_Loop", fingers=True)

    def fing(c, f=0): return {b: m2q(np.swapaxes(c["G"][PAR[b]][f], -1, -2) @ c["G"][b][f]) for b in FINGERS}
    for nm, c in (("grip", g), ("relax", r), ("fist", p), ("cast", sp)): hands[nm] = {b: [round(float(x), 5) for x in q] for b, q in fing(c).items()}
    H = S.B["r"]; grip = {}
    for s in "rl":
        tilt = 0.45; B = S.B[s]; W = np.cos(tilt) * B[:, 1] + np.sin(tilt) * B[:, 0]; E = -np.sin(tilt) * B[:, 1] + np.cos(tilt) * B[:, 0]; Rl = t.R["hand_" + s].T; pos = B @ np.array([0.085, 0.0, 0.028 if s == "l" else -0.028]); grip[s] = dict(pos=(Rl @ pos).round(5).tolist(), up=(Rl @ W).round(5).tolist(), edge=(Rl @ E).round(5).tolist())
    pack(out, clips); loc = t.R["Root"].T @ (t.P["pelvis"] - t.P["Root"]); json.dump(dict(clips=meta, hands=hands, grip=grip, hip=loc.round(5).tolist(), root=m2q(t.R["Root"]).round(6).tolist(), leg=round(float(t.leg), 4)), open(out + "_meta.json", "w")); print(len(CLIPS), "library clips,", len(hero_moves.MOVES), "original moves"); print("grip", grip)
