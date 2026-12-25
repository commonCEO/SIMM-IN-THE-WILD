shader_type spatial;
// Soft grass blades: lit like the ground they stand on, darker at the root, lighter at the tip, light sway.
render_mode cull_disabled, diffuse_lambert, specular_disabled;
uniform float sway = 0.012;
varying vec3 tone;
void vertex() {
	tone = COLOR.rgb;
	vec3 w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	float k = UV.y * UV.y;
	VERTEX.x += sin(TIME * 1.3 + w.x * 1.7 + w.z * 0.9) * sway * k;
	NORMAL = normalize(mix(NORMAL, vec3(0.0, 1.0, 0.0), 0.85));
}
void fragment() {
	if (!FRONT_FACING) NORMAL = -NORMAL;
	ALBEDO = tone * mix(0.84, 1.14, UV.y);
	ROUGHNESS = 1.0;
}
