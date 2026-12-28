shader_type spatial;
// The moss creature: colours of the model's vertices, the soft border between light and shade that people have,
// and "melt": it sinks into its own mist from the hem upwards, the head goes last. At the hem it always fades into mist.
render_mode cull_disabled, diffuse_lambert;
uniform float melt = 0.0;                       // 0 whole, 1 gone
uniform float dark = 0.0;                       // night: a little light of its own, so the friendly face can be read
uniform float hem = 1.0;                        // 0 for things without a hem: eyes, mouth and what grows on the head
uniform float lift = 0.0;                       // how high this part sits on the body
uniform vec3 tint : source_color = vec3(1.0);
uniform vec3 mist : source_color = vec3(0.72, 0.86, 0.84);
varying vec3 at;
float hash(vec3 p) { p = fract(p * 0.3183 + vec3(0.1, 0.2, 0.3)); p *= 17.0; return fract(p.x * p.y * p.z * (p.x + p.y + p.z)); }
float lump(vec3 x) {
	vec3 i = floor(x), f = fract(x);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(mix(hash(i), hash(i + vec3(1, 0, 0)), f.x), mix(hash(i + vec3(0, 1, 0)), hash(i + vec3(1, 1, 0)), f.x), f.y),
		mix(mix(hash(i + vec3(0, 0, 1)), hash(i + vec3(1, 0, 1)), f.x), mix(hash(i + vec3(0, 1, 1)), hash(i + vec3(1, 1, 1)), f.x), f.y), f.z);
}
void vertex() { at = VERTEX; }
void fragment() {
	float n = lump(at * 22.0) * 0.7 + lump(at * 51.0) * 0.3;
	float left = 0.26 * n + 1.7 * min(at.y + lift, 0.5) - melt * 1.13;      // the hem goes first, the head last
	if (left < 0.0) discard;
	vec3 c = COLOR.rgb * tint;
	float low = hem * (1.0 - smoothstep(0.02, 0.13, at.y));
	float rim = melt > 0.0 ? 1.0 - smoothstep(0.0, 0.20, left) : 0.0;
	ALBEDO = mix(c, mist, max(low * 0.30, rim * 0.85));
	EMISSION = (c * vec3(0.12, 0.14, 0.13) + mist * 0.22 * rim) * dark;
	NORMAL = FRONT_FACING ? NORMAL : -NORMAL;
	ROUGHNESS = 0.9;
	SPECULAR = 0.1;
	AO = 0.7;
}
void light() {
	float w = clamp((dot(NORMAL, LIGHT) + 0.5) / 1.5, 0.0, 1.0);
	DIFFUSE_LIGHT += w * w * (3.0 - 2.0 * w) * LIGHT_COLOR * ATTENUATION / PI;
}
