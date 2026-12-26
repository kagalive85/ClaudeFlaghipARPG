shader_type canvas_item;
render_mode unshaded;
// Final paint pass: eight-sector brush filter, colour grade, vignette and state effects (hurt, reaping, underwater).
uniform sampler2D screen : hint_screen_texture, repeat_disable, filter_linear;
uniform sampler2D noise : repeat_enable, filter_linear_mipmap;
uniform float paint = 0.75;
uniform float radius = 2.4;
uniform vec3 lift = vec3(0.0);
uniform vec3 gain = vec3(1.0);
uniform vec3 shadow_tone : source_color = vec3(0.5);
uniform vec3 light_tone : source_color = vec3(0.5);
uniform float tone_amt = 0.35;
uniform float satur = 1.24;
uniform float contrast = 1.12;
uniform float vignette = 0.24;
uniform float hurt = 0.0;
uniform float reap = 0.0;       // 0..1 Reaping Hour
uniform float mono = 0.0;
uniform float aberr = 0.0;
uniform float fade = 0.0;
uniform vec3 fade_col : source_color = vec3(0.0);
uniform float grain = 0.025;
uniform int vision = 0;         // colour vision aid: 1 protan 2 deutan 3 tritan
uniform float gamma = 1.0;

float lum(vec3 c) { return dot(c, vec3(0.299, 0.587, 0.114)); }

vec3 brush(vec2 uv, vec2 px) {
	// Kuwahara by sectors: average the calmest wedge around each pixel, which leaves strokes and keeps edges.
	vec3 sum = vec3(0.0); float tw = 0.0; float a0 = texture(noise, uv * vec2(5.0, 3.0)).r * 3.0;
	for (int k = 0; k < 6; k++) { float a = float(k) * 1.0472 + a0; vec2 d = vec2(cos(a), sin(a)), e = vec2(-d.y, d.x); vec3 m = vec3(0.0), s = vec3(0.0); vec3 c;
		c = textureLod(screen, uv + d * px * radius * 0.5, 0.0).rgb; m += c; s += c * c; c = textureLod(screen, uv + d * px * radius, 0.0).rgb; m += c; s += c * c; c = textureLod(screen, uv + (d + e * 0.45) * px * radius * 0.85, 0.0).rgb; m += c; s += c * c; c = textureLod(screen, uv + (d - e * 0.45) * px * radius * 0.85, 0.0).rgb; m += c; s += c * c; c = textureLod(screen, uv, 0.0).rgb; m += c; s += c * c;
		m /= 5.0; s = abs(s / 5.0 - m * m); float v = s.r + s.g + s.b; float w = 1.0 / (1.0 + pow(v * 900.0, 3.0)); sum += m * w; tw += w; }
	return sum / max(tw, 1e-5);
}

void fragment() {
	vec2 uv = SCREEN_UV, px = SCREEN_PIXEL_SIZE; vec2 q = uv - 0.5; vec3 raw = textureLod(screen, uv, 0.0).rgb; vec3 c = paint > 0.01 ? mix(raw, brush(uv, px), paint) : raw;
	c += (raw - (textureLod(screen, uv + vec2(px.x, 0), 0.0).rgb + textureLod(screen, uv - vec2(px.x, 0), 0.0).rgb + textureLod(screen, uv + vec2(0, px.y), 0.0).rgb + textureLod(screen, uv - vec2(0, px.y), 0.0).rgb) * 0.25) * 0.55;
	float ab = aberr + reap * 0.0025; if (ab > 0.0001) { c.r = mix(c.r, textureLod(screen, uv + q * ab * 2.0, 0.0).r, 0.85); c.b = mix(c.b, textureLod(screen, uv - q * ab * 2.0, 0.0).b, 0.85); }
	c = c * gain + lift * (1.0 - c); float l = lum(c); c = mix(vec3(l), c, satur * (1.0 - reap * 0.55) * (1.0 - mono)); vec3 tn = mix(shadow_tone, light_tone, smoothstep(0.08, 0.85, l)); c = mix(c, c * tn * 2.0, tone_amt); c = (c - 0.45) * contrast + 0.45;
	float r2 = dot(q * vec2(1.0, 0.82), q * vec2(1.0, 0.82)); float v = 1.0 - smoothstep(0.10, 0.62, r2) * (vignette + reap * 0.5) * 1.8; c *= v; if (reap > 0.0) { float s = texture(noise, uv * 1.7 + TIME * 0.02).a; c = mix(c, c * vec3(0.78, 0.86, 1.12) + vec3(0.9, 0.42, 0.08) * smoothstep(0.16, 0.40, r2) * (0.2 + 0.6 * s) * 0.45, reap); }
	if (hurt > 0.0) { float s = texture(noise, uv * 1.3).a * 0.35; c = mix(c, vec3(0.32, 0.02, 0.01), smoothstep(0.10, 0.40, r2 + s * 0.12) * hurt * 0.75); }
	c += (fract(sin(dot(uv * 917.0 + fract(TIME) * 13.0, vec2(12.9898, 78.233))) * 43758.5453) - 0.5) * grain * (1.0 - l * 0.6);
	if (vision > 0) { vec3 e = c; mat3 M = vision == 1 ? mat3(vec3(0.0, 0.0, 0.0), vec3(1.05, 1.0, 0.0), vec3(-0.05, 0.0, 1.0)) : vision == 2 ? mat3(vec3(1.0, 0.95, 0.0), vec3(0.0, 0.0, 0.0), vec3(0.0, 0.05, 1.0)) : mat3(vec3(1.0, 0.0, -0.40), vec3(0.0, 1.0, 1.40), vec3(0.0)); vec3 er = e - M * e; c += vec3(0.0, er.r * 0.7 + er.g, er.r * 0.7 + er.b) * 0.7; }
	c = pow(max(c, 0.0), vec3(1.0 / gamma)); COLOR = vec4(mix(c, fade_col, fade), 1.0);
}
