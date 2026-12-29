shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx;
#include "res://shaders/woodland.gdshaderinc"
uniform sampler2D base_c : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D base_n : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D moss_c : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D moss_n : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D grain_n : filter_linear_mipmap_anisotropic, repeat_enable;
// 1 trunk, 2 boulder, 3 fallen log, 4 stump or root.
uniform int kind = 0;

void vertex() {
	wpos=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;
	wnormal=normalize(MODEL_NORMAL_MATRIX*NORMAL);
	tint=INSTANCE_CUSTOM;
	altitude=VERTEX.y;
	if(kind==1) {
		vec3 offset=vec3(.84,.035,.51)*breeze(wpos,TIME)*COLOR.a;
		VERTEX += transpose(mat3(MODEL_MATRIX))*offset;
	}
}
void fragment() {
	vec3 n=normalize(wnormal);
	vec2 u=UV;
	vec3 pos=wpos;
	if (kind==1) {
		// Break repeating knot patterns with a slow, continuous displacement
		// in world space. This is continuous at the trunk's cylindrical UV join.
		vec2 grain=texture(climate,pos.xz*.083+vec2(.017,.011)*pos.y).rg-.5;
		u+=.018*sin(vec2(u.y*1.73,pos.x*2.1+pos.z*1.6+u.y*1.3)+tint.rg*3.14);
		u+=grain*vec2(.037,.099);
	}
	vec3 base=texture(base_c,u).rgb;
	vec4 surf=texture(base_n,u);
	vec2 projection=pos.xz + vec2(.38,.67)*pos.y;
	// Climate and moss run across the cylindrical UV seam, including roots.
	if(kind==1) projection=pos.xz+vec2(.57,-.43)*pos.y;
	vec4 patch=texture(climate,projection*.097+pos.y*.023);
	vec4 micro=texture(climate,projection*.368+vec2(.33,0.));
	vec4 field=local_light(wpos);
	float sunward=dot(n,vec3(-.83,.23,.39));
	float tuft=(patch.r-.5)*.74+(patch.g-.5)*.41+(micro.b-.5)*.27+(surf.w-.5)*.43;
	float natural=.63*n.y+.32+tuft;
	if(kind==1) {
		float age=smoothstep(.33,.84,patch.b*.76+micro.g*.38+(surf.w-.56)*.24);
		vec2 other=u*vec2(-2.,1.83)+vec2(.38,.26);
		vec3 finer=texture(base_c,other).rgb;
		base=mix(base,finer,.44*age);
		// Smaller longitudinal fissures stay crisp near broad trunk flares.
		// Integral U frequency keeps the wrap around the stem continuous.
		vec4 grain=texture(grain_n,u*vec2(3.,3.6)+tint.gb);
		float detail=1.-smoothstep(3.2,14.,length(VERTEX));
		surf.xy+=(grain.xy-.5)*.54*detail;
		base*=1.+clamp(grain.a-.26,-.18,.38)*detail*.95;
		float pale=dot(base,vec3(.22,.68,.10));
		base=mix(base,pale*vec3(1.,1.067,.99),.28*age+.105);
		base*=vec3(.89,.95,.99)*(.67+.36*patch.g+.24*patch.r);
		natural=COLOR.r*.52+sunward*.21+n.y*.37+tuft*1.31+.04;
	} else if(kind==2) {
		base*=vec3(.59,.70,.71);
		natural+=.02;
	} else if(kind==3) {
		natural+=.1;
		base*=vec3(.66,.7,.68);
	} else {
		natural-=.18;
	}
	float wet=(1.-smoothstep(.015,.31,pos.y+(patch.b-.5)*.18));
	float growth=smoothstep(.51,.82,natural)*(1.-wet*.96);
	vec2 moss_uv = pos.xz*.83;
	vec4 moss=texture(moss_n,moss_uv);
	vec3 soft=texture(moss_c,moss_uv).rgb;
	if(growth>.001) {
		vec3 axis=pow(abs(n),vec3(4.));
		axis/=max(.001,axis.x+axis.y+axis.z);
		vec2 front=pos.xy*vec2(.84,-.84);
		vec2 side=pos.zy*vec2(.84,-.84);
		soft=soft*axis.y+texture(moss_c,side).rgb*axis.x+texture(moss_c,front).rgb*axis.z;
		moss=moss*axis.y+texture(moss_n,side)*axis.x+texture(moss_n,front)*axis.z;
	}
	soft*=vec3(.79,.66,.64)*(.62+.63*patch.b);
	base=mix(base,soft,growth*.89);
	base*=mix(.80,1.13,tint.r)*mix(1.,.46,wet);
	base*=.77+.29*COLOR.g;
	ALBEDO=base;
	vec2 nxy=mix(surf.xy,moss.xy,.72*growth);
	NORMAL_MAP=tangent_normal(nxy,kind==1 ? 1.09 : .96);
	ROUGHNESS=clamp(mix(.36+.56*surf.b,.91,growth)-.39*wet,.25,.96);
	SPECULAR=mix(.22,.48,wet);
	AO=clamp(contact(field,pos)*COLOR.g*(.78+.38*surf.w),.16,1.);
	AO_LIGHT_AFFECT=.13;
	EMISSION=ground_bounce(field,base,altitude);
}
