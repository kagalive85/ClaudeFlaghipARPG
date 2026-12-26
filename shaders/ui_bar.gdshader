shader_type canvas_item;
// A bar laid down with one stroke of a loaded brush.
global uniform sampler2D paint_noise : repeat_enable, filter_linear_mipmap;
uniform vec2 size = vec2(380.0, 26.0);
uniform vec4 col : source_color = vec4(0.80, 0.22, 0.14, 1.0);
uniform vec4 col2 : source_color = vec4(1.0, 0.55, 0.30, 1.0);
uniform vec4 lagcol : source_color = vec4(1.0, 0.88, 0.70, 1.0);
uniform float fill = 0.7;
uniform float lag = 0.8;
uniform float pulse = 0.0;
uniform float seed = 0.0;
uniform float ticks = 0.0;
uniform float mirror = 0.0;
uniform float shield = 0.0;

float n(vec2 p) { return texture(paint_noise, p + seed).r; }
void fragment() {
	vec2 uv = UV; if (mirror > 0.5) uv.x = abs(uv.x - 0.5) * 2.0; vec2 px = uv * size * (mirror > 0.5 ? vec2(0.5, 1.0) : vec2(1.0)); float W = mirror > 0.5 ? size.x * 0.5 : size.x;
	float y = uv.y - 0.5; float ed = n(vec2(px.x / 190.0, 0.13)) * 0.6 + n(vec2(px.x / 47.0, 0.61)) * 0.4; float half_h = 0.40 - 0.16 * ed;
	float bristle = n(vec2(px.x / 620.0, uv.y * 0.55)); float b2 = n(vec2(px.x / 240.0, uv.y * 1.3 + 0.3));
	float ends = smoothstep(0.0, 10.0 + 14.0 * bristle, px.x + (mirror > 0.5 ? 40.0 : 0.0)) * smoothstep(0.0, 16.0 + 40.0 * bristle, W - px.x);
	float shape = smoothstep(half_h + 0.055, half_h - 0.03, abs(y)) * ends; float back = smoothstep(half_h + 0.15, half_h + 0.02, abs(y)) * smoothstep(0.0, 8.0, px.x + (mirror > 0.5 ? 40.0 : 0.0)) * smoothstep(0.0, 14.0 + 30.0 * bristle, W - px.x + 8.0);
	float wob = (b2 - 0.5) * 9.0 / W; float x = uv.x + wob; float on = smoothstep(0.004, -0.004, x - fill) * step(0.001, fill); float lg = smoothstep(0.004, -0.004, x - lag) * (1.0 - on);
	vec3 paint = mix(col.rgb * 0.62, col.rgb, smoothstep(0.25, 0.70, bristle)); paint = mix(paint, col2.rgb, smoothstep(0.62, 0.86, b2) * 0.55 + smoothstep(-0.02, -0.34, y) * 0.28);
	paint += col2.rgb * smoothstep(12.0 / W, 0.0, abs(x - fill)) * 0.75 * step(0.004, fill); paint *= 1.0 + pulse * (0.35 + 0.35 * sin(TIME * 7.0));
	vec3 c = vec3(0.045, 0.030, 0.024); float a = back * 0.80; c = mix(c, lagcol.rgb, lg * shape * 0.92); c = mix(c, paint, on * shape); a = max(a, (on + lg) * shape);
	if (shield > 0.0) { float sh = smoothstep(0.004, -0.004, x - shield) * smoothstep(0.05, 0.0, abs(y + half_h - 0.09)); c = mix(c, vec3(0.75, 0.90, 1.0), sh * shape); }
	if (ticks > 0.0) { float t = abs(fract(uv.x * ticks) - 0.5) * 2.0; float tk = smoothstep(1.0 - 3.0 * ticks / W, 1.0, t) * step(0.5 / ticks, uv.x) * step(uv.x, 1.0 - 0.5 / ticks); c *= 1.0 - 0.55 * tk; }
	COLOR = vec4(c, a * COLOR.a);
}
