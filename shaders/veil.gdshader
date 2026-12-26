shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled, blend_mix, depth_draw_never;
// The skin of light between one season and the next.
global uniform sampler2D paint_noise : repeat_enable, filter_linear_mipmap;
uniform vec4 col : source_color = vec4(0.6, 0.8, 1.0, 1.0);
uniform float power = 1.6;
void fragment() {
	vec2 p = UV * vec2(1.0, 1.3); float a = texture(paint_noise, p * 0.35 + vec2(TIME * 0.02, -TIME * 0.035)).r; float b = texture(paint_noise, p * 0.8 + vec2(-TIME * 0.03, -TIME * 0.05) + a * 0.25).r; float s = smoothstep(0.35, 0.75, a * 0.5 + b * 0.5);
	vec2 q = abs(UV - 0.5) * 2.0; float arch = length(vec2(q.x, max(0.0, (0.35 - UV.y) * 2.6))); float m = smoothstep(1.0, 0.72, arch) * smoothstep(0.0, 0.12, 1.0 - UV.y + 0.02); float rim = smoothstep(0.55, 0.95, arch) * m;
	ALBEDO = mix(col.rgb * 0.55, vec3(1.0), s * 0.55) * power + col.rgb * rim * 1.6; ALPHA = clamp((0.34 + 0.5 * s + rim * 0.6) * m, 0.0, 0.96);
}
