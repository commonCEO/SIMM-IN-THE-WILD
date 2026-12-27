shader_type spatial;
// Clearing floor: turf and trodden earth blended by a mask, worn slabs in the earth. No light is painted in: slabs, seams and small bumps bend the normal.
#include "res://turf.gdshaderinc"
uniform sampler2D soil : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D turf : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D turf_n : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D sand : filter_linear, repeat_disable;       // how light the bare earth is, 1 = 170 of 255
uniform vec3 soil_tint = vec3(1.0);
uniform vec2 tile = vec2(0.425, 0.69);          // size of a slab where the painting shows none
uniform vec4 seam_x[7];               // seams that run away from the viewer, as the painting has them: x at z = 0, change of x per metre of z, depth far away, depth near
uniform vec3 seam_z[7];               // seams from left to right: z, depth on the left, depth on the right
uniform vec2 seam_mid = vec2(-0.22, 0.25);      // z where the depth of the first ones changes, x where that of the others does
uniform float tile_line = 0.40;       // how dark a seam is
uniform float tile_tone = 0.075;       // how much one slab differs from the next
uniform float relief = 1.0;
uniform float turf_size = 0.56;       // repeats per metre
uniform float turf_relief = 0.24;     // how much the dabs of the turf picture bend the normal
varying vec3 wp;
varying float own;                     // 1 = the painted shade holds here
float bumps(vec2 p) { return 0.55 * vn(p * 11.0) + 0.30 * vn(p * 23.0 + 7.0) + 0.15 * vn(p * 47.0 + 3.0); }
void vertex() { wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
void fragment() {
	vec4 mk = mask_at(wp.xz);
	float m = mk.r;
	vec3 s = texture(soil, wp.xz * 0.5).rgb * soil_tint;
	s *= pow(vec3(texture(sand, (wp.xz - mask_center) / mask_span + 0.5).r * 1.5), vec3(1.18, 1.0, 0.76));      // the painting keeps one hue in light and shade, and the film curve would not
	float calm = hue_at(wp.xz).g;
	vec3 t = mix(texture(turf, wp.xz * turf_size).rgb, turf_mean, calm) * turf_tone(wp.xz, mk);
	vec2 w2 = wp.xz + 0.006 * (vec2(vn(wp.xz * 9.0), vn(wp.xz * 9.0 + 31.0)) - 0.5);      // laid by hand: the seams are not quite straight
	vec2 id = vec2(0.0), sd = vec2(100.0), deep = vec2(0.0);                             // number of the slab, metres to the nearest seam (with sign), its depth
	vec2 half_ = smoothstep(vec2(-0.35), vec2(0.35), vec2(wp.z - seam_mid.x, wp.x - seam_mid.y));
	for (int i = 0; i < 7; i++) {
		vec2 d = w2 - vec2(seam_x[i].x + seam_x[i].y * w2.y, seam_z[i].x);
		id += step(vec2(0.0), d);
		if (abs(d.x) < abs(sd.x)) { sd.x = d.x; deep.x = mix(seam_x[i].z, seam_x[i].w, half_.x); }
		if (abs(d.y) < abs(sd.y)) { sd.y = d.y; deep.y = mix(seam_z[i].y, seam_z[i].z, half_.y); }
	}
	for (int k = 0; k < 2; k++) {                                                         // beyond the last measured seam the slabs go on evenly
		if ((id[k] < 0.5 || id[k] > 6.5) && abs(sd[k]) > 0.5 * tile[k]) {
			float n = round(sd[k] / tile[k]);
			id[k] += n;
			sd[k] -= n * tile[k];
			deep[k] = 0.40 + 0.20 * cos(2.0944 * n);
		}
	}
	vec2 px = fwidth(wp.xz), e = abs(sd);
	float worn = mix(0.70, 1.0, smoothstep(0.30, 0.62, vn(wp.xz * 3.1 + 11.0)));          // here and there a seam has filled up
	vec2 line = (1.0 - smoothstep(vec2(0.003, 0.004), vec2(0.018, 0.027), e)) * deep;
	float inside = smoothstep(0.30, 0.72, mk.g) * worn;
	s *= exp(-2.5 * tile_line * vec3(0.80, 0.56, 0.47) * max(line.x, line.y) * inside);      // the film curve weakens red most, so a grey seam needs a red-poor dye
	s *= 1.0 + tile_tone * (h2(id + 3.0) - 0.5) * 2.0 * inside + 0.10 * (vn(wp.xz * 1.7 + 5.0) - 0.5);
	s = mix(s * vec3(0.83, 0.85, 0.71), s, smoothstep(0.35, 0.95, mk.g));                 // damp and dark towards the grass
	vec4 sh = shade_at(wp.xz);
	own = sh.a;
	ALBEDO = mix(t, s, m) * mix(vec3(0.30, 0.27, 0.24), vec3(1.0), mk.a) * shade_dye(sh);
	float d = max(0.006, max(px.x, px.y));
	vec2 slope = vec2(bumps(wp.xz + vec2(d, 0.0)) - bumps(wp.xz - vec2(d, 0.0)), bumps(wp.xz + vec2(0.0, d)) - bumps(wp.xz - vec2(0.0, d))) / (2.0 * d) * 0.010 * relief;
	slope += sign(sd) * (1.0 - smoothstep(vec2(0.0), vec2(0.024), e)) * 0.12 * deep * inside * relief;      // the edges of the slabs are rounded off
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
