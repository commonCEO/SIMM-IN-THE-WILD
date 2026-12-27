shader_type spatial;
// The light of the key picture over a figure that keeps the material of its own file (Simm): everything drawn there is multiplied by the layer.
// lit holds (logarithm of the factor + 1.7) / 3.1, as in people.gdshader.
render_mode unshaded, blend_mul, depth_draw_never, cull_disabled, shadows_disabled, ambient_light_disabled, fog_disabled;
uniform sampler2D lit : filter_linear_mipmap_anisotropic, repeat_disable;
uniform float light_on = 1.0;
void fragment() {
	ALBEDO = exp((texture(lit, UV).rgb * 3.1 - 1.7) * light_on);
}
