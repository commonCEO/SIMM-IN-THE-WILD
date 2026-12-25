shader_type spatial;
// A soft ring of light on the ground under a thing that the next goal needs, or under a thing that is being placed.
render_mode unshaded, blend_mix, depth_draw_never, cull_disabled, shadows_disabled, ambient_light_disabled;
uniform vec4 tint : source_color = vec4(1.0, 0.86, 0.45, 1.0);
uniform float power = 1.0;
uniform float beat = 1.0;
void fragment() {
	float r = length(UV - vec2(0.5)) * 2.0;
	float w = 0.80 + 0.05 * beat * sin(TIME * 4.0);
	float line = smoothstep(0.13, 0.0, abs(r - w));
	float glow = smoothstep(1.0, 0.25, r) * 0.38;
	ALBEDO = tint.rgb * (1.0 + 0.6 * line);
	ALPHA = clamp((line * 0.95 + glow) * power * tint.a, 0.0, 1.0) * smoothstep(1.0, 0.94, r);
}
