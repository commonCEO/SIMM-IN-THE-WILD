shader_type spatial;
// Lavatron: the hot and the cooled down painting mixed, the glow of the cracks, and the soft light of people.gdshader.
render_mode cull_back, diffuse_lambert;
uniform sampler2D hot : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D cold : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D glow : source_color, filter_linear_mipmap, repeat_disable;
uniform float cool : hint_range(0.0, 1.0) = 0.0;      // 0 lava, 1 stone
uniform float heat = 0.6;                              // how strongly the cracks glow
uniform float touched : hint_range(0.0, 1.0) = 0.0;    // just knocked: a short pale moment
uniform float wrap = 0.5;
uniform vec3 warm : source_color = vec3(1.0, 0.84, 0.72);
void fragment() {
	vec3 c = mix(texture(hot, UV).rgb, texture(cold, UV).rgb, cool);
	ALBEDO = mix(c, vec3(1.0, 0.93, 0.80), touched * 0.28);
	EMISSION = texture(glow, UV).rgb * heat * (1.0 - cool);
	ROUGHNESS = 0.8;
	SPECULAR = 0.15;
	AO = 0.75;
}
void light() {
	float w = clamp((dot(NORMAL, LIGHT) + wrap) / (1.0 + wrap), 0.0, 1.0);
	w = w * w * (3.0 - 2.0 * w);
	DIFFUSE_LIGHT += mix(warm, vec3(1.0), smoothstep(0.0, 0.7, w)) * w * LIGHT_COLOR * ATTENUATION / PI;
}
