shader_type spatial;
render_mode cull_back, world_vertex_coords;
#include "res://shaders/inc/paint.gdshaderinc"
// Clipped hedges: a wall of small leaves laid on from three sides. Vertex colour: r occlusion.
uniform sampler2D wall : repeat_enable, filter_linear_mipmap_anisotropic;   // r light and dark, g and b slope, a depth
uniform vec3 ramp_a : source_color = vec3(0.29, 0.44, 0.15);
uniform vec3 ramp_b : source_color = vec3(0.44, 0.54, 0.19);
uniform vec3 ramp_c : source_color = vec3(0.64, 0.60, 0.23);
uniform float size = 1.35;         // metres one tile covers
varying vec3 wpos;
varying vec3 wnrm;
varying float occ;

void vertex() { wpos = VERTEX; sun_v = passing(wpos, MAIN_CAM_INV_VIEW_MATRIX[3].xyz); wnrm = NORMAL; occ = to_srgb(COLOR.rgb).r; }

void fragment() {
	vec3 g = nz(wnrm), q = pow(abs(g), vec3(5.0)); q /= q.x + q.y + q.z; vec3 p = wpos / size + texture(paint_noise, wpos.xz * 0.07 + wpos.y * 0.05).rgb * 0.10;
	vec4 a = texture(wall, p.zy), b = texture(wall, p.xz + 0.37), c = texture(wall, p.xy + 0.71); vec4 t = a * q.x + b * q.y + c * q.z; vec2 ta = a.gb * 2.0 - 1.0, tb = b.gb * 2.0 - 1.0, tc = c.gb * 2.0 - 1.0;
	vec3 n = nz(g + vec3(0.0, ta.y, ta.x) * q.x * 0.9 + vec3(tb.x, 0.0, tb.y) * q.y * 0.9 + vec3(tc.x, tc.y, 0.0) * q.z * 0.9);
	float big = texture(paint_noise, wpos.xz * 0.19 + vec2(wpos.y * 0.23, -wpos.y * 0.17)).r, k = clamp((big - 0.3) * 1.5 + (t.r - 0.45) * 0.55 + (texture(paint_noise, wpos.xz * 0.013).g - 0.5) * 0.6, 0.0, 1.0); vec3 col = k < 0.5 ? mix(ramp_a, ramp_b, k * 2.0) : mix(ramp_b, ramp_c, k * 2.0 - 1.0);
	col *= (0.16 + 1.55 * t.r) * mix(vec3(0.66, 0.60, 0.78), vec3(1.14, 1.10, 1.0), smoothstep(0.30, 0.66, big)); col = stroke(col, wpos.xz * 0.21 + wpos.y * vec2(0.17, 0.33), 0.25);
	float ao = mix(0.35, 1.0, t.a) * mix(0.45, 1.0, occ), sn = season.x * smoothstep(0.35, 0.8, n.y + t.r * 0.3 - 0.1); col = mix(col, vec3(0.88, 0.92, 0.98), sn);
	NORMAL = nz((VIEW_MATRIX * vec4(n, 0.0)).xyz); ALBEDO = col; ROUGHNESS = 0.62; SPECULAR = 0.35; AO = ao; AO_LIGHT_AFFECT = 0.45; ROOM_LIGHT
}

void light() {
	float ndl = dot(NORMAL, LIGHT); vec3 L = LIGHT_COLOR * SUNLIT / 3.14159; DIFFUSE_LIGHT += paint_diffuse(ndl, 0.30, shade_tint.rgb) * L; float ldh; float s = ggx(NORMAL, VIEW, LIGHT, ROUGHNESS, ldh); SPECULAR_LIGHT += min(s * 0.035, 0.6) * max(ndl, 0.0) * LIGHT_COLOR * SUNLIT * SPECULAR_AMOUNT;
}
