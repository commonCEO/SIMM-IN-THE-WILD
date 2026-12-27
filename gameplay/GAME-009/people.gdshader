shader_type spatial;
// Painted light on people: the shade turns warm instead of grey, the border of the light is soft, and edges that look away
// from the main light sink into a deeper tone. Everything else is the model's own painted texture.
render_mode cull_back, diffuse_lambert;
uniform sampler2D paint : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform float wrap = 0.5;                       // how far the light reaches round a form
uniform vec3 warm : source_color = vec3(1.0, 0.82, 0.69);
uniform vec3 key = vec3(-0.72, 0.55, 0.42);      // where the main light comes from, in the world
uniform float edge = 0.55;
uniform float ambient = 0.6;                    // share of the sky light that people receive
uniform float gloss = 0.004;
uniform sampler2D lit : filter_linear_mipmap_anisotropic, repeat_disable;     // the light of the key picture, stored as (logarithm + 1.7) / 3.1. Only for a figure that stands there as in that picture, by day
uniform float light_on = 0.0;
void fragment() {
	vec3 c = texture(paint, UV).rgb;
	if (light_on > 0.0) c *= exp((texture(lit, UV).rgb * 3.1 - 1.7) * light_on);
	float f = 1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0);
	float away = smoothstep(0.55, -0.35, dot(NORMAL, normalize((VIEW_MATRIX * vec4(key, 0.0)).xyz)));
	ALBEDO = c * mix(vec3(1.0), vec3(0.50, 0.34, 0.27), smoothstep(0.30, 0.95, f) * away * edge);
	ROUGHNESS = 0.7;
	SPECULAR = 0.2;
	AO = ambient;
}
void light() {
	float w = clamp((dot(NORMAL, LIGHT) + wrap) / (1.0 + wrap), 0.0, 1.0);
	w = w * w * (3.0 - 2.0 * w);
	DIFFUSE_LIGHT += mix(warm, vec3(1.0), smoothstep(0.0, 0.7, w)) * w * LIGHT_COLOR * ATTENUATION / PI;
	SPECULAR_LIGHT += pow(max(dot(NORMAL, normalize(VIEW + LIGHT)), 0.0), 24.0) * gloss * LIGHT_COLOR * ATTENUATION * w / PI;
}
