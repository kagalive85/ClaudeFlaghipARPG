shader_type spatial;
render_mode cull_back;
#include "res://shaders/inc/paint.gdshaderinc"
// Ground: shared grid patches lifted by the height map, five painted layers blended by height, cliffs projected from the side.
uniform sampler2D height_map : filter_linear, repeat_disable;
uniform sampler2D cover_map : filter_linear, repeat_disable;   // r path, g litter, b rock, a wet
uniform sampler2D growth_map : filter_linear, repeat_disable;  // r grass, g tone, b tone2, a occlusion
uniform sampler2DArray col_set : source_color, repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2DArray nrm_set : repeat_enable, filter_linear_mipmap_anisotropic;
uniform float region = 1024.0;
uniform float lo = 0.0;
uniform float span = 100.0;
uniform float tile = 0.22;
uniform float pave = 0.0;      // use the paving layer inside this radius
uniform vec4 pave_at[8];
uniform vec3 tone_a : source_color = vec3(0.62, 0.50, 0.22);
uniform vec3 tone_b : source_color = vec3(0.44, 0.44, 0.18);
uniform float tone_amt = 0.35;
uniform float path_layer = 2.0;
uniform vec3 snow_col : source_color = vec3(0.86, 0.91, 0.98);
uniform vec3 glow_col : source_color = vec3(0.0);
varying vec3 wpos;
varying vec2 guv;

float h_at(vec2 uv) { return texture(height_map, uv).r * span + lo; }

void vertex() {
	vec3 w = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; guv = (w.xz + region * 0.5 + 0.5) / (region + 1.0); w.y = h_at(guv) - COLOR.r * 6.0; VERTEX = (inverse(MODEL_MATRIX) * vec4(w, 1.0)).xyz; wpos = w;
	float e = 1.0 / (region + 1.0); vec3 n = normalize(vec3(h_at(guv - vec2(e, 0)) - h_at(guv + vec2(e, 0)), 2.0, h_at(guv - vec2(0, e)) - h_at(guv + vec2(0, e)))); NORMAL = n;
}

void sample_flat(float l, vec2 uv, float d, out vec3 c, out vec3 n) {
	// Two scales break the tiling.
	vec3 a = texture(col_set, vec3(uv, l)).rgb, b = texture(col_set, vec3(uv.yx * 0.23 + 0.37, l)).rgb; float k = clamp(d / 70.0, 0.18, 0.72); c = mix(a, b, k); n = texture(nrm_set, vec3(uv, l)).rgb; n.b = mix(n.b, lum(b), k * 0.5);
}

void fragment() {
	vec4 cv = texture(cover_map, guv), gr = texture(growth_map, guv); float dist = length(CAMERA_POSITION_WORLD - wpos); vec2 uv = wpos.xz * tile; float e = 1.0 / (region + 1.0);
	vec3 wn = normalize(vec3(h_at(guv - vec2(e, 0)) - h_at(guv + vec2(e, 0)), 2.0, h_at(guv - vec2(0, e)) - h_at(guv + vec2(0, e))));
	float fuzz = texture(paint_noise, wpos.xz * 0.05).r - 0.5; float slope = 1.0 - wn.y;
	vec3 c0, n0, c1, n1, c2, n2, c3, n3; sample_flat(0.0, uv, dist, c0, n0); sample_flat(1.0, uv * 1.1, dist, c1, n1);
	float pv = 0.0; for (int i = 0; i < 8; i++) { if (pave_at[i].w > 0.5) pv = max(pv, 1.0 - smoothstep(pave_at[i].z - 3.0, pave_at[i].z + 2.0, distance(wpos.xz, pave_at[i].xy) + fuzz * 5.0)); }
	float pl = pv > 0.5 ? 4.0 : path_layer; sample_flat(pl, uv * (pl > 3.5 ? 1.35 : 1.0), dist, c2, n2);
	vec3 bw = pow(abs(wn), vec3(5.0)); bw /= bw.x + bw.y + bw.z; vec2 ux = wpos.zy * tile * 0.45, uz = wpos.xy * tile * 0.45, uy = uv * 0.45;
	c3 = texture(col_set, vec3(ux, 3.0)).rgb * bw.x + texture(col_set, vec3(uz, 3.0)).rgb * bw.z + texture(col_set, vec3(uy, 3.0)).rgb * bw.y; vec3 nx = texture(nrm_set, vec3(ux, 3.0)).rgb, nz = texture(nrm_set, vec3(uz, 3.0)).rgb, ny = texture(nrm_set, vec3(uy, 3.0)).rgb; n3 = nx * bw.x + nz * bw.z + ny * bw.y;
	c0 = mix(c0, mix(tone_a, tone_b, gr.g) * (0.5 + lum(c0) * 1.35), tone_amt * (0.7 + 0.6 * gr.b)); c3 *= 0.82 + 0.36 * texture(paint_noise, vec2(wpos.y * 0.045, wpos.x * 0.006 + wpos.z * 0.006)).r;
	// Height blend: the taller surface wins where two meet.
	float wl = cv.g + fuzz * 0.35, wp = max(cv.r, pv) + fuzz * 0.18, wr = max(cv.b, smoothstep(0.24, 0.46, slope + fuzz * 0.16));
	vec4 w = vec4(1.0, smoothstep(0.15, 0.85, wl) * 1.7, smoothstep(0.2, 0.7, wp) * 3.0, smoothstep(0.1, 0.75, wr) * 5.0); w.x *= 1.0 - smoothstep(0.55, 1.0, cv.r); w *= vec4(0.35 + n0.b, 0.35 + n1.b, 0.35 + n2.b, 0.35 + n3.b); float m = max(max(w.x, w.y), max(w.z, w.w)) * 0.62; w = max(w - m, 0.0); w /= w.x + w.y + w.z + w.w;
	vec3 c = c0 * w.x + c1 * w.y + c2 * w.z + c3 * w.w; vec3 n = n0 * w.x + n1 * w.y + n2 * w.z + n3 * w.w; float r = mix(0.95, 0.78, w.w) - n.b * 0.10;
	c = stroke(c, wpos.xz * 0.035, 0.22) * mix(0.80, 1.12, gr.a); float ao = mix(0.45, 1.0, clamp(n.b * 1.5 + 0.15, 0.0, 1.0));
	// Water's edge, rain, snow
	float wet = clamp(cv.a * 0.85 + season.y * 0.5, 0.0, 1.0); c *= mix(1.0, 0.52, wet); r = mix(r, 0.28, wet * smoothstep(0.75, 0.2, n.b));
	float sn = season.x * smoothstep(0.60, 0.80, wn.y + fuzz * 0.2) * (1.0 - cv.a * 0.7); sn = smoothstep(0.35, 0.65, sn * 1.25 - n.b * 0.25 - max(cv.r, pv) * 0.32 + fuzz * 0.3); c = mix(c, snow_col, sn); r = mix(r, 0.62, sn);
	vec2 t = (n.rg * 2.0 - 1.0) * mix(1.0, 0.35, sn) * mix(1.0, 0.45, clamp(dist / 120.0, 0.0, 1.0)); vec3 nn = normalize(wn + vec3(t.x, 0.0, -t.y) * (1.0 - bw.x * 0.6) + vec3(0.0, t.y * (bw.x + bw.z) * 0.6, 0.0));
	NORMAL = normalize((VIEW_MATRIX * vec4(nn, 0.0)).xyz); ALBEDO = c; ROUGHNESS = r; SPECULAR = 0.3 + wet * 0.3; AO = ao * mix(0.65, 1.0, gr.a); AO_LIGHT_AFFECT = 0.25; EMISSION = glow_col * smoothstep(0.72, 1.0, n1.b) * w.y;
}

void light() {
	float ndl = dot(NORMAL, LIGHT); DIFFUSE_LIGHT += paint_diffuse(ndl, 0.10, shade_tint.rgb) * LIGHT_COLOR * ATTENUATION / 3.14159;
	float ldh; float s = ggx(NORMAL, VIEW, LIGHT, ROUGHNESS, ldh); SPECULAR_LIGHT += s * (0.035 + 0.965 * pow(1.0 - ldh, 5.0)) * max(ndl, 0.0) * LIGHT_COLOR * ATTENUATION * SPECULAR_AMOUNT;
}
