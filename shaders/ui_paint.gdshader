shader_type canvas_item;
// A storybook painting: laid on in strokes, alive with a slow drift, worn at the edges.
global uniform sampler2D paint_noise : repeat_enable, filter_linear_mipmap;
uniform sampler2D tex : source_color, filter_linear_mipmap, repeat_disable;
uniform sampler2D prev : source_color, filter_linear_mipmap, repeat_disable;
uniform float mixv = 1.0;
uniform float has_prev = 0.0;
uniform float edge = 1.0;
uniform vec4 view = vec4(0.5, 0.5, 1.0, 1.0);     // centre and scale of this picture
uniform vec4 view2 = vec4(0.5, 0.5, 1.0, 1.0);
uniform vec3 ink = vec3(0.035, 0.024, 0.019);
uniform float aspect = 1.7778;
uniform float side = 0.0;     // words on the left: the picture sinks into shade there
uniform float foot = 0.0;     // words at the lower left
vec2 warp(vec2 uv, float t) { vec2 q = texture(paint_noise, uv * vec2(0.35, 0.22) + vec2(t * 0.004, -t * 0.003)).rg - 0.5; return uv + q * 0.0045; }
vec3 pic(sampler2D s, vec2 uv, vec4 v) { return texture(s, warp((uv - 0.5) / v.zw + v.xy, TIME)).rgb; }
void fragment() {
	vec2 uv = UV; vec2 p = uv * vec2(aspect, 1.0); float big = texture(paint_noise, p * vec2(0.16, 0.30)).r; float stroke = texture(paint_noise, p * vec2(0.35, 1.6) + 0.37).r; float order = (uv.x * 0.45 + uv.y * 0.25) + big * 0.45 + (stroke - 0.5) * 0.22;
	float m = smoothstep(0.0, 0.10, mixv * 1.28 - order); vec3 a = has_prev > 0.5 ? pic(prev, uv, view2) : ink; vec3 b = pic(tex, uv, view); vec3 c = mix(a, b, m); float wet = smoothstep(0.10, 0.0, abs(mixv * 1.28 - order - 0.05)) * step(mixv, 0.999); c += b * wet * 0.35;
	float grain = texture(paint_noise, p * 2.6).r; c *= 0.94 + 0.12 * grain; vec2 q = abs(uv - 0.5) * 2.0; float ed = max(q.x, q.y); float torn = ed + (big - 0.5) * 0.12 + (stroke - 0.5) * 0.08; float mask = mix(1.0, smoothstep(1.0, 0.86, torn), edge); c = mix(ink, c, mask); c *= mix(1.0, 1.0 - 0.42 * dot(uv - 0.5, uv - 0.5) * 2.0, edge);
	float soft = (big - 0.5) * 0.16 + (stroke - 0.5) * 0.05; float shade = max(side * smoothstep(0.50, 0.02, uv.x + soft) * 0.80, foot * smoothstep(0.52, 0.97, uv.y + soft * 0.7) * smoothstep(0.80, 0.10, uv.x + soft) * 0.90); c = mix(c, ink, shade);
	COLOR = vec4(c, COLOR.a);
}
