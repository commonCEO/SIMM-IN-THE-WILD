# Volcano hall and entrance

Build everything: `python3 build_hall.py` (Blender 3.6.23 in BLENDER) (about 90 s on a quiet machine; `--fast` = coarse draft that stays in `work/`; `hall` or `entrance` builds one of them).
The finished files land whole in `out/`. Pictures: `./shot.sh <folder> --jobs=last,east,start,entrance,plan,door,cor,west,southwest,south [--mark=1] [--cool=1] [--src=../out]`.
Files: `plan.py` (the plan and distances), `paint.py` (textures), `build_hall.py` (meshes, lights), `check.py` (measures the files), `clay.py` and `clay_blender.py` (copies of the project tools), `godot/` (test scene).

## Parts
- hall.glb, root `hall`: `floor_last`, `floor_start`, `floor_east`, `floor_far` (material `floor`, one texture each); `walls_<room or corridor>`, `gate_left`, `gate_right`, `wall_face`, `stones` (material `rock`); `lava` (pools, two falls, glowing seams in one mesh); `moss`; `crystals` (material `crystal`).
- entrance.glb, root `entrance`: `ground` (`floor`), `slope`, `stones` (`rock`), `moss`, `crystals`. There is NO `lava` part in it: the mouth glows by paint and one light.
- World metres = tile * 0.80, no offset, no rotation: put hall.glb at the origin. entrance.glb: origin on the ground before the mouth, opening at z -0.4.
- Tones of rock faces, moss, crystals and flowers come from small ramps in the rock sheet through the texture coordinates.
- lava.gdshader reads UV.y: above 20 = glowing seam in the floor (redder, darker), below -40 = fall (28 percent darker, slower), else pool. Uniforms: `cool` 0..1 (lava to grey blue stone), `speed`, `glow`, colours.
- env.json: parameters of `look.gd`; two of them are new: `ambient_color` (if set: ambient light is that colour instead of the sky) and `light_scale` / `light_attenuation` / `light_specular` for the point lights. See `godot/view.gd`, function `_next`.
- Hall light: {"back": "14100f", "ambient": 0.5, "ambient_color": "a79db0", "exposure": 1.0, "glow": 0.6, "contrast": 1.05, "saturation": 1.08, "fog": 0.0, "sun": "ffe0bc", "sun_energy": 2.1, "elev": 50.0, "yaw": -104.0, "shadow": 0.72, "blur": 2.6, "spec": 0.05, "shadow_far": 40.0, "fill": "ffe4cc", "fill_energy": 0.35, "face_energy": 1.0, "face": "ffe6c4", "bounce_energy": 0.45, "bounce": "ff9a5c", "light_specular": 0.1, "light_attenuation": 1.1, "light_scale": 1.0}
- Entrance light: {"back": "14100f", "ambient": 0.36, "ambient_color": "", "exposure": 1.0, "glow": 0.55, "contrast": 1.06, "saturation": 1.06, "fog": 0.0, "sun": "ffdfae", "sun_energy": 2.1, "elev": 47.0, "yaw": -122.0, "shadow": 0.68, "blur": 2.2, "spec": 0.12, "shadow_far": 40.0, "fill": "ffe2c0", "fill_energy": 0.65, "face_energy": 1.8, "face": "fff0cc", "bounce_energy": 0.62, "bounce": "ffd9c4", "light_specular": 0.1, "light_attenuation": 1.1, "light_scale": 1.0}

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
  walls_start      rock       13633 triangles  x 19.55..32.45  y -0.16..2.51  z 12.33..25.68
  walls_west       rock       15129 triangles  x 5.10..18.84  y -0.16..2.45  z 16.34..29.42
  walls_southwest  rock       14918 triangles  x 6.74..23.67  y -0.16..2.30  z 31.54..44.06
  walls_south      rock       15467 triangles  x 29.10..44.52  y -0.16..2.38  z 29.91..44.07
  walls_east       rock       14410 triangles  x 37.18..54.06  y -0.16..2.63  z 16.54..28.71
  walls_last       rock       22226 triangles  x 36.56..53.78  y -0.16..3.50  z 3.75..15.78
  walls_c_west     rock        2310 triangles  x 16.87..21.51  y -0.16..2.34  z 19.54..25.43
  walls_c_down     rock        3539 triangles  x 9.98..16.44  y -0.16..2.15  z 28.06..33.54
  walls_c_far      rock        5200 triangles  x 21.78..31.13  y -0.16..2.17  z 34.75..40.65
  walls_c_south    rock        5128 triangles  x 33.21..39.65  y -0.16..2.18  z 24.34..31.84
  walls_c_east     rock        4363 triangles  x 30.40..39.15  y -0.16..2.32  z 19.54..25.40
  walls_c_last     rock        1676 triangles  x 42.11..48.19  y -0.16..1.56  z 14.48..18.41
  gate_left        rock       10499 triangles  x 42.93..44.07  y -0.09..1.53  z 14.99..15.87
  gate_right       rock       10500 triangles  x 46.33..47.47  y -0.09..1.53  z 14.99..15.87
  wall_face        rock        8999 triangles  x 43.97..46.43  y -0.03..1.76  z 6.02..6.61
  stones           rock       25632 triangles  x 6.70..52.45  y -0.15..0.48  z 5.86..43.61
  lava             lava       23551 triangles  x 7.98..51.64  y 0.01..2.13  z 5.43..42.35
  moss             moss       11400 triangles  x 18.03..35.77  y -0.09..0.27  z 13.97..25.37
  crystals         crystal    16896 triangles  x 13.91..51.72  y -0.04..0.78  z 6.06..36.95
hall.glb 236276 triangles, textures [(1024, 1024), (1024, 1024), (1024, 1024), (1024, 1024), (1024, 1024)] sha256 6163a2f287bce0e91029160381765be1d1891d4059d4a0dcea7aca767a6ab01c
  floor inside the plan 736.64 m2, plan 736.64 m2
  walls_start      reaches 0.13 m over the floor; hides at most 0.51 m of floor (at x 23.6 z 24.9, height 0.50)
  walls_west       reaches 0.12 m over the floor; hides at most 0.54 m of floor (at x 11.6 z 28.1, height 0.56)
  walls_southwest  reaches 0.12 m over the floor; hides at most 0.50 m of floor (at x 22.4 z 40.1, height 1.20)
  walls_south      reaches 0.13 m over the floor; hides at most 0.49 m of floor (at x 40.1 z 43.3, height 0.47)
  walls_east       reaches 0.12 m over the floor; hides at most 0.57 m of floor (at x 38.7 z 24.8, height 1.16)
  walls_last       reaches 0.26 m over the floor; hides at most 0.48 m of floor (at x 43.5 z 14.5, height 0.50)
  walls_c_west     reaches 0.06 m over the floor; hides at most 0.55 m of floor (at x 17.3 z 24.1, height 0.58)
  walls_c_down     reaches 0.10 m over the floor; hides at most 0.53 m of floor (at x 11.4 z 29.0, height 1.28)
  walls_c_far      reaches 0.13 m over the floor; hides at most 0.53 m of floor (at x 30.0 z 39.2, height 0.45)
  walls_c_south    reaches 0.06 m over the floor; hides at most 0.59 m of floor (at x 37.1 z 24.5, height 0.88)
  walls_c_east     reaches 0.14 m over the floor; hides at most 0.59 m of floor (at x 37.1 z 24.4, height 0.84)
  walls_c_last     reaches 0.04 m over the floor; hides at most 0.38 m of floor (at x 43.8 z 14.6, height 0.49)
  gate_left        reaches 0.07 m over the floor; hides at most 1.00 m of floor (at x 43.5 z 15.1, height 1.44)
  gate_right       reaches 0.07 m over the floor; hides at most 1.00 m of floor (at x 46.9 z 15.1, height 1.44)
  wall_face        reaches 0.21 m over the floor; hides at most 0.06 m of floor (at x 45.2 z 6.5, height 0.03)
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
6163a2f287bce0e91029160381765be1d1891d4059d4a0dcea7aca767a6ab01c  hall.glb  8376844 bytes
574153376b10d0168aa8b5fa8c5b0837ffd19dc6532db13e7da147c3c4017f56  lava.gdshader  2795 bytes
2d150b8396a17046fbb32a0455eccac92c8915cec720c31f0d6b9aeb3b6851bc  lights.json  3587 bytes
835312c32cfb2b8b4b402142c1a30d679d20c68c0602d342e55cadca7b337a7d  plan.png  678707 bytes
d37388ee32e98ff3ea7ebde03ca00675dbb9aede969ef90d7097d146ef125538  view_east.png  1071862 bytes
97d2f2c1dc76bad81ef4cba3f0817930b0afcd37e8d9d9e479ceb9c2377fadcb  view_entrance.png  1153298 bytes
00699afa503ca8d627f94816c0ccf9f0cbf9218df8df84b2d236b980acaef270  view_last.png  1252614 bytes
fe661e545e305d9221c78db248e6126f0c3225454580ea750267a0b92782ffb8  view_start.png  882552 bytes
```
