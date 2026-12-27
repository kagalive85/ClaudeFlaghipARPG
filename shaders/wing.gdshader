shader_type spatial;
render_mode cull_disabled, diffuse_burley;
#include "res://shaders/inc/paint.gdshaderinc"
#include "res://shaders/inc/actor_fx.gdshaderinc"
// Moth wings: powdery scales, scalloped bands and a watching eyespot. UV runs root to tip and front to back.
uniform vec3 base : source_color = vec3(0.55, 0.42, 0.30);
uniform vec3 mark : source_color = vec3(1.0, 0.62, 0.24);
varying vec3 wpos;
varying vec4 chan;
void vertex() { wpos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; sun_v = passing(wpos, MAIN_CAM_INV_VIEW_MATRIX[3].xyz); chan = vec4(to_srgb(COLOR.rgb), COLOR.a); }

void fragment() {
	vec2 uv = UV; vec4 ns = texture(paint_noise, uv * vec2(2.2, 1.4)); vec4 fine = texture(paint_noise, uv * vec2(14.0, 9.0));
	float band = sin(uv.x * 26.0 + ns.r * 3.0 + sin(uv.y * 18.0) * 0.7) * 0.5 + 0.5; vec3 c = mix(base * 0.55, base * 1.25, smoothstep(0.25, 0.8, band * 0.6 + ns.g * 0.5));
	float edge = smoothstep(0.80, 0.98, uv.x + 0.05 * sin(uv.y * 40.0)); c = mix(c, base * 0.22, edge); c = mix(c, vec3(0.93, 0.86, 0.70), smoothstep(0.03, 0.0, abs(uv.x - 0.80 - 0.03 * sin(uv.y * 40.0))) * 0.8);
	vec2 e = (uv - vec2(0.60, 0.46)) * vec2(1.0, 1.15); float r = length(e) * (1.0 + 0.10 * (ns.b - 0.5)); float iris = smoothstep(0.17, 0.155, r); vec3 eye = mix(vec3(0.04, 0.02, 0.03), mark, smoothstep(0.055, 0.075, r)); eye = mix(eye, vec3(0.05, 0.03, 0.04), smoothstep(0.125, 0.135, r)); eye = mix(eye, vec3(0.95, 0.88, 0.72), smoothstep(0.148, 0.156, r));
	c = mix(c, eye, iris); c = mix(c, vec3(1.0), smoothstep(0.022, 0.012, length(e - vec2(0.022, -0.024))) * 0.9); float glow = iris * smoothstep(0.055, 0.075, r) * smoothstep(0.135, 0.120, r);
	c *= 0.75 + 0.5 * fine.r; vec3 n = normalize(NORMAL + (fine.g - 0.5) * 0.35 * TANGENT); NORMAL = n; float rough = 0.92; float metal = 0.0; vec3 em; if (!actor_fx(wpos, FRAGCOORD.xy, n, VIEW, c, rough, metal, em)) discard;
	ALBEDO = c * mix(0.6, 1.0, chan.r); ROUGHNESS = rough; METALLIC = metal; SPECULAR = 0.2; EMISSION = em + mark * glow * 1.6; BACKLIGHT = c * 0.7; soft_v = 0.35; ROOM_LIGHT
}

void light() {
	float ndl = dot(NORMAL, LIGHT); vec3 L = LIGHT_COLOR * SUNLIT / 3.14159; DIFFUSE_LIGHT += paint_diffuse(ndl, 0.35, shade_tint.rgb) * L; DIFFUSE_LIGHT += max(-ndl, 0.0) * BACKLIGHT * L * 1.2;
	float f = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 3.0); DIFFUSE_LIGHT += f * 0.9 * clamp(ndl * 0.6 + 0.4, 0.0, 1.0) * L;
}
