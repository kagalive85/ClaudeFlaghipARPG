shader_type canvas_item;
// A round seal: icon, cooldown sweep, breath cost and readiness.
global uniform sampler2D paint_noise : repeat_enable, filter_linear_mipmap;
uniform sampler2D icon : filter_linear_mipmap, repeat_disable;
uniform float has_icon = 1.0;
uniform float cool = 0.0;       // 1 just used .. 0 ready
uniform float dim = 0.0;        // cannot be paid for
uniform float flash = 0.0;
uniform float sel = 0.0;
uniform float square = 0.0;
uniform float zoom = 0.66;
uniform float seed = 0.0;
uniform vec4 tint : source_color = vec4(0.86, 0.64, 0.31, 1.0);
uniform vec4 gold : source_color = vec4(0.86, 0.64, 0.31, 1.0);

float n(vec2 p) { return texture(paint_noise, p + seed).r; }
float shape(vec2 p) { vec2 q = abs(p); float ro = length(p); float sq = length(max(q - 0.80, 0.0)) + 0.80; sq = max(max(q.x, q.y), sq); return mix(ro, sq, square); }
void fragment() {
	vec2 p = UV * 2.0 - 1.0; float r = shape(p); float w = fwidth(r) + 0.004; float nn = n(p * 0.21); float r2 = r + (nn - 0.5) * 0.05;
	float body = smoothstep(0.90 + w, 0.90 - w, r2); vec3 base = mix(vec3(0.045, 0.031, 0.025), tint.rgb * 0.34, smoothstep(1.05, -0.2, length(p - vec2(-0.25, -0.45))) * 0.9); base += (n(p * vec2(0.1, 0.6)) - 0.5) * 0.035;
	vec2 iu = p / zoom * 0.5 + 0.5; float ic = (iu.x > 0.0 && iu.x < 1.0 && iu.y > 0.0 && iu.y < 1.0) ? textureLod(icon, iu, 0.0).a * 0.5 + texture(icon, iu).a * 0.5 : 0.0; ic *= has_icon;
	vec3 ink = mix(tint.rgb, vec3(1.0, 0.95, 0.84), 0.62); float shade = 0.86 + 0.30 * smoothstep(0.7, -0.7, p.y); vec3 c = mix(base, ink * shade, ic * mix(1.0, 0.30, dim)); 
	float sh = (iu.x > 0.0 && iu.x < 1.0 && iu.y > 0.02 && iu.y < 1.0) ? texture(icon, iu - vec2(0.018, 0.03)).a : 0.0; c = mix(c, vec3(0.01), sh * (1.0 - ic) * 0.55 * has_icon);
	float ang = fract(atan(p.x, -p.y) / 6.28318 + 1.0); float cd = step(ang, cool) * step(0.001, cool); c = mix(c, c * 0.24 + vec3(0.03, 0.02, 0.015), cd); c += tint.rgb * 0.9 * smoothstep(0.02, 0.0, abs(ang - cool)) * step(0.01, cool) * smoothstep(0.1, 0.5, r);
	float worn = 0.62 + 0.55 * n(p * 0.42 + 2.0); float ring = smoothstep(0.045 + w, 0.045 - w, abs(r - 0.885)); vec3 rc = mix(gold.rgb * worn, vec3(1.0, 0.90, 0.62), max(sel, flash)); rc = mix(rc, rc * 0.45, dim * 0.8); c = mix(c, rc, ring);
	float fine = smoothstep(0.014 + w, 0.014 - w, abs(r - 0.79)) * 0.45; c = mix(c, gold.rgb * worn, fine); c += vec3(1.0, 0.86, 0.55) * flash * 0.75 * body; float halo = (sel * 0.75 + flash) * smoothstep(1.0, 0.90, r) * step(0.90, r);
	float a = max(max(body * 0.94, ring), halo); c = mix(c, vec3(1.0, 0.82, 0.45), halo * step(body, 0.5)); COLOR = vec4(c, a * COLOR.a);
}
