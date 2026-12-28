# Crystal hall of Kristallkuningas and the mouth of the forest mine

Build: `python3 build_king_hall.py` (about 80 s; `--fast` = coarse draft that stays in `work/`; `--hold` = full quality, also stays in `work/`; `hall` or `entrance` builds one of them), then `python3 notes.py`.
Pictures: `./shot.sh <folder> --src=../out --jobs=still,still_n,still_s,still_w,still_e,still_sw,still_se,last,start,east,entrance,plan,door,cor,west,southwest,south [--mark=1] [--at=x,z] [--clip=idle --t=0.5] [--cool=1] [--face=eyes_open:brows_grumpy:mouth_jagged]`.
The test scene reads the king with his three pictures from `../kristallkuningas/out/` and uses copies of `mark.gdshader` (the marks of the game) and `king.gdshader`.
Sources: `plan.py` (plan, distances, veins), `paint.py` (textures), `build_king_hall.py` (meshes, lights), `check.py` (measures the files), `clay.py`, `clay_blender.py` (copies of the project tools), `godot/` (test scene).

## Parts
- hall_king.glb, root `hall`, same plan, origin and axes as hall.glb: `floor_last`, `floor_start`, `floor_east`, `floor_far` (material `floor`); `walls_<room or corridor>`, `gate_left`, `gate_right`, `wall_face`, `stones`, `iron`, `under` (material `rock`; `under` = one dark sheet 0.66 m below the floor, 2 triangles, so that no edge of the rock and no empty background shows); `moss` (also the ferns); `crystals` (curtains, beds, wall groups, the small ones on the gate faces; material `crystal`); `timber` (material `wood`); `lamp` (material `lamp`).
- entrance_king.glb, root `entrance`, same origin as entrance.glb: `ground` (`floor`), `slope`, `stones` (`rock`), `moss`, `pines` (`moss`), `crystals`, `timber` (`wood`).
- There is no material `lava` and no shader. `crystal` and `lamp` shine a little through the emission picture in the file. `moss` is two sided.
- The four old lava pools (tiles 11,25 / 13,44 / 41,42 / 51,9) are crystal beds of the same size with a stone rim: light blue, lilac and grey, nothing warm.
- Painted in the floor: light blue veins (8 places), 26 lilac inlays in the rim of the round place, warm earth in the first room that fades out in both corridors.
- lights_king.json (`scene`) and env_king.json (keys) use the file names `hall_king` and `entrance_king`. `kind`: crystal, exit, lamp.
- Hall light: {"back": "141518", "ambient": 0.55, "ambient_color": "b2b2cc", "exposure": 1.0, "glow": 0.55, "contrast": 1.05, "saturation": 1.08, "fog": 0.0, "sun": "fff0e2", "sun_energy": 1.75, "elev": 50.0, "yaw": -104.0, "shadow": 0.62, "blur": 3.2, "spec": 0.05, "shadow_far": 40.0, "fill": "e4e4ff", "fill_energy": 0.35, "face_energy": 1.0, "face": "ffe6c4", "bounce_energy": 0.45, "bounce": "e0b8a0", "light_specular": 0.1, "light_attenuation": 1.1, "light_scale": 1.0}
- Entrance light: {"back": "14160f", "ambient": 0.42, "ambient_color": "", "exposure": 1.0, "glow": 0.55, "contrast": 1.06, "saturation": 1.06, "fog": 0.0, "sun": "ffdfae", "sun_energy": 2.5, "elev": 47.0, "yaw": -122.0, "shadow": 0.68, "blur": 2.2, "spec": 0.12, "shadow_far": 40.0, "fill": "ffe2c0", "fill_energy": 0.65, "face_energy": 1.8, "face": "fff0cc", "bounce_energy": 0.62, "bounce": "ffd9c4", "light_specular": 0.1, "light_attenuation": 1.1, "light_scale": 1.0}

## The still camera in the last hall
The jobs `still...` draw what the game shows there: aimed at tile 56.5, 13.0, 0.45 m higher as in `stage.gd`, size 8.0, Simm in the middle or at an edge. Round this hall the rock stays light for 2.8 m and sinks into the dark only outside the window.

## On the floor
- The cart track (x 21.9 to 23.1, z 15.5 to 19.9, first room, along the west wall) lies flat, up to 0.09 m high, on ground where Simm may walk: the feet sink into it.
- Timber, crystals, moss and ferns at the walls lean over the edge of the floor by the lengths below; nobody bumps into them.

## Measured
```
  floor_last       floor       1536 triangles  x 38.80..51.60  y 0.00..0.00  z 6.00..18.00
  floor_start      floor       1720 triangles  x 21.20..38.80  y 0.00..0.00  z 14.00..26.00
  floor_east       floor       2080 triangles  x 17.20..52.40  y 0.00..0.00  z 18.00..31.60
  floor_far        floor       5464 triangles  x 6.80..42.80  y 0.00..0.00  z 18.00..43.60
  walls_start      rock       12253 triangles  x 19.30..32.72  y -0.72..2.56  z 12.10..25.88
  walls_west       rock       13313 triangles  x 4.89..19.09  y -0.80..2.52  z 16.10..29.63
  walls_southwest  rock       13258 triangles  x 6.46..23.82  y -0.74..2.37  z 31.30..44.29
  walls_south      rock       13644 triangles  x 28.94..44.67  y -0.77..2.54  z 29.72..44.29
  walls_east       rock       12363 triangles  x 36.05..54.69  y -0.72..2.89  z 15.64..29.00
  walls_last       rock       24315 triangles  x 35.36..55.04  y -0.77..3.51  z 2.80..16.50
  walls_c_west     rock        1878 triangles  x 16.71..21.59  y -0.72..2.25  z 19.32..25.74
  walls_c_down     rock        2984 triangles  x 9.77..16.65  y -0.72..2.18  z 28.01..33.64
  walls_c_far      rock        4229 triangles  x 21.55..31.23  y -0.72..2.18  z 34.58..40.91
  walls_c_south    rock        4430 triangles  x 32.93..39.73  y -0.72..2.34  z 24.33..32.04
  walls_c_east     rock        3550 triangles  x 30.41..39.12  y -0.72..2.35  z 19.34..25.74
  walls_c_last     rock        1501 triangles  x 42.02..48.37  y -0.72..1.75  z 14.41..18.47
  under            rock           2 triangles  x -30.00..90.00  y -0.66..-0.66  z -30.00..80.00
  gate_left        rock       10499 triangles  x 42.93..44.07  y -0.09..1.53  z 14.98..15.87
  gate_right       rock       10500 triangles  x 46.33..47.47  y -0.09..1.53  z 14.98..15.87
  wall_face        rock        9000 triangles  x 43.97..46.43  y -0.04..1.76  z 6.02..6.61
  stones           rock       39016 triangles  x 6.73..52.51  y -0.16..0.50  z 5.84..43.62
  moss             moss       18635 triangles  x 17.98..35.74  y -0.08..0.45  z 13.94..25.42
  crystals         crystal    28392 triangles  x 7.10..52.13  y -0.05..2.16  z 5.85..37.00
  timber           wood       10400 triangles  x 17.35..36.05  y -0.10..1.99  z 14.13..21.71
  iron             rock        2152 triangles  x 22.21..30.38  y 0.02..1.74  z 15.50..21.56
  lamp             lamp         288 triangles  x 30.14..30.34  y 1.21..1.48  z 21.32..21.52
hall_king.glb 247402 triangles, textures [(1024, 1024), (1024, 1024), (1024, 1024), (1024, 1024), (1024, 1024)] sha256 a7a8639425f079e4eaa6e042bc21535bff5457f49d88dd2ad5cc5f3aab7af59e
  floor inside the plan 736.64 m2, plan 736.64 m2
  walls_start      reaches 0.16 m over the floor; hides at most 0.39 m of floor (at x 29.8 z 24.8, height 0.35)
  walls_west       reaches 0.14 m over the floor; hides at most 0.44 m of floor (at x 10.8 z 28.0, height 0.40)
  walls_southwest  reaches 0.15 m over the floor; hides at most 0.42 m of floor (at x 20.1 z 43.3, height 0.40)
  walls_south      reaches 0.13 m over the floor; hides at most 0.41 m of floor (at x 30.1 z 40.8, height 1.71)
  walls_east       reaches 0.12 m over the floor; hides at most 0.42 m of floor (at x 49.9 z 27.2, height 0.37)
  walls_last       reaches 0.16 m over the floor; hides at most 0.42 m of floor (at x 39.7 z 14.4, height 0.37)
  walls_c_west     reaches 0.09 m over the floor; hides at most 0.34 m of floor (at x 17.2 z 24.4, height 0.64)
  walls_c_down     reaches 0.13 m over the floor; hides at most 0.48 m of floor (at x 10.9 z 29.4, height 1.61)
  walls_c_far      reaches 0.10 m over the floor; hides at most 0.42 m of floor (at x 29.8 z 39.3, height 0.41)
  walls_c_south    reaches 0.13 m over the floor; hides at most 0.45 m of floor (at x 35.4 z 24.4, height 0.72)
  walls_c_east     reaches 0.15 m over the floor; hides at most 0.45 m of floor (at x 35.4 z 24.4, height 0.72)
  walls_c_last     reaches 0.13 m over the floor; hides at most 0.19 m of floor (at x 43.8 z 14.6, height 0.34)
  under            reaches 0.00 m over the floor; hides at most 0.00 m of floor (at x 10.0 z 43.3, height -0.66)
  gate_left        reaches 0.07 m over the floor; hides at most 1.00 m of floor (at x 43.5 z 15.1, height 1.44)
  gate_right       reaches 0.07 m over the floor; hides at most 1.00 m of floor (at x 46.9 z 15.1, height 1.44)
  wall_face        reaches 0.21 m over the floor; hides at most 0.06 m of floor (at x 45.1 z 6.5, height 0.03)
  stones           reaches 2.22 m over the floor; hides at most 2.19 m of floor (at x 33.4 z 34.3, height 0.07)
  moss             reaches 0.37 m over the floor; hides at most 0.53 m of floor (at x 29.2 z 24.6, height 0.26)
  crystals         reaches 2.02 m over the floor; hides at most 1.98 m of floor (at x 9.2 z 20.4, height 0.03)
  iron             reaches 1.19 m over the floor; hides at most 1.19 m of floor (at x 22.8 z 16.3, height 0.06)
  ground           floor          2 triangles  x -9.60..9.60  y 0.00..0.00  z -3.40..9.60
  slope            rock       12199 triangles  x -9.56..9.56  y -0.11..5.31  z -3.54..0.86
  stones           rock       11136 triangles  x -8.27..8.52  y -0.24..0.71  z -0.18..8.13
  moss             moss       18405 triangles  x -8.69..8.62  y -0.14..0.76  z -0.28..8.21
  crystals         crystal     3960 triangles  x -3.41..3.47  y -0.03..0.62  z 0.05..0.53
  timber           wood        4907 triangles  x -5.82..5.79  y -0.12..2.62  z -1.53..1.18
  pines            moss        9200 triangles  x -6.98..6.82  y 0.14..2.70  z -0.58..2.34
entrance_king.glb 59809 triangles, textures [(1024, 1024), (1024, 1024)] sha256 b7d657f9aeec47627b88405a5bfe0241a3f197aa7f9ce70c436a836d06022438
lights hall 23 entrance 2 most in one screen of 12.8 x 12.5 m: (6, np.float64(46.2), np.float64(13.2))
```

## sha256 of out/
```
b7d657f9aeec47627b88405a5bfe0241a3f197aa7f9ce70c436a836d06022438  entrance_king.glb
83e16f8ec41440239a0014de02093afba5c4834b0867855d364a88a964201daa  env_king.json
a7a8639425f079e4eaa6e042bc21535bff5457f49d88dd2ad5cc5f3aab7af59e  hall_king.glb
1ba2a6ceb4ca6f9f251a9b7636d49fe1b7ebdd5c81012f1b42518b7766133c6e  lights_king.json
62e64064d573e519218008243090aa9ceb868c865d00604268fe26a9487c0c50  view_entrance_king.png
0e7bd61539943af129e42c4002f5fef54253007cc6e2780c8c2c19df27a77436  view_last_king.png
7c79e0e1b36e4ad8afc8e7d24d3315dc187682f1fd98f8fa9797e857f7f3fa16  view_start_king.png
```
