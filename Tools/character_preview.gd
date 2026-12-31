extends SceneTree

var folder = ProjectSettings.globalize_path("res://../.build/review/character/2.06/")
var grove
var model
var camera := Camera3D.new()

func _initialize():
	run.call_deferred()

func floor_at(p):
	var start = Vector3(p.x, 10, p.z)
	var query = PhysicsRayQueryParameters3D.create(start, start - Vector3.UP*12)
	var skip: Array[RID] = [grove.walker.get_rid()]
	for body in grove.woodland.get_node("Collision").get_children():
		if body.name != "soil":
			skip.append(body.get_rid())
	query.exclude = skip
	return grove.get_world_3d().direct_space_state.intersect_ray(query).position.y

func shot(label, at, offset, fov):
	camera.fov = fov
	camera.global_position = model.to_global(at + offset)
	camera.look_at(model.to_global(at))
	for i in 14:
		await RenderingServer.frame_post_draw
	var error = root.get_texture().get_image().save_png(folder + label + ".png")
	if error != OK:
		push_error(label)
		quit(1)
	print(label, " saved ", error)

func run():
	grove = load("res://scenes/grove.tscn").instantiate()
	root.add_child(grove)
	grove.walker.enabled = false
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	await physics_frame
	var doc = GLTFDocument.new()
	var state = GLTFState.new()
	if doc.append_from_file(folder+"shaded.glb", state) != OK:
		quit(1)
		return
	model = doc.generate_scene(state)
	grove.add_child(model)
	grove.add_child(camera)
	camera.current = true
	camera.near = .025
	model.rotation.y = -.48
	var surfaces = {}
	for part in model.find_children("*","MeshInstance3D",true,false):
		for i in part.mesh.get_surface_count():
			var key = part.mesh.surface_get_material(i).resource_name
			if not surfaces.has(key):
				surfaces[key] = finish(key)
			part.set_surface_override_material(i,surfaces[key])
	print("Materials ", surfaces.keys())
	var trail = load("res://scripts/verification.gd").TRAIL
	for j in [0,2]:
		var prefix = "sun-" if j == 0 else "shade-"
		place(trail[j])
		await shot(prefix+"front",Vector3(0,.90,0),Vector3(0,0,-2.7),42)
		await shot(prefix+"back",Vector3(0,.90,0),Vector3(0,0,2.7),42)
		await shot(prefix+"side",Vector3(0,.90,0),Vector3(-1.82,.09,0),59)
		await shot(prefix+"face",Vector3(0,1.64,-.04),Vector3(.24,.015,-.68),28)
		await shot(prefix+"shirt",Vector3(0,1.29,0),Vector3(-.35,.09,-1.1),32)
		await shot(prefix+"hand",Vector3(.536,.98,-.075),Vector3(.44,.05,-.56),41)
		await shot(prefix+"boots",Vector3(0,.25,-.04),Vector3(.43,.075,-.91),34)
	quit()

func place(center):
	var best = INF
	var chosen
	for a in range(-12,13):
		for b in range(-12,13):
			model.position = Vector3(center.x+a*.05,0,center.y+b*.05)
			var levels = []
			for x in [-.156,.156]:
				for z in [.049,-.107]:
					levels.append(floor_at(model.to_global(Vector3(x,0,z))))
			var score = levels.max()-levels.min()+.00035*Vector2(a,b).length()
			if score < best:
				best = score
				chosen = [model.position,levels]
	model.position = chosen[0]
	model.position.y = chosen[1].min()-.002
	print("Position ",model.position," soil ",chosen[1])

const PALETTE = {
	"Tobacco thread":"ac7945", "Antique brass":"a46b32", "Rubber":"28211d",
	"Worn welt":"85542e", "Waxed lace":"bb8748", "Madder thread":"65261b",
	"Dark horn":"321f17", "Burnished leather":"602f19", "Denim facing":"31465a"
}

func tile(path):
	var img = Image.load_from_file(folder+path+".png")
	img.generate_mipmaps()
	return ImageTexture.create_from_image(img)

func finish(key):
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
		mat.albedo_texture = tile(maps+"_base")
		mat.normal_enabled = true
		mat.normal_texture = tile(maps+"_normal")
		mat.roughness = 1
		mat.roughness_texture = tile(maps+"_rough")
		if maps != "cotton":
			mat.uv1_triplanar = true
			mat.uv1_scale = Vector3.ONE * {"skin":10.0,"indigo":5.0,"hide":7.5}[maps]
	return mat

