shader_type canvas_item;
// A sheet of ink wash with a torn edge and a worn gilded frame.
global uniform sampler2D paint_noise : repeat_enable, filter_linear_mipmap;
uniform vec2 size = vec2(400.0, 300.0);
uniform vec4 ink : source_color = vec4(0.062, 0.043, 0.034, 0.95);
uniform vec4 glow : source_color = vec4(0.30, 0.17, 0.07, 1.0);
uniform vec4 gold : source_color = vec4(0.86, 0.64, 0.31, 1.0);
uniform float rough = 6.0;
uniform float line = 1.0;
uniform float inset = 11.0;
uniform float seed = 0.0;
uniform float paper = 0.0;   // 0 ink, 1 parchment
uniform float open : hint_range(0.0, 1.0) = 1.0;

float n(vec2 p, float s) { return texture(paint_noise, p / s + seed).r; }
float frame(vec2 p, vec2 b, float r) {
	vec2 q = abs(p) - b; float d = max(q.x, q.y); return max(d, r - length(abs(p) - b));
}
void fragment() {
	vec2 px = UV * size; vec2 c = px - size * 0.5; float d = min(min(px.x, size.x - px.x), min(px.y, size.y - px.y));
	float a1 = n(px, 210.0); float a2 = n(px + 40.0, 58.0); float a3 = n(px + 11.0, 19.0); float edge = (a1 * 0.45 + a2 * 0.35 + a3 * 0.2);
	float body = smoothstep(0.0, 2.2, d - rough * edge * 1.6);
	float wash = n(px * vec2(0.7, 1.0), 900.0) * 0.6 + n(px, 260.0) * 0.4; float fibre = n(px * vec2(0.35, 3.0), 160.0);
	vec3 col = mix(ink.rgb, ink.rgb + glow.rgb * 0.16, smoothstep(0.35, 0.75, wash)); col += (fibre - 0.5) * 0.018; col *= 0.86 + 0.24 * smoothstep(size.y, 0.0, px.y);
	float vig = smoothstep(0.0, 90.0, d); col *= mix(0.72, 1.0, vig); float al = ink.a;
	if (paper > 0.0) {
		vec3 pc = mix(vec3(0.80, 0.68, 0.49), vec3(0.93, 0.85, 0.69), smoothstep(0.25, 0.8, wash)); pc += (fibre - 0.5) * 0.07 + (a3 - 0.5) * 0.05;
		pc = mix(pc * vec3(0.52, 0.36, 0.22), pc, smoothstep(0.0, 46.0, d - 14.0 * a2)); float blot = smoothstep(0.52, 0.86, n(px * vec2(1.0, 0.8) + 400.0, 1500.0) * 0.65 + a1 * 0.35); pc = mix(pc, pc * vec3(0.88, 0.76, 0.58), blot * 0.55); float ring = 1.0 - smoothstep(0.0, 5.0, abs(length((px - size * vec2(0.86, 0.80)) * (1.0 + (a2 - 0.5) * 0.05)) - 74.0)); pc *= 1.0 - ring * 0.10 * a1 * 1.6; col = mix(col, pc, paper); al = mix(al, 1.0, paper);
	}
	float s1 = abs(frame(c, size * 0.5 - inset, 15.0)); float s2 = abs(frame(c, size * 0.5 - inset - 5.0, 12.0)); float wear = smoothstep(0.24, 0.52, a2 * 0.6 + a3 * 0.4);
	float ln = (smoothstep(1.5, 0.5, s1) + 0.45 * smoothstep(1.0, 0.2, s2)) * mix(0.35, 1.0, wear) * line;
	vec2 k = abs(c) - (size * 0.5 - inset); float dia = abs(k.x) + abs(k.y); ln = max(ln, smoothstep(4.4, 3.2, dia) * line);
	float sheen = 0.80 + 0.45 * sin((px.x + px.y) * 0.011 + TIME * 0.35 + a1 * 6.0); vec3 gc = mix(gold.rgb, vec3(0.42, 0.27, 0.12), paper * 0.7) * mix(sheen, 1.0, paper);
	col = mix(col, gc, clamp(ln, 0.0, 1.0) * 0.92);
	float wipe = smoothstep(0.0, 0.10, open * 1.12 - (abs(c.x) / size.x * 1.7 + (a2 - 0.5) * 0.24));
	COLOR = vec4(col, body * al * wipe) * COLOR.a;
	COLOR.rgb = col;
}
