extends RefCounted

const PALETTE = {
	"Tobacco thread":"ac7945", "Antique brass":"a46b32", "Rubber":"28211d",
	"Worn welt":"85542e", "Waxed lace":"bb8748", "Madder thread":"65261b",
	"Dark horn":"321f17", "Burnished leather":"602f19", "Denim facing":"31465a"
}

static func finish(key, tile: Callable, triplanar := false):
	var mat = StandardMaterial3D.new()
	mat.cull_mode = BaseMaterial3D.CULL_DISABLED
	mat.albedo_color = Color(PALETTE.get(key,"ffffff"))
	mat.roughness = .72
	var maps = ""
	match key:
		"Brush cotton - 72 mm repeat":
			maps = "cotton"
		"Washed indigo":
			maps = "indigo"
		"Oiled leather":
			maps = "hide"
		"Weathered skin":
			maps = "skin"
			mat.vertex_color_use_as_albedo = true
			mat.subsurf_scatter_enabled = true
			mat.subsurf_scatter_skin_mode = true
			mat.subsurf_scatter_strength = .16
		"Chestnut and silver","Horn","Wet cornea":
			mat.vertex_color_use_as_albedo = true
			mat.albedo_color = Color("aaa094") if key == "Wet cornea" else Color("e1d7c9")
			mat.roughness = {"Chestnut and silver":.69,"Horn":.39,"Wet cornea":.2}[key]
		"Antique brass":
			mat.metallic = .76
			mat.roughness = .36
	if maps:
		mat.texture_filter = BaseMaterial3D.TEXTURE_FILTER_LINEAR_WITH_MIPMAPS_ANISOTROPIC
		mat.albedo_texture = tile.call(maps+"_base")
		mat.normal_enabled = true
		mat.normal_texture = tile.call(maps+"_normal")
		mat.roughness = 1
		mat.roughness_texture = tile.call(maps+"_rough")
		if triplanar and maps != "cotton":
			mat.uv1_triplanar = true
			mat.uv1_scale = Vector3.ONE * {"skin":10.0,"indigo":5.0,"hide":7.5}[maps]
	return mat

