shader_type spatial;
render_mode cull_disabled;
#include "res://shaders/inc/paint.gdshaderinc"
#include "res://shaders/inc/weather.gdshaderinc"
// Built things without textures: stone, wood, metal, cloth and glass painted from one colour. Vertex colour: r occlusion, g edge wear, b height or tone, a cloth sway.
uniform vec3 base : source_color = vec3(0.5);
uniform sampler2D detail : repeat_enable, filter_linear_mipmap_anisotropic;
uniform float scale = 1.0;
uniform float bumpy = 1.0;
uniform float rough = 0.85;
uniform float metal = 0.0;
uniform float sheen = 0.0;
uniform float cavity = 0.6;
uniform float brush = 0.45;
uniform vec3 worn : source_color = vec3(0.7);
uniform float wear = 0.5;
uniform float glow = 0.0;
uniform float sway = 0.0;
uniform float pulse = 0.0;
instance uniform vec4 flash : source_color, instance_index(1) = vec4(0.0);
varying vec3 opos;
varying vec3 onrm;
varying vec3 wpos;
varying vec4 chan;

void vertex() {
	opos = VERTEX * vec3(length(MODEL_MATRIX[0].xyz), length(MODEL_MATRIX[1].xyz), length(MODEL_MATRIX[2].xyz)); onrm = NORMAL; chan = vec4(to_srgb(COLOR.rgb), COLOR.a); vec3 w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	if (sway > 0.0) { vec2 wd = normalize(wind.xy); float k = (1.0 - COLOR.a); float f = wind.w * 2.2 + dot(w, vec3(0.9, 0.5, 0.9)); w.xz += wd * (0.35 + 0.65 * sin(f) * 0.5 + 0.25 * sin(f * 2.3)) * k * sway * wind.z; w.y += sin(f * 1.4) * k * 0.06 * sway; VERTEX = (inverse(MODEL_MATRIX) * vec4(w, 1.0)).xyz; } wpos = w; sun_v = passing(wpos, MAIN_CAM_INV_VIEW_MATRIX[3].xyz);
}

void fragment() {
	vec3 q = pow(abs(onrm), vec3(6.0)); q /= q.x + q.y + q.z; vec4 dx = texture(detail, opos.zy * scale), dy = texture(detail, opos.xz * scale), dz = texture(detail, opos.xy * scale); vec4 d = dx * q.x + dy * q.y + dz * q.z; float tone = texture(paint_noise, opos.xy * 0.13 + opos.z * 0.17).r;
	vec3 n = nz(NORMAL); vec3 gn = n; vec2 t = d.rg * 2.0 - 1.0; vec3 up3 = abs(n.y) > 0.9 ? vec3(1, 0, 0) : vec3(0, 1, 0); vec3 tx = nz(cross(up3, n)); vec3 ty = cross(n, tx); n = nz(n + (tx * t.x + ty * t.y) * bumpy * 0.8);
	vec3 c = stroke(base, opos.xz * 0.21 + opos.y * vec2(0.17, 0.33), brush); c *= mix(1.0, 0.45 + d.b * 1.1, cavity) * (0.78 + 0.44 * mix(tone, chan.b, 0.5)); float e = smoothstep(0.30, 0.95, chan.g * (0.55 + 0.8 * texture(paint_noise, opos.xy * 1.3 + opos.z).b)) * wear; c = mix(c, worn, e);
	float r = clamp(rough + (d.a - 0.5) * 0.7 - e * metal * 0.15, 0.05, 1.0); float m = metal; vec3 em = base * glow * (1.0 + pulse * sin(TIME * 1.7 + wpos.x)); vec3 wn = nz((INV_VIEW_MATRIX * vec4(n + gn * 1.3, 0.0)).xyz); weather(wpos, wn, d.b, c, r, m, em); float ao = mix(1.0, chan.r, 0.9);
	float f = pow(1.0 - clamp(dot(n, VIEW), 0.0, 1.0), 2.0); em += flash.rgb * flash.a * (0.25 + f); NORMAL = n; ALBEDO = tame(c, m) * mix(vec3(1.0), vec3(0.80, 0.72, 0.74), (1.0 - ao) * 0.5) * mix(0.5, 1.0, ao); ROUGHNESS = r; METALLIC = m * mix(1.0, mix(1.0, 0.55, smoothstep(0.08, 0.22, r)), room_dim.w); SPECULAR = 0.4; AO = ao; AO_LIGHT_AFFECT = 0.35; EMISSION = em; soft_v = sheen; ROOM_LIGHT
}

void light() {
	float ndl = dot(NORMAL, LIGHT); vec3 L = LIGHT_COLOR * SUNLIT / 3.14159; DIFFUSE_LIGHT += paint_diffuse(ndl, 0.10 + 0.2 * sheen, shade_tint.rgb) * L; if (sheen > 0.0) DIFFUSE_LIGHT += pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 3.0) * sheen * clamp(ndl * 0.6 + 0.4, 0.0, 1.0) * L;
	float ldh; float s = ggx(NORMAL, VIEW, LIGHT, ROUGHNESS, ldh); vec3 f0 = mix(vec3(0.035), ALBEDO, METALLIC); SPECULAR_LIGHT += min(s * (f0 + (1.0 - f0) * pow(max(1.0 - ldh, 0.0), 5.0)), vec3(2.5)) * max(ndl, 0.0) * LIGHT_COLOR * SUNLIT * SPECULAR_AMOUNT;
}
