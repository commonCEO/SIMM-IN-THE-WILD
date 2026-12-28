shader_type spatial;
// Soft grass blades: the colour of the turf under them, a little darker at the root and lighter at the tip, light sway.
render_mode cull_disabled, diffuse_lambert, specular_disabled;
#include "res://grove/turf.gdshaderinc"
uniform float sway = 0.012;
uniform int lit_count = 0;
uniform vec3 lit[10];                                        // rings of light on the ground (x, z, radius): blades in them lie low, so that no tip pokes through
uniform vec4 flat_room = vec4(0.0);                          // middle and half size of the clearing (x, z). Blades that stand in it are drawn as if they lay on the floor:
uniform float flat_high = 0.016;                             // above the ground and the slabs (0.012), below the marks of the game (0.02), so they never hide a mark or a foot
varying vec3 at;
varying float inside;
varying vec3 tone;
varying float own;
varying float still;               // 1 = no blade shows here
void vertex() {
	vec3 w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	vec2 foot = (MODEL_MATRIX * vec4(0.0, 0.0, 0.0, 1.0)).xz;
	vec4 mk = textureLod(mask, (foot - mask_center) / mask_span + 0.5, 0.0);
	float calm = calm_at(foot, mk);
	vec4 sh = shade_at(foot);
	own = sh.a;
	tone = turf_mean * turf_tone(foot, mk) * mix(COLOR.rgb * COLOR.rgb, vec3(1.0), 0.8 * calm) * mix(vec3(0.30, 0.27, 0.24), vec3(1.0), mk.a) * shade_dye(sh);
	float k = UV.y * UV.y;
	VERTEX.x += sin(TIME * 1.3 + w.x * 1.7 + w.z * 0.9) * sway * k;
	float up = 1.0;
	for (int i = 0; i < lit_count; i++) up = min(up, smoothstep(0.92, 1.12, distance(foot, lit[i].xy) / lit[i].z));
	VERTEX.y *= mix(0.22, 1.0, up) * mix(1.0, 0.25, calm) * mix(0.12, 1.0, smoothstep(0.42, 0.90, shade_dye(sh).g));      // and in a painted shade, or light tips would cut it to pieces
	VERTEX += (inverse(mat3(MODEL_MATRIX)) * vec3(0.016, 0.0, 0.002)) * k * (1.0 - calm);      // the lawn leans to the right, as painted
	at = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	vec2 far = abs(foot - flat_room.xy) - flat_room.zw;
	inside = step(max(far.x, far.y), 0.25);
	still = calm;
	NORMAL = normalize(mix(NORMAL, vec3(0.0, 1.0, 0.0), 0.85));
}
void fragment() {
	if (!FRONT_FACING) NORMAL = -NORMAL;
	ALBEDO = tone * mix(mix(0.74, 1.17, UV.y), 1.0, 0.7 * still);
	ROUGHNESS = 1.0;
	DEPTH = FRAGCOORD.z;
	if (inside > 0.5) {
		vec3 way = PROJECTION_MATRIX[3][3] > 0.5 ? -INV_VIEW_MATRIX[2].xyz : normalize(at - CAMERA_POSITION_WORLD);      // the line of sight, also for a camera without perspective
		vec4 c = PROJECTION_MATRIX * VIEW_MATRIX * vec4(at + way * ((flat_high - at.y) / min(way.y, -0.05)), 1.0);
		DEPTH = c.z / c.w;
	}
}
void light() { DIFFUSE_LIGHT += LIGHT_COLOR / PI * clamp(dot(NORMAL, LIGHT), 0.0, 1.0) * (LIGHT_IS_DIRECTIONAL ? mix(ATTENUATION, 1.0, own) : ATTENUATION); }
