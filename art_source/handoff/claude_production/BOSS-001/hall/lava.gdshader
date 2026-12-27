// Calm flowing lava for every surface whose material is called "lava": pools, falls and floor cracks.
// Unshaded; the light of the lava is in the colour itself (values above 1 glow through the glow of the environment).
// cool: 0 = warm lava, 1 = grey blue stone. The game moves it slowly when Lavatron has cooled down.
shader_type spatial;
render_mode unshaded, cull_back, shadows_disabled;

uniform vec3 deep : source_color = vec3(0.62, 0.13, 0.03);
uniform vec3 mid : source_color = vec3(0.95, 0.33, 0.05);
uniform vec3 hot : source_color = vec3(1.0, 0.52, 0.13);
uniform vec3 stone_dark : source_color = vec3(0.36, 0.37, 0.40);
uniform vec3 stone_light : source_color = vec3(0.54, 0.55, 0.58);
uniform float cool : hint_range(0.0, 1.0) = 0.0;
uniform float speed : hint_range(0.0, 2.0) = 1.0;
uniform float glow : hint_range(0.0, 4.0) = 1.35;

varying vec3 wp;
varying float steep;

void vertex() {
	wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	vec3 n = normalize(MODEL_NORMAL_MATRIX * NORMAL);
	steep = smoothstep(0.75, 0.35, n.y);
}

float hash(vec2 p) {
	p = fract(p * vec2(123.34, 345.45));
	p += dot(p, p + 34.345);
	return fract(p.x * p.y);
}

float soft(vec2 p) {
	vec2 i = floor(p), f = fract(p);
	f = f * f * f * (f * (f * 6.0 - 15.0) + 10.0);
	return mix(mix(hash(i), hash(i + vec2(1.0, 0.0)), f.x), mix(hash(i + vec2(0.0, 1.0)), hash(i + vec2(1.0, 1.0)), f.x), f.y);
}

void fragment() {
	float t = TIME * speed * (1.0 - cool);
	// level lava drifts and turns slowly, hanging lava runs down in long soft folds
	vec2 a = wp.xz * 2.6 + vec2(0.05, 0.08) * t;
	a += 0.55 * vec2(soft(a * 0.8 + 0.06 * t), soft(a * 0.8 + 7.3 - 0.05 * t));
	float hang = clamp(-UV.y - 40.0, 0.0, 1.0);         // the falls carry places below -40: a calm, darker curtain; the pool keeps its light
	vec2 b = vec2(wp.x * 4.6 + 0.4 * soft(vec2(wp.x * 2.0, wp.y * 1.2 + 0.18 * t)), (wp.y + wp.z * 0.4) * 1.1 + 0.26 * t);
	float la = soft(a) * 0.45 + soft(mat2(vec2(0.80, 0.60), vec2(-0.60, 0.80)) * a * 1.35 + 3.1) * 0.35 + soft(mat2(vec2(0.54, -0.84), vec2(0.84, 0.54)) * a * 2.3 + 9.2) * 0.20;
	float lb = soft(b) * 0.70 + soft(b * vec2(1.9, 1.7) + 5.7) * 0.30;
	float v = mix(la, lb, steep);
	vec3 c = mix(deep, mid, smoothstep(0.18, 0.46, v));
	float thin = step(20.0, UV.y);                      // floor cracks: darker and redder than the yellow markings of the game
	c = mix(c, hot, smoothstep(0.52, 0.85, v) * (0.85 - 0.75 * thin));
	c = mix(c, mix(c, mid * 0.82, 0.45), hang);
	c *= mix(1.0, 0.66, thin) * mix(1.0, 0.72, hang) * glow * (0.96 + 0.04 * sin(TIME * 0.8 + wp.x));
	vec3 s = mix(stone_dark, stone_light, smoothstep(0.25, 0.75, v)) * 0.75;
	vec3 o = mix(c, s, smoothstep(0.0, 1.0, clamp(cool * 1.6 - v * 0.6, 0.0, 1.0)));
	ALBEDO = o;
	EMISSION = o;
	ROUGHNESS = 1.0;
	SPECULAR = 0.0;
}
