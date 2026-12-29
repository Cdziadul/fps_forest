shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx;
#include "res://shaders/woodland.gdshaderinc"
uniform sampler2D base_c : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D base_n : filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D moss_c : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D moss_n : filter_linear_mipmap_anisotropic, repeat_enable;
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
		vec2 grain=texture(climate,pos.xz*.112+vec2(.019,.013)*pos.y).rb-.5;
		u+=.026*sin(vec2(u.y*1.73,pos.x*2.1+pos.z*1.6+u.y*1.3)+tint.rg*3.14);
		u+=grain*vec2(.048,.31);
	}
	vec3 base=texture(base_c,u).rgb;
	vec4 surf=texture(base_n,u);
	vec2 projection=pos.xz + vec2(.38,.67)*pos.y;
	if(kind==1) projection=vec2(u.x*.95,u.y*1.57)+pos.xz*.084;
	vec4 patch=texture(climate,projection*.097+pos.y*.023);
	vec4 micro=texture(climate,projection*.368+vec2(.33,0.));
	vec4 field=local_light(wpos);
	float sunward=dot(n,vec3(-.83,.23,.39));
	float tuft=(patch.r-.5)*.74+(patch.g-.5)*.41+(micro.b-.5)*.27+(surf.w-.5)*.43;
	float natural=.63*n.y+.32+tuft;
	if(kind==1) {
		float age=smoothstep(.33,.84,patch.b*.76+micro.g*.38+(surf.w-.56)*.24);
		vec2 other=u*vec2(-1.61,1.43)+vec2(.38,.26);
		vec3 finer=texture(base_c,other).rgb;
		base=mix(base,finer,.53*age);
		float pale=dot(base,vec3(.22,.68,.10));
		base=mix(base,pale*vec3(1.,1.067,.99),.23*age+.09);
		base*=vec3(.81,.87,.91)*(.59+.39*patch.g+.26*patch.r);
		natural=COLOR.r*.51+sunward*.19+n.y*.36+tuft+.067;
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
	vec2 moss_uv = kind==1 ? projection*1.22 : pos.xz*.83;
	vec4 moss=texture(moss_n,moss_uv);
	vec3 soft=texture(moss_c,moss_uv).rgb;
	if(kind!=1) {
		vec3 axis=pow(abs(n),vec3(4.));
		axis/=max(.001,axis.x+axis.y+axis.z);
		soft=soft*axis.y+texture(moss_c,pos.zy*.84).rgb*axis.x+texture(moss_c,pos.xy*.84).rgb*axis.z;
	}
	soft*=vec3(.73,.62,.59)*(.59+.68*patch.b);
	base=mix(base,soft,growth*.89);
	base*=mix(.80,1.13,tint.r)*mix(1.,.46,wet);
	base*=.77+.29*COLOR.g;
	ALBEDO=base;
	vec2 nxy=mix(surf.xy,moss.xy,.72*growth);
	NORMAL_MAP=tangent_normal(nxy,kind==1 ? 1.09 : .96);
	ROUGHNESS=clamp(mix(.36+.56*surf.b,.91,growth)-.39*wet,.25,.96);
	SPECULAR=mix(.22,.48,wet);
	AO=clamp(contact(field,pos)*COLOR.g*(.75+.39*surf.w),.12,1.);
	AO_LIGHT_AFFECT=.13;
	EMISSION=ground_bounce(field,base,altitude);
}
