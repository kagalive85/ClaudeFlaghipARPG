shader_type spatial;
render_mode unshaded, blend_mix, cull_disabled, depth_draw_never, shadows_disabled, fog_disabled;
// Painted flames on a card that always turns to the lens but stays upright: flat bands of colour, torn at the edges.
global uniform sampler2D paint_noise : repeat_enable, filter_linear_mipmap;
global uniform vec4 wind;
uniform sampler2D depth_tex : hint_depth_texture, filter_nearest;
uniform vec3 core : source_color = vec3(1.0, 0.90, 0.56);
uniform vec3 mid : source_color = vec3(1.0, 0.50, 0.10);
uniform vec3 edge : source_color = vec3(0.80, 0.13, 0.03);
uniform float power = 1.35;
uniform float seed = 0.0;
uniform float pace = 1.0;
instance uniform float dies : hint_range(0.0, 1.0) = 0.0;
varying float far;

void vertex() {
	vec3 look = INV_VIEW_MATRIX[2].xyz; look.y = 0.0; look = normalize(look + vec3(0.0, 0.0, 1e-5)); vec3 side = normalize(cross(vec3(0.0, 1.0, 0.0), look));
	vec3 s = vec3(length(MODEL_MATRIX[0].xyz), length(MODEL_MATRIX[1].xyz), 1.0);
	vec3 p = MODEL_MATRIX[3].xyz + side * VERTEX.x * s.x + vec3(0.0, VERTEX.y * s.y, 0.0) + look * VERTEX.z;
	POSITION = PROJECTION_MATRIX * VIEW_MATRIX * vec4(p, 1.0); far = -(VIEW_MATRIX * vec4(p, 1.0)).z;
}

void fragment() {
	float y = 1.0 - UV.y, x = UV.x * 2.0 - 1.0, t = TIME * pace + seed * 7.3;
	float a = texture(paint_noise, vec2(UV.x * 0.34 + seed, UV.y * 0.30 + t * 0.42)).r;
	float b = texture(paint_noise, vec2(UV.x * 0.30 - seed * 1.7, UV.y * 0.19 + t * 0.34)).g;
	x += (a - 0.5) * 0.85 * y + (b - 0.5) * 0.30 * y;                                                   // the tongue sways, more at the tip
	float wide = 0.80 * sqrt(clamp(y * 7.0, 0.0, 1.0)) * pow(max(1.0 - y, 0.0), 0.72) + 0.001;
	float body = 1.0 - abs(x) / wide;
	float heat = body * 1.02 - y * 0.42 + (b - 0.5) * 1.15 + (a - 0.5) * 0.55 + 0.10 - dies * 1.6;
	float cut = smoothstep(0.02, 0.10, heat) * smoothstep(0.0, 0.05, body);
	vec3 c = mix(edge, mid, smoothstep(0.12, 0.30, heat)); c = mix(c, core, smoothstep(0.58, 0.80, heat));
	float d = textureLod(depth_tex, SCREEN_UV, 0.0).r; vec4 q = INV_PROJECTION_MATRIX * vec4(SCREEN_UV * 2.0 - 1.0, d, 1.0); float gap = -q.z / q.w - far;
	ALBEDO = c * power * mix(1.0, 1.45, smoothstep(0.5, 0.9, heat));
	ALPHA = cut * 0.94 * smoothstep(0.0, 0.12, gap) * smoothstep(0.15, 0.6, far);
}
