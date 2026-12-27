shader_type spatial;
render_mode cull_back;
#include "res://shaders/inc/paint.gdshaderinc"
// Carved places: walls projected from the side, floors from above, moss on the ledges, ice you can see into. Vertex colour: r occlusion, g trodden path, b tone, a wetness.
uniform sampler2DArray col_set : source_color, repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2DArray nrm_set : repeat_enable, filter_linear_mipmap_anisotropic;
uniform vec4 layers = vec4(3.0, 0.0, 2.0, 1.0);  // wall, floor, path, litter
uniform float wall_tile = 0.15;
uniform float floor_tile = 0.24;
uniform vec3 wall_col : source_color = vec3(0.35, 0.25, 0.18);
uniform float wall_amt = 0.5;
uniform vec3 floor_col : source_color = vec3(0.4, 0.3, 0.2);
uniform float floor_amt = 0.3;
uniform vec3 moss_col : source_color = vec3(0.4, 0.45, 0.15);
uniform float moss_amt = 0.4;
uniform vec3 vein_col : source_color = vec3(1.0, 0.7, 0.3);
uniform float vein_amt = 0.0;
uniform float ice = 0.0;
uniform float wet = 0.2;
uniform float level = 0.60;
varying vec3 wpos;
varying vec3 wnrm;
varying vec4 chan;

void vertex() { wpos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; sun_v = passing(wpos, MAIN_CAM_INV_VIEW_MATRIX[3].xyz); wnrm = normalize(mat3(MODEL_MATRIX) * NORMAL); chan = vec4(to_srgb(COLOR.rgb), COLOR.a); }

void fragment() {
	vec3 n = nz(wnrm); vec4 pn = texture(paint_noise, wpos.xz * 0.06 + wpos.y * vec2(0.031, 0.047)), p2 = texture(paint_noise, vec2(wpos.x + wpos.z, wpos.y * 1.3) * 0.11); float fz = pn.r - 0.5;
	vec3 b = pow(abs(n), vec3(4.0)); b /= b.x + b.y + b.z; vec3 q = wpos * wall_tile; vec3 cw = vec3(0.0), nw = vec3(0.0);
	if (b.x > 0.02) { cw += mix(texture(col_set, vec3(q.zy, layers.x)).rgb, texture(col_set, vec3(q.yz * 0.31 + 0.4, layers.x)).rgb, 0.4) * b.x; nw += texture(nrm_set, vec3(q.zy, layers.x)).rgb * b.x; }
	if (b.y > 0.02) { cw += texture(col_set, vec3(q.xz, layers.x)).rgb * b.y; nw += texture(nrm_set, vec3(q.xz, layers.x)).rgb * b.y; }
	if (b.z > 0.02) { cw += mix(texture(col_set, vec3(q.xy, layers.x)).rgb, texture(col_set, vec3(q.yx * 0.31 + 0.7, layers.x)).rgb, 0.4) * b.z; nw += texture(nrm_set, vec3(q.xy, layers.x)).rgb * b.z; }
	cw = mix(cw, wall_col * (0.40 + lum(cw) * 1.9), wall_amt); cw *= 0.75 + 0.5 * p2.r; float fl = smoothstep(level - 0.14, level + 0.14, n.y + fz * 0.30 + (nw.b - 0.5) * 0.18);
	vec3 c = cw, t = nw; float r = 0.86 - nw.b * 0.12;
	if (fl > 0.01) {
		vec2 uv = wpos.xz * floor_tile; vec3 cf = texture(col_set, vec3(uv, layers.y)).rgb, nf = texture(nrm_set, vec3(uv, layers.y)).rgb; cf = mix(cf, texture(col_set, vec3(uv.yx * 0.29 + 0.2, layers.y)).rgb, 0.35); cf = mix(cf, floor_col * (0.45 + lum(cf) * 1.6), floor_amt);
		float li = smoothstep(0.58, 0.72, pn.g + (1.0 - chan.r) * 0.25); vec3 cl = texture(col_set, vec3(uv * 1.1, layers.w)).rgb, nl = texture(nrm_set, vec3(uv * 1.1, layers.w)).rgb; cf = mix(cf, cl, li * 0.8); nf = mix(nf, nl, li * 0.8);
		float pt = smoothstep(0.25, 0.65, chan.g + fz * 0.5); vec3 cp = texture(col_set, vec3(uv, layers.z)).rgb, np = texture(nrm_set, vec3(uv, layers.z)).rgb; cf = mix(cf, cp, pt); nf = mix(nf, np, pt); float h = clamp((fl - 0.5) * 2.4 + 0.5 + (nf.b - nw.b) * 0.7, 0.0, 1.0); c = mix(cw, cf, h); t = mix(nw, nf, h); r = mix(r, 0.93 - nf.b * 0.1, h);
	}
	float mo = moss_amt * smoothstep(0.42, 0.78, n.y * 0.35 + pn.a * 0.55 + p2.b * 0.25 + (1.0 - chan.r) * 0.15); c = mix(c, moss_col * (0.35 + 1.1 * lum(c) + 0.5 * p2.g), mo * 0.85); r = mix(r, 0.95, mo);
	c = stroke(c, wpos.xz * 0.05 + wpos.y * vec2(0.037, 0.061), 0.30) * (0.72 + 0.56 * chan.b); float w = clamp(chan.a + wet * smoothstep(0.55, 0.85, p2.a + (1.0 - n.y) * 0.1), 0.0, 1.0); c *= 1.0 - 0.45 * w; r = mix(r, 0.22, w * 0.9);
	vec3 em = vec3(0.0); if (vein_amt > 0.0) { vec2 vq = b.x > b.z ? wpos.zy : wpos.xy; vq += (p2.rb - 0.5) * 1.6; float v = abs(texture(paint_noise, vq * vec2(0.050, 0.021)).g - 0.5) * 2.0; v = smoothstep(0.045, 0.0, v) * smoothstep(0.52, 0.72, pn.b) * smoothstep(0.75, 0.35, abs(n.y)) * (1.0 - fl); em += vein_col * v * vein_amt * (0.75 + 0.25 * sin(TIME * 0.8 + wpos.x * 0.4 + wpos.y)); c = mix(c, vein_col * 0.5, v * min(vein_amt, 1.0) * 0.6); }
	vec3 up3 = abs(n.y) > 0.9 ? vec3(1.0, 0.0, 0.0) : vec3(0.0, 1.0, 0.0); vec3 tx = nz(cross(up3, n)), ty = cross(n, tx); vec2 tt = (t.rg * 2.0 - 1.0) * (1.0 - 0.35 * w); vec3 nn = nz(n + (tx * tt.x - ty * tt.y) * 0.95);
	if (ice > 0.0) {
		// Light goes in, wanders and comes back blue; old cracks hang below the surface.
		vec3 vw = nz((INV_VIEW_MATRIX * vec4(VIEW, 0.0)).xyz); float f = pow(1.0 - clamp(dot(n, vw), 0.0, 1.0), 3.0); vec3 a = wpos - vw * 0.30, d = wpos - vw * 0.85; float k1 = abs(texture(paint_noise, vec2(a.x + a.z, a.y) * 0.17).g - 0.5) * 2.0, k2 = abs(texture(paint_noise, vec2(d.x - d.z, d.y * 0.7) * 0.09 + 0.3).r - 0.5) * 2.0; float cr = smoothstep(0.10, 0.0, k1) * 0.55 + smoothstep(0.13, 0.0, k2) * 0.45; float fr = smoothstep(0.35, 0.8, n.y + fz * 0.5) * 0.85 + smoothstep(0.55, 0.8, pn.a) * 0.25; vec3 deep = wall_col * (0.30 + 0.55 * p2.r); vec3 ic = mix(deep, vec3(0.62, 0.80, 0.95), cr * 0.8 + f * 0.35); ic = mix(ic, vec3(0.86, 0.92, 0.98), clamp(fr, 0.0, 1.0)); c = mix(c, ic, ice); r = mix(r, mix(0.10 + 0.16 * p2.b, 0.72, clamp(fr, 0.0, 1.0)), ice); em += wall_col * ice * (0.07 + 0.16 * cr + 0.20 * f) * (1.0 - clamp(fr, 0.0, 1.0) * 0.7) * mix(0.5, 1.0, chan.r); nn = normalize(mix(nn, n, 0.55 * ice));
	}
	float ao = chan.r; NORMAL = nz((VIEW_MATRIX * vec4(nn, 0.0)).xyz); ALBEDO = c * mix(vec3(0.62, 0.52, 0.55), vec3(1.0), smoothstep(0.0, 0.8, ao)); ROUGHNESS = clamp(r, 0.06, 1.0); SPECULAR = 0.35 + 0.35 * max(w, ice); AO = ao * mix(0.55, 1.0, clamp(t.b * 1.5 + 0.15, 0.0, 1.0)); AO_LIGHT_AFFECT = 0.35; EMISSION = em; IRRADIANCE = room(wpos, nn);
}

void light() {
	float ndl = dot(NORMAL, LIGHT); DIFFUSE_LIGHT += paint_diffuse(ndl, 0.12 + 0.35 * ice, shade_tint.rgb) * LIGHT_COLOR * SUNLIT / 3.14159;
	float ldh; float s = ggx(NORMAL, VIEW, LIGHT, ROUGHNESS, ldh); SPECULAR_LIGHT += s * (0.04 + 0.96 * pow(max(1.0 - ldh, 0.0), 5.0)) * max(ndl, 0.0) * LIGHT_COLOR * SUNLIT * SPECULAR_AMOUNT;
}
