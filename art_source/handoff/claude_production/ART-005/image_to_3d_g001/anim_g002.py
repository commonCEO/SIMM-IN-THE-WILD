# ART-005 G002: livelier idle/walk/gather for the chibi G001 body. Run on the saved G001 blend:
#   blender -b <simm_g001.blend> --python anim_g002.py -- <abs out .blend>
# Rebuilds the three actions from the ORIGINAL SimmRig curves (same names, frame ranges, 30 fps loops), by scaling
# existing channels and adding channels derived from existing curves, so every loop still closes. The starter's
# actions are never touched; this writes a new file. Bone axes (SimmRig, roll kept): rotation_euler X = pitch
# (+ bends forward), Y = twist about the bone, Z = side tilt.
import bpy, sys, math
OUT = sys.argv[sys.argv.index("--") + 1]
assert OUT.startswith("/") and OUT.endswith(".blend") and OUT != bpy.data.filepath
A = bpy.data.actions
def fc(act, bone, prop, i):
    return act.fcurves.find(f'pose.bones["{bone}"].{prop}', index=i)
def scale(act, bone, prop, i, k):
    for p in fc(act, bone, prop, i).keyframe_points:
        p.co[1] *= k; p.handle_left[1] *= k; p.handle_right[1] *= k
def derive(act, bone, prop, i, fn):
    """New or replaced channel, keyed on every frame from fn(frame); evaluated before any edits to the source."""
    f0, f1 = int(act.frame_range[0]), int(act.frame_range[1])
    vals = [(f, fn(f)) for f in range(f0, f1 + 1)]
    old = fc(act, bone, prop, i)
    base = 0.0
    if old is not None:
        base = 0.0; act.fcurves.remove(old)
    c = act.fcurves.new(f'pose.bones["{bone}"].{prop}', index=i, action_group=bone)
    for f, v in vals: c.keyframe_points.insert(f, v, options={'FAST'})
    c.update()
def ev(act, bone, prop, i):
    c = fc(act, bone, prop, i); snap = [c.evaluate(f) for f in range(0, int(act.frame_range[1]) + 1)]
    return lambda f: snap[int(f)]
R, L = "rotation_euler", "location"
# ---- walk: more bounce, arm swing, hip twist, head bobble, slight eager lean
w = A["walk"]
hz, thl, cz, hdz = ev(w, "hips", L, 2), ev(w, "thigh_l", R, 0), ev(w, "chest", R, 2), ev(w, "head", R, 2)
scale(w, "hips", L, 2, 1.6)                       # bob 12 mm -> 19 mm
for s in ("l", "r"):
    scale(w, f"upper_arm_{s}", R, 0, 1.4)         # arm swing 0.32 -> 0.45 rad
    scale(w, f"forearm_{s}", R, 0, 1.5)
scale(w, "chest", R, 2, 1.6)                      # side tilt 0.025 -> 0.04
scale(w, "head", R, 2, 2.0)                       # head bobble 0.018 -> 0.036
derive(w, "hips", R, 1, lambda f: 0.15 * thl(f))  # hip twist with the stride, about 0.06 rad
derive(w, "spine", R, 0, lambda f: 0.05)          # constant small forward lean
derive(w, "head", R, 0, lambda f: -0.05 + 3.0 * hz(f))  # head counters the lean and nods with the bob
# ---- idle: visible breathing and a cute head tilt
d = A["idle"]
sp, hd = ev(d, "spine", R, 0), ev(d, "head", R, 2)
scale(d, "spine", R, 0, 2.5)                      # 0.012 -> 0.03
derive(d, "chest", R, 0, lambda f: 1.5 * sp(f))   # breath in the chest
scale(d, "head", R, 2, 3.0)                       # tilt 0.018 -> 0.054
derive(d, "head", R, 0, lambda f: -1.0 * sp(f))   # head stays level while the spine breathes
for s in ("l", "r"): scale(d, f"upper_arm_{s}", R, 0, 2.0)
derive(d, "hips", L, 2, lambda f: 0.004 * math.sin(4 * math.pi * f / 90))  # small weight shift, 2 per loop
# ---- gather: deeper bend and a real crouch for the short legs
g = A["gather"]
sh = ev(g, "shin_l", R, 0)
scale(g, "spine", R, 0, 1.6); scale(g, "chest", R, 0, 1.75); scale(g, "head", R, 0, 1.6)
scale(g, "upper_arm_r", R, 0, 1.25); scale(g, "forearm_r", R, 0, 1.25); scale(g, "upper_arm_l", R, 0, 1.5)
scale(g, "hips", L, 2, 2.0)                       # drop 18 mm -> 36 mm
for s in ("l", "r"):
    scale(g, f"shin_{s}", R, 0, 2.5)              # knee bend 0.08 -> 0.2
    derive(g, f"thigh_{s}", R, 0, lambda f: -1.25 * sh(f))  # thighs forward to match, about 0.1 rad
for a in (w, d, g):
    for c in a.fcurves: c.update()
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
print("G002 saved", OUT, {a.name: len(a.fcurves) for a in (w, d, g)})
