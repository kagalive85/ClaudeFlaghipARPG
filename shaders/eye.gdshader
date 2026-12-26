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
	vec3 c = texture(iris, UV).rgb; float white = smoothstep(0.35, 0.75, lum(c)); c = mix(c * 1.25, c * vec3(0.80, 0.78, 0.76), white);
	vec3 n = normalize(NORMAL); float shade = smoothstep(0.42, -0.05, (INV_VIEW_MATRIX * vec4(n, 0.0)).y - 0.12); float r = 0.07; float m = 0.0; vec3 em;
	if (!actor_fx(wpos, FRAGCOORD.xy, n, VIEW, c, r, m, em)) discard;
	ALBEDO = c * mix(0.45, 1.0, shade); ROUGHNESS = r; SPECULAR = 0.6; EMISSION = em + glow * glow_amt * (1.2 - white); SSS_STRENGTH = 0.1; ROOM_LIGHT
}
