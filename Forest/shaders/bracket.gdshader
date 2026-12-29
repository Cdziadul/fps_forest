shader_type spatial;
render_mode diffuse_burley, cull_disabled;
#include "res://shaders/woodland.gdshaderinc"

void vertex() {
	wpos=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;
	tint=INSTANCE_CUSTOM;
}

void fragment() {
	vec4 field=local_light(wpos);
	vec4 flecks=texture(climate,UV*vec2(1.57,.83)+tint.rg);
	vec4 dust=texture(climate,wpos.xz*7.4+wpos.y*2.11);
	float r=UV.y+.069*(flecks.g-.5)+.011*sin(UV.x*27.+tint.b*5.);
	float ring=.5+.5*sin((28.+tint.g*24.)*r+1.35*sin(24.*r+tint.r*6.)+tint.g*9.);
	vec3 chestnut=mix(vec3(.055,.028,.016),vec3(.255,.122,.043),tint.r);
	vec3 top=mix(chestnut,vec3(.206,.127,.072),ring*.59);
	top*=.21+.36*ring+.6*flecks.b+.45*dust.a;
	top=mix(top,vec3(.39,.26,.145),smoothstep(.74,.934,r)*.59);
	vec3 pores=vec3(.45,.35,.21)*(.4+.46*flecks.a+.39*dust.a);
	vec3 base=mix(pores,top,COLOR.r*(1.-smoothstep(.926,.997,r)));
	ALBEDO=base*(.3+.72*COLOR.g);
	NORMAL_MAP=tangent_normal(flecks.ba*.52+dust.ga*.48,.43);
	ROUGHNESS=.86;
	SPECULAR=.16;
	AO=COLOR.g*contact(field,wpos);
	AO_LIGHT_AFFECT=.36;
	EMISSION=ground_bounce(field,base,0.);
}
