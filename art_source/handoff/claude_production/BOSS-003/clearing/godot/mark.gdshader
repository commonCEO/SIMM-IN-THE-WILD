shader_type spatial;
// The place on the floor that will be hit. Round or a strip with round ends: `reach` is half the length of its middle line, `wide` its radius, in metres.
// Read without colour too: a pale edge, slanted stripes inside, and a filling that grows from the middle line to the edge. When it is full, it strikes.
render_mode unshaded, blend_mix, depth_draw_never, cull_disabled, shadows_disabled, ambient_light_disabled, fog_disabled;
uniform float reach = 0.0;
uniform float wide = 1.4;
uniform float p : hint_range(0.0, 1.0) = 0.0;
uniform float hit : hint_range(0.0, 1.0) = 0.0;
uniform float gone : hint_range(0.0, 1.0) = 0.0;     // 1: it can no longer hurt
uniform float seen : hint_range(0.0, 1.0) = 1.0;
uniform vec3 rim : source_color = vec3(1.0, 0.96, 0.80);
uniform vec3 body : source_color = vec3(0.98, 0.25, 0.10);
uniform vec3 full : source_color = vec3(1.0, 0.72, 0.16);
varying vec2 at;
void vertex() { at = VERTEX.xz; }
void fragment() {
	float d = length(vec2(max(abs(at.x) - reach, 0.0), at.y));
	float inside = smoothstep(wide, wide - 0.03, d);
	float line = smoothstep(wide - 0.13, wide - 0.09, d) * inside;
	float dark = smoothstep(wide - 0.20, wide - 0.15, d) * inside * (1.0 - line);
	float stripe = smoothstep(0.42, 0.50, abs(fract((at.x + at.y) * 1.6) - 0.5) * 2.0) * 0.16;
	float filled = smoothstep(0.03, 0.0, d - (wide - 0.12) * p);
	float front = smoothstep(0.10, 0.0, abs(d - (wide - 0.12) * p)) * step(0.02, p);
	vec3 c = mix(body, full, filled * 0.55 + front * 0.45);
	float a = 0.42 + stripe + filled * 0.24 + front * 0.25;
	c = mix(c, vec3(0.20, 0.05, 0.02), dark * 0.6);
	c = mix(c, rim, line);
	a = mix(a, 1.0, max(line, dark * 0.5));
	// While it strikes and can still hurt, the whole place is bright orange with its edge. Pale only when it is over.
	c = mix(c, vec3(1.15, 0.72, 0.14), hit * (1.0 - line));
	a = mix(a, 0.96, hit);
	c = mix(c, vec3(1.0, 0.95, 0.80), gone * 0.85);
	a = mix(a, 0.45, gone);
	ALBEDO = c;
	ALPHA = clamp(a, 0.0, 1.0) * inside * seen;
}
