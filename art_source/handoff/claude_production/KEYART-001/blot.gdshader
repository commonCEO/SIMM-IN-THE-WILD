shader_type spatial;
// Soft contact shade under a small thing on the ground.
render_mode unshaded, blend_mul, depth_draw_never, shadows_disabled, ambient_light_disabled;
uniform float dark = 0.5;
uniform vec3 tint = vec3(0.30, 0.24, 0.20);
void fragment() {
	float r = length(UV - 0.5) * 2.0;
	float k = dark * (1.0 - smoothstep(0.35, 1.0, r));
	ALBEDO = mix(vec3(1.0), tint, k);
}
