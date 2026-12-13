"""ENV-004 W005 review sheets (Fable). Deterministic; resize, crop and paste only. Run from the repo root:

  python3 w005_sheet.py <workbench_w005 dir> <frames dir> <workbench_w004 dir>

Reads render_workbench_w005.py's frames, colour_compare_w005.json, bake_check_w005.json and mips_w005.json, and the
approved painting from Codex's branch with `git cat-file` at run time (only Codex's bench window, not stored here).
Writes into <workbench_w005 dir>:
  w005_sheet_compare.png  the painting's bench window beside W004 and W005 under one warm and one neutral light at
                          112.5 px per metre, front and painted angle (2x nearest), the close frames, and the
                          measured separations
  w005_sheet_atlas.png    the two albedo atlases, the bleed check picture and the mip strip
"""
import io, json, os, subprocess, sys
from PIL import Image, ImageDraw

D, R, D4 = sys.argv[1], sys.argv[2], sys.argv[3]
BG, FG, LBL = (28, 28, 28), (230, 230, 230), 22
raw = subprocess.run(["git", "cat-file", "-p",
                      "origin/codex/simm-art-handoff:art_source/handoff/claude_simm/APPROVED_REFERENCE.png"],
                     check=True, capture_output=True).stdout
ref = Image.open(io.BytesIO(raw)).convert("RGB")
WIN = (985, 390, 1230, 605)               # Codex's bench window; the bench is about 245 px wide in it
win = ref.crop(WIN)
win_native = win.resize((round(win.width * 140 / 245), round(win.height * 140 / 245)), Image.LANCZOS)

lay = json.load(open(os.path.join(R, "w005_frame_layout.json")))
cc = json.load(open(os.path.join(D, "colour_compare_w005.json")))
bk = json.load(open(os.path.join(D, "bake_check_w005.json")))
mp = json.load(open(os.path.join(D, "mips_w005.json")))
import hashlib
sha = lambda p: hashlib.sha256(open(p, "rb").read()).hexdigest()
if lay["glb_sha256"]["w005"] != sha(os.path.join(D, "workbench_w005.glb")) or \
        lay["glb_sha256"]["w004"] != sha(os.path.join(D4, "workbench_w004.glb")):
    raise SystemExit("the frames are not of the GLBs in these folders")


def row_sheet(rows, header=()):
    W = max(sum(im.width for _, im in r) + 10 * (len(r) + 1) for r in rows)
    W = max(W, 10 + 7 * max((len(h) for h in header), default=0))
    H = 8 + 15 * len(header) + sum(max(im.height for _, im in r) + LBL + 10 for r in rows)
    g = Image.new("RGB", (W, H), BG)
    dr = ImageDraw.Draw(g)
    for i, ln in enumerate(header):
        dr.text((10, 6 + 15 * i), ln, fill=FG)
    y = 8 + 15 * len(header)
    for r in rows:
        x = 10
        for label, im in r:
            dr.text((x, y + 4), label, fill=FG)
            g.paste(im, (x, y + LBL))
            x += im.width + 10
        y += max(im.height for _, im in r) + LBL + 10
    return g


def frame(name):
    return Image.open(os.path.join(R, name + ".png")).convert("RGB")


def x2(im):
    return im.resize((im.width * 2, im.height * 2), Image.NEAREST)


def sc(im, k):
    return im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)


LIGHTS = ("Blender Cycles renders of the exported GLBs, %d samples, Standard view, stand-in sand ground d2b48c. Neutral: "
          "white sun of strength pi from the native sun's direction, white ambient 0.5. Warm: sun ffe2b7 at 1.41 pi, fill "
          "ffdfb8 at 0.24 pi, native sky gradient. Assumed lights, not Godot frames." % lay["samples"])


def seps(fr):
    out = []
    for b in ("w004", "w005"):
        s = cc["frames"][fr][b]["separations"]
        out.append("%s %s: top-ground %+.0f, handle-top %+.0f, tray-top %+.0f, wrench-frame %+.0f, vise-top %+.0f, "
                   "plank middle-joint %+.0f (luma, 0 to 255)" % (fr, b.upper(), s["top_vs_ground"], s["handle_vs_top"] or 0,
                                                                  s["tray_vs_top"] or 0, s["wrench_vs_frame"] or 0,
                                                                  s["vise_vs_top"] or 0, s["joints_middle_minus_joint"] or 0))
    return out


ps = cc["painting_separations"]
header = ["ENV-004 W005 texture pass beside W004. Same geometry, UVs, parts and PBR factors (bake_check_w005.json: %s)."
          % ("PASS" if bk["pass"] else "FAIL"),
          LIGHTS,
          "Rows 1 and 2: 112.5 px per metre shown at 2x nearest, W004 left and W005 right in every frame. The painting's "
          "bench window (x 985-1230, y 390-605) is shown scaled to the native bench width (140 px) and at 1:1.",
          "Painting (window, luma): top lit %s, top front face %s, under the top %s, lower rail %s, vise side %s, sand %s."
          % tuple(cc["painting"][k]["luma"] for k in ("top_lit", "top_front_face", "under_top_dark", "lower_rail",
                                                       "vise_side", "sand"))] + seps("pair_warm_front") + seps("pair_neutral_painted")
rows = [[("painting, scaled to 140 px, 2x", x2(win_native)), ("W004 | W005 warm, front", x2(frame("pair_warm_front"))),
         ("W004 | W005 warm, painted angle", x2(frame("pair_warm_painted")))],
        [("painting window 1:1", win), ("W004 | W005 neutral, front", x2(frame("pair_neutral_front"))),
         ("W004 | W005 neutral, painted angle", x2(frame("pair_neutral_painted")))],
        [("W004 warm, close (450 px/m)", frame("close_warm_w004")), ("W005 warm, close", frame("close_warm_w005"))],
        [("W004 neutral, close", frame("close_neutral_w004")), ("W005 neutral, close", frame("close_neutral_w005"))]]
row_sheet(rows, header).save(os.path.join(D, "w005_sheet_compare.png"))

lv = {k: {r["level"]: r for r in mp[k + "_levels"]} for k in ("w004", "w005")}
mh = ["Mip check (mips_w005.json): luma change at island rims, levels 3 to 7: W004 %s; W005 %s (share of 0 to 1)."
      % (", ".join("%+.3f" % lv["w004"][l]["rim_mean_luma_change"] for l in range(3, 8)),
         ", ".join("%+.3f" % lv["w005"][l]["rim_mean_luma_change"] for l in range(3, 8))),
      "Atlas density: median %.0f texels per metre, about mip level %.1f for a face seen square on at 112.5 px per metre."
      % (mp["texels_per_metre"]["median"], mp["native_square_on_mip_level"]["median"]),
      "Bleed check: %d baked texels painted for another part or material; %d of %d unbaked edge texels (centre exactly on a "
      "face edge) painted for another; dark texels within 2 px of an island: W004 %d, W005 %d; dark uncovered texels "
      "anywhere: W004 %d, W005 %d."
      % (bk["totals"]["bleed_texels_outside_overlaps"], bk["totals"]["unbaked_edge_texels_painted_for_another"],
         bk["totals"]["unbaked_edge_texels"], bk["dark_texels"]["within_2px_of_an_island"]["w004"],
         bk["dark_texels"]["within_2px_of_an_island"]["w005"], bk["dark_texels"]["anywhere_uncovered"]["w004"],
         bk["dark_texels"]["anywhere_uncovered"]["w005"])]


def atlas(path):
    import struct
    raw = open(path, "rb").read()
    jl = struct.unpack_from("<I", raw, 12)[0]
    j = json.loads(raw[20:20 + jl])
    b = raw[20 + jl + 8:]
    for im in j["images"]:
        if "albedo" in im["name"]:
            bv = j["bufferViews"][im["bufferView"]]
            o = bv.get("byteOffset", 0)
            return Image.open(io.BytesIO(b[o:o + bv["byteLength"]])).convert("RGB")


rows = [[("W004 albedo atlas (2048, shown at 900)", sc(atlas(os.path.join(D4, "workbench_w004.glb")), 900 / 2048)),
         ("W005 albedo atlas", sc(atlas(os.path.join(D, "workbench_w005.glb")), 900 / 2048)),
         ("bleed check: grey covered, red bleed, orange unbaked edge texel, blue overlap, yellow dark rim",
          sc(Image.open(os.path.join(D, "bake_check_w005.png")).convert("RGB"), 900 / 2048))],
        [("mip strip: one 512-texel region at levels 0 to 5, W004 above, W005 below (scaled back up, nearest)",
          sc(Image.open(os.path.join(D, "mips_w005_strip.png")).convert("RGB"), 0.6))]]
row_sheet(rows, mh).save(os.path.join(D, "w005_sheet_atlas.png"))
print("sheets written")
