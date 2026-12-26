shader_type sky;
render_mode use_half_res_pass;
// Painted sky: three-stop gradient, brushed clouds in two decks, sun, stars and aurora.
uniform sampler2D noise : repeat_enable, filter_linear_mipmap;
uniform vec3 top : source_color = vec3(0.20, 0.32, 0.52);
uniform vec3 mid : source_color = vec3(0.75, 0.62, 0.50);
uniform vec3 low : source_color = vec3(1.0, 0.72, 0.38);
uniform vec3 ground : source_color = vec3(0.30, 0.22, 0.16);
uniform vec3 sun_col : source_color = vec3(1.0, 0.8, 0.5);
uniform vec3 cloud_lit : source_color = vec3(1.0, 0.82, 0.60);
uniform vec3 cloud_dark : source_color = vec3(0.52, 0.42, 0.50);
uniform vec3 sun_dir = vec3(0.4, 0.3, 0.6);
uniform float sun_size = 0.035;
uniform float sun_power = 6.0;
uniform float cover = 0.5;
uniform float cloud_speed = 1.0;
uniform float stars = 0.0;
uniform float aurora = 0.0;
uniform vec3 aurora_a : source_color = vec3(0.15, 0.9, 0.6);
uniform vec3 aurora_b : source_color = vec3(0.45, 0.3, 1.0);
uniform float energy = 1.0;
uniform float moon = 0.0;

float fbm(vec2 p) { return texture(noise, p).r * 0.5 + texture(noise, p * 2.13 + 0.37).r * 0.28 + texture(noise, p * 4.7 + 0.11).g * 0.14 + texture(noise, p * 9.3).b * 0.08; }

vec4 deck(vec3 d, float h, float sc, float cov, float t) {
	vec2 p = d.xz / (d.y + 0.10) * h * sc + vec2(t, t * 0.4); vec2 warp = vec2(texture(noise, p * 0.7).r, texture(noise, p * 0.7 + 0.5).r) - 0.5; p += warp * 0.10; float n = fbm(p); float a = smoothstep(1.0 - cov - 0.10, 1.0 - cov + 0.16, n * 1.25); vec3 sd = normalize(sun_dir); vec2 ls = sd.xz * 0.030; float n2 = fbm(p + ls); float lit = clamp((n - n2) * 5.0 + 0.55, 0.0, 1.0);
	float edge = 1.0 - smoothstep(0.35, 0.95, a); vec3 c = mix(cloud_dark, cloud_lit, lit * 0.75 + edge * 0.35); float tow = pow(max(dot(d, sd), 0.0), 6.0); c += sun_col * tow * edge * 1.1; return vec4(c, a * smoothstep(0.015, 0.20, d.y));
}

void sky() {
	vec3 d = EYEDIR; vec3 sd = normalize(sun_dir); float y = d.y; float g1 = smoothstep(-0.02, 0.22, y), g2 = smoothstep(0.12, 0.75, y); vec3 c = mix(mix(low, mid, g1), top, g2); c = mix(c, ground, smoothstep(0.0, -0.12, y)); float tow = max(dot(d, sd), 0.0); float haze = pow(tow, 5.0) * (1.0 - smoothstep(0.0, 0.7, y)); c += sun_col * haze * 0.45; c += sun_col * pow(tow, 48.0) * 0.55;
	if (stars > 0.0 && y > 0.0) { vec2 sp = d.xz / (y + 0.6) * 6.0; vec2 id = floor(sp * 22.0); vec2 r = fract(sin(vec2(dot(id, vec2(127.1, 311.7)), dot(id, vec2(269.5, 183.3)))) * 43758.5453); vec2 q = fract(sp * 22.0) - 0.2 - 0.6 * r; float s = step(0.86, r.x) * smoothstep(0.10, 0.0, length(q)) * (0.6 + 0.4 * sin(TIME * (1.0 + r.y * 3.0) + r.x * 40.0)); float mw = texture(noise, d.xz * 0.6 + 0.2).r * smoothstep(0.5, 0.0, abs(d.x * 0.7 + d.z * 0.5)); c += (s * (0.6 + r.y) + mw * mw * 0.10) * stars * mix(vec3(0.8, 0.88, 1.0), vec3(1.0, 0.85, 0.7), r.y); }
	if (aurora > 0.0 && y > 0.02) { vec2 p = d.xz / (y + 0.25); float acc = 0.0; vec3 ac = vec3(0.0); float dj = fract(52.9829189 * fract(dot(FRAGCOORD.xy, vec2(0.06711056, 0.00583715)) + fract(TIME * 7.3))); for (int i = 0; i < 14; i++) { float k = (float(i) + dj) / 14.0; vec2 q = p * (1.0 + k * 0.28) * 0.16 + vec2(TIME * 0.0035, 0.0); float w = texture(noise, q * vec2(1.0, 0.55)).r; float band = pow(1.0 - abs(w * 2.0 - 1.0), 14.0); float ray = 0.55 + 0.45 * texture(noise, vec2(q.x * 5.0 + w, TIME * 0.006)).g; ac += mix(aurora_a, aurora_b, k * 1.15) * band * ray * (1.0 - k * 0.75); } c += ac * aurora * 0.103 * smoothstep(0.02, 0.30, y); }
	if (y > 0.0) { float t = TIME * 0.0011 * cloud_speed; vec4 hi = deck(d, 0.55, 0.16, cover * 0.72, t * 0.6); c = mix(c, mix(hi.rgb, c, 0.35), hi.a * 0.55); float disc = smoothstep(cos(sun_size), cos(sun_size * 0.86), dot(d, sd)); c += mix(sun_col, vec3(1.0, 0.94, 0.82), 0.45) * max(sun_power, 2.6) * disc * (1.0 - hi.a * 0.5); vec4 lo = deck(d, 0.30, 0.17, cover, t); c = mix(c, lo.rgb, lo.a * 0.92); }
	if (moon > 0.0) { vec3 md = normalize(vec3(-sd.x, 0.55, -sd.z)); float mm = smoothstep(cos(0.045), cos(0.041), dot(d, md)); c = mix(c, vec3(0.95, 0.96, 1.0) * (1.6 + texture(noise, d.xy * 5.0).r * 0.6), mm * moon); c += vec3(0.5, 0.6, 0.9) * pow(max(dot(d, md), 0.0), 60.0) * 0.25 * moon; }
	COLOR = c * energy;
}
