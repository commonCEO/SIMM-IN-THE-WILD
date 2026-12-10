"""ENV-005 P006 evidence helper: reruns the unchanged P005 builder with one added step that saves its paint inputs
(small AO, large AO and pointiness before and after P005's smoothing, the tip and normal terms, coverage, the composed
foliage colour) as <out_dir>/dbg.npz, so p006_band_check.py can show which input draws the bands at P005's tips.
build_pine_p005.py is read and patched in memory; the file and the P005 packet are not touched. The output directory
should be a scratch directory: the GLB it writes is P005 again.

  blender -t 1 -b --factory-startup --python-exit-code 1 -P p006_p005_paint_dump.py -- <scratch_out_dir>
"""
import os

src_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "build_pine_p005.py")
s = open(src_path).read()
a = "alb_lin, ao, ao_big, nobj, eh, pos = (dilate(x, COV, DIL) for x in (alb_lin, ao, ao_big, nobj, eh, pos))\n"
b = "paint = np.where(is_bark, bark, fol)\n"
assert s.count(a) == 1 and s.count(b) == 1
s = s.replace(a, a + '_raw = {"ao": ao.copy(), "ao_big": ao_big.copy(), "point": eh[..., 0].copy()}\n')
s = s.replace(b, '''np.savez_compressed(os.path.join(OUT, "dbg.npz"), ao_raw=_raw["ao"].astype(np.float16), ao_big_raw=_raw["ao_big"].astype(np.float16),
                    point_raw=_raw["point"].astype(np.float16), ao=ao.astype(np.float16), ao_big=ao_big.astype(np.float16),
                    point=point.astype(np.float16), tip=tip.astype(np.float16), cov=COV, pos=pos.astype(np.float16),
                    nz=nobj[..., 2].astype(np.float16), convex=convex.astype(np.float16), lit=lit[..., 0].astype(np.float16),
                    e=e[..., 0].astype(np.float16), fol=fol.astype(np.float16), is_bark=is_bark[..., 0])
''' + b)
exec(compile(s, src_path, "exec"), {"__name__": "__main__", "__file__": src_path})
