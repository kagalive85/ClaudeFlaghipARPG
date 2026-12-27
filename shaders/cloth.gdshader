shader_type spatial;
render_mode cull_disabled, diffuse_burley;
#include "res://shaders/inc/paint.gdshaderinc"
#include "res://shaders/inc/actor_fx.gdshaderinc"
// Clothing, leather, armour, trims. UVs are in metres, so detail keeps one scale everywhere.
uniform vec3 base : source_color = vec3(0.4);
uniform sampler2D detail : hint_default_white, repeat_enable, filter_linear_mipmap_anisotropic;
uniform float scale = 6.0;
uniform float bumpy = 1.0;
uniform float rough = 0.8;
uniform float metal = 0.0;
uniform float sheen = 0.0;
uniform float cavity = 0.6;
uniform float brush = 0.35;
uniform vec3 worn : source_color = vec3(0.6);
uniform float wear = 0.4;
uniform float grime = 0.35;
uniform float glow = 0.0;
uniform float wrap = 0.12;
varying vec3 wpos;
varying vec4 chan;

void vertex() { wpos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; sun_v = passing(wpos, MAIN_CAM_INV_VIEW_MATRIX[3].xyz); chan = vec4(to_srgb(COLOR.rgb), COLOR.a); }

void fragment() {
	vec4 d = texture(detail, UV * scale); vec2 nx = (d.rg * 2.0 - 1.0) * bumpy;
	vec3 n = nz(NORMAL);
	vec3 nn = nz(n + (TANGENT * nx.x + BINORMAL * nx.y)); NORMAL = nn;
	float ao = mix(1.0, chan.r, 0.9); vec3 c = stroke(base, UV * 1.3, brush);
	c *= mix(1.0, 0.45 + d.b * 1.1, cavity);
	float e = smoothstep(0.35, 0.95, chan.g * (0.55 + 0.7 * texture(paint_noise, UV * 5.0).b)) * wear;
	c = mix(c, worn, e); c *= mix(1.0, 0.72 + 0.4 * chan.b, 0.8);
	float mud = grime * smoothstep(0.34, 0.0, chan.b + texture(paint_noise, UV * 1.7).r * 0.18 - 0.09); c = mix(c, vec3(0.115, 0.082, 0.055), mud * 0.75);
	float r = clamp(rough + (d.a - 0.5) * 0.7 - e * metal * 0.15 + mud * 0.2, 0.05, 1.0); float m = metal * (1.0 - mud);
	float up = smoothstep(0.45, 0.9, (INV_VIEW_MATRIX * vec4(nn, 0.0)).y + (d.b - 0.5) * 0.3) * season.x * 0.0; c = mix(c, vec3(0.86, 0.9, 0.96), up);
	c = mix(c, c * 0.62, season.y * (1.0 - metal) * 0.6); r = mix(r, r * 0.55, season.y * 0.7);
	vec3 em; if (!actor_fx(wpos, FRAGCOORD.xy, nn, VIEW, c, r, m, em)) discard;
	ALBEDO = tame(c, m) * mix(vec3(1.0), vec3(0.80, 0.72, 0.74), (1.0 - ao) * 0.5) * mix(0.55, 1.0, ao); ROUGHNESS = r; METALLIC = m; SPECULAR = 0.42; AO = ao; AO_LIGHT_AFFECT = 0.35; EMISSION = em + base * glow; soft_v = wrap; ROOM_LIGHT
}

void light() {
	float ndl = dot(NORMAL, LIGHT); vec3 L = LIGHT_COLOR / 3.14159; L *= SUNLIT / (1.0 + 0.42 * smoothstep(0.22, 0.60, lum(ALBEDO)) * max(max(L.r, max(L.g, L.b)) - 1.2, 0.0));   // white linen keeps its folds in strong sun
	DIFFUSE_LIGHT += paint_diffuse(ndl, wrap, shade_tint.rgb) * L;
	if (sheen > 0.0) { float f = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 3.0); DIFFUSE_LIGHT += f * sheen * clamp(ndl * 0.6 + 0.4, 0.0, 1.0) * L; }
	float ldh; float s = ggx(NORMAL, VIEW, LIGHT, ROUGHNESS, ldh); vec3 f0 = mix(vec3(0.035), ALBEDO, METALLIC); SPECULAR_LIGHT += s * (f0 + (1.0 - f0) * pow(max(1.0 - ldh, 0.0), 5.0)) * max(ndl, 0.0) * LIGHT_COLOR * SUNLIT * SPECULAR_AMOUNT;
}
