shader_type canvas_item;
// The lantern: its flame is the Toll, its rim is experience.
global uniform sampler2D paint_noise : repeat_enable, filter_linear_mipmap;
uniform float fill = 0.4;
uniform float xp = 0.3;
uniform float full = 0.0;
uniform float drain = 0.0;
uniform vec4 gold : source_color = vec4(0.86, 0.64, 0.31, 1.0);
uniform vec4 lo : source_color = vec4(0.85, 0.26, 0.05, 1.0);
uniform vec4 hi : source_color = vec4(1.0, 0.86, 0.50, 1.0);

float n(vec2 p) { return texture(paint_noise, p).r; }
void fragment() {
	vec2 p = UV * 2.0 - 1.0; float r = length(p); float w = fwidth(r); float ang = atan(p.x, -p.y) / 6.28318 + 0.5; ang = fract(ang + 0.5);
	float inside = smoothstep(0.80 + w, 0.80 - w, r); vec3 c = mix(vec3(0.05, 0.032, 0.024), vec3(0.16, 0.085, 0.04), smoothstep(1.0, 0.0, r) * (0.4 + 0.6 * fill)); float a = inside * 0.93;
	float t = TIME * (0.45 + 0.5 * full); float f1 = n(vec2(p.x * 0.42, p.y * 0.36 + t)); float f2 = n(vec2(p.x * 0.95 + 0.4, p.y * 0.75 + t * 1.7));
	float h = mix(-0.92, 0.80, fill); float top = -p.y - h + (f1 - 0.5) * 0.62 + (f2 - 0.5) * 0.34 - (1.0 - abs(p.x)) * 0.20 * step(0.02, fill); float fl = smoothstep(0.10, -0.12, top) * inside * step(0.005, fill);
	vec3 fc = mix(hi.rgb, lo.rgb, smoothstep(-0.85, 0.08, top)); fc += hi.rgb * smoothstep(0.55, 0.85, f2) * 0.35; c = mix(c, fc, fl * 0.95); c += hi.rgb * smoothstep(0.75, 0.0, r) * fill * 0.10;
	float ring = smoothstep(0.022 + w, 0.022 - w, abs(r - 0.835)); float worn = 0.65 + 0.5 * n(p * 0.5 + 3.0); c = mix(c, gold.rgb * worn, ring); a = max(a, ring);
	float band = smoothstep(0.036 + w, 0.036 - w, abs(r - 0.915)); vec3 bc = mix(vec3(0.09, 0.06, 0.045), hi.rgb, step(ang, xp)); c = mix(c, bc, band); a = max(a, band * 0.92);
	float rim = smoothstep(0.012 + w, 0.012 - w, abs(r - 0.972)); c = mix(c, gold.rgb * worn, rim); a = max(a, rim);
	float halo = full * smoothstep(1.0, 0.80, r) * smoothstep(0.78, 0.84, r) * (0.6 + 0.4 * sin(TIME * 5.0)); c += hi.rgb * halo * 0.8;
	COLOR = vec4(c, a * COLOR.a);
}
