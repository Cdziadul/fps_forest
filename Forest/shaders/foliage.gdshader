shader_type spatial;
render_mode cull_disabled, diffuse_lambert_wrap, specular_schlick_ggx;
#include "res://shaders/woodland.gdshaderinc"
uniform sampler2D base_c : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D base_n : filter_linear_mipmap, repeat_disable;
uniform int style=0;
varying vec3 leaf_normal;

void vertex() {
	wpos=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;
	float wave=breeze(wpos,TIME);
	float phase=dot(wpos,vec3(.81,.42,.32))+INSTANCE_CUSTOM.y*6.;
	float fine=sin(TIME*3.08+phase)*.33+sin(phase*3.4+TIME*1.84)*.3;
	tint=INSTANCE_CUSTOM;
	altitude=VERTEX.y;
	float amount=COLOR.r;
	if(style==1 || style==2){
		amount*=style==1?.215:.125;
	} else if(style==4) {
		amount=0.;
	} else {
		amount*=style==5?.075:.038;
	}
	vec3 offset=vec3(.83,-.12,.41)*(wave+.18*fine)*amount;
	offset.y+=.27*fine*amount;
	vec3 wp=wpos+offset;
	POSITION=PROJECTION_MATRIX*VIEW_MATRIX*vec4(wp,1.);
	VERTEX+=transpose(mat3(MODEL_MATRIX))*offset;
	vec3 wn=normalize(MODEL_NORMAL_MATRIX*NORMAL);
	if(style==1 || style==2) {
		wn=normalize(wn*vec3(.94,.66,.94)+vec3(0.,.33,0.));
	} else {
		wn=normalize(wn+vec3(0.,.46,0.));
	}
	leaf_normal=mat3(VIEW_MATRIX)*wn;
}
void fragment() {
	vec4 pigment=texture(base_c,UV);
	ALPHA=pigment.a;
	ALPHA_SCISSOR_THRESHOLD=.39;
	vec4 field=local_light(wpos);
	vec3 leaf=pigment.rgb;
	vec3 shade=vec3(1.);
	vec3 nn=normalize(leaf_normal);
	float ao=contact(field,wpos);
	float tissue=.42;
	if(style==1) {
		shade=vec3(.68,.82,.78);
		tissue=.32;
	} else if(style==2) {
		shade=vec3(.98,.94,.82);
		tissue=.42;
	} else if(style==6) {
		shade=vec3(1.14,1.42,1.08);
		tissue=.24;
	} else if(style==4) {
		float dry=dot(leaf,vec3(.2,.72,.08));
		leaf=mix(vec3(1.31,.88,.29),vec3(2.38,1.19,.28),tint.g)*dry;
		shade=vec3(1.05,.94,.87);
		tissue=.11;
	} else {
		vec2 nm=texture(base_n,UV).xy*2.-1.;
		nn=normalize(nn+(.42*TANGENT*nm.x+.42*BINORMAL*nm.y));
		shade=vec3(.88,.90,.84);
	}
	NORMAL=nn;
	shade*=mix(vec3(.79,.92,.98),vec3(1.17,1.04,.76),tint.r);
	leaf*=shade*(.78+.47*tint.b)*(.72+.31*COLOR.g);
	ALBEDO=leaf;
	BACKLIGHT=leaf*vec3(1.28,1.14,.63)*tissue;
	ROUGHNESS=.75;
	SPECULAR=.17;
	AO=clamp(ao*COLOR.g,.12,1.);
	AO_LIGHT_AFFECT=.14;
	EMISSION=ground_bounce(field,leaf,altitude);
}
