// Snow, moss, amber and wet surfaces for anything that stands outdoors.
uniform float moss = 0.0;
uniform float shelter = 0.0;        // 1 keeps snow and rain off (interiors)
void weather(vec3 wp, vec3 wn, float hgt, inout vec3 c, inout float r, inout float m, inout vec3 em) {
	vec4 a = texture(paint_noise, wp.xz * 0.11 + wp.y * 0.07); vec4 b = texture(paint_noise, wp.xz * 0.47 + wp.y * 0.21); float up = wn.y + (a.r - 0.5) * 0.45 + (hgt - 0.5) * 0.25;
	float mo = moss * smoothstep(0.35, 0.85, up * 0.7 + a.a * 0.55 - 0.10); c = mix(c, mix(vec3(0.10, 0.13, 0.035), vec3(0.28, 0.31, 0.08), b.g), mo * 0.85); r = mix(r, 0.95, mo); m *= 1.0 - mo;
	float g = season.w * (1.0 - shelter) * smoothstep(0.62, 0.80, a.a * 0.75 + b.r * 0.35 + season.w * 0.15); c = mix(c, vec3(0.85, 0.48, 0.10), g * 0.8); r = mix(r, 0.22, g); em += vec3(0.35, 0.16, 0.02) * g * 0.5;
	float sn = season.x * (1.0 - shelter) * smoothstep(0.42, 0.72, up); c = mix(c, vec3(0.86, 0.91, 0.98), sn); r = mix(r, 0.6, sn); m *= 1.0 - sn;
	float w = season.y * (1.0 - shelter) * (1.0 - sn); c *= 1.0 - 0.35 * w * (1.0 - m); r = mix(r, r * 0.45, w);
}
