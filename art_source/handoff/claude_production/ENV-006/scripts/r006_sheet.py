"""ENV-006 rock R006 review sheets (Fable). Deterministic; resize, crop and paste only. The approved reference is read
from Codex's branch with `git cat-file` at run time and not stored here. Blender renders, not Godot frames.

  python3 r006_sheet.py <r006_dir> <frames_dir>

<frames_dir> holds the frames of render_rock_r006.py and r006_frame_layout.json. <r006_dir> holds check_r006.json,
coverage_r006.json and the ID maps of r006_coverage.py in coverage/. Writes into <r006_dir>:
  r006_sheet_views.png   the comparison sheet. Row 1: the reference boulder, R005 and R006 close in colour (600 px/m,
                         comp direction) and R006 close in clay. Row 2, play size: the reference boulder scaled to
                         112.5 px/m (it is about 175 px/m in the painting) beside R005 and R006 cut from the native and
                         comp play frames, each at 1x and 3x nearest. Then the projected coverage: the ID maps (stone red,
                         moss green) of R005 and R006 at 300 px/m in the native, comp and reverse views with the moss
                         share at 112.5 and 300 px/m. Then the pair frames at 300 px/m (native, comp, reverse, side,
                         low), colour beside clay. Last row: the play frames whole, warm light.
  r006_sheet_close.png   R005 and R006 close at 600 px/m: clay, colour and warm from the comp direction, colour from
                         behind; the check report's results and the stone albedo by side.
"""
import io, json, subprocess, sys
from PIL import Image, ImageDraw

d, fr = sys.argv[1], sys.argv[2]
raw = subprocess.run(["git", "cat-file", "-p",
                      "origin/codex/simm-art-handoff:art_source/handoff/claude_simm/APPROVED_REFERENCE.png"],
                     check=True, capture_output=True).stdout
ref = Image.open(io.BytesIO(raw)).convert("RGB")
lay = json.load(open(fr + "/r006_frame_layout.json"))["frames"]
chk = json.load(open(d + "/check_r006.json"))
cov = json.load(open(d + "/coverage_r006.json"))["rocks"]
BG, FG, LBL = (28, 28, 28), (230, 230, 230), 20
REF_ROCK = (1185, 560, 1420, 745)            # the boulder beside the smith, right of the camp (as R005 and R004)
REF_PPM = 175.0                              # the boulder is about 175 px across in the painting and 1.0 m wide


def F(name):
    return Image.open(f"{fr}/{name}.png").convert("RGB")


def rock_cut(name, rock, w_m=1.3, h_m=0.9):
    """The rock's own box out of a pair or play frame, from its pivot pixel in the layout."""
    L = lay[name]
    ppm = L["px_per_m"]
    px = [r["pivot_px"] for r in L["rocks"] if r["rock"] == rock][0]
    cx, cy = px[0], px[1] - 0.25 * ppm
    return F(name).crop((round(cx - w_m / 2 * ppm), round(cy - h_m / 2 * ppm), round(cx + w_m / 2 * ppm),
                         round(cy + h_m / 2 * ppm)))


def row(tiles, height):
    ims = []
    for label, im in tiles:
        w = round(im.size[0] * height / im.size[1])
        ims.append((label, im.resize((w, height), Image.LANCZOS if w < im.size[0] else Image.NEAREST)))
    W = sum(im.size[0] for _, im in ims) + 8 * (len(ims) - 1)
    g = Image.new("RGB", (W, height + LBL), BG)
    dr = ImageDraw.Draw(g)
    x = 0
    for label, im in ims:
        g.paste(im, (x, LBL))
        dr.text((x + 4, 4), label, fill=FG)
        x += im.size[0] + 8
    return g


def stack(rows, header):
    W = max(r.size[0] for r in rows)
    H = sum(r.size[1] for r in rows) + 10 * len(rows) + 16 * len(header) + 10
    g = Image.new("RGB", (W, H), BG)
    dr = ImageDraw.Draw(g)
    y = 6
    for line in header:
        dr.text((6, y), line, fill=FG)
        y += 16
    y += 4
    for r in rows:
        g.paste(r, (0, y))
        y += r.size[1] + 10
    return g


def nearest(im, k):
    return im.resize((im.size[0] * k, im.size[1] * k), Image.NEAREST)


refc = ref.crop(REF_ROCK)
rows = [row([("approved reference, boulder beside the smith", refc),
             ("R005 colour, close, 600 px/m", F("r005_color_close")), ("R006 colour, close", F("r006_color_close")),
             ("R006 clay, close", F("r006_clay_close"))], 330)]
k = 112.5 / REF_PPM
refp = refc.resize((round(refc.size[0] * k), round(refc.size[1] * k)), Image.LANCZOS)
play = [("reference at 112.5 px/m", refp)]
for v in ("native", "comp"):
    for r in ("r005", "r006"):
        play.append(("%s %s" % (r.upper(), v), rock_cut("play_color_%s" % v, r)))
rows.append(row(play, refp.size[1]))
rows.append(row([(lbl + ", 3x nearest", nearest(im, 3)) for lbl, im in play], refp.size[1] * 3))
cmaps = []
for v in ("native", "comp", "reverse"):
    for r in ("r005", "r006"):
        m = Image.open("%s/coverage/%s_%s.png" % (d, r, v)).convert("RGB")
        cx, cy = m.size[0] // 2, m.size[1] // 2
        a, b = cov[r]["views_112_5"][v], cov[r]["views"][v]
        cmaps.append(("%s %s: moss %.1f %% at 112.5, %.1f %% at 300 px/m; top 40 %% %.1f %%"
                      % (r.upper(), v, 100 * a["moss_share"], 100 * b["moss_share"], 100 * b["moss_share_top40"]),
                      m.crop((cx - 195, cy - 135, cx + 195, cy + 135))))
rows.append(row(cmaps[:4], 270))
rows.append(row(cmaps[4:], 270))
for v in ("native", "comp", "reverse", "side", "low"):
    rows.append(row([("pair %s, colour, 300 px/m: %s" % (v, "R006 left, R005 right (from behind)" if v == "reverse" else "R005 left, R006 right"),
                      F("pair_color_%s" % v)), ("clay", F("pair_clay_%s" % v))], 360))
rows.append(row([("play native, warm, 112.5 px/m", F("play_warm_native")), ("play comp, warm", F("play_warm_comp")),
                 ("play native, clay", F("play_clay_native"))], 300))
R5, R3 = chk["reported"]["r006"], chk["reported"]["r005"]
head = ["ENV-006 R006 mossy boulder against R005 (Fable). Blender Cycles under stand-in lights, not Godot frames.",
        "moss share of area R006 %.1f %% (R005 %.1f %%); of area looking up %.1f %% (R005 %.1f %%); moss outermost at the ground in %.0f %% of 72 directions (R005 %.0f %%)"
        % (100 * R5["moss_share_of_area"], 100 * R3["moss_share_of_area"], 100 * R5["moss_share_of_area_looking_up"],
           100 * R3["moss_share_of_area_looking_up"], 100 * R5["moss_outermost_at_ground_share"], 100 * R3["moss_outermost_at_ground_share"]),
        "stone albedo luminance, faces looking up against sideways: R006 %.3f / %.3f (R005 %.3f / %.3f); moss albedo by area p5 %s p50 %s p95 %s (R005 %s %s %s)"
        % (*R5["stone_albedo_luminance_up_vs_side"], *R3["stone_albedo_luminance_up_vs_side"],
           R5["moss_albedo_by_area"]["p5"], R5["moss_albedo_by_area"]["p50"], R5["moss_albedo_by_area"]["p95"],
           R3["moss_albedo_by_area"]["p5"], R3["moss_albedo_by_area"]["p50"], R3["moss_albedo_by_area"]["p95"])]
stack(rows, head).save(d + "/r006_sheet_views.png")

rows = []
for r in ("r005", "r006"):
    rows.append(row([("%s clay, comp, 600 px/m" % r.upper(), F("%s_clay_close" % r)), ("colour", F("%s_color_close" % r)),
                     ("warm", F("%s_warm_close" % r)), ("colour from behind", F("%s_color_reverse_close" % r))], 300))
head = ["ENV-006 R006 close (Fable). Blender Cycles under stand-in lights, not Godot frames.",
        "check_r006.json: %s; rules %s" % (chk["result"], ", ".join("%s %s" % (k, "PASS" if v["pass"] else "FAIL") for k, v in chk["rules"].items())),
        "stone albedo by side (+X, -X, +Z, -Z), exposed stone: R006 %s, ratio %.3f (R005 %.3f); under the moss: ratio %.3f (R005 %.3f); all the stone: ratio %.3f (R005 %.3f)"
        % (" ".join("%.3f" % x for x in R5["stone_albedo_luminance_facing_exposed"].values()),
           R5["stone_albedo_luminance_ratio_sideways_exposed"], R3["stone_albedo_luminance_ratio_sideways_exposed"],
           R5["stone_albedo_luminance_ratio_sideways_under_moss"], R3["stone_albedo_luminance_ratio_sideways_under_moss"],
           R5["stone_albedo_luminance_ratio_sideways"], R3["stone_albedo_luminance_ratio_sideways"]),
        "exposed stone albedo by area p5 / p50 / p95: R006 %s / %s / %s (R005 %s / %s / %s); stone under the moss %.1f %% of its area (R005 %.1f %%)"
        % (R5["stone_albedo_by_area_exposed"]["p5"], R5["stone_albedo_by_area_exposed"]["p50"], R5["stone_albedo_by_area_exposed"]["p95"],
           R3["stone_albedo_by_area_exposed"]["p5"], R3["stone_albedo_by_area_exposed"]["p50"], R3["stone_albedo_by_area_exposed"]["p95"],
           100 * R5["stone_share_of_area_under_moss"], 100 * R3["stone_share_of_area_under_moss"])]
stack(rows, head).save(d + "/r006_sheet_close.png")
print("SHEETS", Image.open(d + "/r006_sheet_views.png").size, Image.open(d + "/r006_sheet_close.png").size)
