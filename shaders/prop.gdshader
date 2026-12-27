shader_type spatial;
render_mode world_vertex_coords;
#include "res://shaders/inc/paint.gdshaderinc"
#include "res://shaders/inc/weather.gdshaderinc"
#include "res://shaders/inc/lod.gdshaderinc"
// Textured kit pieces: houses, furniture, bark, rocks.
uniform sampler2D tex : source_color, repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D nrm : hint_normal, repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D orm : hint_default_white, repeat_enable, filter_linear_mipmap_anisotropic;
uniform float use_orm = 0.0;     // 0 none, 1 roughness only, 2 packed occlusion/roughness/metal
uniform float use_nrm = 1.0;
uniform vec3 tint : source_color = vec3(1.0);
uniform float rough = 0.85;
uniform float metal = 0.0;
uniform float brush = 0.30;
uniform float sway = 0.0;        // trunks bend with their leaves
uniform float bright = 1.0;
varying vec3 wpos;
varying vec3 wnrm;
varying float vao;
uniform float use_ao = 1.0;
uniform float own = 0.0;         // how far the region's own colour takes over (boulders)

void vertex() {
	float lvq; lod_fade = lod_vis(MODEL_MATRIX[3].xyz, MAIN_CAM_INV_VIEW_MATRIX[3].xyz, INSTANCE_CUSTOM, lvq); lod_flip = lvq; vec3 w = VERTEX;
	if (sway > 0.0) { vec3 o = MODEL_MATRIX[3].xyz; float ph = dot(o.xz, vec2(0.13, 0.17)); vec2 wd = normalize(wind.xy); float g = textureLod(paint_noise, o.xz * 0.012 - wd * wind.w * 0.045, 0.0).r; float big = sin(wind.w * 0.9 + ph) * 0.10 + g * g * 0.34; w.xz += wd * big * wind.z * sway * COLOR.g * COLOR.g * 1.1; VERTEX = w; }
	vao = COLOR.r; wpos = w; sun_v = passing(wpos, MAIN_CAM_INV_VIEW_MATRIX[3].xyz); wnrm = NORMAL; if (lod_fade < 0.004) VERTEX = vec3(0.0, -9999.0, 0.0);
}

void fragment() {
	if (lod_drop(FRAGCOORD.xy)) discard; vec3 c = texture(tex, UV).rgb; if (own > 0.0) c = mix(c * tint, tint * clamp(0.42 + lum(c) * 1.9, 0.0, 1.5), own); else c *= tint; c *= bright; vec3 o = texture(orm, UV).rgb; float ao = 1.0, r = rough, m = metal; float bk = mix(1.0, vao, use_ao); if (use_orm > 1.5) { ao = o.r; r = o.g; m = o.b; } else if (use_orm > 0.5) r = o.r;
	vec3 n = nz(NORMAL); if (use_nrm > 0.5) { vec3 t = texture(nrm, UV).rgb * 2.0 - 1.0; vec3 p1 = dFdx(VERTEX), p2 = dFdy(VERTEX); vec2 u1 = dFdx(UV), u2 = dFdy(UV); vec3 q2 = cross(p2, n), q1 = cross(n, p1); vec3 T = q2 * u1.x + q1 * u2.x, B = q2 * u1.y + q1 * u2.y; float k = inversesqrt(max(max(dot(T, T), dot(B, B)), 1e-12)); n = normalize(T * k * t.x * 0.9 - B * k * t.y * 0.9 + n); NORMAL = n; }
	float l = lum(c); c = stroke(c, wpos.xz * 0.31 + wpos.y * vec2(0.23, 0.29), brush); vec3 em = vec3(0.0); vec3 wn = nz((INV_VIEW_MATRIX * vec4(n, 0.0)).xyz); float low = 1.0; weather(wpos, wn, l, c, r, m, em);
	ALBEDO = c * mix(vec3(0.42, 0.36, 0.40), vec3(1.0), bk); ao *= bk; ROUGHNESS = clamp(r, 0.08, 1.0); METALLIC = m; SPECULAR = 0.35; AO = ao; AO_LIGHT_AFFECT = 0.3; EMISSION = em; ROOM_LIGHT
}

void light() {
	float ndl = dot(NORMAL, LIGHT); DIFFUSE_LIGHT += paint_diffuse(ndl, 0.10, shade_tint.rgb) * LIGHT_COLOR * SUNLIT / 3.14159;
	float ldh; float s = ggx(NORMAL, VIEW, LIGHT, ROUGHNESS, ldh); vec3 f0 = mix(vec3(0.035), ALBEDO, METALLIC); SPECULAR_LIGHT += min(s * (f0 + (1.0 - f0) * pow(max(1.0 - ldh, 0.0), 5.0)), vec3(2.5)) * max(ndl, 0.0) * LIGHT_COLOR * SUNLIT * SPECULAR_AMOUNT;
}
