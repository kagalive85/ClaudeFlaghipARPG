shader_type spatial;
render_mode cull_disabled, shadows_disabled, skip_vertex_transform;
#include "res://shaders/inc/paint.gdshaderinc"
// Grass that plants itself: one shared field of tufts follows the camera, each tuft reads the ground it stands on.
uniform sampler2D height_map : filter_linear, repeat_disable;
uniform sampler2D cover_map : filter_linear, repeat_disable;
uniform sampler2D growth_map : filter_linear, repeat_disable;
uniform float region = 1024.0;
uniform float lo = 0.0;
uniform float span = 100.0;
uniform float cell = 0.5;       // spacing between tufts
uniform float count = 160.0;    // tufts per side
uniform float side = 160.0;     // tufts per side of one square; the field is drawn in squares
instance uniform vec2 slab = vec2(0.0);
uniform float reach = 40.0;
uniform float inner = 0.0;      // this ring starts here
uniform float tall = 0.55;
uniform float need = 0.25;      // growth needed
uniform float litter_like = 0.0;// 1 grows on leaf litter instead
uniform float rare = 1.0;       // share of cells that sprout
uniform vec3 root : source_color = vec3(0.16, 0.14, 0.05);
uniform vec3 tip_a : source_color = vec3(0.72, 0.56, 0.20);
uniform vec3 tip_b : source_color = vec3(0.50, 0.50, 0.16);
uniform vec3 tip_c : source_color = vec3(0.80, 0.34, 0.12);
uniform float seed = 0.0;
uniform float lawn = 0.0;        // 1: kept short and mown in stripes
uniform float of_ground = 0.0;  // 1: the foot of the blade wears the colour of the ground
varying vec3 root_v;
varying float up_v;
varying vec3 tint_v;
varying float thick_v;           // how densely the grass stands here: 0 single tufts, 1 a full meadow

vec4 hash4(vec2 p) { vec4 q = fract(vec4(p.xyxy) * vec4(0.1031, 0.1030, 0.0973, 0.1099) + seed); q += dot(q, q.wzxy + 33.33); return fract((q.xxyz + q.yzzw) * q.zywx); }

void vertex() {
	vec2 g = vec2(mod(float(INSTANCE_ID), side), floor(float(INSTANCE_ID) / side)) + slab * side - count * 0.5; vec2 id = floor(MAIN_CAM_INV_VIEW_MATRIX[3].xyz.xz / cell) + g; vec4 r = hash4(id); vec2 p = (id + r.xy) * cell; vec2 uv = (p + region * 0.5 + 0.5) / (region + 1.0);
	vec4 gr = textureLod(growth_map, uv, 0.0), cv = textureLod(cover_map, uv, 0.0); cv.r = min(cv.r * 2.0, 1.0); float d = distance(p, MAIN_CAM_INV_VIEW_MATRIX[3].xyz.xz); float grow = mix(gr.r, cv.g * (1.0 - cv.r), litter_like); float patchy = textureLod(paint_noise, p * 0.021, 0.0).r;
	float nd = mix(need, -0.12, lawn);   // a lawn has no bare patches
	float k = mix(1.0, smoothstep(0.05, 0.24, grow), lawn) * smoothstep(nd, nd + 0.3, grow * (0.55 + 0.75 * patchy) + (r.z - 0.5) * 0.25) * (1.0 - smoothstep(reach * 0.72, reach, d + (r.w - 0.5) * reach * 0.2)) * smoothstep(inner * 0.86, inner * 1.0 + 0.001, d + (r.w - 0.5) * inner * 0.12 + 0.002); if (r.w > rare || max(abs(p.x), abs(p.y)) > region * 0.5 - 2.0) k = 0.0;
	k *= 1.0 - season.x * 0.45; float s = k * mix((0.65 + 0.8 * r.z) * (0.8 + 0.5 * patchy), 0.95 + 0.25 * r.z, lawn); float a = r.x * 6.2831; vec3 v = VERTEX; v.xz = mat2(vec2(cos(a), sin(a)), vec2(-sin(a), cos(a))) * v.xz; float up = COLOR.a > 0.0 ? UV.y : 0.0; up_v = clamp(v.y, 0.0, 1.0); v *= vec3(s * 0.9 + 0.1 * k, s, s * 0.9 + 0.1 * k) * tall * 1.6; v *= mix(vec3(1.0), vec3(0.72, 0.30, 0.72), lawn);
	// Wind rolls through in fronts; footsteps press the blades aside.
	vec2 wd = normalize(wind.xy); float front = textureLod(paint_noise, p * 0.012 - wd * wind.w * 0.045, 0.0).r; float gust = (front * front * 1.7 + 0.18 * sin(wind.w * 2.7 + r.y * 6.0 + p.x)) * wind.z; float bend = up_v * up_v; v.xz += wd * gust * bend * 0.42 * tall * 1.5; v.y -= gust * gust * bend * 0.10 * tall;
	vec2 away = p - hero_pos.xz; float press = (1.0 - smoothstep(0.25, 1.05, length(away))) * step(abs(hero_pos.y - 0.0), 100000.0); v.xz += normalize(away + 0.001) * press * up_v * 0.45; v.y *= 1.0 - press * 0.55;
	float y = textureLod(height_map, uv, 0.0).r * span + lo; vec3 w = vec3(p.x, y - 0.03, p.y) + v; sun_v = passing(w, MAIN_CAM_INV_VIEW_MATRIX[3].xyz); if (k < 0.02) w = vec3(p.x, y - 30.0, p.y); VERTEX = (VIEW_MATRIX * vec4(w, 1.0)).xyz;
	NORMAL = nz((VIEW_MATRIX * vec4(normalize(mix(vec3(0.0, 1.0, 0.0), NORMAL, 0.25)), 0.0)).xyz); vec3 tip = meadow(p, gr.g, (r.z - 0.5) * 0.12, tip_a, tip_b, tip_c); thick_v = smoothstep(need + 0.08, need + 0.45, grow * (0.55 + 0.75 * patchy)); vec3 soil = meadow(p, gr.g, 0.0, tip_a, tip_b, tip_c); root_v = mix(mix(soil * 0.62, root, 0.35 + 0.65 * thick_v), soil * mix(mix(0.80, 0.40, thick_v), 0.56 * mow(p, 1.0), lawn), of_ground); tip *= (0.8 + 0.4 * r.y + front * 0.16) * mow(p, lawn) * mix(1.0, 0.76, lawn); tint_v = tip;
}

void fragment() {
	vec3 c = mix(root_v, tint_v, smoothstep(0.05, 0.95, up_v)); c = mix(c, vec3(0.85, 0.9, 0.97), season.x * smoothstep(0.35, 0.9, up_v) * 0.75); if (!FRONT_FACING) { NORMAL = -NORMAL; c *= 1.0 - 0.64 * thick_v * (1.0 - lawn); }   // in a full meadow the backs of the blades are dark and give it depth; single tufts and lawns would look like weeds
	 ALBEDO = c; ROUGHNESS = 0.85; SPECULAR = 0.12; AO = mix(mix(mix(0.80, 0.35, thick_v), 0.85, lawn), 1.0, up_v); AO_LIGHT_AFFECT = 0.5; BACKLIGHT = c * 0.4;
}

void light() {
	float ndl = dot(NORMAL, LIGHT); vec3 L = LIGHT_COLOR * SUNLIT / 3.14159; DIFFUSE_LIGHT += paint_diffuse(ndl, 0.5, vec3(1.05, 0.95, 0.6)) * L * 0.85; float back = pow(clamp(dot(VIEW, -LIGHT), 0.0, 1.0), 3.0); DIFFUSE_LIGHT += back * vec3(1.3, 1.05, 0.5) * L * 0.9 * up_v;
}
