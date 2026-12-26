shader_type spatial;
render_mode cull_back;
#include "res://shaders/inc/paint.gdshaderinc"
#include "res://shaders/inc/actor_fx.gdshaderinc"
uniform sampler2D iris : source_color, filter_linear_mipmap_anisotropic;
uniform vec3 glow : source_color = vec3(0.0);
uniform float glow_amt = 0.0;
varying vec3 wpos;
void vertex() { wpos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
void fragment() {
	// Where on the iris: 0 the pupil's centre, 1 its rim. The two eyes sit at fixed places in the picture.
	vec2 eye = distance(UV, vec2(0.706, 0.297)) < distance(UV, vec2(0.2914, 0.703)) ? vec2(0.706, 0.297) : vec2(0.2914, 0.703);
	vec2 q = (UV - eye) / 0.114; float d = length(q); float white = smoothstep(0.95, 1.06, d); vec3 c = texture(iris, UV).rgb;
	// Painted eyes: no iris so pale that it drowns in the white, a dark rim, light gathered at the bottom, a wide pupil.
	float l = lum(c); vec3 i = max(mix(vec3(l), c, 1.35), vec3(0.0)) * (0.25 / max(0.25, l)); i = mix(i, max(i.r, 0.10) * vec3(1.0, 0.50, 0.22), 0.8 * smoothstep(0.45, 0.80, (i.r - i.g) / max(i.r, 0.001)));   // brown eyes, not red ones
	float hi = max(i.r, max(i.g, i.b)); i = mix(vec3(0.060, 0.118, 0.165), i, smoothstep(0.16, 0.42, (hi - min(i.r, min(i.g, i.b))) / max(hi, 0.001)));   // grey eyes are the colour of slate, so that they never melt into the white
	i *= mix(0.55, 1.75, smoothstep(-0.75, 0.85, q.y)) * (1.0 - 0.80 * smoothstep(0.66, 0.98, d)) * smoothstep(0.30, 0.46, d);
	c = mix(i, c * vec3(0.68, 0.645, 0.62), white);
	vec3 n = nz(NORMAL); float shade = smoothstep(0.42, -0.05, (INV_VIEW_MATRIX * vec4(n, 0.0)).y - 0.12); float r = 0.07; float m = 0.0; vec3 em;
	if (!actor_fx(wpos, FRAGCOORD.xy, n, VIEW, c, r, m, em)) discard;
	float spark = clamp(smoothstep(0.25, 0.15, distance(q, vec2(-0.34, -0.26))) + 0.35 * smoothstep(0.16, 0.08, distance(q, vec2(0.36, 0.44))), 0.0, 1.0);   // the points of light that make an eye alive
	ALBEDO = mix(c * mix(0.45, 1.0, shade), vec3(1.0), spark); ROUGHNESS = r; SPECULAR = 0.35; EMISSION = em + glow * glow_amt * (1.2 - white) + vec3(0.10) * spark; SSS_STRENGTH = 0.1; ROOM_LIGHT
}
