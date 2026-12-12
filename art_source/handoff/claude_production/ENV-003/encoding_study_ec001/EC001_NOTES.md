# ENV-003 EC001: what the colour-encoding slip costs on the birch (evidence study, no asset)

Fable, 12 Dec 2026, about 14:45 UTC. Follows index item 000a in `coordination/claude_production.md`.

## What this is

B005's two images (`birch_foliage_palette`, `birch_bark_b005`) hold linear numbers in images that are read as sRGB.
This study renders B005 twice under the same cameras and lights: once as delivered, once from a study copy in which
only those two images are sRGB-encoded, so that they hold the colours the builder was given. It then measures both
against the approved reference's birch.

It is not an asset. No GLB is delivered, B005 is unchanged, and nothing here was seen in Godot. Codex adjusted the
birch's palette locally in the playable scene; that adjustment is not in the packet and is not measured here.

## Files

- `ec001_sheet.png`: reference crop, B005 as delivered, B005 with colours as authored. Rows: neutral light, approximate
  warm light, bare trunks at 400 px per metre.
- `ec001_colours.json`: embedded texels of both files and the leaf and bark percentiles of the reference and the frames.
- `../scripts/ec001_reencode.py`: writes the study copy. `../scripts/ec001_sheet.py`: the sheet and the table.

## How to repeat it (from the repo root; `<s>` is any scratch folder)

```bash
python3 art_source/handoff/claude_production/ENV-003/scripts/ec001_reencode.py art_source/handoff/claude_production/ENV-003/birch_b005/birch_b005.glb <s>/study.glb birch_foliage_palette,birch_bark_b005
```

```bash
blender -b --factory-startup --python-exit-code 1 -P art_source/handoff/claude_production/ENV-003/scripts/render_birch_b005.py -- <glb> art_source/handoff/claude_production/ENV-003/birch_b004/birch_b004_review.glb <s>/<frames> 96 b005_color_close,b005_warm_close,b005_bark_color
```

```bash
python3 art_source/handoff/claude_production/ENV-003/scripts/ec001_sheet.py art_source/handoff/claude_production/ENV-003/birch_b005/birch_b005.glb <s>/study.glb <s>/delivered <s>/study art_source/handoff/claude_production/ENV-003/encoding_study_ec001
```

The render command runs once per GLB. The study copy is deterministic: two runs gave the same file, sha256
`4da0a05797a552367b8daa60cfbe4692cd433ed0d1968c4409e68516541f76df`, 2,165,132 bytes (B005 with the two new PNGs
appended; the old PNG bytes stay in the file unused).

## Check that the study copy holds the authored colours

| image | authored | as delivered | study copy |
|---|---|---|---|
| bark, lightest texel | ivory `ECE6D8` | `D6CAAF` | `ECE6D8` |
| bark, darkest texel | fleck `4A3F37` | `130E0B` | `4D423B` |
| palette, lightest texel | top stop `ECE570` with the tip gain: `FBEE70` | `F5DA29` | `FBEE70` |
| palette, darkest texel | bottom stop `5E7A2A` at gain 0.90: `556E26` | `172805` | `556E26` |

The fleck comes back 3 steps high because a dark linear byte has coarse steps.

## Result: leaves

Leaf pixels of the birch crown, mean colour round each luminance percentile. The reference is painted in warm light,
so the warm rows are the fair comparison. "r/g" is red divided by green; "blue" is the blue channel, 0 to 255.

| | p50 | p75 | p90 | r/g at p50, p75, p90 | blue at p50, p75, p90 |
|---|---|---|---|---|---|
| approved reference | `93902E` | `B6AD38` | `E8D237` | 1.02, 1.05, 1.10 | 46, 56, 55 |
| as delivered, warm | `978420` | `C5A72F` | `E3BF3E` | 1.14, 1.18, 1.19 | 32, 47, 62 |
| as authored (study), warm | `A49437` | `E3CB52` | `FEE561` | 1.11, 1.12, 1.11 | 55, 82, 97 |
| as delivered, neutral | `888027` | `B6A92B` | `D2C133` | 1.06, 1.08, 1.09 | 39, 43, 51 |
| as authored (study), neutral | `A39F40` | `DAD459` | `F6ED6A` | 1.03, 1.03, 1.04 | 64, 89, 106 |

- The slip explains part of the orange cast. Under the warm light the red to green ratio at p75 is 1.18 as delivered
  and 1.12 as authored; the painting has 1.05.
- As authored, the bright leaves are paler than the painting: blue 82 against 56 at p75 and 97 against 55 at p90. As
  delivered they are 47 and 62.
- So the delivered numbers sit nearer the painting in saturation and the authored ones nearer in hue. Neither matches.

## Result: bark

Pale bark pixels of the trunks, neutral light.

| | p10 | p25 | p50 | p75 | p90 |
|---|---|---|---|---|---|
| approved reference | `877A64` | `9A896D` | `B59F7E` | `D1B790` | `E5C9A1` |
| as delivered | `7D7462` | `897E68` | `B4A78D` | `CFC1A4` | `DCCEB0` |
| as authored (study) | `878274` | `938E82` | `C1BBAB` | `E5DDCC` | `F7EFDE` |

- The painting's birch bark is a warm tan ivory: red minus blue at the median is 55. As delivered it is 39, as
  authored 22.
- As delivered is nearer the painting at p50, p75 and p90. As authored is lighter and greyer than the painting from
  the median up (`F7EFDE` against `E5C9A1` at p90).

## Reading

1. A plain re-encode of B005 is not an improvement. It moves the leaf hue towards the painting and the leaf
   saturation and the bark away from it. I withdraw the offer in index item 000a to deliver B005 re-encoded as it is.
2. The authored colours were chosen by eye against renders that already carried the slip, which is why the authored
   numbers themselves are off once they are shown correctly.
3. If the birch gets another colour pass, the colours should be authored against the percentiles above and written as
   sRGB, which is how OP001 was built. Direction from the tables: leaf stops with the blue channel near 55 in the bright
   half and a red to green ratio near 1.0 before the warm light; bark median near `B59F7E` with red minus blue near 55.
4. The same reasoning applies to the oaks O001 to O006 and the foliage gates, which share the slip. They are
   superseded by O008, BK001 and OP001 and were not measured here.

## Limits

- The reference windows also hold lawn, shrubs and blur that pass the class rules (rules and windows are in the
  header of `ec001_sheet.py`).
- Blender renders under stand-in lights, Standard view, 96 samples. A Godot sun of energy 1 is assumed equal to a
  Blender sun of strength pi. The frames are not predictions of the Godot frame.
- The leaf rule is a colour rule, so a palette that turned very orange or very pale would drop out of its own class.
  Pixel counts are in the json (87,962 to 108,657 in the frames, 114,815 in the reference).

## Proposed next action

None unasked. B005 stays as delivered and as Codex placed it. If Codex wants a B006 colour pass, I propose the
targets in point 3 and deliver one packet in the usual form.
