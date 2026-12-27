shader_type spatial;
render_mode cull_back;
#include "res://shaders/inc/paint.gdshaderinc"
#include "res://shaders/inc/actor_fx.gdshaderinc"
uniform sampler2D skin : source_color, repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D detail : hint_default_white, repeat_enable, filter_linear_mipmap_anisotropic;
uniform vec3 tint : source_color = vec3(1.0);
uniform vec3 mood : source_color = vec3(0.5);  // overlay colour for fae, frost or the drowned
uniform float mood_amt = 0.0;
uniform float satur = 1.20;
uniform float scatter = 0.45;
uniform float gloss = 0.0;
uniform vec3 veins : source_color = vec3(1.0, 0.7, 0.2);
uniform float vein_amt = 0.0;
uniform float crease = 0.0;   // old faces: the lines in the picture catch the light
uniform float inner = 0.0;   // teeth: only light from about where we look from gets in between the lips
varying vec3 wpos;
varying vec4 chan;
varying vec4 macro;   // from the middle of the head to here, and how much that counts
instance uniform vec4 head_c : instance_index(5) = vec4(0.0);   // where the head is, and how big
void vertex() { wpos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; sun_v = passing(wpos, MAIN_CAM_INV_VIEW_MATRIX[3].xyz); chan = vec4(to_srgb(COLOR.rgb), COLOR.a);
	vec3 hd = wpos - head_c.xyz; float hl = max(length(hd), 0.0001); macro = vec4((VIEW_MATRIX * vec4(hd / hl, 0.0)).xyz, head_c.w > 0.0 ? 1.0 - smoothstep(head_c.w, head_c.w * 1.35, hl) : 0.0);
}

void fragment() {
	vec4 d = texture(detail, UV * 22.0); vec2 nx = (d.rg * 2.0 - 1.0) * 0.32; vec3 n = normalize(nz(NORMAL) + TANGENT * nx.x + BINORMAL * nx.y); NORMAL = n;
	if (crease > 0.0) { vec2 px = 2.2 / vec2(textureSize(skin, 0)); float hx = lum(texture(skin, UV + vec2(px.x, 0.0)).rgb) - lum(texture(skin, UV - vec2(px.x, 0.0)).rgb); float hy = lum(texture(skin, UV + vec2(0.0, px.y)).rgb) - lum(texture(skin, UV - vec2(0.0, px.y)).rgb); n = normalize(n - (TANGENT * hx - BINORMAL * hy) * crease); NORMAL = n; }
	vec3 c = texture(skin, UV).rgb * tint; c = sat(c, satur) * vec3(0.96, 0.87, 0.80); c = stroke(c, UV * 7.0, 0.13);   // blood under the skin: it stays warm in the shade
	float g = lum(c); c = mix(c, mood * (0.35 + g * 1.5), mood_amt); float r = clamp(0.50 - gloss * 0.25 + (d.a - 0.5) * 0.30, 0.1, 1.0); float m = 0.0;
	float f = 1.0 - clamp(dot(n, VIEW), 0.0, 1.0); c *= mix(vec3(1.0), vec3(1.12, 0.92, 0.88), f * 0.4 * (1.0 - mood_amt));
	vec3 em; float ao = mix(1.0, chan.r, 0.75);
	if (!actor_fx(wpos, FRAGCOORD.xy, n, VIEW, c, r, m, em)) discard;
	if (vein_amt > 0.0) em += veins * vein_amt * (pow(f, 2.6) * 0.75 + 0.035);   // the light of an Hour, shining through its ruler at the edges
	ALBEDO = c * mix(vec3(0.62, 0.40, 0.36), vec3(1.0), ao); ROUGHNESS = r; SPECULAR = 0.42; AO = ao * 0.86; AO_LIGHT_AFFECT = 0.25; SSS_STRENGTH = scatter * (1.0 - mood_amt * 0.5); EMISSION = em; ROOM_LIGHT
}

void light() {
	float ndl = dot(NORMAL, LIGHT); vec3 L = LIGHT_COLOR / 3.14159; L *= SUNLIT / (1.0 + 0.34 * max(max(L.r, max(L.g, L.b)) - 1.2, 0.0));   // strong sun does not burn a face out
	float open_ = mix(mix(0.32, 1.0, smoothstep(0.0, 0.24, chan.r)), pow(clamp(dot(LIGHT, VIEW) * 0.5 + 0.5, 0.0, 1.0), 3.0), inner);   // what a hat or a collar covers stays covered
	open_ *= mix(1.0, smoothstep(-0.35, 0.05, dot(normalize(macro.xyz + vec3(0.0, 0.0, 0.0001)), LIGHT)), macro.w); L *= open_;   // a head is solid: light from behind it does not reach the lips
	vec3 w = clamp((vec3(ndl) + vec3(0.42, 0.20, 0.12)) / vec3(1.42, 1.20, 1.12), 0.0, 1.0); DIFFUSE_LIGHT += w * w * (1.55 - 0.55 * w) * L;
	float ldh; float s = ggx(NORMAL, VIEW, LIGHT, ROUGHNESS, ldh) * 0.75 + ggx(NORMAL, VIEW, LIGHT, ROUGHNESS * 0.6, ldh) * 0.25; SPECULAR_LIGHT += s * (0.03 + 0.97 * pow(max(1.0 - ldh, 0.0), 5.0)) * max(ndl, 0.0) * LIGHT_COLOR * SUNLIT * SPECULAR_AMOUNT * open_ * mix(smoothstep(0.15, 0.75, chan.r), 1.0, inner);   // no glints from the crease between the lips
}
