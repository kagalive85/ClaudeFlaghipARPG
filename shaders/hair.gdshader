shader_type spatial;
render_mode cull_disabled;
#include "res://shaders/inc/paint.gdshaderinc"
#include "res://shaders/inc/actor_fx.gdshaderinc"
uniform sampler2D strands : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform vec3 base : source_color = vec3(0.2, 0.13, 0.09);
uniform float cut = 0.38;
uniform float shine = 0.6;
uniform float gain = 2.4;
uniform float glow = 0.0;
varying vec3 wpos;
varying float ao_v;
void vertex() { wpos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; sun_v = passing(wpos, MAIN_CAM_INV_VIEW_MATRIX[3].xyz); ao_v = to_srgb(COLOR.rgb).r; }

void fragment() {
	vec4 t = texture(strands, UV); vec2 ts = vec2(textureSize(strands, 0)); vec2 dx = dFdx(UV * ts), dy = dFdy(UV * ts); float mip = max(0.0, 0.5 * log2(max(dot(dx, dx), dot(dy, dy)))); float a = t.a * (1.0 + mip * 0.22);
	vec3 n = nz(NORMAL);   // the engine has already turned it towards the viewer on the back of a strand
	float l = lum(t.rgb); vec3 c = base * mix(0.35, gain, clamp(l * 1.35, 0.0, 1.0)); c = stroke(c, UV * 4.0, 0.22); c /= 1.0 + max(max(c.r, max(c.g, c.b)) - 0.30, 0.0) * 1.1;   // silver, not a lamp
	float r = 0.48; float m = 0.0; vec3 em;
	if (a < cut || !actor_fx(wpos, FRAGCOORD.xy, n, VIEW, c, r, m, em)) discard;
	NORMAL = n; ALBEDO = c * mix(0.45, 1.0, ao_v); ROUGHNESS = r; SPECULAR = 0.35; AO = ao_v; AO_LIGHT_AFFECT = 0.4; EMISSION = em + base * glow * (0.4 + l); ROOM_LIGHT
}

void light() {
	float ndl = dot(NORMAL, LIGHT); vec3 L = LIGHT_COLOR / 3.14159; L *= SUNLIT / (1.0 + 0.25 * max(max(L.r, max(L.g, L.b)) - 1.2, 0.0)); DIFFUSE_LIGHT += paint_diffuse(ndl, 0.45, vec3(1.0, 0.85, 0.7)) * L; DIFFUSE_LIGHT += pow(clamp(dot(VIEW, -LIGHT), 0.0, 1.0), 4.0) * 0.5 * L;
	vec3 T = nz(cross(NORMAL, cross((VIEW_MATRIX * vec4(0.0, 1.0, 0.0, 0.0)).xyz, NORMAL)) + 0.001); vec3 h = nz(LIGHT + VIEW); float th = dot(normalize(T + NORMAL * 0.18), h); float s = pow(max(1.0 - th * th, 0.0), 34.0) * smoothstep(-0.2, 0.5, ndl); SPECULAR_LIGHT += s * shine * (ALBEDO * 2.2 + 0.04) * LIGHT_COLOR * SUNLIT * 0.32;
}
