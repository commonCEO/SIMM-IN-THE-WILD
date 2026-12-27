shader_type spatial;
// The people light of the project (people.gdshader), with the mix of the hot and the cooled colours and the glow of Lavatron.
render_mode cull_back, diffuse_lambert;
uniform sampler2D hot : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D cold : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D glow : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform float cool = 0.0;                       // 0 hot, 1 cooled down
uniform float glow_power = 1.0;
uniform float wrap = 0.5;
uniform vec3 warm : source_color = vec3(1.0, 0.82, 0.69);
uniform vec3 key = vec3(-0.72, 0.55, 0.42);
uniform float edge = 0.55;
uniform float ambient = 0.6;
varying float up;
void vertex() { up = (MODEL_MATRIX * vec4(VERTEX, 1.0)).y; }
void fragment() {
	// cooling runs from the top to the feet and passes through dark crust, not through pink
	float k = smoothstep(0.0, 1.0, clamp(cool * 1.7 - 0.7 * (1.0 - clamp(up / 2.4, 0.0, 1.0)), 0.0, 1.0));
	vec3 warm_c = texture(hot, UV).rgb;
	vec3 cold_c = texture(cold, UV).rgb;
	vec3 c = k < 0.5 ? mix(warm_c, cold_c * 0.4, smoothstep(0.0, 0.5, k)) : mix(cold_c * 0.4, cold_c, smoothstep(0.5, 1.0, k));
	float f = 1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0);
	float away = smoothstep(0.55, -0.35, dot(NORMAL, normalize((VIEW_MATRIX * vec4(key, 0.0)).xyz)));
	ALBEDO = c * mix(vec3(1.0), vec3(0.50, 0.34, 0.27), smoothstep(0.30, 0.95, f) * away * edge);
	EMISSION = texture(glow, UV).rgb * glow_power * (1.0 - k);
	ROUGHNESS = 0.9;
	SPECULAR = 0.2;
	AO = ambient;
}
void light() {
	float w = clamp((dot(NORMAL, LIGHT) + wrap) / (1.0 + wrap), 0.0, 1.0);
	w = w * w * (3.0 - 2.0 * w);
	DIFFUSE_LIGHT += mix(warm, vec3(1.0), smoothstep(0.0, 0.7, w)) * w * LIGHT_COLOR * ATTENUATION / PI;
}
