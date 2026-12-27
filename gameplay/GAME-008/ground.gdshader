shader_type spatial;
// Clearing floor: turf and trodden earth blended by a mask, worn slabs in the earth. No light is painted in: slabs, seams and the rough face of the stone bend the normal.
#include "res://turf.gdshaderinc"
uniform sampler2D soil : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D turf : source_color, filter_linear_mipmap_anisotropic, repeat_enable;      // the lawn. Alpha: height of the bare stone, the whole range is 24 mm (build_turf.py)
uniform sampler2D turf_n : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D sand : filter_linear, repeat_disable;       // how light the bare earth is, 1 = 170 of 255
uniform vec3 soil_tint = vec3(1.0);
uniform vec2 tile = vec2(0.4415, 0.69);         // size of a slab where the painting shows none
uniform vec4 seam_x[7];               // seams that run away from the viewer, as the painting has them: x at z = 0, change of x per metre of z, depth far away, depth near
uniform vec3 seam_z[7];               // seams from left to right: z, depth on the left, depth on the right
uniform vec2 seam_mid = vec2(-0.22, 0.25);      // z where the depth of the first ones changes, x where that of the others does
uniform float tile_line = 0.40;       // how dark a seam is
uniform float tile_tone = 0.075;       // how much one slab differs from the next
uniform float relief = 1.0;
uniform float turf_size = 0.28;       // repeats per metre
uniform float turf_relief = 0.24;     // how much the dabs of the turf picture bend the normal
varying vec3 wp;
varying float own;                     // 1 = the painted shade holds here
// measured in the painting
const float PIECE_X[72] = {0.43, 0.43, 0.29, 0.00, 1.00, 0.71, 0.00, 0.00, 0.27, 0.48, 0.27, 0.54, 1.00, 1.00, 0.27, 0.00, 0.18, 0.18, 0.24, 0.35, 0.47, 1.00, 0.90, 0.24, 0.40, 0.00, 0.00, 0.33, 0.50, 1.00, 0.00, 0.00, 0.00, 0.00, 0.00, 0.74, 1.00, 0.48, 0.00, 0.00, 0.06, 0.00, 0.94, 0.86, 0.78, 0.97, 1.00, 0.35, 0.05, 0.00, 0.57, 0.91, 1.00, 0.80, 0.56, 0.16, 0.00, 0.38, 0.00, 0.00, 0.00, 0.12, 0.00, 0.00, 0.38, 1.00, 0.88, 0.00, 0.38, 0.12, 0.00, 0.00};      // how deep each piece of a seam is, 1 = as deep as the seam gets: nine seams that run away from the viewer, eight rows of slabs each
const float PIECE_Z[80] = {0.00, 0.00, 0.00, 0.00, 0.00, 0.00, 0.00, 0.00, 0.00, 0.00, 0.00, 0.00, 0.00, 1.00, 1.00, 0.60, 0.60, 0.60, 0.84, 0.74, 0.00, 0.65, 1.00, 0.87, 0.76, 0.80, 0.80, 0.93, 0.29, 0.85, 0.00, 0.06, 1.00, 0.71, 0.31, 0.89, 0.54, 0.71, 0.24, 0.24, 1.00, 0.98, 0.99, 0.56, 0.33, 0.79, 0.92, 0.79, 0.00, 0.00, 0.24, 1.00, 1.00, 0.86, 0.76, 0.41, 0.62, 0.38, 0.23, 0.29, 0.00, 0.72, 0.92, 0.90, 0.58, 1.00, 0.89, 0.59, 0.38, 0.24, 0.00, 0.50, 0.50, 0.81, 0.83, 1.00, 0.83, 0.00, 0.00, 0.00};      // eight seams from left to right, ten columns of slabs each
const float SLAB[80] = {0.44, 0.21, -1.60, -0.83, 0.61, 0.22, 0.46, -0.64, -0.51, -0.65, -0.12, -0.74, 0.37, 0.63, -0.28, 0.00, 0.00, 1.15, 1.37, -0.82, 0.00, 0.40, 0.74, 0.00, -0.16, -0.65, -0.38, 1.22, 0.96, -0.03, -0.52, -0.12, 0.27, 0.00, -0.22, -0.60, -0.47, 0.27, 0.00, 0.00, -0.17, -0.15, -0.07, 0.00, -0.29, -0.40, 0.01, -0.24, -0.30, -0.97, 0.00, -0.03, 0.59, 0.40, -0.37, -0.20, 0.46, -0.27, -0.46, 0.98, 0.00, 0.40, 0.40, 0.52, 0.47, -0.14, 0.01, -0.11, -0.50, 0.10, -0.16, -0.16, 0.00, 0.20, 0.44, 0.41, -0.10, 0.58, 0.00, 0.00};      // how light each slab is beside its neighbours: eight rows, ten columns
// end of the tables
float stone(vec2 p) { return texture(turf, p * 0.28 + vec2(0.37, 0.11)).a; }
void vertex() { wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
void fragment() {
	vec4 mk = mask_at(wp.xz);
	float m = mk.r;
	float high = stone(wp.xz);
	float close = clamp(0.0092 / max(fwidth(wp.z), 1e-5), 0.45, 1.0);                      // far away the face of the stone looks smooth
	close *= close;
	vec3 s = texture(soil, wp.xz * 0.5).rgb * soil_tint;
	s *= pow(vec3(texture(sand, (wp.xz - mask_center) / mask_span + 0.5).r * 1.5), vec3(1.18, 1.0, 0.76));      // the painting keeps one hue in light and shade, and the film curve would not
	float calm = calm_at(wp.xz, mk);
	vec3 t = mix(texture(turf, wp.xz * turf_size).rgb, turf_mean, calm) * turf_tone(wp.xz, mk);
	vec2 w2 = wp.xz + 0.008 * (vec2(vn(wp.xz * 9.0), vn(wp.xz * 9.0 + 31.0)) - 0.5) + 0.006 * (vec2(vn(wp.xz * 31.0), vn(wp.xz * 31.0 + 13.0)) - 0.5) - vec2(0.003, 0.004);      // laid by hand: the seams are not quite straight
	vec2 id = vec2(0.0), sd = vec2(100.0), deep = vec2(0.0), at = vec2(0.0);             // number of the slab, metres to the nearest seam (with sign), its depth and its number
	vec2 half_ = smoothstep(vec2(-0.35), vec2(0.35), vec2(wp.z - seam_mid.x, wp.x - seam_mid.y));
	for (int i = 0; i < 7; i++) {
		vec2 d = w2 - vec2(seam_x[i].x + seam_x[i].y * w2.y, seam_z[i].x);
		id += step(vec2(0.0), d);
		if (abs(d.x) < abs(sd.x)) { sd.x = d.x; deep.x = mix(seam_x[i].z, seam_x[i].w, half_.x); at.x = float(i); }
		if (abs(d.y) < abs(sd.y)) { sd.y = d.y; deep.y = mix(seam_z[i].y, seam_z[i].z, half_.y); at.y = float(i); }
	}
	for (int k = 0; k < 2; k++) {                                                         // beyond the last measured seam the slabs go on evenly
		if ((id[k] < 0.5 || id[k] > 6.5) && abs(sd[k]) > 0.5 * tile[k]) {
			float n = round(sd[k] / tile[k]);
			id[k] += n;
			at[k] += n;
			sd[k] -= n * tile[k];
			deep[k] = 0.45;
		}
	}
	ivec2 slab = clamp(ivec2(id + 0.5), ivec2(0), ivec2(9, 7)), piece = ivec2(at + vec2(0.5, 1.5));
	deep.x *= piece.x > 8 || at.x < -0.5 ? 0.0 : PIECE_X[clamp(piece.x, 0, 8) * 8 + slab.y];
	deep.y *= piece.y > 7 || at.y < -1.5 ? 0.0 : PIECE_Z[clamp(piece.y, 0, 7) * 10 + slab.x];
	vec2 e = abs(sd);
	vec2 wear = vec2(vn(vec2(wp.z * 13.0, at.x * 7.3)), vn(vec2(wp.x * 13.0, at.y * 5.1 + 40.0)));      // along a seam: wide and open, or narrow and nearly filled up
	vec2 chip = 0.006 * smoothstep(0.060, 0.015, e.yx) * vn(wp.xz * 34.0) + 0.030 * (0.5 - high);       // broken corners and edges
	vec2 line = (1.0 - smoothstep(vec2(0.001, 0.002) + 0.006 * wear, vec2(0.013, 0.021) + 0.008 * wear, e - chip * vec2(1.0, 1.5))) * deep * mix(vec2(0.46, 0.52), vec2(0.96, 1.05), smoothstep(vec2(0.10), vec2(0.85), wear));
	float inside = smoothstep(0.22, 0.60, mk.g);
	s *= exp(-2.5 * tile_line * vec3(0.80, 0.56, 0.47) * max(line.x, line.y) * inside);      // the film curve weakens red most, so a grey seam needs a red-poor dye
	s *= pow(vec3(exp(tile_tone * SLAB[slab.y * 10 + slab.x] * inside)), vec3(1.18, 1.0, 0.76));
	s *= 1.0 + 0.10 * (vn(wp.xz * 1.7 + 5.0) - 0.5) + 0.22 * (high - 0.5) * relief * close;       // hollows and pits are darker
	s = mix(s * vec3(0.83, 0.85, 0.71), s, smoothstep(0.35, 0.95, mk.g));                 // damp and dark towards the grass
	vec4 sh = shade_at(wp.xz);
	own = sh.a;
	ALBEDO = mix(t, s, m) * mix(vec3(0.30, 0.27, 0.24), vec3(1.0), mk.a) * shade_dye(sh);
	vec2 slope = vec2(stone(wp.xz + vec2(0.004, 0.0)) - stone(wp.xz - vec2(0.004, 0.0)), stone(wp.xz + vec2(0.0, 0.006)) - stone(wp.xz - vec2(0.0, 0.006))) / vec2(0.008, 0.012) * 0.019 * relief * close;
	slope += sign(sd) * (1.0 - smoothstep(vec2(0.0), vec2(0.024), e)) * 0.14 * deep * inside * relief;      // the edges of the slabs are rounded off
	vec3 n = texture(turf_n, wp.xz * turf_size).xyz * 2.0 - 1.0;
	slope = mix(-n.xy * vec2(1.0, -1.0) * turf_relief * (1.0 - calm), slope, m);
	NORMAL = normalize((VIEW_MATRIX * vec4(-slope.x, 1.0, -slope.y, 0.0)).xyz);
	ROUGHNESS = 0.97;
	SPECULAR = 0.15;
}
void light() {                         // the usual light of a rough surface (Burley), only that a shadow does not count where the painted shade holds
	float nl = clamp(dot(NORMAL, LIGHT), 0.0, 1.0), nv = clamp(dot(NORMAL, VIEW), 0.0, 1.0), lh = clamp(dot(LIGHT, normalize(VIEW + LIGHT)), 0.0, 1.0);
	float f = 2.0 * lh * lh * ROUGHNESS - 0.5;
	float a = LIGHT_IS_DIRECTIONAL ? mix(ATTENUATION, 1.0, own) : ATTENUATION;
	DIFFUSE_LIGHT += LIGHT_COLOR / PI * nl * (1.0 + f * pow(1.0 - nv, 5.0)) * (1.0 + f * pow(1.0 - nl, 5.0)) * a;
}
