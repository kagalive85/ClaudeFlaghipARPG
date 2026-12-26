// Per-character effects, shared by skin, hair, eyes, cloth and creatures.
instance uniform float dissolve : instance_index(0) = 0.0;           // 0 whole, 1 gone to leaves
instance uniform vec4 flash : source_color, instance_index(1) = vec4(0.0);  // rgb glow, a amount
instance uniform float frost : instance_index(2) = 0.0;
instance uniform float seen : instance_index(3) = 1.0;               // fades when the camera is too close
instance uniform vec4 rimglow : source_color, instance_index(4) = vec4(0.0);

float leafy(vec3 p) {
	vec4 a = texture(paint_noise, p.xy * 0.9 + p.z * 0.4); vec4 b = texture(paint_noise, p.zy * 2.3 + p.x * 0.7);
	return clamp(a.a * 0.55 + b.g * 0.25 + b.r * 0.25, 0.0, 1.0);
}

float ign(vec2 p) { return fract(52.9829189 * fract(dot(p, vec2(0.06711056, 0.00583715)))); }

// Returns false when the pixel should vanish.
bool actor_fx(vec3 wp, vec2 frag, vec3 nrm, vec3 view, inout vec3 alb, inout float rough, inout float metal, out vec3 emit) {
	emit = vec3(0.0);
	if (seen < 0.99 && ign(frag) > seen) return false;
	if (dissolve > 0.001) {
		float n = leafy(wp) + (wp.y - floor(wp.y)) * 0.0; float e = n - dissolve * 1.12 + 0.02;
		if (e < 0.0) return false;
		float g = 1.0 - smoothstep(0.0, 0.09, e); emit += vec3(1.0, 0.46, 0.10) * g * g * 7.0; alb = mix(alb, vec3(0.75, 0.32, 0.06), smoothstep(0.3, 0.0, e));
	}
	float f = 1.0 - clamp(dot(nrm, view), 0.0, 1.0);   // never below nought: a power of that is no number, and one such pixel blooms into a white ball
	if (frost > 0.001) {
		float k = smoothstep(1.0 - frost, 1.25 - frost, leafy(wp * 1.7) * 0.7 + 0.3 * f + 0.15);
		alb = mix(alb, vec3(0.62, 0.80, 0.95), k * 0.85); rough = mix(rough, 0.16, k); metal *= 1.0 - k; emit += vec3(0.05, 0.13, 0.22) * k * (0.4 + f);
	}
	emit += flash.rgb * flash.a * (0.16 + 1.5 * f * f);
	emit += rimglow.rgb * rimglow.a * pow(f, 2.5);
	return true;
}
