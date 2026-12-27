shader_type canvas_item;
// The last touch over the drawn picture: edges as soft as the painted ones, and a dark rim that spares the lights.
uniform sampler2D screen : hint_screen_texture, filter_linear, repeat_disable;
uniform float amount = 0.34;
uniform float soft = 1.25;	// radius of the softness (one sigma) in pixels of a picture that is 2048 wide
uniform vec3 faces[4];	// middle (x, y) and radius, all as parts of the width of the picture: eyes stay dark and clear there
uniform float face_soft = 0.3;	// how much of the softness a face gets
uniform int face_count = 0;

vec3 seen(vec2 uv, vec2 px) {
	float s = soft / (2048.0 * px.x);
	vec2 here = vec2(uv.x, uv.y * px.x / px.y);
	for (int i = 0; i < face_count; i++) s *= mix(face_soft, 1.0, smoothstep(0.75 * faces[i].z, 1.35 * faces[i].z, distance(here, faces[i].xy)));
	if (s < 0.3) return textureLod(screen, uv, 0.0).rgb;	// too little to be seen, and the weights below would run out of digits
	vec4 w = exp(-vec4(1.0, 4.0, 9.0, 16.0) / (2.0 * s * s));
	float near = w.x + w.y, far = w.z + w.w;	// two neighbours in one look, between the two
	float at[5] = {0.0, 1.0 + w.y / near, -1.0 - w.y / near, 3.0 + w.w / far, -3.0 - w.w / far};
	float weight[5] = {1.0, near, near, far, far};
	vec3 sum = vec3(0.0);
	for (int j = 0; j < 5; j++) for (int i = 0; i < 5; i++) sum += weight[i] * weight[j] * textureLod(screen, uv + px * vec2(at[i], at[j]), 0.0).rgb;
	float all = 1.0 + 2.0 * (near + far);
	return sum / (all * all);
}

void fragment() {
	vec2 d = (UV - vec2(0.5, 0.47)) * vec2(1.02, 1.12);
	float v = smoothstep(0.34, 0.86, length(d)) * amount;
	vec3 c = seen(SCREEN_UV, SCREEN_PIXEL_SIZE);
	v *= 1.0 - smoothstep(0.60, 0.90, dot(c, vec3(0.3, 0.59, 0.11)));
	COLOR = vec4(mix(c, vec3(0.05, 0.07, 0.02), v), 1.0);
}
