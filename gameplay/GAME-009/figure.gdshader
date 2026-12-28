shader_type spatial;
// A boss: its painting and the one of the friend mixed, its glow, and the soft light of people.gdshader.
render_mode cull_back, diffuse_lambert;
uniform sampler2D hot : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D cold : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D glow : source_color, filter_linear_mipmap, repeat_disable;
uniform float cool : hint_range(0.0, 1.0) = 0.0;      // 0 boss, 1 friend
uniform float crust : hint_range(0.0, 1.0) = 1.0;     // 1: the colours change through a dark crust
uniform float tall = 2.4;                              // metres
uniform float heat = 0.6;                              // how strongly the cracks glow
uniform float touched : hint_range(0.0, 1.0) = 0.0;    // just knocked: a short lighter moment, never white: three knocks a second would flicker
uniform float wrap = 0.5;
uniform vec3 warm : source_color = vec3(1.0, 0.84, 0.72);
varying float up;
void vertex() { up = (MODEL_MATRIX * vec4(VERTEX, 1.0)).y; }
void fragment() {
	// Cooling runs from the head down to the feet and passes through a dark crust: a straight mix of red and blue-grey is pink halfway.
	float k = smoothstep(0.0, 1.0, clamp(cool * 1.7 - 0.7 * (1.0 - clamp(up / tall, 0.0, 1.0)), 0.0, 1.0));
	vec3 h = texture(hot, UV).rgb;
	vec3 s = texture(cold, UV).rgb;
	float dark = mix(1.0, 0.4, crust);
	vec3 c = k < 0.5 ? mix(h, s * dark, smoothstep(0.0, 0.5, k)) : mix(s * dark, s, smoothstep(0.5, 1.0, k));
	ALBEDO = mix(c, vec3(1.0, 0.93, 0.80), touched * 0.1);
	EMISSION = texture(glow, UV).rgb * heat * (1.0 - k);
	ROUGHNESS = 0.8;
	SPECULAR = 0.15;
	AO = 0.75;
}
void light() {
	float w = clamp((dot(NORMAL, LIGHT) + wrap) / (1.0 + wrap), 0.0, 1.0);
	w = w * w * (3.0 - 2.0 * w);
	DIFFUSE_LIGHT += mix(warm, vec3(1.0), smoothstep(0.0, 0.7, w)) * w * LIGHT_COLOR * ATTENUATION / PI;
}
