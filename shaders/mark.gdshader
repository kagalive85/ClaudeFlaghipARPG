shader_type spatial;
render_mode unshaded, depth_test_disabled, cull_front, shadows_disabled, blend_mix, fog_disabled;
// Drawn onto whatever ground lies inside a box: warnings, cracks, magic circles, scorch marks.
uniform sampler2D depth_tex : hint_depth_texture, repeat_disable, filter_nearest;
uniform sampler2D pic : hint_default_black, repeat_disable, filter_linear_mipmap;
uniform int shape = 0;        // 0 filling circle, 1 cone, 2 lane, 3 picture, 4 cracks, 5 ring wave, 6 pool
uniform vec3 col : source_color = vec3(1.0, 0.35, 0.12);
uniform vec3 hot : source_color = vec3(1.0, 0.85, 0.5);
uniform float gain = 1.0;
uniform float half_angle = 0.6;
uniform float spin = 0.0;
uniform float inner = 0.0;
instance uniform float fill = 0.0;
instance uniform float fade = 1.0;
global uniform sampler2D paint_noise;

void fragment() {
	float d = texture(depth_tex, SCREEN_UV).r; vec4 v = INV_PROJECTION_MATRIX * vec4(SCREEN_UV * 2.0 - 1.0, d, 1.0); v.xyz /= v.w; vec3 w = (INV_VIEW_MATRIX * vec4(v.xyz, 1.0)).xyz; vec3 l = (inverse(MODEL_MATRIX) * vec4(w, 1.0)).xyz * 2.0;
	if (any(greaterThan(abs(l), vec3(1.0)))) discard;
	vec3 nn = normalize(cross(dFdy(w), dFdx(w)) + vec3(0.0, 1e-9, 0.0)); float lying = smoothstep(0.64, 0.78, abs(nn.y)); if (lying <= 0.0) discard;   // the ground, not the rocks and people on it
	vec2 p = l.xz; float r = length(p); vec4 nz = texture(paint_noise, w.xz * 0.22 + TIME * 0.03); vec4 n2 = texture(paint_noise, w.xz * 0.7 - TIME * 0.05); vec3 c = col; float a = 0.0; float e = 1.0;
	if (shape == 0) {
		if (r > 1.0) discard; float rim = smoothstep(0.90, 0.97, r) * smoothstep(1.0, 0.985, r); float f = smoothstep(fill, fill - 0.05, r); float front = smoothstep(0.07, 0.0, abs(r - fill)); a = rim * 0.95 + f * (0.24 + 0.22 * nz.r) + front * 0.7 + 0.10; c = mix(col, hot, clamp(front + rim * 0.4, 0.0, 1.0)); if (r < inner) a *= 0.0;
	} else if (shape == 1) {
		float an = abs(atan(p.x, p.y)); if (r > 1.0 || an > half_angle) discard; float side = smoothstep(half_angle - 0.05 / max(r, 0.15), half_angle, an); float rim = smoothstep(0.95, 0.985, r); float f = smoothstep(fill, fill - 0.05, r); float front = smoothstep(0.06, 0.0, abs(r - fill)); a = max(rim, side) * 0.8 + f * (0.24 + 0.2 * nz.r) + front * 0.7 + 0.10; c = mix(col, hot, clamp(front + rim * 0.4, 0.0, 1.0));
	} else if (shape == 2) {
		float y = p.y * 0.5 + 0.5; float side = smoothstep(0.86, 0.98, abs(p.x)); float f = smoothstep(fill, fill - 0.04, y); float front = smoothstep(0.05, 0.0, abs(y - fill)); a = side * 0.8 + f * (0.24 + 0.2 * nz.r) + front * 0.7 + 0.10; c = mix(col, hot, clamp(front + side * 0.3, 0.0, 1.0));
	} else if (shape == 3) {
		float s = sin(spin * TIME), k = cos(spin * TIME); vec2 q = mat2(vec2(k, s), vec2(-s, k)) * p; vec4 t = texture(pic, q * 0.5 + 0.5); a = t.a * (0.75 + 0.4 * n2.r); c = mix(col, hot, t.r * 0.7); e = 1.5;
	} else if (shape == 4) {
		vec4 t = texture(pic, p * 0.5 + 0.5); float reach = smoothstep(fill, fill - 0.12, r); a = max(t.r, t.g * 0.55) * reach; c = mix(vec3(0.03, 0.02, 0.02), mix(col, hot, t.r) * 2.0, clamp(t.r * (1.0 - fade * 0.0) + t.g * 0.6, 0.0, 1.0) * gain);
	} else if (shape == 5) {
		float wv = smoothstep(0.10 + 0.05 * nz.r, 0.0, abs(r - fill)); float tail = smoothstep(fill - 0.45, fill, r) * step(r, fill); a = (wv + tail * 0.35 * smoothstep(0.3, 0.7, n2.g)) * smoothstep(1.0, 0.85, r); c = mix(col, hot, wv); e = 1.6;
	} else {
		float edge = r + (nz.r - 0.5) * 0.35; if (edge > 0.92 * fill) discard; float b = smoothstep(0.55, 0.75, n2.r + 0.25 * sin(TIME * 2.0 + nz.g * 20.0)); a = 0.62 + 0.3 * b; float rim = smoothstep(0.92 * fill - 0.14, 0.92 * fill, edge); c = mix(col * (0.45 + 0.6 * nz.b), hot, max(b * 0.5, rim * 0.7));
	}
	ALBEDO = c * e * mix(1.0, gain, shape == 4 ? 0.0 : 1.0); ALPHA = clamp(a, 0.0, 1.0) * fade * lying;
}
