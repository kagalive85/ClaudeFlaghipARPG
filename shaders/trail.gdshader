shader_type spatial;
render_mode unshaded, cull_disabled, blend_add, shadows_disabled, fog_disabled;
// Ribbon behind a weapon. UV.x is age (0 new, 1 gone), UV.y runs from the guard to the tip.
uniform vec3 col : source_color = vec3(1.0, 0.8, 0.5);
uniform vec3 core : source_color = vec3(1.0, 0.95, 0.85);
uniform float power = 1.6;
global uniform sampler2D paint_noise;
void fragment() {
	float n = texture(paint_noise, vec2(UV.x * 0.35 - TIME * 0.2, UV.y * 0.9)).g; float s = texture(paint_noise, vec2(UV.x * 0.15, UV.y * 3.5)).r;
	float a = (1.0 - UV.x); a *= a; float edge = smoothstep(0.0, 0.25, UV.y) * smoothstep(1.0, 0.94, UV.y); float tip = smoothstep(0.72, 0.97, UV.y);
	float k = a * edge * mix(0.35 + 0.65 * smoothstep(0.35, 0.65, s + n * 0.3), 1.0, tip); ALBEDO = mix(col, core, tip * a) * power * (0.55 + 0.9 * tip); ALPHA = clamp(k, 0.0, 1.0) * COLOR.a;
}
