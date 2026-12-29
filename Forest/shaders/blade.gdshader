shader_type spatial;
render_mode cull_disabled, diffuse_lambert_wrap, specular_schlick_ggx;
#include "res://shaders/woodland.gdshaderinc"
varying vec3 tilt_n;
varying vec3 leaf;
void vertex() {
	wpos=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;
	float flex=COLOR.r;
	float high=breeze(wpos,TIME);
	float fine=sin(TIME*2.12+wpos.x*2.7+wpos.z*1.88+INSTANCE_CUSTOM.r*6.1);
	wpos+=vec3(.89,-.09,.39)*flex*flex*(.041*high+.009*fine);
	POSITION=PROJECTION_MATRIX*VIEW_MATRIX*vec4(wpos,1.);
	vec3 n=normalize(MODEL_NORMAL_MATRIX*NORMAL);
	tilt_n=mat3(VIEW_MATRIX)*normalize(n*.47+vec3(0.,.74,0.));
	vec3 tip=mix(vec3(.10,.155,.044),vec3(.29,.325,.067),INSTANCE_CUSTOM.b);
	vec3 base=vec3(.019,.038,.011);
	leaf=mix(base,tip,pow(flex,.74));
	leaf=mix(leaf,vec3(.23,.143,.048)*(.34+flex*.68),COLOR.b*COLOR.b*.71);
	leaf*=.68+INSTANCE_CUSTOM.r*.37+COLOR.g*.29;
}
void fragment() {
	vec4 field=local_light(wpos);
	ALBEDO=leaf;
	NORMAL=normalize(tilt_n);
	SPECULAR=.11;
	ROUGHNESS=.81;
	AO=contact(field,wpos)*(.43+.55*COLOR.r);
	AO_LIGHT_AFFECT=.18;
	BACKLIGHT=leaf*vec3(.82,.67,.26);
	EMISSION=ground_bounce(field,leaf,0.);
}
