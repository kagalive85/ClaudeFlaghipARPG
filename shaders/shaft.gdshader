shader_type spatial;
render_mode unshaded, blend_add, cull_disabled, depth_draw_never, shadows_disabled, fog_disabled;
// A slanting column of light: brightest along its middle, thick with dust, gone before it touches anything.
global uniform sampler2D paint_noise : repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D depth_tex : hint_depth_texture, filter_nearest;
uniform vec3 col : source_color = vec3(1.0, 0.85, 0.6);
uniform float k = 1.0;
varying vec3 wpos;
void vertex() { wpos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
void fragment() {
	float f = pow(abs(dot(normalize(NORMAL), VIEW)), 2.2); float d = textureLod(depth_tex, SCREEN_UV, 0.0).r; vec4 p = INV_PROJECTION_MATRIX * vec4(SCREEN_UV * 2.0 - 1.0, d, 1.0); float gap = clamp((VERTEX.z - p.z / p.w) * 0.35, 0.0, 1.0); float near = smoothstep(0.6, 4.0, -VERTEX.z);
	float n = texture(paint_noise, vec2(UV.x * 2.0 + TIME * 0.006, UV.y * 0.35 - TIME * 0.010)).r * 0.6 + texture(paint_noise, wpos.xz * 0.05 + wpos.y * 0.03 + TIME * 0.008).g * 0.7; float a = f * gap * near * smoothstep(0.0, 0.12, UV.y) * (1.0 - smoothstep(0.45, 1.0, UV.y)) * (0.45 + 0.8 * n); ALBEDO = col * k * a * 0.085;
}
