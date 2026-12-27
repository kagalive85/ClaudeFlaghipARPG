// Shared painterly toolkit. Included by every lit shader so the whole world is lit by the same hand.
global uniform sampler2D paint_noise : repeat_enable, filter_linear_mipmap_anisotropic;
global uniform vec4 wind;      // xy direction, z strength, w gust phase
global uniform vec4 season;    // x snow, y wetness, z bloom, w gold (amber creep)
global uniform vec4 hero_pos;  // xyz position, w unused
global uniform vec4 shade_tint;// rgb colour of shadow edges, a strength

global uniform sampler3D room_tex : repeat_disable, filter_linear; // indoors: bounced light, six directions one after another along z
global uniform vec4 room_lo;   // xyz first probe, w spacing
global uniform vec4 room_tone; // the whole room can warm or cool when the story turns
global uniform vec4 room_dim;  // xyz how many probes, w 1 when there is a roof overhead

global uniform sampler2D cloud_map : repeat_enable, filter_linear;  // one soft tile, 900 m across
global uniform vec4 clouds;    // x how deep the shadows of passing clouds are, y 1 while a scene keeps the sun for itself, zw how far the wind has carried them

varying float soft_v;
varying float sun_v;           // how much of the sun the clouds let through here

// The shadows of passing clouds, blurred as they are by a thousand metres of air.
float passing(vec3 p, vec3 eye) {
	if (clouds.x < 0.01) return 1.0;
	return 1.0 - clouds.x * smoothstep(0.54, 0.76, textureLod(cloud_map, (p.xz - clouds.zw) / 900.0, 0.0).r) * mix(1.0, smoothstep(45.0, 160.0, distance(p.xz, eye.xz)), clouds.y);
}
#define SUNLIT (LIGHT_IS_DIRECTIONAL ? ATTENUATION * sun_v : ATTENUATION)

// A normalise that never divides by nought: one bad pixel would bloom into a white ball.
// A mown lawn: broad stripes, laid down by somebody who has had time to get them straight.
float mow(vec2 p, float k) { float s = abs(fract((p.x * 0.956 + p.y * 0.292) / 6.4) * 2.0 - 1.0); return mix(1.0, mix(0.80, 1.14, smoothstep(0.44, 0.56, s)), k); }
// The colour of a meadow at a spot. Ground and blades both ask here, so that one grows out of the other.
vec3 meadow(vec2 p, float dry, float vary, vec3 a, vec3 b, vec3 c) { return mix(mix(a, b, smoothstep(0.3, 0.7, dry)), c, smoothstep(0.62, 0.85, textureLod(paint_noise, p * 0.009 + 0.3, 0.0).r + 0.07 + vary)); }
vec3 nz(vec3 v) { float q = dot(v, v); return q > 1e-14 ? v * inversesqrt(q) : vec3(0.0, 1.0, 0.0); }

// Light that has already bounced round the room, for a point and the way it faces. a 0 outdoors, where the sky does the work.
vec4 room(vec3 p, vec3 n) {
	if (room_dim.w < 0.5) return vec4(0.0);
	vec3 d = room_dim.xyz; vec3 q = clamp((p + n * room_lo.w * 0.55 - room_lo.xyz) / room_lo.w, vec3(0.0), d - 1.0); vec2 u = (q.xy + 0.5) / d.xy; float k = 1.0 / (d.z * 6.0); float z = (q.z + 0.5) * k; vec3 w = n * n; float f = 1.0 / 6.0;
	vec3 c = textureLod(room_tex, vec3(u, z + (n.x > 0.0 ? 0.0 : f)), 0.0).rgb * w.x + textureLod(room_tex, vec3(u, z + (n.y > 0.0 ? 2.0 : 3.0) * f), 0.0).rgb * w.y + textureLod(room_tex, vec3(u, z + (n.z > 0.0 ? 4.0 : 5.0) * f), 0.0).rgb * w.z; return vec4(c * room_tone.rgb, 1.0);
}
#define ROOM_LIGHT IRRADIANCE = room((INV_VIEW_MATRIX * vec4(VERTEX, 1.0)).xyz, nz((INV_VIEW_MATRIX * vec4(NORMAL, 0.0)).xyz));

vec3 to_srgb(vec3 c) { return pow(max(c, vec3(0.0)), vec3(0.4545)); }
float lum(vec3 c) { return dot(c, vec3(0.299, 0.587, 0.114)); }
// Paint has no pure white: very bright colours are held back, so that linen in the sun keeps its folds.
vec3 tame(vec3 c, float metal) { return c * mix(1.0, 0.68, smoothstep(0.40, 0.88, lum(c)) * (1.0 - metal)); }
vec3 sat(vec3 c, float s) { return max(mix(vec3(lum(c)), c, s), vec3(0.0)); }

// Break a flat colour into strokes: value, warmth and saturation wander the way mixed paint does.
vec3 stroke(vec3 c, vec2 uv, float amt) {
	vec4 a = texture(paint_noise, uv); vec4 b = texture(paint_noise, uv * 0.37 + 0.31);
	float v = (a.g - 0.5) * 0.7 + (b.r - 0.5) * 0.9;
	c *= 1.0 + v * amt;
	c = sat(c, 1.0 + (b.g - 0.5) * amt * 0.9);
	return c * mix(vec3(1.0), mix(vec3(0.90, 0.97, 1.12), vec3(1.10, 1.01, 0.86), a.r), amt * 0.6);
}

// Bump from a scalar height without needing tangents.
vec3 bump(vec3 n, vec3 p, float h, float s) {
	vec3 dx = dFdx(p), dy = dFdy(p); vec3 r1 = cross(dy, n), r2 = cross(n, dx); float det = dot(dx, r1);
	vec3 g = sign(det) * (dFdx(h) * r1 + dFdy(h) * r2);
	return nz(mix(n, abs(det) * n - s * g, step(1e-20, abs(det))));
}

vec4 tri(sampler2D t, vec3 p, vec3 n, float k) {
	vec3 w = pow(abs(n), vec3(4.0)); w /= w.x + w.y + w.z;
	return texture(t, p.zy * k) * w.x + texture(t, p.xz * k) * w.y + texture(t, p.xy * k) * w.z;
}

float ggx(vec3 n, vec3 v, vec3 l, float r, out float ldh) {
	vec3 h = nz(v + l); float ndh = clamp(dot(n, h), 0.0, 1.0); ldh = clamp(dot(l, h), 0.0, 1.0);
	float a = max(r * r, 0.0025); float a2 = a * a; float d = ndh * ndh * (a2 - 1.0) + 1.0;
	return a2 / (3.14159 * d * d) / (max(0.1, ldh * ldh) * (r * 4.0 + 2.0));
}

// Soft light with a coloured edge: a wrap term plus a warm or cool band where light turns to shadow.
vec3 paint_diffuse(float ndl, float wrap, vec3 tint) {
	float d = clamp((ndl + wrap) / (1.0 + wrap), 0.0, 1.0);
	float edge = smoothstep(0.0, 0.30, d) * (1.0 - smoothstep(0.22, 0.75, d));
	return vec3(d) * mix(vec3(1.0), tint * 1.55, edge * 0.75);
}
