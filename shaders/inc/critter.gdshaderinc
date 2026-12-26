// Small animals: one mesh for a kind, a whole flock in one draw. The alpha of a vertex says which part it belongs to, the instance says how the parts are held.
// INSTANCE_CUSTOM: x nod (radians, down), y turn (radians, to the left), z stride (-1 to 1), w wings (0 folded, else 2 + flap from -1 to 1).
uniform vec3 neck = vec3(0.0, 0.27, 0.085);
uniform vec3 hip = vec3(0.045, 0.20, 0.0);
uniform vec3 arm = vec3(0.055, 0.292, 0.010);
uniform float beat = 0.95;       // how far the wings swing
uniform float sheen = 0.0;       // the blue on a crow
uniform float thin = 0.0;        // light shines through the wings
#ifdef SKEIN
uniform vec3 haze : source_color = vec3(0.8);
#endif
uniform float roam = 0.0;        // 1 flutters about its place like a butterfly, 2 hums about it like a bee; then INSTANCE_CUSTOM is: phase, how wide, how fast, where in its round
varying vec3 vc;
varying vec3 op;
varying float wing_v;

vec3 rx(vec3 p, float a) { float c = cos(a), s = sin(a); return vec3(p.x, p.y * c - p.z * s, p.y * s + p.z * c); }
vec3 ry(vec3 p, float a) { float c = cos(a), s = sin(a); return vec3(p.x * c + p.z * s, p.y, -p.x * s + p.z * c); }
vec3 rz(vec3 p, float a) { float c = cos(a), s = sin(a); return vec3(p.x * c - p.y * s, p.x * s + p.y * c, p.z); }

vec3 path(float t, float a, float r) { return vec3((sin(t * 0.61 + a) + 0.45 * sin(t * 1.73 + a * 2.3)) * r, sin(t * 0.83 + a * 1.7) * 0.22 + sin(t * 2.9 + a) * 0.07, (cos(t * 0.53 + a * 1.3) + 0.45 * sin(t * 1.49 + a * 3.1)) * r); }

void vertex() {
	int part = int(floor(COLOR.a * 10.0 + 0.5)); vec4 q = INSTANCE_CUSTOM; vec3 p = VERTEX, n = NORMAL; vc = COLOR.rgb; op = VERTEX; float bee = step(1.5, roam), yaw = 0.0; vec3 off = vec3(0.0); if (roam > 0.5) { float a0 = q.x * 40.0, t = wind.w * q.z * mix(0.85, 2.4, bee) + q.w * 100.0; off = path(t, a0, q.y); vec3 on = path(t + 0.05, a0, q.y) - off; yaw = atan(on.x, on.z + 1e-6); float lazy = smoothstep(0.2, 0.7, sin(t * 0.9 + a0) * 0.5 + 0.5), f = sin(wind.w * mix(52.0, 170.0, bee) + a0 * 7.0) * mix(0.25, 1.0, max(lazy, bee)); off.y += f * 0.010 * (1.0 - bee); q = vec4(0.0, 0.0, 0.0, 2.0 + mix(0.42 + 0.58 * f, 0.5 + 0.5 * f, bee)); } bool open = q.w > 0.5; float lean = max(q.x - 0.35, 0.0) * 0.36; vec3 h = vec3(0.0, hip.y, hip.z); wing_v = 0.0;
	if (part == 1) { float w = smoothstep(0.0, 0.62, UV.x), a = q.x * w, b = q.y * w; p = neck + ry(rx(p - neck, a), b); n = ry(rx(n, a), b); }
	if (part == 2 || part == 3) { float s = part == 2 ? 1.0 : -1.0, a = q.z * 0.62 * s; p = h + rx(p - h, a); p.y += max(q.z * s, 0.0) * hip.y * 0.10 * UV.x; n = rx(n, a); if (open) p = h; }
	else if (part == 4 && open) p = h;
	else if (part >= 5 && part <= 6) {
		float s = part == 5 ? 1.0 : -1.0; vec3 o = vec3(arm.x * s, arm.yz); float f = q.w - 2.0, a = (f * beat + UV.x * f * 0.45) * s; if (open) { p = o + rz(p - o, a); n = rz(n, a); } else p = h; wing_v = UV.x;
	}
	if (part != 2 && part != 3) { p = h + rx(p - h, lean); n = rx(n, lean); }
	if (roam > 0.5) { p = ry(p, yaw) + off; n = ry(n, yaw); }
	VERTEX = p; NORMAL = n;
}

void fragment() {
	vec3 c = pow(vc, vec3(2.2)); c = stroke(c, UV * 0.9 + op.xy * 1.7, 0.22); vec3 n = nz(NORMAL); float f = pow(1.0 - clamp(dot(n, VIEW), 0.0, 1.0), 3.0);
	c += sheen * (f * 0.55 + 0.05) * mix(vec3(0.04, 0.07, 0.15), vec3(0.07, 0.05, 0.13), 0.5 + 0.5 * sin(op.z * 40.0)); ALBEDO = tame(c, 0.0); ROUGHNESS = mix(0.86, 0.46, sheen); SPECULAR = 0.25; BACKLIGHT = c * thin; NORMAL = n; soft_v = 0.3; ROOM_LIGHT
#ifdef SKEIN
	ALBEDO *= 0.42; BACKLIGHT = vec3(0.0); FOG = vec4(haze, smoothstep(60.0, 900.0, length(VERTEX)) * 0.9);   // dark against the sky, however thick the haze over the land is
#endif
}

void light() {
	float ndl = dot(NORMAL, LIGHT); vec3 L = LIGHT_COLOR * ATTENUATION / 3.14159; DIFFUSE_LIGHT += paint_diffuse(ndl, 0.24, shade_tint.rgb) * L; DIFFUSE_LIGHT += max(-ndl, 0.0) * BACKLIGHT / max(ALBEDO, vec3(0.02)) * L * 1.4;
	float ldh; float s = ggx(NORMAL, VIEW, LIGHT, ROUGHNESS, ldh); SPECULAR_LIGHT += s * (0.03 + 0.97 * pow(max(1.0 - ldh, 0.0), 5.0)) * max(ndl, 0.0) * L * 3.14159 * SPECULAR_AMOUNT;
	float rim = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 3.0); DIFFUSE_LIGHT += rim * 0.7 * clamp(ndl * 0.6 + 0.4, 0.0, 1.0) * L;
}
