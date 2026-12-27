shader_type spatial;
// The two seconds after a hit in which nothing can hurt Simm: a soft bubble.
render_mode unshaded, blend_mix, depth_draw_never, cull_back, shadows_disabled, ambient_light_disabled;
uniform float power : hint_range(0.0, 1.0) = 1.0;
void fragment() {
	float f = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 2.2);
	ALBEDO = mix(vec3(0.62, 0.92, 1.0), vec3(1.0), f * 0.5);
	ALPHA = (0.07 + 0.55 * f) * power;
}
