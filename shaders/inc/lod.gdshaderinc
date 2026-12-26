// Per-instance level of detail for MultiMesh plants. Custom data: r tint, g level (0,1,2)/3, b range scale, a cut-off distance / 1000.
uniform float use_lod = 0.0;
varying float lod_fade;
varying float lod_flip;
float lod_vis(vec3 origin, vec3 eye, vec4 cd, out float lv) {
	lv = 0.0; if (use_lod < 0.5 || cd.b < 0.001) return 1.0;     // things without per-plant data are always drawn
	float d = distance(origin, eye) / max(cd.b, 0.05); float l = floor(cd.g * 3.0 + 0.5); float a = smoothstep(42.0, 50.0, d), b = smoothstep(112.0, 126.0, d); lv = l; float f = l < 0.5 ? 1.0 - a : l < 1.5 ? a * (1.0 - b) : b;
	if (cd.a > 0.0) f *= 1.0 - smoothstep(cd.a * 880.0, cd.a * 1000.0, distance(origin, eye)); return f;
}
float lod_ign(vec2 p) { return fract(52.9829189 * fract(dot(p, vec2(0.06711056, 0.00583715)))); }
bool lod_drop(vec2 frag) { if (use_lod < 0.5 || lod_fade > 0.995) return false; float n = lod_ign(frag); return lod_flip < 0.5 ? n > lod_fade : lod_flip < 1.5 ? (1.0 - n) > lod_fade : n < 1.0 - lod_fade; }
