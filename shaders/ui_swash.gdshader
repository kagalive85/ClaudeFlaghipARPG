shader_type canvas_item;
// A wide, soft stroke of ink to sit behind words. It is drawn on and dries away.
global uniform sampler2D paint_noise : repeat_enable, filter_linear_mipmap;
uniform vec2 size = vec2(900.0, 120.0);
uniform vec4 col : source_color = vec4(0.045, 0.030, 0.024, 0.86);
uniform float show = 1.0;
uniform float seed = 0.0;
uniform float soft = 0.42;
uniform float left = 0.0;     // 0 from the middle, 1 from the left, 2 from the right
void fragment() {
	vec2 px = UV * size; float y = abs(UV.y - 0.5) * 2.0; float b1 = texture(paint_noise, vec2(px.x / 1500.0, UV.y * 0.42) + seed).r; float b2 = texture(paint_noise, vec2(px.x / 420.0, UV.y * 1.1) + seed + 0.3).r; float e = texture(paint_noise, vec2(px.x / 330.0, 0.2) + seed).r;
	float x = left < 0.5 ? abs(UV.x - 0.5) * 2.0 : left < 1.5 ? UV.x : 1.0 - UV.x; float v = smoothstep(1.0 - 0.22 * e, soft, y); float h = smoothstep(1.0, 0.45, x + (b1 - 0.5) * 0.5); float dry = smoothstep(0.30, 0.62, b1 * 0.55 + b2 * 0.45 + 0.42 * (1.0 - x)); float wipe = smoothstep(0.0, 0.22, show * 1.35 - x - (b2 - 0.5) * 0.35);
	COLOR = vec4(col.rgb, col.a * v * h * mix(0.55, 1.0, dry) * wipe * COLOR.a);
}
