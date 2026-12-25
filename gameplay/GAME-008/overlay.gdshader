shader_type canvas_item;
// Soft darkening towards the corners.
uniform float amount = 0.34;
void fragment() {
	vec2 d = (UV - vec2(0.5, 0.47)) * vec2(1.02, 1.12);
	float v = smoothstep(0.34, 0.86, length(d));
	COLOR = vec4(0.05, 0.07, 0.02, v * amount);
}
