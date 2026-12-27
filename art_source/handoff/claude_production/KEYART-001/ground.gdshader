shader_type spatial;
// Clearing floor: turf and trodden earth blended by a mask, worn slabs in the earth. No light is painted in: slabs, seams and small bumps bend the normal.
#include "res://turf.gdshaderinc"
uniform sampler2D soil : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D turf : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D turf_n : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D sand : filter_linear, repeat_disable;       // how light the bare earth is, 1 = 170 of 255
uniform vec3 soil_tint = vec3(1.0);
uniform vec2 tile = vec2(0.425, 0.69);
uniform vec2 tile_at = vec2(0.115, -0.055);
uniform float tile_line = 0.40;       // how dark a seam is
uniform float tile_tone = 0.075;       // how much one slab differs from the next
uniform float relief = 1.0;
uniform float turf_size = 0.56;       // repeats per metre
uniform float turf_relief = 0.24;     // how much the dabs of the turf picture bend the normal
varying vec3 wp;
float bumps(vec2 p) { return 0.55 * vn(p * 11.0) + 0.30 * vn(p * 23.0 + 7.0) + 0.15 * vn(p * 47.0 + 3.0); }
void vertex() { wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
void fragment() {
	vec4 mk = mask_at(wp.xz);
	float m = mk.r;
	vec3 s = texture(soil, wp.xz * 0.5).rgb * soil_tint;
	s *= pow(vec3(texture(sand, (wp.xz - mask_center) / mask_span + 0.5).r * 1.5), vec3(1.18, 1.0, 0.76));      // the painting keeps one hue in light and shade, and the film curve would not
	vec3 t = texture(turf, wp.xz * turf_size).rgb * turf_tone(wp.xz, mk);
	vec2 w2 = wp.xz + 0.006 * (vec2(vn(wp.xz * 9.0), vn(wp.xz * 9.0 + 31.0)) - 0.5);      // laid by hand: slabs of uneven width, seams a little worn
	w2 += 0.075 * (vec2(vn(vec2(wp.x * 1.3, 4.0)), vn(vec2(9.0, wp.z * 0.9))) - 0.5);
	vec2 q = (w2 - tile_at) / tile;
	vec2 id = floor(q), f = fract(q) - 0.5;
	vec2 px = fwidth(wp.xz);
	vec2 e = (0.5 - abs(f)) * tile;                  // metres to the nearest seam on either axis
	float worn = mix(0.35, 1.0, smoothstep(0.30, 0.62, vn(wp.xz * 3.1 + 11.0)));          // here and there a seam has filled up
	vec2 aa = max(vec2(0.0045), px);
	vec2 line = 1.0 - smoothstep(vec2(0.0020), vec2(0.0060) + aa * 1.6, e);
	line *= vec2(0.72 + 0.28 * cos(2.0944 * (floor(q.x + 0.5) - 2.0)), 0.88);      // every third seam away from the viewer is a deep one, the others are half filled
	float inside = smoothstep(0.30, 0.72, mk.g) * worn;
	float seam = max(line.x, line.y) * inside;
	s *= mix(vec3(1.0), vec3(0.60, 0.54, 0.46), tile_line * 2.0 * seam);
	s *= 1.0 + tile_tone * (h2(id + 3.0) - 0.5) * 2.0 * inside + 0.10 * (vn(wp.xz * 1.7 + 5.0) - 0.5);
	s = mix(s * vec3(0.83, 0.85, 0.71), s, smoothstep(0.35, 0.95, mk.g));                 // damp and dark towards the grass
	ALBEDO = mix(t, s, m) * mix(vec3(0.30, 0.27, 0.24), vec3(1.0), mk.a);
	float d = max(0.006, max(px.x, px.y));
	vec2 slope = vec2(bumps(wp.xz + vec2(d, 0.0)) - bumps(wp.xz - vec2(d, 0.0)), bumps(wp.xz + vec2(0.0, d)) - bumps(wp.xz - vec2(0.0, d))) / (2.0 * d) * 0.010 * relief;
	slope -= sign(f) * (1.0 - smoothstep(vec2(0.0), vec2(0.024), e)) * 0.30 * inside * relief;      // the edges of the slabs are rounded off
	vec3 n = texture(turf_n, wp.xz * turf_size).xyz * 2.0 - 1.0;
	slope = mix(-n.xy * vec2(1.0, -1.0) * turf_relief, slope, m);
	NORMAL = normalize((VIEW_MATRIX * vec4(-slope.x, 1.0, -slope.y, 0.0)).xyz);
	ROUGHNESS = 0.97;
	SPECULAR = 0.15;
}
