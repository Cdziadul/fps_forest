shader_type spatial;
render_mode cull_disabled, depth_draw_never, diffuse_burley, specular_schlick_ggx, fog_disabled;
#include "res://shaders/woodland.gdshaderinc"
uniform sampler2D water_depth : hint_depth_texture, repeat_disable, filter_nearest;
uniform sampler2D behind : hint_screen_texture, repeat_disable, filter_linear;
uniform sampler2D flow_map : repeat_disable, filter_linear;
uniform sampler2D canopy_map : repeat_disable, filter_linear;
uniform int reflection_steps = 19;

void vertex() {
	wpos=(MODEL_MATRIX*vec4(VERTEX,1.)).xyz;
}

// March only the visible creek pixels. Test the opaque depth before the
// transparent pass. Out-of-frame reflections fall back to the shaded canopy.
vec4 bank_reflection(vec3 origin, vec3 dir, mat4 projection) {
	float d=.072;
	float increment=.107;
	for(int i=0;i<reflection_steps;i++) {
		d+=increment;
		vec3 at=origin+dir*d;
		vec4 proj=projection*vec4(at,1.);
		vec2 uv=proj.xy/proj.w*.5+.5;
		if(proj.w<=.1 || any(lessThan(uv,vec2(.001))) || any(greaterThan(uv,vec2(.999)))) break;
		float raw=textureLod(water_depth,uv,0.).r;
		float gap=proj.w-projection[3][2]/(raw+projection[2][2]);
		if(gap>=0.) {
			float left=d-increment;
			float right=d;
			for(int j=0;j<4;j++) {
				float t=(left+right)*.5;
				vec4 test=projection*vec4(origin+dir*t,1.);
				vec2 pix=test.xy/test.w*.5+.5;
				float depth=textureLod(water_depth,pix,0.).r;
				if(depth>test.z/test.w) {
					right=t;
					uv=pix;
				} else {
					left=t;
				}
			}
			float thickness=origin.z*(-1.)-right*dir.z-projection[3][2]/(textureLod(water_depth,uv,0.).r+projection[2][2]);
			vec2 bounds=min(uv,1.-uv);
			float trust=smoothstep(.002,.052,min(bounds.x,bounds.y))*(1.-smoothstep(.16,.86,abs(thickness)));
			return vec4(textureLod(behind,uv,0.).rgb,trust);
		}
		increment*=1.195;
	}
	return vec4(0.);
}

// Two staggered phases limit the UV deformation to one short interval.
// A varying current cannot keep stretching the texture during a long walk.
vec4 carried(vec2 p, vec2 drift, float phase) {
	float first=fract(phase);
	float second=fract(phase+.5);
	float blend=1.-abs(2.*first-1.);
	return mix(texture(climate,p+drift*(second-.5)+vec2(.19,.28)),
	           texture(climate,p+drift*(first-.5)),smoothstep(0.,1.,blend));
}

float sky_visibility(vec3 dir,float x) {
	// Each strip is a hemisphere traced from just above the water. Blend
	// neighboring stations to avoid hard changes as the player walks.
	float u=atan(dir.z,dir.x)/TAU+.5;
	float elev=asin(clamp(dir.y,0.,1.))*2./PI;
	float v=(.5+elev*95.)/96.;
	float station=clamp(x*.5+16.,0.,32.);
	float current=floor(station);
	float a=texture(canopy_map,vec2(u,(current+v)/33.)).r;
	float b=texture(canopy_map,vec2(u,(min(32.,current+1.)+v)/33.)).r;
	return mix(a,b,fract(station));
}

void fragment(){
	vec2 p=wpos.xz;
	vec4 current=texture(flow_map,vec2(p.x/64.+.5,1.+p.y/16.));
	vec2 flow=current.rg*2.-1.;
	float speed=min(1.,length(flow));
	float chop=current.b;
	vec2 a=carried(p*.091,flow*.132,TIME*.31).ba-.5;
	vec2 b=carried(p*.173,flow*.156,TIME*.57+.19).yz-.5;
	vec4 crest=carried(p*.368,flow*.221,TIME*.83+.38);
	vec2 c=crest.rg-.5;
	vec2 slope=(a*.105+b*.071+c*.064)*(.74+.51*speed+.72*chop);
	slope+=(.004+.009*chop)*sin(vec2(p.y*32.+p.x*7.,p.x*47.-p.y*8.)+TIME*vec2(1.4,3.5)+a*7.);
	vec3 n=normalize(vec3(slope.x,1.,slope.y));
	NORMAL=normalize(mat3(VIEW_MATRIX)*n);
	float z=texture(water_depth,SCREEN_UV).r;
	vec4 cell=INV_PROJECTION_MATRIX*vec4(SCREEN_UV*2.-1.,z,1.);
	float depth=clamp(VERTEX.z-cell.z/cell.w,.0,2.25);
	float facing=1.-clamp(dot(VIEW,NORMAL),0.,1.);
	vec2 warped=SCREEN_UV+slope*.148*clamp(depth*1.66,0.,1.);
	vec3 under=texture(behind,textureLod(water_depth,warped,0.).r>FRAGCOORD.z ? SCREEN_UV : warped).rgb;
	vec3 reflection=reflect(-VIEW,NORMAL);
	vec3 world_reflected=mat3(INV_VIEW_MATRIX)*reflection;
	float sky=sky_visibility(world_reflected,p.x);
	vec3 canopy=mix(vec3(.047,.059,.041),vec3(.115,.154,.091),max(0.,world_reflected.y));
	vec3 fallback=mix(canopy,vec3(.56,.72,.87),sky);
	vec4 banks=bank_reflection(VERTEX,reflection,PROJECTION_MATRIX);
	vec3 reflected=mix(fallback,banks.rgb,banks.w*.94);
	float fresnel=.037+.95*pow(facing,4.32);
	vec3 filter_color=exp(-depth*vec3(1.84,1.16,1.62));
	vec3 bed=under*filter_color*1.21+vec3(.021,.048,.036)*(1.-filter_color);
	float foam=smoothstep(.53,.81,crest.a+.34*(crest.b-.5))*smoothstep(.25,.84,chop);
	foam*=smoothstep(.02,.106,depth);
	EMISSION=mix(bed,reflected,fresnel)*(1.-.35*foam);
	ALBEDO=vec3(.30,.34,.32)*foam;
	ROUGHNESS=.103+.069*chop;
	SPECULAR=.44;
	RADIANCE=vec4(0.,0.,0.,1.);
	ALPHA=smoothstep(0.,.037,depth);
}
