shader_type spatial;
// Clearing floor: turf and trodden earth blended by a mask, faint laid tiles in the earth.
uniform sampler2D mask : filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D soil : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D soil_n : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D turf : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D turf_n : hint_normal, filter_linear_mipmap_anisotropic, repeat_enable;
uniform vec2 mask_center;
uniform float mask_span = 16.0;
uniform vec3 soil_tint = vec3(1.0);
uniform vec3 turf_tint = vec3(1.0);
uniform vec2 tile = vec2(0.425, 0.69);
uniform vec2 tile_at = vec2(0.115, -0.055);
uniform float tile_line = 0.50;
uniform float tile_tone = 0.07;
varying vec3 wp;
float h2(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
void vertex() { wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
void fragment() {
	vec4 mk = texture(mask, (wp.xz - mask_center) / mask_span + 0.5);      // earth, soft earth, how light the turf is, contact shade
	float m = mk.r;
	vec3 s = texture(soil, wp.xz * 0.5).rgb * soil_tint;
	vec3 t = texture(turf, wp.xz * 0.5).rgb * turf_tint;
	t *= mix(0.34, 1.42, mk.b) * mix(vec3(0.90, 1.02, 1.14), vec3(1.0), smoothstep(0.0, 0.55, mk.b));      // grass in the shade is cooler
	vec2 q = (wp.xz - tile_at) / tile;
	vec2 id = floor(q);
	vec2 f = abs(fract(q) - 0.5);
	vec2 px = fwidth(q);
	vec2 e = (0.5 - f) * tile;                       // metres to the nearest seam
	float w = 0.0022 + 0.0022 * h2(id);
	float aa = max(0.0055, 0.8 * max(px.x * tile.x, px.y * tile.y));   // never thinner than a pixel
	float seam = 1.0 - smoothstep(w, w + aa, min(e.x, e.y));
	float inside = smoothstep(0.75, 1.0, mk.g);
	s *= 1.0 - tile_line * seam * inside;
	s *= 1.0 + tile_tone * (h2(id + 3.0) - 0.5) * 2.0 * inside;
	s = mix(s * vec3(0.86, 0.84, 0.72), s, smoothstep(0.45, 1.0, mk.g));
	ALBEDO = mix(t, s, m) * mix(vec3(0.30, 0.27, 0.24), vec3(1.0), mk.a);
	NORMAL_MAP = mix(texture(turf_n, wp.xz * 0.5).rgb, texture(soil_n, wp.xz * 0.5).rgb, m);
	NORMAL_MAP_DEPTH = 0.7;
	ROUGHNESS = 0.97;
	SPECULAR = 0.15;
}
