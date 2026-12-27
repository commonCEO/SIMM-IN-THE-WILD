shader_type spatial;
// Soft contact shade under a small thing on the ground.
render_mode unshaded, blend_mul, depth_draw_never, shadows_disabled, ambient_light_disabled;
uniform float dark = 0.5;
uniform vec3 tint = vec3(0.30, 0.24, 0.20);
uniform sampler2D pic : filter_linear, repeat_disable, hint_default_white;      // the shape of the shade, where a thing has one of its own
uniform float drawn = 0.0;       // 1 = take the shape from the picture, 0 = a soft oval
void fragment() {
	float r = length(UV - 0.5) * 2.0;
	float k = dark * mix(1.0 - smoothstep(0.35, 1.0, r), texture(pic, UV).r, drawn);
	ALBEDO = mix(vec3(1.0), tint, k);
}
