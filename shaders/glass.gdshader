shader_type spatial;
render_mode cull_disabled;
#include "res://shaders/inc/paint.gdshaderinc"
#include "res://shaders/inc/actor_fx.gdshaderinc"
// Thick translucent stuff: amber, ice, sun-glass. Opaque pass with a refracted look, so it stays cheap and sorts correctly.
uniform vec3 base : source_color = vec3(0.9, 0.45, 0.08);
uniform vec3 deep : source_color = vec3(0.35, 0.10, 0.01);
uniform vec3 inner : source_color = vec3(1.0, 0.62, 0.15);
uniform float glow = 0.5;
uniform float rough = 0.08;
uniform sampler2D screen : hint_screen_texture, repeat_disable, filter_linear_mipmap;
uniform float see = 0.35;
uniform float own_uv = 0.0;   // creatures carry the pattern with them
varying vec3 wpos;
varying vec3 opos;
varying vec3 onrm;

void vertex() { wpos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; opos = mix(wpos, vec3(UV * 1.5, UV.x * 0.7), own_uv); onrm = NORMAL; }

void fragment() {
	vec3 n = normalize(NORMAL); if (!FRONT_FACING) n = -n; vec4 a = texture(paint_noise, opos.xy * 0.33 + opos.z * 0.21), b = texture(paint_noise, opos.zy * 0.9 + opos.x * 0.4); n = normalize(n + (vec3(a.r, b.r, a.b) - 0.5) * 0.35); float f = 1.0 - max(dot(n, VIEW), 0.0);
	vec3 wv = (INV_VIEW_MATRIX * vec4(VIEW, 0.0)).xyz; vec4 inside = texture(paint_noise, opos.xz * 0.4 + opos.y * 0.31 - wv.xz * 0.35); float vein = smoothstep(0.55, 0.72, inside.a) ; vec3 c = mix(mix(base, deep, clamp(inside.r * 1.3 - 0.15, 0.0, 1.0)), inner, vein * 0.6);
	vec3 em; float rr = rough; float mm = 0.0; if (!actor_fx(wpos, FRAGCOORD.xy, n, VIEW, c, rr, mm, em)) discard;
	vec3 behind = textureLod(screen, SCREEN_UV + n.xy * 0.045, 1.5).rgb; ALBEDO = c * (1.0 - see * (1.0 - f)); EMISSION = c * glow * (0.35 + 0.9 * f * f + vein * 0.6) + behind * base * see * (1.0 - f) * 1.4 + em; ROUGHNESS = rr; SPECULAR = 0.65; NORMAL = n; RIM = 0.4; RIM_TINT = 0.6; ROOM_LIGHT
}
