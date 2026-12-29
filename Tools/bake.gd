extends SceneTree
## Editor-side importer. Only the packed scene and native resources ship.
const OUT := "res://generated/"
const TEX := "res://assets/surfaces/"
const SH := "res://shaders/"
var input_dir: String
var woodland := Node3D.new()
var materials := {}
var plan: Dictionary
var failed := false

func _initialize() -> void:
	call_deferred("bake")

func _read(path: String) -> FileAccess:
	var file := FileAccess.open(input_dir + path, FileAccess.READ)
	assert(file != null, "Missing " + path)
	return file

func _tex(key: String) -> Texture2D:
	var img := load(TEX + key + ".png") as Texture2D
	if img == null:
		push_error("Texture missing: " + key)
		failed = true
	return img

func _material(key: String) -> Material:
	if materials.has(key):
		return materials[key]
	var mat := ShaderMaterial.new()
	var shader_name := "solid"
	var cutout := key in ["fern_02", "shrub_sorrel_01", "shrub_02", "shrub_03", "nettle_plant", "grass_medium_02", "moss_01", "alder", "fir", "litter"]
	if key in ["floor", "water", "blade", "bracket"]:
		shader_name = key
	elif cutout:
		shader_name = "foliage"
	mat.shader = load(SH + shader_name + ".gdshader")
	assert(mat.shader != null, "Missing shader " + shader_name)
	mat.resource_name = key
	mat.set_shader_parameter("climate", _tex("microclimate"))
	if shader_name == "water":
		mat.set_shader_parameter("flow_map", load("res://assets/field/flow.png"))
		mat.set_shader_parameter("canopy_map", load("res://assets/field/canopy.png"))
		mat.set_shader_parameter("reflection_steps", 19)
	if shader_name == "floor":
		for entry in [["duff","forest_leaves_02"], ["tread","forest_ground_06"], ["leaves","forest_leaves_03"], ["wet","mud_forest"], ["moss","moss"]]:
			for channel in ["_c", "_n"]:
				mat.set_shader_parameter(entry[0] + channel, _tex(entry[1] + channel))
	elif shader_name == "solid":
		for channel in ["_c","_n"]:
			mat.set_shader_parameter("base" + channel, _tex(key + channel))
			mat.set_shader_parameter("moss" + channel, _tex("moss" + channel))
		var kind := 0
		if "bark" in key:
			kind = 1
			mat.set_shader_parameter("grain_n", _tex("bark_brown_02_n"))
		if key.begins_with("rock"): kind = 2
		if key.begins_with("dead_tree"): kind = 3
		if key.begins_with("tree_stump") or "woodland" in key: kind = 4
		mat.set_shader_parameter("kind",kind)
	elif shader_name == "foliage":
		mat.set_shader_parameter("base_c",_tex(key + "_c"))
		var tree := key in ["fir","alder"]
		mat.set_shader_parameter("base_n",_tex("fern_02_n" if tree or key == "litter" else key + "_n"))
		var style := 0
		if key == "fir": style = 1
		if key == "alder": style = 2
		if key == "grass_medium_02": style = 3
		if key == "litter": style = 4
		if key == "shrub_02": style = 5
		if key == "moss_01": style = 6
		mat.set_shader_parameter("style",style)
	var map_path := "res://assets/field/irradiance.png"
	if ResourceLoader.exists(map_path):
		mat.set_shader_parameter("light_field", load(map_path))
		mat.set_shader_parameter("has_field", true)
	var path := OUT+"materials/"+key+".tres"
	var err := ResourceSaver.save(mat,path,ResourceSaver.FLAG_CHANGE_PATH)
	assert(err == OK, "Failed to save material " + key)
	materials[key] = mat
	return mat

func _make_mesh(file: FileAccess, key: String, record: Array) -> ArrayMesh:
	var mesh := ArrayMesh.new()
	mesh.resource_name = key
	var simplify := false
	var source := ImporterMesh.new()
	file.seek(int(record[0]))
	for material in record[1]:
		var nv := file.get_32()
		var nf := file.get_32()
		assert(nv > 0 and nf > 0)
		simplify = simplify or (nf > 300 and material not in ["water","fir","alder"])
		var a := []
		a.resize(Mesh.ARRAY_MAX)
		a[Mesh.ARRAY_VERTEX] = file.get_buffer(nv*12).to_vector3_array()
		a[Mesh.ARRAY_NORMAL] = file.get_buffer(nv*12).to_vector3_array()
		a[Mesh.ARRAY_TANGENT] = file.get_buffer(nv*16).to_float32_array()
		a[Mesh.ARRAY_TEX_UV] = file.get_buffer(nv*8).to_vector2_array()
		a[Mesh.ARRAY_COLOR] = file.get_buffer(nv*16).to_color_array()
		a[Mesh.ARRAY_INDEX] = file.get_buffer(nf*12).to_int32_array()
		source.add_surface(Mesh.PRIMITIVE_TRIANGLES,a,[],{},_material(material),material)
	assert(source.get_surface_count() == record[1].size(),key)
	if simplify:
		source.generate_lods(35.0,60.0,[])
	mesh = source.get_mesh()
	assert(mesh != null and mesh.get_surface_count() == record[1].size(),key)
	mesh.resource_name = key
	return mesh

func _attach(node: Node, parent: Node, label: String) -> void:
	node.name = label
	parent.add_child(node,true)
	node.owner = woodland

func _instances() -> void:
	var mesh_file := _read("geometry.bin")
	var table := {}
	for key in plan.models:
		table[key] = _make_mesh(mesh_file,key,plan.models[key])
	mesh_file.close()
	var transforms := _read("transforms.bin")
	var sections := {}
	var count := 0
	for rec in plan.groups:
		var group: String = rec[0]
		var model: String = rec[1]
		if not sections.has(group):
			var section := Node3D.new()
			_attach(section,woodland,group)
			sections[group] = section
		var item := MultiMeshInstance3D.new()
		var batch := MultiMesh.new()
		batch.transform_format = MultiMesh.TRANSFORM_3D
		batch.use_custom_data = true
		batch.mesh = table[model]
		batch.instance_count = int(rec[8])
		transforms.seek(int(rec[7]))
		batch.buffer = transforms.get_buffer(batch.instance_count*64).to_float32_array()
		item.multimesh = batch
		# Near terrain supports leaves and pebbles just millimetres across.
		# Defer its first simplification until the details have receded.
		if group == "Land":
			item.lod_bias = 2.5
		item.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if rec[5] else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		item.visibility_range_end = rec[4]
		item.visibility_range_begin = rec[6]
		if rec[4] > 0:
			item.visibility_range_end_margin = 1.2
		if rec[6] > 0:
			item.visibility_range_begin_margin = 1.0
		item.extra_cull_margin = 0.34
		item.gi_mode = GeometryInstance3D.GI_MODE_DISABLED
		_attach(item,sections[group],"%s_%d_%d" % [model,rec[2],rec[3]])
		count += batch.instance_count
	transforms.close()
	print("Baked ",table.size()," meshes, ",plan.groups.size()," batches, ",count," placements.")

func _shape(body: StaticBody3D, shape: Shape3D, xf: Transform3D, label: String) -> void:
	var collider := CollisionShape3D.new()
	collider.shape = shape
	collider.transform = xf
	_attach(collider,body,label)

func _physics() -> void:
	var folder := Node3D.new()
	_attach(folder,woodland,"Collision")
	var bodies := {}
	for key in ["soil", "stone", "wood", "boundary"]:
		var body := StaticBody3D.new()
		body.set_meta("surface",key)
		_attach(body,folder,key)
		bodies[key] = body
	var size := int(plan.extra.land[0])
	var step_size := float(plan.extra.land[1])
	var data := _read("height.bin").get_buffer(size*size*4).to_float32_array()
	# A metres-scale triangle surface keeps slopes and character motion consistent
	# on both Jolt and Godot Physics, which have differing scaled heightmap limits.
	var ground := ConcavePolygonShape3D.new()
	var grid := PackedVector3Array()
	grid.resize(size*size)
	for z in size:
		for x in size:
			grid[z*size+x] = Vector3((x-(size-1)*0.5)*step_size,data[z*size+x],(z-(size-1)*0.5)*step_size)
	var faces := PackedVector3Array()
	faces.resize((size-1)*(size-1)*6)
	var n := 0
	for z in size-1:
		for x in size-1:
			var i := z*size+x
			faces[n] = grid[i]
			faces[n+1] = grid[i+1]
			faces[n+2] = grid[i+size]
			faces[n+3] = grid[i+1]
			faces[n+4] = grid[i+size+1]
			faces[n+5] = grid[i+size]
			n += 6
	ground.set_faces(faces)
	_shape(bodies.soil,ground,Transform3D.IDENTITY,"Hillside")
	for key in ["stone","wood"]:
		var file := _read(key + ".bin")
		var solid := ConcavePolygonShape3D.new()
		solid.backface_collision = true
		solid.set_faces(file.get_buffer(file.get_length()).to_vector3_array())
		_shape(bodies[key],solid,Transform3D.IDENTITY,"Surface")
	var serial := 0
	for rec in plan.physics:
		var a: Array = rec[1]
		var shape := CylinderShape3D.new()
		shape.radius = rec[2][0]
		shape.height = rec[2][1]
		var xf := Transform3D(Vector3(a[0],a[4],a[8]),Vector3(a[1],a[5],a[9]),Vector3(a[2],a[6],a[10]),Vector3(a[3],a[7],a[11]))
		_shape(bodies[rec[3]],shape,xf,"Stem%d" % serial)
		serial += 1
	for edge in 4:
		var wall := BoxShape3D.new()
		wall.size = Vector3(53.,30.,.8)
		var xf := Transform3D(Basis(Vector3.UP,edge*PI*.5),Vector3.ZERO)
		xf.origin = xf.basis * Vector3(0,4,25.55)
		_shape(bodies.boundary,wall,xf,"Limit%d" % edge)
	var views := []
	for rec in plan.extra.views:
		var fx: float = rec[1]/step_size+(size-1)*.5
		var fz: float = rec[2]/step_size+(size-1)*.5
		var index := floori(fz)*size + floori(fx)
		var y := lerpf(lerpf(data[index],data[index+1],fmod(fx,1.)),lerpf(data[index+size],data[index+size+1],fmod(fx,1.)),fmod(fz,1.))
		views.append([rec[0],Vector3(rec[1],y,rec[2]),deg_to_rad(-rec[3]),deg_to_rad(rec[4])])
	woodland.set_meta("views",views)
	woodland.set_meta("sun",Vector3(plan.extra.sun[0],plan.extra.sun[1],plan.extra.sun[2]))
	var stream := PackedVector2Array()
	for coords in plan.extra.stream:
		stream.append(Vector2(coords[0],coords[1]))
	woodland.set_meta("creek",stream)

func bake() -> void:
	input_dir = ProjectSettings.globalize_path("res://../.build/assembly/").simplify_path()
	if not input_dir.ends_with("/"): input_dir += "/"
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(OUT+"materials"))
	plan = JSON.parse_string(_read("plan.json").get_as_text())
	woodland.name = "Woodland"
	_instances()
	_physics()
	var packed := PackedScene.new()
	var result := packed.pack(woodland)
	assert(result == OK)
	if not failed:
		result = ResourceSaver.save(packed,OUT+"woods.scn",ResourceSaver.FLAG_COMPRESS)
		print("Saved woods.scn, result ",error_string(result))
	woodland.free()
	quit(1 if failed or result != OK else 0)
