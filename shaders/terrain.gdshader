shader_type spatial;
render_mode cull_back, world_vertex_coords;
#include "res://shaders/inc/paint.gdshaderinc"
// Ground: shared grid patches lifted by the height map, five painted layers blended by height, cliffs projected from the side.
uniform sampler2D height_map : filter_linear, repeat_disable;
uniform sampler2D cover_map : filter_linear, repeat_disable;   // r path up to one half, paving above; g litter, b rock, a wet
uniform sampler2D growth_map : filter_linear, repeat_disable;  // r grass, g tone, b tone2, a occlusion
uniform sampler2DArray col_set : source_color, repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2DArray nrm_set : repeat_enable, filter_linear_mipmap_anisotropic;
uniform float region = 1024.0;
uniform float lo = 0.0;
uniform float span = 100.0;
uniform float tile = 0.22;
uniform vec3 tone_a : source_color = vec3(0.62, 0.50, 0.22);
uniform vec3 tone_b : source_color = vec3(0.44, 0.44, 0.18);
uniform float tone_amt = 0.35;
uniform vec3 sward_a : source_color = vec3(0.72, 0.56, 0.20);
uniform vec3 sward_b : source_color = vec3(0.50, 0.50, 0.16);
uniform vec3 sward_c : source_color = vec3(0.80, 0.34, 0.12);
uniform float sward_amt = 0.8;   // how much the ground under a meadow takes its colour
uniform float path_lum = 1.0;    // how bright paths and paving are
uniform float lawn = 0.0;        // mown in stripes
uniform float ripple = 0.0;      // wind-drawn sand
uniform vec3 old_sand = vec3(1.0); // the darker sand that shows between the drifts
uniform float path_layer = 2.0;
uniform vec2 laid = vec2(0.0);   // paving made of laid stones: how freely its patches may be shifted along and across the courses
uniform vec3 snow_col : source_color = vec3(0.86, 0.91, 0.98);
uniform vec3 glow_col : source_color = vec3(0.0);
varying vec3 wpos;
varying vec2 guv;

float h_at(vec2 uv) { return texture(height_map, uv).r * span + lo; }

void vertex() {
	vec3 w = VERTEX; guv = (w.xz + region * 0.5 + 0.5) / (region + 1.0); w.y = h_at(guv) - COLOR.r * 6.0; VERTEX = w; wpos = w; sun_v = passing(wpos, MAIN_CAM_INV_VIEW_MATRIX[3].xyz);
	float e = 1.0 / (region + 1.0); vec3 n = normalize(vec3(h_at(guv - vec2(e, 0)) - h_at(guv + vec2(e, 0)), 2.0, h_at(guv - vec2(0, e)) - h_at(guv + vec2(0, e)))); NORMAL = n;
}

void sample_flat(float l, vec2 uv, vec2 gx, vec2 gy, float d, out vec3 c, out vec3 n) {
	// Two scales break the tiling.
	float k = clamp(d / 70.0, 0.18, 0.72); vec3 b = textureGrad(col_set, vec3(uv.yx * 0.23 + 0.37, l), gx.yx * 0.23, gy.yx * 0.23).rgb; c = mix(textureGrad(col_set, vec3(uv, l), gx, gy).rgb, b, k); n = textureGrad(nrm_set, vec3(uv, l), gx, gy).rgb; n.b = mix(n.b, lum(b), k * 0.5);
}

void sample_laid(float l, vec2 uv, vec2 gx, vec2 gy, out vec3 c, out vec3 n) {
	// Every patch of a few metres is cut from another part of the texture, so nothing repeats. Where two patches meet, the taller stone wins.
	float q = textureLod(paint_noise, uv * 0.027, 0.0).r * 11.0 + textureLod(paint_noise, uv * 0.0071 + 0.43, 0.0).g * 7.0, i = floor(q), f = q - i; vec2 a = fract(sin(vec2(12.9, 78.2) * (i + 1.0)) * 43.7) * laid, b = fract(sin(vec2(12.9, 78.2) * (i + 2.0)) * 43.7) * laid;
	vec3 ca = textureGrad(col_set, vec3(uv + a, l), gx, gy).rgb, cb = textureGrad(col_set, vec3(uv + b, l), gx, gy).rgb, na = textureGrad(nrm_set, vec3(uv + a, l), gx, gy).rgb, nb = textureGrad(nrm_set, vec3(uv + b, l), gx, gy).rgb;
	float k = smoothstep(0.38, 0.62, f + (nb.b - na.b) * 0.5); c = mix(ca, cb, k) * (0.84 + 0.32 * textureLod(paint_noise, uv * 0.055 + 0.2, 0.0).b); n = mix(na, nb, k);
}

void fragment() {
	vec4 cv = texture(cover_map, guv); float pv = smoothstep(0.02, 0.98, clamp(cv.r * 2.0 - 1.0, 0.0, 1.0)); cv.r = min(cv.r * 2.0, 1.0); vec4 gr = texture(growth_map, guv); float dist = length(CAMERA_POSITION_WORLD - wpos); vec2 uv = wpos.xz * tile; float e = 1.0 / (region + 1.0); vec3 px = dFdx(wpos) * tile, py = dFdy(wpos) * tile;
	vec3 wn = normalize(vec3(h_at(guv - vec2(e, 0)) - h_at(guv + vec2(e, 0)), 2.0, h_at(guv - vec2(0, e)) - h_at(guv + vec2(0, e))));
	float fuzz = texture(paint_noise, wpos.xz * 0.05).r - 0.5; float slope = 1.0 - wn.y;
	// Little ledges in the middle of a cliff belong to the cliff, not to the meadow.
	vec3 wide = normalize(vec3(h_at(guv - vec2(e * 5.0, 0)) - h_at(guv + vec2(e * 5.0, 0)), 10.0, h_at(guv - vec2(0, e * 5.0)) - h_at(guv + vec2(0, e * 5.0)))); float crag = smoothstep(0.34, 0.52, 1.0 - wide.y + fuzz * 0.10);
	float wl = cv.g * (1.0 - crag * 0.8) + fuzz * 0.35, wp = cv.r + fuzz * 0.18, wr = max(max(cv.b, crag * 0.62), smoothstep(0.24, 0.46, slope + fuzz * 0.16));
	vec4 w = vec4(1.0, smoothstep(0.15, 0.85, wl) * 1.7, smoothstep(0.2, 0.7, wp) * 3.0, smoothstep(0.1, 0.75, wr) * 5.0); w.x *= 1.0 - smoothstep(0.55, 1.0, cv.r);
	// Only touch the materials that are really here.
	vec3 c0 = vec3(0.0), n0 = vec3(0.5), c1 = c0, n1 = n0, c2 = c0, n2 = n0, c3 = c0, n3 = n0; float pl = pv + fuzz * 0.5 > 0.5 ? 4.0 : path_layer, ps = pl > 3.5 ? 1.35 : 1.0; float top = max(max(w.x, w.y), max(w.z, w.w)); vec3 bw = pow(abs(wn), vec3(5.0)); bw /= bw.x + bw.y + bw.z;
	if (w.x > top * 0.12) { sample_flat(0.0, uv, px.xz, py.xz, dist, c0, n0); c0 = mix(c0, mix(tone_a, tone_b, gr.g) * (0.5 + lum(c0) * 1.35), tone_amt * (0.7 + 0.6 * gr.b)); float gk = smoothstep(0.12, 0.45, gr.r * (0.55 + 0.75 * texture(paint_noise, wpos.xz * 0.021).r)) * sward_amt * (1.0 - season.x * 0.6); c0 = mix(c0, meadow(wpos.xz, gr.g, 0.0, sward_a, sward_b, sward_c) * mow(wpos.xz, lawn) * mix(0.44, 0.78, smoothstep(30.0, 110.0, dist)) * (0.72 + lum(c0) * 0.9), gk); } else w.x = 0.0;
	if (w.y > top * 0.12) sample_flat(1.0, uv * 1.1, px.xz * 1.1, py.xz * 1.1, dist, c1, n1); else w.y = 0.0;
	if (w.z > top * 0.12) { if (pl > 3.5 && laid.x > 0.0) sample_laid(pl, uv * ps, px.xz * ps, py.xz * ps, c2, n2); else sample_flat(pl, uv * ps, px.xz * ps, py.xz * ps, dist, c2, n2); c2 *= path_lum; } else w.z = 0.0;
	if (w.w > top * 0.12) { vec3 q = wpos * tile * 0.45, qx = px * 0.45, qy = py * 0.45; n3 = vec3(0.0); if (bw.x > 0.02) { c3 += textureGrad(col_set, vec3(q.zy, 3.0), qx.zy, qy.zy).rgb * bw.x; n3 += textureGrad(nrm_set, vec3(q.zy, 3.0), qx.zy, qy.zy).rgb * bw.x; } if (bw.z > 0.02) { c3 += textureGrad(col_set, vec3(q.xy, 3.0), qx.xy, qy.xy).rgb * bw.z; n3 += textureGrad(nrm_set, vec3(q.xy, 3.0), qx.xy, qy.xy).rgb * bw.z; } if (bw.y > 0.02) { c3 += textureGrad(col_set, vec3(q.xz, 3.0), qx.xz, qy.xz).rgb * bw.y; n3 += textureGrad(nrm_set, vec3(q.xz, 3.0), qx.xz, qy.xz).rgb * bw.y; } float fk = smoothstep(25.0, 130.0, dist); vec4 big = texture(paint_noise, vec2((wpos.x + wpos.z) * 0.0045, wpos.y * 0.013)), str = texture(paint_noise, vec2((wpos.x - wpos.z) * 0.0016, wpos.y * 0.034)); if (fk > 0.01) {
		// From far away the same rock is painted again at the size of a cliff, so that big faces keep their cracks and ledges.
		bool side = bw.x > bw.z; vec2 fa = side ? wpos.zy : wpos.xy, fx = side ? px.zy : px.xy, fy = side ? py.zy : py.xy; vec3 l = vec3(fa * tile * 0.085, 3.0), k = vec3(fa.x * tile * 0.026 + 0.31, fa.y * tile * 0.034, 3.0);
		vec3 a1 = textureGrad(col_set, l, fx * 0.085, fy * 0.085).rgb, a2 = textureGrad(col_set, k, fx * 0.03, fy * 0.03).rgb; vec3 n1f = textureGrad(nrm_set, l, fx * 0.085, fy * 0.085).rgb, n2f = textureGrad(nrm_set, k, fx * 0.03, fy * 0.03).rgb;
		vec3 far_c = mix(a1, a2, 0.55); float d3 = lum(far_c) / 0.42; far_c *= mix(1.0, d3, 0.75) * (0.62 + 0.55 * (big.r * 0.5 + str.g * 0.5) * 1.25); c3 = mix(c3, far_c, fk * 0.9); n3 = mix(n3, vec3(0.5) + ((n1f + n2f) - vec3(1.0)) * 0.75, fk * 0.9);
	}
		// Weathering: beds of warm and cool stone, dark seams between them, and stains where water has run down for a thousand years.
		float al = bw.x > bw.z ? wpos.z : wpos.x, bed = wpos.y + (big.g - 0.5) * 11.0 + (str.g - 0.5) * 5.0; float fine = texture(paint_noise, vec2(al * 0.004 + 0.2, bed * 0.047)).r, seam = smoothstep(0.80, 0.98, abs(fract(bed * 0.104) * 2.0 - 1.0)) * smoothstep(0.35, 0.62, texture(paint_noise, vec2(al * 0.011, bed * 0.02)).a + 0.08), steep = clamp(1.0 - bw.y * 1.6, 0.0, 1.0);
		float stain = smoothstep(0.50, 0.78, texture(paint_noise, vec2(al * 0.050 + big.r * 0.06, wpos.y * 0.0045)).g) * smoothstep(0.30, 0.62, texture(paint_noise, vec2(al * 0.013, wpos.y * 0.009 + 0.3)).b + 0.06);
		vec3 bedc = mix(vec3(0.46, 0.42, 0.62), vec3(1.34, 1.12, 0.86), smoothstep(0.34, 0.62, fine * 0.8 + big.r * 0.2)); c3 *= mix(vec3(1.0), bedc, 0.9 * steep) * (1.0 - seam * 0.58 * steep) * mix(vec3(1.0), vec3(0.46, 0.44, 0.56), stain * steep * 0.9); n3.g -= seam * steep * 0.30;
		c3 *= 0.80 + 0.40 * str.r; } else w.w = 0.0;
	// Height blend: the taller surface wins where two meet.
	w *= vec4(0.35 + n0.b, 0.35 + n1.b, 0.35 + n2.b, 0.35 + n3.b); float m = max(max(w.x, w.y), max(w.z, w.w)) * 0.62; w = max(w - m, 0.0); w /= w.x + w.y + w.z + w.w;
	vec2 rp = vec2(0.0); float rs = 0.0;
	if (ripple > 0.0 && w.x > 0.02) {
		// Wind-drawn sand: ripples underfoot, longer ones beyond them, and older sand laid bare between the drifts.
		float wide_ = texture(paint_noise, wpos.xz * 0.0043 + 0.17).g, mid_ = texture(paint_noise, wpos.xz * 0.019 + 0.4).r, wa = texture(paint_noise, wpos.xz * 0.011).r * 7.0 + texture(paint_noise, wpos.xz * 0.047).r * 1.5, flat_ = w.x * ripple * smoothstep(0.42, 0.18, slope); vec2 rd = vec2(0.87, 0.49);
		c0 = mix(c0, c0 * old_sand, smoothstep(0.40, 0.66, wide_ * 0.62 + mid_ * 0.38) * ripple * 0.85); float am = (0.40 + 0.60 * smoothstep(0.20, 0.50, mid_)) * flat_;
		float f1 = dot(wpos.xz, rd) * 13.0 + wa * 7.0, f2 = dot(wpos.xz, vec2(0.95, 0.30)) * 1.7 + wa * 2.4, k1 = (1.0 - smoothstep(9.0, 34.0, dist)), k2 = 1.0 - smoothstep(130.0, 300.0, dist); f1 += 0.55 * sin(f1); f2 += 0.6 * sin(f2);
		rp = rd * (cos(f1) * 0.46 * k1 + cos(f2) * 0.44 * k2) * am; rs = (sin(f1) * 0.085 * k1 + sin(f2) * 0.12 * k2) * am;
	}

	vec3 c = c0 * w.x + c1 * w.y + c2 * w.z + c3 * w.w; c *= 1.0 + rs; vec3 n = n0 * w.x + n1 * w.y + n2 * w.z + n3 * w.w; n.rg += vec2(-rp.x, rp.y) * 0.5; float r = mix(0.95, 0.78, w.w) - n.b * 0.10;
	c = stroke(c, wpos.xz * 0.035, 0.22) * mix(0.80, 1.12, gr.a); float ao = mix(0.45, 1.0, clamp(n.b * 1.5 + 0.15, 0.0, 1.0));
	// Water's edge, rain, snow
	float wet = clamp(cv.a * 0.85 + season.y * 0.5, 0.0, 1.0); c *= mix(1.0, 0.52, wet); r = mix(r, 0.28, wet * smoothstep(0.75, 0.2, n.b));
	float sn = season.x * smoothstep(0.60, 0.80, wn.y + fuzz * 0.2) * (1.0 - cv.a * 0.7); sn = smoothstep(0.35, 0.65, sn * 1.25 - n.b * 0.25 - cv.r * 0.32 + fuzz * 0.3); c = mix(c, snow_col, sn); r = mix(r, 0.62, sn);
	vec2 t = (n.rg * 2.0 - 1.0) * mix(1.0, 0.35, sn) * mix(1.0, 0.45, clamp(dist / 120.0, 0.0, 1.0) * (1.0 - w.w)); vec3 nn = nz(wn + vec3(t.x, 0.0, -t.y) * (1.0 - bw.x * 0.6) + vec3(0.0, t.y * (bw.x + bw.z) * 0.6, 0.0));
	NORMAL = nz((VIEW_MATRIX * vec4(nn, 0.0)).xyz); ALBEDO = c; ROUGHNESS = r; SPECULAR = 0.3 + wet * 0.3; AO = ao * mix(0.65, 1.0, gr.a); AO_LIGHT_AFFECT = 0.25; EMISSION = glow_col * smoothstep(0.72, 1.0, n1.b) * w.y;
}

void light() {
	float ndl = dot(NORMAL, LIGHT); DIFFUSE_LIGHT += paint_diffuse(ndl, 0.10, shade_tint.rgb) * LIGHT_COLOR * SUNLIT / 3.14159;
	float ldh; float s = ggx(NORMAL, VIEW, LIGHT, ROUGHNESS, ldh); SPECULAR_LIGHT += s * (0.035 + 0.965 * pow(max(1.0 - ldh, 0.0), 5.0)) * max(ndl, 0.0) * LIGHT_COLOR * SUNLIT * SPECULAR_AMOUNT;
}
