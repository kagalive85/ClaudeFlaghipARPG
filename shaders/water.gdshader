shader_type spatial;
render_mode cull_disabled, depth_draw_always;
#include "res://shaders/inc/paint.gdshaderinc"
// Rivers and lakes. UV.x across, UV.y along in metres; COLOR.r marks flowing water.
uniform sampler2D screen : hint_screen_texture, repeat_disable, filter_linear_mipmap;
uniform sampler2D depth_t : hint_depth_texture, repeat_disable, filter_nearest;
uniform sampler2D ripples : hint_normal, repeat_enable, filter_linear_mipmap_anisotropic;
uniform vec3 shallow : source_color = vec3(0.25, 0.42, 0.38);
uniform vec3 deep : source_color = vec3(0.035, 0.10, 0.12);
uniform vec3 foam_col : source_color = vec3(0.95, 0.92, 0.84);
uniform float clear = 0.45;
uniform float flow = 1.0;
uniform float ice = 0.0;
uniform float chop = 1.0;
uniform float swell = 0.0;      // height of the long waves of an open sea, metres
varying vec3 wpos;

void vertex() {
	wpos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	if (swell > 0.0) {
		vec2 p = wpos.xz; float t = TIME; vec2 k1 = vec2(0.11, 0.17), k2 = vec2(-0.21, 0.13), k3 = vec2(0.31, 0.37); vec3 ph = vec3(dot(p, k1) + t * 0.8, dot(p, k2) + t * 1.1, dot(p, k3) + t * 1.6); float a = swell * (1.0 - smoothstep(180.0, 300.0, length(p)));
		VERTEX.y += a * (sin(ph.x) * 0.5 + sin(ph.y) * 0.3 + sin(ph.z) * 0.2); vec2 g = k1 * cos(ph.x) * 0.5 + k2 * cos(ph.y) * 0.3 + k3 * cos(ph.z) * 0.2; NORMAL = normalize(vec3(-g.x * a, 1.0, -g.y * a)); wpos.y = VERTEX.y;
	}
}

void fragment() {
	float t = TIME; vec2 a, b; if (COLOR.r > 0.5) { a = vec2(UV.x * 3.0, UV.y * 0.16 - t * 0.20 * flow); b = vec2(UV.x * 5.0 + 0.3, UV.y * 0.31 - t * 0.33 * flow); } else { a = wpos.xz * 0.07 + vec2(t * 0.010, t * 0.007); b = wpos.xz * 0.16 - vec2(t * 0.013, -t * 0.009); }
	vec4 na = texture(paint_noise, a), nb = texture(paint_noise, b); float hh = na.r * 0.6 + nb.r * 0.4; vec3 dpx = dFdx(wpos), dpy = dFdy(wpos); vec3 n = nz((INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz); if (n.y < 0.0) n = -n; vec4 na2 = texture(paint_noise, a + vec2(0.012, 0.0)), na3 = texture(paint_noise, a + vec2(0.0, 0.012)), nb2 = texture(paint_noise, b + vec2(0.012, 0.0)), nb3 = texture(paint_noise, b + vec2(0.0, 0.012));
	vec2 g = vec2(na.r - na2.r + (nb.r - nb2.r) * 0.7, na.r - na3.r + (nb.r - nb3.r) * 0.7) * 5.0 * chop; g *= mix(1.0, 0.12, ice); vec3 wn = nz(n + vec3(g.x, 0.0, g.y)); vec3 vn = nz((VIEW_MATRIX * vec4(wn, 0.0)).xyz);
	float d = texture(depth_t, SCREEN_UV).r; vec4 up = INV_PROJECTION_MATRIX * vec4(SCREEN_UV * 2.0 - 1.0, d, 1.0); float zb = -up.z / up.w, zs = -VERTEX.z; float thick = max(zb - zs, 0.0); vec2 off = vn.xy * 0.035 * clamp(thick, 0.0, 1.0); float d2 = texture(depth_t, SCREEN_UV + off).r; vec4 up2 = INV_PROJECTION_MATRIX * vec4((SCREEN_UV + off) * 2.0 - 1.0, d2, 1.0); float zb2 = -up2.z / up2.w; if (zb2 < zs) { off = vec2(0.0); zb2 = zb; } thick = max(zb2 - zs, 0.0);
	vec3 behind = textureLod(screen, SCREEN_UV + off, 0.0).rgb; float ab = 1.0 - exp(-thick * clear); vec3 body = mix(shallow, deep, clamp(thick * 0.22, 0.0, 1.0)); float f = pow(1.0 - clamp(dot(vn, VIEW), 0.0, 1.0), 4.0);
	float edge = 1.0 - smoothstep(0.0, 0.55, thick + (hh - 0.5) * 0.7); float line = smoothstep(0.72, 0.80, nb.g * 0.55 + na.b * 0.45) * 0.0; float streak = COLOR.r * smoothstep(0.60, 0.72, texture(paint_noise, vec2(UV.x * 2.2, UV.y * 0.055 - t * 0.075 * flow)).g * 0.6 + nb.r * 0.45); float foam = clamp(edge * 0.85 + streak * 0.55 + line, 0.0, 1.0) * (1.0 - ice);
	vec3 c = mix(body, foam_col, foam); float fr = ice * smoothstep(0.35, 0.6, texture(paint_noise, wpos.xz * 0.045).r + 0.12); c = mix(c, mix(vec3(0.55, 0.74, 0.84), vec3(0.87, 0.93, 0.97), texture(paint_noise, wpos.xz * 0.19).g), max(fr, ice * 0.82)); float op = clamp(max(ab, foam) + ice * 0.9, 0.0, 1.0);
	ALBEDO = c * op; EMISSION = behind * (1.0 - op) * (1.0 - f * 0.6); ROUGHNESS = mix(0.045, 0.6, max(foam, ice * 0.35)); SPECULAR = 0.6; METALLIC = 0.0; NORMAL = vn;
}
