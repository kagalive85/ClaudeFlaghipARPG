shader_type spatial;
render_mode unshaded, cull_disabled, blend_add, shadows_disabled, fog_disabled;
// Lightning, chains, light shafts and beams. UV.y runs along the length, UV.x across it.
uniform vec3 col : source_color = vec3(0.6, 0.5, 1.0);
uniform vec3 core : source_color = vec3(1.0);
uniform float power = 3.0;
uniform float flow = 3.0;
uniform float soft = 0.0;     // 1 for shafts of light
instance uniform float fade = 1.0;
global uniform sampler2D paint_noise;
void fragment() {
	float x = min(abs(UV.x * 2.0 - 1.0), 1.0); float n = texture(paint_noise, vec2(UV.x * 0.4, UV.y * 0.5 - TIME * flow * 0.2)).g; float a = mix(smoothstep(1.0, 0.0, x), pow(1.0 - x, 2.0) * smoothstep(1.0, 0.55, UV.y) * smoothstep(0.0, 0.06, UV.y), soft); float k = smoothstep(0.30, 0.0, x) * (1.0 - soft);
	ALBEDO = mix(col, core, k) * power * (0.6 + 0.8 * n); ALPHA = clamp((a * a + k) * fade * (0.55 + 0.7 * n), 0.0, 1.0);
}
