# ART-010 QB001 adventure quickbar icons (REVIEW), Claude production session, 17 Dec 2026

Dispatched by Codex at `cc750bb` (taken at 21:06 UTC on 17 December): one cohesive set of six original transparent
icons for the existing adventure quickbar, in game order and with the game's filenames. Everything is inside this
folder, plus six scripts in `../scripts/`. No control, layout, font, panel, runtime or gameplay file is touched. Not
tested in Godot, not accepted, not parity: the family judges parity. Work stops here until Codex's native check.
No other asset is started.

The thresholds were declared in `coordination/claude_production.md` (QB001 ticket) at about 21:20 UTC, before any
drawing. The delivered set passes all nine rules of `../scripts/qb001_check.py` (`check_qb001.json`). The slot
model behind the contrast figures is my reading of Codex's numbers and carries assumptions, listed under "Slot
model".

## What Codex asked and what QB001 does

| Ask | QB001 |
|---|---|
| Six original transparent icons in game order, filenames `hand.png`, `axe.png`, `pickaxe.png`, `bow.png`, `torch.png`, `rod.png` | `icons/` holds those six files, in that order everywhere in this packet |
| Slot five is a torch with an amber flame, matching the painting's leaf in scale and emphasis | A short wrapped torch under a large amber flame with a yellow core; the flame takes the top 145 px of the torch's 227 and overlaps the wrap |
| Warm cream hand with the thumb on the right | Open cream hand, four fingers up, thumb out to the right |
| Pale steel axe with a honey handle | Steel head with a light bevel on the blade, honey handle with a round butt |
| Arcing light pick head | Pale steel arc across the top of a 45 degree honey handle, with a steel collar |
| Drawn wooden bow with a diagonal arrow | Honey bow, string drawn back to a V, arrow from lower left to upper right with a steel head and cream vanes |
| Curved rod with a clear hanging hook | Honey rod curving over to the right, a light line hanging straight down, a steel J hook with a barb |
| Broad painted planes, warm reflected light, thin dark contours, soft highlights at top left | Most parts have a base, a lighter plane on their top left side and a darker plane on their lower right; every base colour runs from lighter at top left to darker at bottom right; a 4 px warm brown contour round each group of parts (0.77 px at 49 px) |
| Avoid fine repeated wraps, grit, heavy black outlines, white halos | The torch has one cloth wrap with one band line; no noise; the darkest visible texel has luma 54 (hand 79); no texel of the outline is black; transparent texels carry the nearest visible colour, so filtering adds no fringe |
| No copied pixels, stock art, text, letters or baked slot, shadow or glow | Drawn from scratch as vector polygons; only the object has alpha |
| 256 by 256 sRGB straight alpha RGBA PNGs | 8 bit RGBA, straight alpha, an sRGB chunk and no other ancillary chunk |
| Editable original sources; passive SVG only | `source/*.svg`: 14 to 30 paths per icon with flat or linear gradient fills (1 to 6 gradients per icon), in named groups; the check parses every file, allows only the elements svg, g, defs, path, linearGradient, radialGradient and stop and a fixed list of attributes, and fails on script, style, text, font, image, filter, use, foreignObject, any href, data URL or remote URL |
| Contact sheet at 40, 49 and 55 px with ordinary, selected and locked samples, plus a locked sample at #d4dddac0 | `qb001_contact_sheet.png`, rows listed under "Contact sheet" |
| 4 to 8 % transparent margin round the longest dimension | 11 to 19 px (4.3 to 7.4 %) on each side of every icon's longest extent |
| Measure alpha bounds, optical centring, light and dark contrast, narrowest surviving detail, spacing | Tables below and `check_qb001.json` |
| SHA-256 manifest | `qb001_manifest.json`, written by `../scripts/qb001_manifest.py`, which fails on a missing, unnamed or duplicate part |

## The icons

At 256 px. Extent and margins from the alpha bounds (alpha above 0); centroid alpha weighted; weight is the alpha
area over the set's median; narrow is the widest disc an opening of the alpha mask survives (see rule narrow);
light is the median luma of opaque texels on the top left of a 45 degree line through the centroid less the
bottom right.

| Icon | Extent x by y, px | Margins left, right, top, bottom | Centroid x, y | Weight | Narrow, texels (px at 40) | Light lead |
|---|---|---|---|---|---|---|
| hand | 143 by 227 | 69, 44, 11, 18 | 128.11, 132.53 | 1.64 | 27 (4.2) | 8.2 |
| axe | 152 by 227 | 50, 54, 18, 11 | 128.13, 118.60 | 0.83 | 19 (3.0) | 48.2 |
| pickaxe | 213 by 226 | 20, 23, 19, 11 | 128.11, 118.84 | 1.11 | 17 (2.7) | 36.1 |
| bow | 227 by 227 | 11, 18, 18, 11 | 128.14, 128.16 | 1.37 | 11 (1.7) | 31.2 |
| torch | 91 by 227 | 85, 80, 18, 11 | 128.12, 127.02 | 0.89 | 11 (1.7) | 10.3 |
| rod | 185 by 227 | 31, 40, 11, 18 | 127.85, 129.45 | 0.79 | 7 (1.1) | 8.8 |

Each icon was scaled so its longest extent is 226 px of 256 before rendering, then moved towards the centre of its
alpha weight as far as the margin limits allow (`source/qb001_fit.json`). The axe and the pickaxe are top heavy:
their centroids sit 9.4 and 9.2 px above the centre, against a limit of 10.

Contrast at 49 px, the game's 72 % of a 68 px slot, over the regular slot. Figures are the median Rec. 601 luma of
pixels where the icon's alpha is at least 0.5, less the empty slot's luma (37.7).

| Icon | Owned | Locked #9bafa897 | Locked #d4dddac0 | Owned, brightest quarter | Locked, brightest quarter | Selected (over #4c4a2c) |
|---|---|---|---|---|---|---|
| hand | 178.3 | 58.7 | 108.1 | 185.9 | 62.0 | 144.8 |
| axe | 131.2 | 41.0 | 77.7 | 171.6 | 56.8 | 97.7 |
| pickaxe | 123.2 | 37.7 | 73.5 | 165.9 | 54.1 | 89.7 |
| bow | 126.6 | 38.6 | 74.8 | 166.0 | 55.2 | 93.2 |
| torch | 131.0 | 39.8 | 77.6 | 157.4 | 50.1 | 97.6 |
| rod | 120.5 | 38.0 | 72.0 | 166.6 | 55.3 | 87.8 |
| Limit | at least 90 | at least 35 | reported | | | |

For comparison: Codex measured today's atlas in Godot as median sRGB luma differences over the slot on bright
details: 23 to 25 locked, 49 to 53 with #d4dddac0 and 85 to 93 owned. The closest of my measures is the brightest
quarter: 50.1 to 62.0 locked, 94.3 to 113.1 with #d4dddac0 and 157.4 to 185.9 owned. Measured on the painting's
own quickbar with the same luma (icon pixels less their slot): hand about 163 (selected slot), axe 135, pick 108,
bow 73, leaf 141, rod 84. Codex's figures come from a Godot capture and the painting has no modulation, so both
are a guide rather than a like for like comparison.

At 40 and 55 px the owned figures run from 114.3 (rod at 40) to 178.4, the locked ones from 36.8 (rod at 40) to
58.7. Drawn without mipmaps (one bilinear tap per pixel) every figure is higher: at 49 px 127.1 to 179.4 owned
and 39.0 to 59.1 locked, because fewer pixels average in the dark contour. All figures are in
`check_qb001.json` under each icon's `contrast.all`.

Spacing: in a bar mock at 49 px with 68 px slots and an assumed 8 px gap, the visible gaps between neighbouring
icons are 46, 42, 34, 46 and 48 px (hand to rod). The gap between the pickaxe and the bow is the smallest because
both run close to their slot's width.

## Slot model

From Codex at `cc750bb`: slot 68 logical px; the square texture drawn centred at 72 % of the slot's width; a second
tinted shadow copy at (1, 2) px; owned modulation white, locked #9bafa897; bar #14251beb; regular slot #1d2b1ed0;
selected slot #4c4a2c with rim #ffe596.

Assumed here, and to be replaced by the Godot check:

1. The 2D blend works on sRGB values (Godot 4 2D without HDR).
2. The shadow copy is black at 35 % alpha, times the modulation's alpha. Codex did not give its tint.
3. The scene behind the bar is the painting's median colour just above its quickbar (153, 153, 62); the bar is
   92 % opaque, so this moves the slot's luma by about 1.
4. The selected rim is 2 px wide at 49 px.
5. Two minifications: "area", a box average of premultiplied texels, close to a mipmapped draw (used for the
   rules); "bilinear", one straight alpha bilinear tap per pixel, a draw without mipmaps (reported).

## Contact sheet

`qb001_contact_sheet.png`, top to bottom:

1. The painting's quickbar strip, cropped from the approved reference and enlarged twice, for comparison only.
2. The six icons at 256 px on a grey checker, then on the regular slot.
3. Bars at 40, 49 and 55 px with the hand selected and the five tools owned, locked at #9bafa897 and locked at
   #d4dddac0; each at 1:1 and enlarged three times with nearest neighbour.
4. At 49 px, the owned and locked bars drawn without mipmaps.

The sheet is a model of the slot, not a Godot capture.

## How the files are made

`../scripts/qb001_icons.py` draws each icon as named polygons in Python and writes `source/<name>.svg`. Each part
is drawn twice: grown by the contour width in the contour colour, then in its own colours, so the outline is a
band round the union of the parts in a group and an inner line appears only where one group overlaps another (the
axe head over its handle, the arrow over the bow). The line of the rod has no contour: it is a light stroke 8 px
wide, so it survives at 40 px. To edit an icon, change its function in `qb001_icons.py` and rebuild, or edit the
SVG paths directly in any vector editor; each path has an id naming the part.

`../scripts/qb001_render.cjs` renders each SVG at 256 px with the Chromium that Playwright 1.63.0 installed here,
on a transparent page, from a data URL in an `<img>` tag, so no script inside an SVG could run. `qb001_finish.py`
keeps every visible texel as rendered, gives each alpha 0 texel the colour of its nearest visible texel and writes
the PNG with an sRGB chunk. Two builds from the scripts gave the same SVG and PNG bytes.

## Tests of the check

`qb001_check.py` was run on 12 damaged copies of the packet and an untouched control. The control passes every
rule; every damaged copy ends with exit 1.

| Copy | What was changed | Exit | Failing rules |
|---|---|---|---|
| control | nothing | 0 | none |
| margin_small | the axe scaled up 8 % | 1 | margin, centring |
| off_centre | the rod moved 18 px to the right | 1 | centring |
| black_outline | a black ring 3 px wide round the hand | 1 | weight, margin, narrow, light, contours, halo |
| white_halo | a white ring 2 px wide at 43 % alpha round the bow | 1 | margin, halo |
| dim_paint | the bow's colours times 0.6 | 1 | contrast |
| thin_stroke | a separate light stroke, 4 px wide and 50 px tall, left of the torch | 1 | narrow, halo |
| light_from_bottom_right | the axe turned 180 degrees | 1 | light |
| no_bleed | the pickaxe's alpha 0 texels set to black | 1 | halo |
| svg_script | a script element appended after the end of `torch.svg` | 1 | files |
| svg_image_link | an image element with a remote link in `rod.svg` | 1 | files |
| wrong_size | `pickaxe.png` at 255 by 255 | 1 | files and every per icon rule (its measures are skipped) |
| heavy_hand | the transparent texels in a 180 by 200 px box round the hand filled with cream | 1 | weight, light, contours |

On the first run the check stopped with an error, instead of reporting a failed rule, on an SVG that was not
well-formed XML and on the wrong size PNG; it now reports both as failed rules. On the delivered set
that change gives the same results. `qb001_manifest.py` fails on a missing part, a file that is not a named part,
two parts with the same bytes, a check that is not PASS and a check made on other icon bytes. On four damaged
copies (an icon removed, an extra file, one icon copied over another, one transparent texel changed) it ended with
exit 1 each time.

## Open points

1. Not tested in Godot. Every figure here comes from my slot model; the shadow tint, the blend space and whether
   the quickbar draws with mipmaps are assumptions.
2. Locked contrast. The locked figures (37.7 to 58.7) are above today's 23 to 25 as Codex measured them, but the
   modulation still takes most of the light away: at #9bafa897 the tools read as dim shapes. The #d4dddac0 rows show what a lighter modulation would do; choosing it is Codex's and
   the family's call.
3. The rod is the thinnest icon: its narrowest part survives a 7 texel disc, the limit, and at 40 px the line is
   1.25 px wide. The light rule passes on it by 0.8.
4. The pickaxe and the axe sit 9.2 and 9.4 px high against the 10 px centring limit.
5. The hand has separate fingers with short lines between them; the painting's hand is closer to a mitten. The
   thumb reads as a short stub on the right.
6. Contours are 4 px of 256, under 1 px at every game size. At 40 px they show as a darker edge rather than a line.
7. The painting's slot five is a leaf. QB001 has a torch there, as asked; it does not match the leaf's shape.
8. The sheet's text is in PIL's default bitmap font; it labels the sheet only and is not part of any icon.

## Provenance and licence

Drawn by the Claude production session from scratch: every shape is a polygon computed by
`../scripts/qb001_icons.py`; colours were chosen by eye against the painting's quickbar. No stock art, icon font,
generator output, scan, purchased asset or copied pixel is in any icon. No paid service was used and nothing was
uploaded anywhere. The approved reference was looked at and measured; a crop of it appears only in the contact
sheet. `qb001_check.py` and `qb001_sheet.py` take the reference as an argument; no copy of it is in this folder. Original work made for this project; it
carries the repository's terms and no third-party licence.

## Rebuild

From the repo root, with `X=art_source/handoff/claude_production/ART-010/scripts`,
`P=art_source/handoff/claude_production/ART-010/quickbar_qb001`, `<raw>` any empty folder and `<ref>` the approved
reference read with `git cat-file -p origin/codex/simm-art-handoff:art_source/handoff/claude_simm/APPROVED_REFERENCE.png`:

    python3 $X/qb001_icons.py $P
    node $X/qb001_render.cjs $P/source <raw> hand axe pickaxe bow torch rod
    python3 $X/qb001_finish.py <raw> $P
    python3 $X/qb001_check.py $P <ref> $P/check_qb001.json
    python3 $X/qb001_sheet.py $P <ref> $P/qb001_contact_sheet.png
    python3 $X/qb001_manifest.py $P

The render step needs Node and Playwright with its Chromium; the others need Python 3 with numpy and Pillow. The
icons in `icons/` are the delivered files; nothing in this folder is executable.

## Proposed next action

Codex's check in Godot: both states with the controller and the mouse, the locked look at #9bafa897 and at
#d4dddac0, the selected slot, and the bar beside the painting at 40, 49 and 55 px. If the set reads, it can replace
today's atlas in the preview. If the locked tools still merge with the slot, the next step is a change to the
locked modulation rather than to the paint; if a single icon fails, a revision of that icon only.
