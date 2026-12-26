shader_type canvas_item;
// The world behind a menu, gone soft and dark.
uniform sampler2D screen : hint_screen_texture, filter_linear_mipmap;
global uniform sampler2D paint_noise : repeat_enable, filter_linear_mipmap;
uniform float amount : hint_range(0.0, 1.0) = 1.0;
uniform float dark = 0.62;
void fragment() {
	vec2 q = (texture(paint_noise, UV * vec2(0.8, 0.5)).rg - 0.5) * 0.02 * amount; vec3 c = vec3(0.0); float l = 4.4 * amount; vec2 s = SCREEN_PIXEL_SIZE * 9.0 * amount;
	for (int i = 0; i < 6; i++) { float a = float(i) * 1.0472; c += textureLod(screen, SCREEN_UV + q + vec2(cos(a), sin(a)) * s, l).rgb; } c /= 6.0;
	float g = dot(c, vec3(0.3, 0.55, 0.15)); c = mix(c, mix(vec3(g), c, 0.55) * vec3(1.05, 0.92, 0.78), amount); vec2 v = UV - 0.5; c *= mix(1.0, (1.0 - dark) * (1.0 - dot(v, v) * 0.9), amount); COLOR = vec4(c, 1.0);
}
