shader_type spatial;
render_mode cull_disabled, depth_draw_never, diffuse_burley, specular_schlick_ggx, fog_disabled;
#include "res://shaders/woodland.gdshaderinc"
uniform sampler2D water_depth : hint_depth_texture, repeat_disable, filter_nearest;
uniform sampler2D behind : hint_screen_texture, repeat_disable, filter_linear;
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

void fragment(){
	vec2 p=wpos.xz;
	vec2 flow=normalize(vec2(1.,(COLOR.r-.5)*2.86));
	vec2 a=texture(climate,p*.091+flow*TIME*.016).ba-.5;
	vec2 b=texture(climate,p*.14+flow*TIME*.029).yz-.5;
	vec2 c=texture(climate,p*.331+flow*TIME*.067).rg-.5;
	vec2 slope=a*.094+b*.07+c*.044;
	slope+=.009*sin(vec2(p.y*28.+p.x*6.,p.x*38.-p.y*8.)+TIME*vec2(1.4,3.5)+a*7.);
	vec3 n=normalize(vec3(slope.x,1.,slope.y));
	NORMAL=normalize(mat3(VIEW_MATRIX)*n);
	float z=texture(water_depth,SCREEN_UV).r;
	vec4 cell=INV_PROJECTION_MATRIX*vec4(SCREEN_UV*2.-1.,z,1.);
	float depth=clamp(VERTEX.z-cell.z/cell.w,.0,2.25);
	float facing=1.-clamp(dot(VIEW,NORMAL),0.,1.);
	vec2 warped=SCREEN_UV+slope*.215*clamp(depth*1.66,0.,1.);
	vec3 under=texture(behind,textureLod(water_depth,warped,0.).r>FRAGCOORD.z ? SCREEN_UV : warped).rgb;
	vec3 reflection=reflect(-VIEW,NORMAL);
	vec3 world_reflected=mat3(INV_VIEW_MATRIX)*reflection;
	vec3 fallback=mix(vec3(.052,.068,.056),vec3(.33,.46,.57),smoothstep(.0,.89,world_reflected.y));
	vec4 banks=bank_reflection(VERTEX,reflection,PROJECTION_MATRIX);
	vec3 reflected=mix(fallback,banks.rgb,banks.w*.98);
	float fresnel=.068+.92*pow(facing,3.46);
	vec3 filter_color=exp(-depth*vec3(1.99,1.53,1.85));
	vec3 bed=under*filter_color*1.18+vec3(.024,.052,.047)*(1.-filter_color);
	EMISSION=mix(bed,reflected,fresnel);
	ALBEDO=vec3(0.);
	ROUGHNESS=.139;
	SPECULAR=.44;
	RADIANCE=vec4(0.,0.,0.,1.);
	ALPHA=smoothstep(0.,.037,depth);
}
