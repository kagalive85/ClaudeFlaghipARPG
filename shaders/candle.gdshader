shader_type spatial;
render_mode unshaded, blend_mix, cull_disabled, depth_draw_never, shadows_disabled, fog_disabled;
// One candle flame on a card that turns to the lens and stays upright however the candle is held.
global uniform sampler2D paint_noise : repeat_enable, filter_linear_mipmap;
global uniform vec4 wind;
uniform float seed = 0.0;
uniform float power = 1.5;

void vertex() {
	vec3 look = INV_VIEW_MATRIX[2].xyz; look.y = 0.0; look = normalize(look + vec3(0.0, 0.0, 1e-5)); vec3 side = normalize(cross(vec3(0.0, 1.0, 0.0), look));
	float tall = 0.90 + 0.12 * sin(TIME * 5.3 + seed * 40.0) + 0.05 * sin(TIME * 13.1 + seed * 17.0);
	vec3 p = MODEL_MATRIX[3].xyz + side * VERTEX.x + vec3(0.0, VERTEX.y * tall, 0.0);
	POSITION = PROJECTION_MATRIX * VIEW_MATRIX * vec4(p, 1.0);
}

void fragment() {
	float y = 1.0 - UV.y, x = UV.x * 2.0 - 1.0;
	float a = texture(paint_noise, vec2(seed * 3.1, TIME * 0.17 + seed)).r - 0.5, b = texture(paint_noise, vec2(UV.y * 0.10 + TIME * 0.31, seed)).g - 0.5;
	x += (a * 1.5 + b * 0.5) * y * y;                                                                   // the tip leans, the foot stands
	float wide = 1.75 * sqrt(clamp(y, 0.0, 1.0)) * max(1.0 - y, 0.0) + 0.001;
	float body = 1.0 - abs(x) / wide;
	float heat = body * 1.15 - y * 0.55 + 0.12;
	vec3 c = mix(vec3(0.95, 0.24, 0.03), vec3(1.0, 0.55, 0.13), smoothstep(0.10, 0.34, heat)); c = mix(c, vec3(1.0, 0.90, 0.60), smoothstep(0.42, 0.62, heat));
	c = mix(vec3(0.24, 0.22, 0.62), c, smoothstep(0.03, 0.20, y));                                       // blue at the wick
	ALBEDO = c * power * mix(1.0, 1.7, smoothstep(0.4, 0.7, heat));
	ALPHA = smoothstep(0.0, 0.16, body) * smoothstep(0.0, 0.06, y) * 0.96;
}
