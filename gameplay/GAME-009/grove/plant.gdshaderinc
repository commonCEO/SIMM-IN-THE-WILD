// Leaves and wood with a tint. Over the leaves lies a soft light that changes evenly from left to right and from the foot to the top. Its few
// numbers stand in layout.json. tools/lightfit.py measures them: the painter let every tree go from a light upper left to a dark lower right.
uniform sampler2D albedo_tex : source_color, filter_linear_mipmap_anisotropic, repeat_disable;      // no repeat: at the edge of a leaf the place in the picture runs past its border, and the far side of the palette would show as bright specks
uniform vec4 base : source_color = vec4(1.0);
uniform float rough = 1.0;
uniform vec3 tone = vec3(1.0);        // in linear light
uniform vec3 right = vec3(0.0);       // natural logarithm of the gain per unit to the right
uniform vec3 up = vec3(0.0);          // the same per unit up the picture
uniform vec3 wide = vec3(0.0);        // and with the squares: to both sides,
uniform vec3 high = vec3(0.0);        // up and down,
uniform vec3 cross_ = vec3(0.0);      // and along the diagonal
uniform vec4 span = vec4(-1.3, 1.3, -1.3, 1.3);      // the measured part of the plant: left, right, foot, top. Beyond it the light stays as it is at the border
uniform vec3 middle = vec3(0.0);
uniform vec3 axis_up = vec3(0.0, 0.788, -0.616);
uniform float unit = 1.0;             // metres
varying vec3 gain;

void vertex() {
	vec3 d = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz - middle;
	float u = clamp(d.x / unit, span.x, span.y);
	float v = clamp(dot(d, axis_up) / unit, span.z, span.w);
	gain = tone * exp(clamp(right * u + up * v + wide * u * u + high * v * v + cross_ * u * v, vec3(-1.2), vec3(1.2)));
}

#ifdef VEIL
uniform float fade_far = 0.01;        // metres. The plant turns half open when this is larger than its distance to the camera, as "object dither" of a StandardMaterial3D does
#endif

void fragment() {
#ifdef VEIL
	float seen = smoothstep(0.0, fade_far, length((VIEW_MATRIX * MODEL_MATRIX[3]).xyz));
	if (seen < fract(52.9829189 * fract(dot(FRAGCOORD.xy, vec2(0.06711056, 0.00583715))))) discard;
#endif
	ALBEDO = base.rgb * texture(albedo_tex, UV).rgb * gain;
	ROUGHNESS = rough;
}
