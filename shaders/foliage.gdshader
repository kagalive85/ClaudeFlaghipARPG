shader_type spatial;
render_mode cull_disabled, world_vertex_coords;
#include "res://shaders/inc/paint.gdshaderinc"
#include "res://shaders/inc/lod.gdshaderinc"
// Leaves on trees and bushes. Vertex colour: r crown depth, g height, b reach. Instance colour rgb tint, a sway phase.
uniform sampler2D leaf : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform vec3 ramp_a : source_color = vec3(0.86, 0.36, 0.10);
uniform vec3 ramp_b : source_color = vec3(0.93, 0.66, 0.18);
uniform vec3 ramp_c : source_color = vec3(0.62, 0.17, 0.08);
uniform float own_colour = 0.0;     // keep the texture's own colour (flowers)
uniform float cut = 0.42;
uniform float sway = 1.0;
uniform float glow = 0.0;
uniform float bare = 0.0;           // drops this share of the leaves
varying vec4 vc;
varying vec3 tint_v;
varying vec3 wpos;

void vertex() {
	vec3 o = MODEL_MATRIX[3].xyz; float lvq; lod_fade = lod_vis(o, MAIN_CAM_INV_VIEW_MATRIX[3].xyz, INSTANCE_CUSTOM, lvq); lod_flip = lvq; vec3 w = VERTEX; vc = COLOR; float ph = dot(o.xz, vec2(0.13, 0.17)); vec2 wd = normalize(wind.xy); float g = textureLod(paint_noise, o.xz * 0.012 - wd * wind.w * 0.045, 0.0).r;
	float h = UV2.x; float big = sin(wind.w * 0.9 + ph) * 0.10 + g * g * 0.34; w.xz += wd * big * wind.z * sway * vc.g * vc.g * 1.1; float f = wind.w * 5.0 + dot(w, vec3(1.7, 2.3, 1.3)); w += vec3(sin(f), cos(f * 1.3), sin(f * 0.8)) * 0.028 * vc.b * wind.z * (0.4 + g) * sway; wpos = w; VERTEX = w; sun_v = passing(wpos, MAIN_CAM_INV_VIEW_MATRIX[3].xyz);
	float t = INSTANCE_CUSTOM.r + (textureLod(paint_noise, o.xz * 0.0061, 0.0).r - 0.5) * 0.9; tint_v = t < 0.5 ? mix(ramp_a, ramp_b, clamp(t * 2.0, 0.0, 1.0)) : mix(ramp_b, ramp_c, clamp(t * 2.0 - 1.0, 0.0, 1.0)); if (lod_fade < 0.004) VERTEX = vec3(0.0, -9999.0, 0.0);
}

void fragment() {
	if (lod_drop(FRAGCOORD.xy)) discard; float near_ = length(CAMERA_POSITION_WORLD - wpos); if (near_ < 3.4 && lod_ign(FRAGCOORD.xy) > smoothstep(1.1, 3.4, near_)) discard; vec4 t = texture(leaf, UV); vec2 ts = vec2(textureSize(leaf, 0)); vec2 dx = dFdx(UV * ts), dy = dFdy(UV * ts); float mip = max(0.0, 0.5 * log2(max(dot(dx, dx), dot(dy, dy)))); float a = t.a * (1.0 + mip * 0.28); if (a < cut + bare * step(0.5 - bare * 0.5, texture(paint_noise, wpos.xy * 0.9 + wpos.z).a) * 0.6) discard;
	float l = lum(t.rgb); vec3 c = mix(tint_v * (0.42 + l * 1.35), t.rgb, own_colour); c = mix(c, c * mix(vec3(0.62, 0.50, 0.62), vec3(1.10, 1.06, 0.96), smoothstep(0.15, 0.95, vc.r)), 0.85); c = stroke(c, UV * 2.0 + wpos.xz * 0.05, 0.20); vec3 n = nz(NORMAL);
	// Clumps of lighter and darker leaves, so that a crown in the shade still reads as leaves and not as one brown shape.
	float cl = texture(paint_noise, wpos.xz * 0.21 + vec2(wpos.y * 0.33, wpos.y * -0.27)).r + (texture(paint_noise, wpos.zy * 0.62 + wpos.x * 0.4).g - 0.5) * 0.55 + (l - 0.5) * 0.4; c *= mix(vec3(0.62, 0.55, 0.70), vec3(1.26, 1.20, 1.02), smoothstep(0.30, 0.72, cl)) * mix(1.0, 0.96, own_colour);
	float up = (INV_VIEW_MATRIX * vec4(n, 0.0)).y; float flake = texture(paint_noise, wpos.xz * 0.83 + wpos.y * 0.31).g; float sn = season.x * smoothstep(0.0, 0.16, up * 0.95 + (flake - 0.5) * 0.85 + (l - 0.5) * 0.40 - 0.40) * smoothstep(0.12, 0.50, vc.r); c = mix(c, vec3(0.80, 0.86, 0.96) * (0.82 + 0.36 * l), sn); NORMAL = n; ALBEDO = c; ROUGHNESS = 0.78; SPECULAR = 0.2; AO = mix(0.40, 1.0, vc.r); AO_LIGHT_AFFECT = 0.45; EMISSION = tint_v * glow * l * vc.r; ROOM_LIGHT
}

void light() {
	float ndl = dot(NORMAL, LIGHT); vec3 L = LIGHT_COLOR * SUNLIT / 3.14159; DIFFUSE_LIGHT += paint_diffuse(ndl, 0.38, vec3(1.2, 0.85, 0.55)) * L; float back = pow(clamp(dot(VIEW, -LIGHT) * 0.5 + 0.5, 0.0, 1.0), 5.0); DIFFUSE_LIGHT += back * vec3(1.35, 1.0, 0.55) * L * 0.75 * (0.35 + 0.65 * vc.r);
}
