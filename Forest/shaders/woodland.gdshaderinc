// All fields are indexed in metres, with common phase across neighboring plants.
uniform sampler2D climate : repeat_enable, filter_linear_mipmap;
uniform sampler2D light_field : hint_default_white, repeat_disable, filter_linear;
uniform bool has_field = false;
varying vec3 wpos;
varying vec3 wnormal;
varying vec4 tint;
varying float altitude;

vec4 local_light(vec3 p) {
	if (!has_field) return vec4(.87,.73,.06,.2);
	vec2 uv = p.xz / 64.0 + .5;
	vec4 field = texture(light_field, uv);
	float outer = smoothstep(28.5,31.95,max(abs(p.x),abs(p.z)));
	field = mix(field,vec4(.86,.65,.07,.2),outer);
	return field;
}

float contact(vec4 field, vec3 p) {
	float h = max(0., p.y - (field.w*10.-1.5));
	float local = mix(field.r,1.,smoothstep(.02,1.12,h));
	float horizon = mix(field.g, .94, smoothstep(.5,15.,h));
	return local*(.47+.53*horizon);
}

vec3 ground_bounce(vec4 field, vec3 base, float h){
	return base*vec3(1.05,.81,.46)*field.b*mix(.53,.11,smoothstep(.5,9.,h));
}

vec3 tangent_normal(vec2 xy, float strength) {
	vec2 v = (xy*2.-1.)*strength;
	return vec3(.5+.5*v,.5+.5*sqrt(max(.001,1.-dot(v,v))));
}

float breeze(vec3 p, float t) {
	float a = sin(dot(p.xz,vec2(.371,.216))+p.y*.16-t*1.03);
	float b = sin(dot(p.xz,vec2(-.178,.337))-t*1.77+p.y*.35);
	float c = sin(dot(p.xz,vec2(.59,.89))+p.y*.42-t*2.41);
	float g = .78+.22*sin(dot(p.xz,vec2(.134,-.081))-t*.57);
	return (.56*a+.29*b+.15*c)*g;
}
