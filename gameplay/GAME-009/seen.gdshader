shader_type spatial;
// Simm behind something large: a soft light shape shows through it, so that a child never loses the figure it moves.
render_mode unshaded, blend_mix, depth_test_disabled, depth_draw_never, cull_back, shadows_disabled, fog_disabled;
uniform sampler2D deep : hint_depth_texture, filter_nearest, repeat_disable;
uniform float least = 0.42;                    // metres that must lie between: Simm's own arm and tool are nearer
uniform vec3 tint : source_color = vec3(1.0, 0.88, 0.55);
void fragment() {
	vec4 q = INV_PROJECTION_MATRIX * vec4(SCREEN_UV * 2.0 - 1.0, texture(deep, SCREEN_UV).r, 1.0);
	float behind = q.z / q.w - VERTEX.z;          // metres between this point and what is seen in front of it
	float f = 1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0);
	ALBEDO = tint;
	ALPHA = smoothstep(least, least + 0.08, behind) * (0.50 + 0.45 * smoothstep(0.35, 0.8, f));
}
