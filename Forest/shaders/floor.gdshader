shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx;
#include "res://shaders/woodland.gdshaderinc"
uniform sampler2D duff_c : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D duff_n : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D tread_c : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D tread_n : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D wet_c : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D wet_n : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D leaves_c : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D leaves_n : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D moss_c : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D moss_n : filter_linear_mipmap_anisotropic, repeat_enable;

void vertex() {
	wpos=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;
}

void fragment() {
	vec2 p = wpos.xz;
	vec4 grain = texture(climate, p*.048);
	vec4 broad = texture(climate,p*.0093);
	vec2 uv = p+.14*(broad.xy-.5)+.039*(grain.xy-.5);
	vec2 u0 = uv*.339;
	vec2 u1 = uv*.527;
	vec2 u2 = uv*.409;
	vec2 u3 = uv*.447;
	vec2 u4 = uv*.725;
	vec4 duff=texture(duff_n,u0);
	vec4 litter=texture(leaves_n,u2);
	vec4 soil=texture(tread_n,u1);
	vec4 clay=texture(wet_n,u3);
	vec4 moss=texture(moss_n,u4);
	float scatter = (grain.r-.5)*.72 + (grain.b-.5)*.47 + (broad.b-.5)*.28;
	float twigs = smoothstep(.21,.85,COLOR.b+scatter+(litter.a-duff.a)*.72);
	float green = .84*smoothstep(.31,.93,COLOR.g-scatter*.81+(moss.a-.5)*.7);
	float path = smoothstep(.16,.94,COLOR.r+scatter*.64+(soil.a-.55)*.48);
	float wet = max(smoothstep(.26,.96,COLOR.a+scatter*.53),1.-smoothstep(.02,.18,wpos.y));
	float dark = max(wet,(.35+.65*grain.g)*path*.47);
	vec3 base = mix(texture(duff_c,u0).rgb*vec3(.60,.71,.59),texture(leaves_c,u2).rgb*vec3(.86,.82,.72),twigs);
	base = mix(base,texture(moss_c,u4).rgb*vec3(.66,.59,.62),green);
	base = mix(base,texture(tread_c,u1).rgb*vec3(.99,1.08,1.04),path);
	base = mix(base,texture(wet_c,u3).rgb*vec3(.9,1.02,.94),dark);
	vec4 surf = mix(mix(mix(mix(duff,litter,twigs),moss,green),soil,path),clay,dark);
	vec4 field=local_light(wpos);
	base *= (.68+.42*broad.r+.22*grain.r)*(.7+.5*surf.w);
	base *= mix(vec3(1.),vec3(.48,.72,.73),1.-smoothstep(-.15,.09,wpos.y));
	ALBEDO=base;
	ROUGHNESS=clamp(.48+.48*surf.b-.36*wet,.29,.98);
	SPECULAR=mix(.21,.47,wet);
	NORMAL_MAP=tangent_normal(surf.xy,1.08);
	AO=clamp(field.r*(.43+.57*field.g)*(.74+.36*surf.w),.04,1.);
	AO_LIGHT_AFFECT=.18;
	EMISSION=ground_bounce(field,base,0.);
}
