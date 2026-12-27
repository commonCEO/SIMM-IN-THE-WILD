shader_type spatial;
// Soft grass blades: the colour of the turf under them, a little darker at the root and lighter at the tip, light sway.
render_mode cull_disabled, diffuse_lambert, specular_disabled;
#include "res://turf.gdshaderinc"
uniform vec3 turf_mean = vec3(0.1950, 0.2386, 0.0528);      // average of the turf picture
uniform float sway = 0.012;
uniform int lit_count = 0;
uniform vec3 lit[10];                                        // rings of light on the ground (x, z, radius): blades in them lie low, so that no tip pokes through
varying vec3 tone;
void vertex() {
	vec3 w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	vec2 foot = (MODEL_MATRIX * vec4(0.0, 0.0, 0.0, 1.0)).xz;
	vec4 mk = textureLod(mask, (foot - mask_center) / mask_span + 0.5, 0.0);
	tone = turf_mean * turf_tone(foot, mk) * COLOR.rgb * mix(vec3(0.30, 0.27, 0.24), vec3(1.0), mk.a);
	float k = UV.y * UV.y;
	VERTEX.x += sin(TIME * 1.3 + w.x * 1.7 + w.z * 0.9) * sway * k;
	float up = 1.0;
	for (int i = 0; i < lit_count; i++) up = min(up, smoothstep(0.92, 1.12, distance(foot, lit[i].xy) / lit[i].z));
	VERTEX.y *= mix(0.22, 1.0, up);
	NORMAL = normalize(mix(NORMAL, vec3(0.0, 1.0, 0.0), 0.85));
}
void fragment() {
	if (!FRONT_FACING) NORMAL = -NORMAL;
	ALBEDO = tone * mix(0.84, 1.12, UV.y);
	ROUGHNESS = 1.0;
}
