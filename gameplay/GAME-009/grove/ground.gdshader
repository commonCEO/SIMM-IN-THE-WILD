shader_type spatial;
// Clearing floor: turf and trodden earth blended by a mask, as in GAME-008 but without its slabs.
#include "res://grove/turf.gdshaderinc"
uniform sampler2D soil : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D turf : source_color, filter_linear_mipmap_anisotropic, repeat_enable;      // the lawn. Alpha: height of the bare stone, the whole range is 24 mm (build_turf.py)
uniform sampler2D turf_n : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D sand : filter_linear, repeat_disable;       // how light the bare earth is, 1 = 170 of 255
uniform vec3 soil_tint = vec3(1.0);
uniform float relief = 1.0;
uniform float turf_size = 0.28;       // repeats per metre
uniform float turf_relief = 0.24;     // how much the dabs of the turf picture bend the normal
varying vec3 wp;
varying float own;                     // 1 = the painted shade holds here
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
	s *= 1.0 + 0.10 * (vn(wp.xz * 1.7 + 5.0) - 0.5) + 0.22 * (high - 0.5) * relief * close;       // hollows and pits are darker
	s = mix(s * vec3(0.83, 0.85, 0.71), s, smoothstep(0.35, 0.95, mk.g));                 // damp and dark towards the grass
	vec4 sh = shade_at(wp.xz);
	own = sh.a;
	ALBEDO = mix(t, s, m) * mix(vec3(0.30, 0.27, 0.24), vec3(1.0), mk.a) * shade_dye(sh);
	vec2 slope = vec2(stone(wp.xz + vec2(0.004, 0.0)) - stone(wp.xz - vec2(0.004, 0.0)), stone(wp.xz + vec2(0.0, 0.006)) - stone(wp.xz - vec2(0.0, 0.006))) / vec2(0.008, 0.012) * 0.019 * relief * close;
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
