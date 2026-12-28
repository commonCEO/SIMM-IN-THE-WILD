// Shared by the ground and by the blades that stand on it, so that both have the same colour at the same place.
uniform sampler2D mask : filter_linear_mipmap_anisotropic, repeat_disable;
uniform vec2 mask_center;
uniform float mask_span = 16.0;
uniform vec3 turf_tint = vec3(1.0);
uniform float blotch = 1.0;
uniform vec3 turf_mean = vec3(0.1950, 0.2386, 0.0528);      // average of the turf picture
uniform sampler2D turf_hue : filter_linear, repeat_disable;      // red, blue: hue of the turf at this place against green, 0.5 = as in the turf picture. Green: how calm it is, 0 = every blade shows, 1 = smooth
uniform sampler2D ground_shade : filter_linear, repeat_disable, hint_default_transparent;      // shade as painted: how much is left of red, green and blue (logarithm). Alpha 1: it holds here and the sun of the scene throws none
float h2(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
float vn(vec2 p) {
	vec2 i = floor(p), f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(h2(i), h2(i + vec2(1.0, 0.0)), f.x), mix(h2(i + vec2(0.0, 1.0)), h2(i + vec2(1.0, 1.0)), f.x), f.y);
}
vec4 mask_at(vec2 p) { return texture(mask, (p - mask_center) / mask_span + 0.5); }      // earth, soft earth, how light the turf is, contact shade
vec3 hue_at(vec2 p) { return textureLod(turf_hue, (p - mask_center) / mask_span + 0.5, 0.0).rgb; }
vec4 shade_at(vec2 p) { return textureLod(ground_shade, (p - mask_center) / mask_span + 0.5, 0.0); }
vec3 shade_dye(vec4 h) { return exp(h.a * (h.rgb * 3.6 - 3.2)); }
float calm_at(vec2 p, vec4 mk) { return max(hue_at(p).g, smoothstep(0.80, 0.35, mk.a)); }      // in the deep shade at the foot of a plant no blade shows
vec3 turf_tone(vec2 p, vec4 mk) {
	float k = mix(0.06, 2.16, mk.b);
	vec3 t = turf_tint * k * mix(vec3(0.63, 1.07, 1.48), vec3(1.0), smoothstep(0.0133, 0.28, mk.b));      // grass in the shade is cooler
	t.b *= pow(max(k, 0.5), -0.32);      // the painting keeps one saturation in light and shade, the film curve would bleach the light
	float dry = 0.55 * vn(p * 2.3 + 3.0) + 0.45 * vn(p * 6.1 + 17.0);
	t *= mix(vec3(1.0), mix(vec3(0.80, 0.91, 0.86), vec3(1.20, 1.07, 1.02), smoothstep(0.28, 0.72, dry)), blotch);      // green patches and dry patches
	float tuft = vn(p * vec2(8.5, 5.4) + 9.0) + 0.6 * vn(p * vec2(19.0, 12.0) + 21.0) - 0.8;      // light tufts and dents between them, the same for the ground and for the blades on it
	t *= exp((1.0 - 0.35 * calm_at(p, mk)) * blotch * 0.15 * tuft);
	vec3 h = hue_at(p);
	t *= exp(vec3(h.r - 0.5, 0.0, h.b - 0.5) * 2.0);
	return t * mix(vec3(1.0), vec3(1.14, 1.04, 1.03), blotch * smoothstep(0.04, 0.45, mk.g));      // worn and dry beside the earth
}
