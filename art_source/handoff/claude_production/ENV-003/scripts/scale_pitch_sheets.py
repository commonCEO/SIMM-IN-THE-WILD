"""Scale and pitch check sheets for the oak and the pine (Fable). Evidence only: render previews, no asset.

  python3 scale_pitch_sheets.py <sweep_dir> <scale_dir> <out_dir>

Run from the repo root. <sweep_dir> holds {bk001,study,p005}_color_p<pitch>.png and <scale_dir> holds
{bk001_auth,study_scaled,p005_auth,p005_scaled}_color_p35.7.png, all from ../../ENV-005/scripts/render_pitch_sweep.py
(1000 px over 6.5 m). "study" is the oak trunk proportion study's scratch tree (o008_trunk_study_*.py). The scale
renders carry a plain 1.35 m stand-in figure (SWEEP_PROXY), 1.35 m being the player's height in Codex's game manifest.
The reference is read from Codex's branch with git at run time; only crops inside the sheets are stored.
Writes:
  pitch_sweep.png   the reference oak and pine beside the delivered oak, the oak study and the delivered pine at six
                    camera pitches, each tile with its ratios from oak_proportions.py and pine_proportions.py
  scale_check.png   the reference trees beside its characters, and our trees beside the stand-in figure, all drawn
                    so that the player (269 px in the reference) and the stand-in figure are the same height
"""
import io, os, re, subprocess, sys
from PIL import Image, ImageDraw

sweep, scale, out = sys.argv[1:4]
HERE = os.path.dirname(os.path.abspath(__file__))
PINE = os.path.join(HERE, "..", "..", "ENV-005", "scripts", "pine_proportions.py")
PITCHES = ["20", "28", "35.7", "45", "55", "65"]
raw = subprocess.run(["git", "cat-file", "-p",
                      "origin/codex/simm-art-handoff:art_source/handoff/claude_simm/APPROVED_REFERENCE.png"],
                     check=True, capture_output=True).stdout
ref = Image.open(io.BytesIO(raw)).convert("RGB")
BG, FG, DIM = (34, 34, 34), (232, 232, 232), (170, 170, 170)


def run(args):
    return subprocess.run([sys.executable] + args, check=True, capture_output=True, text=True).stdout


def oak_ratios(spec):
    o = run([os.path.join(HERE, "oak_proportions.py"), spec])
    m = re.search(r"in crown widths: waist ([\d.]+), flare ([\d.]+), visible bole ([\d.]+), crown height ([\d.]+), "
                  r"whole height ([\d.]+)", o)
    return [float(v) for v in m.groups()]


def pine_ratios(spec):
    o = run([PINE, spec])
    m = re.search(r"whole height / crown width ([\d.]+) \| crown height / crown width ([\d.]+) \| visible trunk / "
                  r"crown width ([\d.]+) \| trunk width / crown width ([\d.]+)", o)
    return [float(v) for v in m.groups()]


def text(d, xy, lines, fill=FG):
    x, y = xy
    for ln in lines:
        d.text((x, y), ln, fill=fill)
        y += 13


# ------------------------------------------------------------------ pitch sweep
T = 300                                                     # tile size: the 1000 px renders at 0.3
ro = oak_ratios("ref=REF:0,120,520,700:90,360:15,492")
rp = pine_ratios("ref=EYE:82,1592,1965,505,492,595,57")
W = 20 + 300 + 6 * (T + 6) + 14
ROWH = T + 62
sheet = Image.new("RGB", (W, 40 + 3 * ROWH), BG)
d = ImageDraw.Draw(sheet)
text(d, (12, 8), ["Does a different camera pitch explain the proportions? Reference tree at the left, then our tree from the "
                  "close camera's direction at six pitches (35.7 degrees is Codex's close camera).",
                  "Under each tile: the same ratios as the reference's. No pitch brings the delivered oak or pine to the "
                  "reference's ratios; the oak study is near them at 35.7 degrees."])
rows = [("Delivered oak BK001", "bk001", "oak"), ("Oak trunk proportion study (scratch, not an asset)", "study", "oak"),
        ("Delivered pine P005", "p005", "pine")]
for r, (label, pre, kind) in enumerate(rows):
    y0 = 40 + r * ROWH
    if kind == "oak":
        crop = ref.crop((0, 120, 520, 700))
        cap = [f"Reference, left oak (crown width read by eye)", f"crown height / width {ro[3]:.2f}",
               f"whole height / crown width {ro[4]:.2f}", f"visible bole / crown width {ro[2]:.2f}"]
    else:
        crop = ref.crop((1560, 40, 2048, 640))
        cap = [f"Reference, right-hand pine (read by eye)", f"crown height / width {rp[1]:.2f}",
               f"whole height / crown width {rp[0]:.2f}", f"trunk width / crown width {rp[3]:.2f}"]
    k = min(300 / crop.width, T / crop.height)
    crop = crop.resize((int(crop.width * k), int(crop.height * k)), Image.LANCZOS)
    sheet.paste(crop, (12, y0))
    text(d, (12, y0 + T + 4), cap)
    for i, p in enumerate(PITCHES):
        path = os.path.join(sweep, f"{pre}_color_p{p}.png")
        x0 = 20 + 300 + i * (T + 6)
        sheet.paste(Image.open(path).convert("RGB").resize((T, T), Image.LANCZOS), (x0, y0))
        if kind == "oak":
            v = oak_ratios(f"t={path}:full:350,650,render")
            cap = [f"{label if i == 0 else ''}", f"pitch {p}: crown h/w {v[3]:.2f}", f"whole height / crown width {v[4]:.2f}",
                   f"visible bole / crown width {v[2]:.2f}"]
        else:
            v = pine_ratios(f"t={path}")
            cap = [f"{label if i == 0 else ''}", f"pitch {p}: crown h/w {v[1]:.2f}", f"whole height / crown width {v[0]:.2f}",
                   f"trunk width / crown width {v[3]:.2f}"]
        text(d, (x0, y0 + T + 4), cap)
sheet.save(os.path.join(out, "pitch_sweep.png"))

# ------------------------------------------------------------------ scale check
FIG = 135                                                   # the player's height on the sheet, px
KR = FIG / 269.0                                            # reference: the player is 269 px tall
KA = FIG / 195.0                                            # renders: the 1.35 m stand-in figure is 195 px tall


def ref_tile(box):
    c = ref.crop(box)
    return c.resize((int(c.width * KR), int(c.height * KR)), Image.LANCZOS)


def our_tile(name, box):
    c = Image.open(os.path.join(scale, f"{name}_color_p35.7.png")).convert("RGB").crop(box)
    return c.resize((int(c.width * KA), int(c.height * KA)), Image.LANCZOS)


rows = [
    [("Reference: left oak and the player (269 px tall)", ref_tile((0, 100, 1060, 830))),
     ("BK001 as delivered (4.44 m) and a 1.35 m stand-in figure", our_tile("bk001_auth", (150, 110, 1000, 880))),
     ("Oak study at 0.68 of its size (about 2.3 m): the size the reference implies", our_tile("study_scaled", (150, 110, 1000, 880)))],
    [("Reference: right-hand pine; the smith is 290 px tall, the player 269 px", ref_tile((1180, 40, 2048, 770))),
     ("P005 as delivered (5.49 m) and the 1.35 m stand-in figure", our_tile("p005_auth", (150, 60, 1000, 880))),
     ("P005 at 0.60 of its size (about 3.3 m): crown width as the reference implies", our_tile("p005_scaled", (150, 60, 1000, 880)))],
]
colw = [max(rows[r][c][1].width for r in range(2)) for c in range(3)]
rowh = [max(t[1].height for t in row) for row in rows]
W = 12 + sum(colw) + 12 * 3
H = 64 + sum(rowh) + 2 * 30
sheet = Image.new("RGB", (W, H), BG)
d = ImageDraw.Draw(sheet)
text(d, (12, 8), ["Scale check. Every tile is drawn so that the player is the same height: 135 px for the reference's player "
                  "(269 px in the picture) and for a 1.35 m stand-in figure beside our trees (1.35 m is the player's height in",
                  "Codex's game manifest; the figure is a plain cylinder and ball, not an asset). Close camera, 35.7 degrees. "
                  "Read by eye in the reference: the oak is about 1.8 player heights tall and its crown 2.1 wide; the pine about",
                  "1.9 tall and 1.4 wide. Ours at authored size: oak about 3.3 tall and 3.0 wide, pine about 3.7 tall and 2.3 wide. "
                  "Whether and how to scale is Codex's and the user's decision."])
y = 64
for r, row in enumerate(rows):
    x = 12
    for c, (label, im) in enumerate(row):
        d.text((x, y), label, fill=FG)
        sheet.paste(im, (x, y + 16))
        x += colw[c] + 12
    y += rowh[r] + 30
sheet.save(os.path.join(out, "scale_check.png"))
print("wrote pitch_sweep.png and scale_check.png")
