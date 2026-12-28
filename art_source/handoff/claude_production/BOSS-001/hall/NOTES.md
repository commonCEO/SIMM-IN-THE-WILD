# Volcano hall and entrance

Build everything: `python3 build_hall.py` (about 90 s on a quiet machine; `--fast` = coarse draft that stays in `work/`; `--hold` = full quality, also stays in `work/`; `hall` or `entrance` builds one of them).
The finished files land whole in `out/`. Pictures: `./shot.sh <folder> --jobs=still,still_n,still_s,still_w,still_e,still_sw,still_se,last,east,start,entrance,plan,door,cor,west,southwest,south [--mark=1] [--cool=1] [--src=../out]`.
Files: `plan.py` (the plan and distances), `paint.py` (textures), `build_hall.py` (meshes, lights), `check.py` (measures the files), `clay.py` and `clay_blender.py` (copies of the project tools), `godot/` (test scene).

## Parts
- hall.glb, root `hall`: `floor_last`, `floor_start`, `floor_east`, `floor_far` (material `floor`, one texture each); `walls_<room or corridor>`, `gate_left`, `gate_right`, `wall_face`, `stones`, `under` (material `rock`; `under` = one dark sheet 0.66 m below the floor, 2 triangles, so that no edge of the rock and no empty background shows); `lava` (pools, two falls, glowing seams in one mesh); `moss`; `crystals` (material `crystal`).
- entrance.glb, root `entrance`: `ground` (`floor`), `slope`, `stones` (`rock`), `moss`, `crystals`. There is NO `lava` part in it: the mouth glows by paint and one light.
- World metres = tile * 0.80, no offset, no rotation: put hall.glb at the origin. entrance.glb: origin on the ground before the mouth, opening at z -0.4.
- Tones of rock faces, moss, crystals and flowers come from small ramps in the rock sheet through the texture coordinates.
- lava.gdshader reads UV.y: above 20 = glowing seam in the floor (redder, darker), below -40 = fall (28 percent darker, slower), else pool. Uniforms: `cool` 0..1 (lava to grey blue stone), `speed`, `glow`, colours.
- env.json: parameters of `look.gd`; two of them are new: `ambient_color` (if set: ambient light is that colour instead of the sky) and `light_scale` / `light_attenuation` / `light_specular` for the point lights. See `godot/view.gd`, function `_next`.
- Hall light: {"back": "14100f", "ambient": 0.5, "ambient_color": "a79db0", "exposure": 1.0, "glow": 0.6, "contrast": 1.05, "saturation": 1.08, "fog": 0.0, "sun": "ffe0bc", "sun_energy": 2.1, "elev": 50.0, "yaw": -104.0, "shadow": 0.72, "blur": 2.6, "spec": 0.05, "shadow_far": 40.0, "fill": "ffe4cc", "fill_energy": 0.35, "face_energy": 1.0, "face": "ffe6c4", "bounce_energy": 0.45, "bounce": "ff9a5c", "light_specular": 0.1, "light_attenuation": 1.1, "light_scale": 1.0}
- Entrance light: {"back": "14100f", "ambient": 0.36, "ambient_color": "", "exposure": 1.0, "glow": 0.55, "contrast": 1.06, "saturation": 1.06, "fog": 0.0, "sun": "ffdfae", "sun_energy": 2.1, "elev": 47.0, "yaw": -122.0, "shadow": 0.68, "blur": 2.2, "spec": 0.12, "shadow_far": 40.0, "fill": "ffe2c0", "fill_energy": 0.65, "face_energy": 1.8, "face": "fff0cc", "bounce_energy": 0.62, "bounce": "ffd9c4", "light_specular": 0.1, "light_attenuation": 1.1, "light_scale": 1.0}

## The still camera in the last hall
The jobs `still...` draw what the game shows there: aimed at tile 56.5, 13.0, 0.45 m higher as in `stage.gd`, size 8.0, Simm in the middle or at an edge. Round this hall the rock stays light for 2.8 m and sinks into the dark only outside the window.

## Notes on the plan
- Corridor 44,31 (up from the south room) ends one tile below corridor 36,27, exactly as in `src/model.js`: it is a dead end, a low rock wall closes it.
- The floor runs 0.4 m under the walls so that no gap shows; where Simm must stop is the plan. In front of the start room a round apron of light (0.84 m wide each side, 1.2 m deep) lies outside the plan: the way out at x 25.6, z 24.8.
- In room corners small boulders lean over the floor; the middle of Simm never gets there (0.175 m margin of the old game).

## Measured
```
  floor_last       floor       1536 triangles  x 38.80..51.60  y 0.00..0.00  z 6.00..18.00
  floor_start      floor       1720 triangles  x 21.20..38.80  y 0.00..0.00  z 14.00..26.00
  floor_east       floor       2080 triangles  x 17.20..52.40  y 0.00..0.00  z 18.00..31.60
  floor_far        floor       5464 triangles  x 6.80..42.80  y 0.00..0.00  z 18.00..43.60
  walls_start      rock       14278 triangles  x 19.30..32.72  y -0.72..2.56  z 12.10..25.88
  walls_west       rock       15536 triangles  x 4.89..19.09  y -0.80..2.52  z 16.10..29.73
  walls_southwest  rock       15420 triangles  x 6.46..23.82  y -0.74..2.37  z 31.30..44.29
  walls_south      rock       15782 triangles  x 28.94..44.67  y -0.77..2.54  z 29.72..44.29
  walls_east       rock       14372 triangles  x 36.06..54.69  y -0.72..3.05  z 15.69..28.90
  walls_last       rock       28577 triangles  x 35.36..55.04  y -0.78..3.51  z 2.80..16.50
  walls_c_west     rock        2194 triangles  x 16.74..21.60  y -0.72..2.25  z 19.32..25.74
  walls_c_down     rock        3521 triangles  x 9.77..16.65  y -0.72..2.18  z 28.01..33.64
  walls_c_far      rock        4895 triangles  x 21.56..31.23  y -0.72..2.18  z 34.58..40.97
  walls_c_south    rock        5151 triangles  x 32.93..39.73  y -0.72..2.34  z 24.37..32.04
  walls_c_east     rock        4257 triangles  x 30.41..39.12  y -0.72..2.35  z 19.34..25.74
  walls_c_last     rock        1719 triangles  x 42.01..48.37  y -0.72..1.75  z 14.41..18.47
  under            rock           2 triangles  x -30.00..90.00  y -0.66..-0.66  z -30.00..80.00
  gate_left        rock       10499 triangles  x 42.93..44.07  y -0.09..1.53  z 14.98..15.87
  gate_right       rock       10500 triangles  x 46.33..47.47  y -0.09..1.53  z 14.98..15.87
  wall_face        rock        9000 triangles  x 43.97..46.43  y -0.04..1.76  z 6.02..6.61
  stones           rock       25632 triangles  x 6.70..52.45  y -0.15..0.48  z 5.86..43.61
  lava             lava       21977 triangles  x 8.10..51.63  y 0.01..2.13  z 5.43..42.35
  moss             moss       11400 triangles  x 18.03..35.77  y -0.09..0.27  z 13.97..25.37
  crystals         crystal     9504 triangles  x 13.91..51.72  y -0.04..0.78  z 6.24..36.95
hall.glb 235016 triangles, textures [(1024, 1024), (1024, 1024), (1024, 1024), (1024, 1024), (1024, 1024)] sha256 483bfbca1f9503a0ac23aa05d2c4088ab81581dc8642686de27f82f7e818ea79
  floor inside the plan 736.64 m2, plan 736.64 m2
  walls_start      reaches 0.16 m over the floor; hides at most 0.42 m of floor (at x 29.7 z 24.8, height 0.36)
  walls_west       reaches 0.14 m over the floor; hides at most 0.47 m of floor (at x 10.9 z 28.1, height 0.45)
  walls_southwest  reaches 0.16 m over the floor; hides at most 0.47 m of floor (at x 20.0 z 43.2, height 0.43)
  walls_south      reaches 0.13 m over the floor; hides at most 0.47 m of floor (at x 30.0 z 40.9, height 1.81)
  walls_east       reaches 0.11 m over the floor; hides at most 0.45 m of floor (at x 49.9 z 27.2, height 0.39)
  walls_last       reaches 0.26 m over the floor; hides at most 0.45 m of floor (at x 39.7 z 14.5, height 0.43)
  walls_c_west     reaches 0.09 m over the floor; hides at most 0.37 m of floor (at x 17.2 z 24.5, height 0.69)
  walls_c_down     reaches 0.13 m over the floor; hides at most 0.51 m of floor (at x 15.4 z 29.3, height 1.52)
  walls_c_far      reaches 0.09 m over the floor; hides at most 0.45 m of floor (at x 29.8 z 39.2, height 0.42)
  walls_c_south    reaches 0.13 m over the floor; hides at most 0.48 m of floor (at x 35.4 z 24.4, height 0.75)
  walls_c_east     reaches 0.15 m over the floor; hides at most 0.48 m of floor (at x 35.4 z 24.4, height 0.75)
  walls_c_last     reaches 0.13 m over the floor; hides at most 0.22 m of floor (at x 43.8 z 14.6, height 0.36)
  under            reaches 0.00 m over the floor; hides at most 0.00 m of floor (at x 10.0 z 43.3, height -0.66)
  gate_left        reaches 0.07 m over the floor; hides at most 1.00 m of floor (at x 43.5 z 15.1, height 1.44)
  gate_right       reaches 0.07 m over the floor; hides at most 1.00 m of floor (at x 46.9 z 15.1, height 1.44)
  wall_face        reaches 0.21 m over the floor; hides at most 0.06 m of floor (at x 45.1 z 6.5, height 0.03)
  stones           reaches 2.23 m over the floor; hides at most 2.19 m of floor (at x 33.4 z 34.3, height 0.05)
  lava             reaches 2.05 m over the floor; hides at most 2.02 m of floor (at x 10.8 z 35.7, height 0.10)
  moss             reaches 0.15 m over the floor; hides at most 0.32 m of floor (at x 28.0 z 24.7, height 0.20)
  crystals         reaches 0.28 m over the floor; hides at most 0.28 m of floor (at x 39.5 z 12.6, height 0.53)
  ground           floor          2 triangles  x -9.60..9.60  y 0.00..0.00  z -3.40..9.60
  slope            rock       20999 triangles  x -9.56..9.56  y -0.12..5.31  z -3.32..0.75
  stones           rock       10288 triangles  x -8.29..8.53  y -0.25..0.75  z -0.18..8.09
  moss             moss       25780 triangles  x -8.48..8.68  y -0.17..0.69  z 0.05..8.36
  crystals         crystal     2376 triangles  x -3.40..3.46  y -0.03..0.62  z 0.06..0.53
entrance.glb 59445 triangles, textures [(1024, 1024), (1024, 1024)] sha256 e8093cb2cfa7ef8cd0c69ebbc28a16afe52db57d44718f49ec6694011b063864
lights hall 23 entrance 3 most in one screen of 12.8 x 12.5 m: (6, np.float64(46.2), np.float64(13.2))
```

## sha256 of out/
```
e8093cb2cfa7ef8cd0c69ebbc28a16afe52db57d44718f49ec6694011b063864  entrance.glb  2394888 bytes
fd51238083097c4d0d5845fba822a1b9edd6baa937ee455903f95aac4224e841  env.json  1203 bytes
483bfbca1f9503a0ac23aa05d2c4088ab81581dc8642686de27f82f7e818ea79  hall.glb  8291820 bytes
574153376b10d0168aa8b5fa8c5b0837ffd19dc6532db13e7da147c3c4017f56  lava.gdshader  2795 bytes
2d150b8396a17046fbb32a0455eccac92c8915cec720c31f0d6b9aeb3b6851bc  lights.json  3587 bytes
f14f7f01a1b65c4b119f9f6a1e1d55e55e26389dc17ee511172b1967fcf9a6bb  plan.png  736277 bytes
384869ca92f610dc7ca5583d565c36237b00b6f91371f2c39f7125b54257c59c  view_east.png  1037816 bytes
97d2f2c1dc76bad81ef4cba3f0817930b0afcd37e8d9d9e479ceb9c2377fadcb  view_entrance.png  1153298 bytes
63671639cfa33d55025bd3fb9838d56450b9283297070fc6ffef26172e0eeb07  view_last.png  1185739 bytes
f86b37a347b1b3a5e20fb2dba9fd2b961ca3b5384b24b490ac08fce892dd7722  view_start.png  879817 bytes
```
