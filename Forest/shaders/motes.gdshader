shader_type spatial;
render_mode world_vertex_coords, blend_add, cull_disabled, depth_draw_never, ambient_light_disabled, fog_disabled, specular_disabled;

// Wrap a sparse, fixed world lattice at the edge of sight. Only the small
// amount of air around the eye is drawn. Each fleck samples the live shadows.
varying float visibility;

void vertex() {
	vec3 rnd = INSTANCE_CUSTOM.xyz;
	float seed = INSTANCE_CUSTOM.w;
	float phase = 6.283185 * seed;
	vec3 span = vec3(18.,11.,18.);
	vec3 p = span * rnd;
	p.x += TIME * (.051 + rnd.y*.066) + .34*sin(rnd.z*9.0+TIME*.79);
	p.y += .28*sin(phase+TIME*(.48+rnd.x*.3)) - .024*TIME;
	p.z += .53*cos(phase+TIME*.55) + TIME*.044;
	vec3 local = mod(p - CAMERA_POSITION_WORLD + span*.5,span) - span*.5;
	vec3 center = CAMERA_POSITION_WORLD + local;
	float distance_to_eye = length(local);
	float alpha = smoothstep(.72,2.22,distance_to_eye)*(1.-smoothstep(5.9,8.9,distance_to_eye));
	alpha *= 1.0 - smoothstep(3.55,5.46,abs(local.y));
	visibility = alpha * (.46 + .36*sin(phase*7.51+TIME*1.29));
	float size = mix(.009,.026,seed*seed) + distance_to_eye*.0029;
	VERTEX = center + (INV_VIEW_MATRIX[0].xyz*VERTEX.x + INV_VIEW_MATRIX[1].xyz*VERTEX.y) * size;
	NORMAL = INV_VIEW_MATRIX[2].xyz;
}

void fragment() {
	vec2 q = (UV - .5)*2.;
	float d = dot(q,q);
	ALBEDO = vec3(1.0,.94,.70);
	EMISSION = vec3(.080,.065,.043);
	ALPHA = visibility * max(0., (exp(-4.1*d)-.017));
}

void light() {
	DIFFUSE_LIGHT += ALBEDO * LIGHT_COLOR * ATTENUATION * .14;
}
