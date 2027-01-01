extends SceneTree
## External test. No review camera or marker data in the playable project.
var folder = ProjectSettings.globalize_path("res://../.build/review/character/2.09/")
var failed := false

func _initialize():
	run.call_deferred()

func check(ok, label):
	if not ok:
		push_error(label)
		failed = true

func point(a):
	return Vector3(a[0], a[1], a[2])

func run():
	var grove = load("res://scenes/grove.tscn").instantiate()
	root.add_child(grove)
	var walker = grove.walker
	walker.enabled = false
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	var model = walker.get_node("PlayerVisual")
	var anim: AnimationPlayer = model.player
	var rig: Skeleton3D = model.find_child("Skeleton3D", true, false)
	print(anim.get_animation_list(), " bones ", rig.get_bone_count())
	check(root.get_camera_3d() == grove.eye and not model.visible, "first person")
	check(walker.find_children("*","CollisionShape3D",true,false) == [walker.get_node("Body")], "collider")
	check(anim.current_animation == "Idle" and rig.get_bone_count() == 52, "start")
	var parts = model.find_children("*","MeshInstance3D",true,false)
	var finishes := {}
	for part in parts:
		check(part.skin and part.get_node(part.skeleton) == rig and not part.is_visible_in_tree(), part.name)
		for i in part.mesh.get_surface_count():
			var mat = part.get_active_material(i)
			finishes[part.mesh.surface_get_material(i).resource_name] = mat
			if mat.normal_enabled:
				check(mat.albedo_texture and mat.normal_texture and mat.roughness_texture, "maps")
	print(parts.size(), " meshes ", finishes.keys())
	check(parts.size() == 163 and finishes.size() == 16, "surfaces")
	anim.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
	var data = JSON.parse_string(FileAccess.get_file_as_string(folder+"contacts.json"))
	var bones = ["Foot.R","Toe.R","Foot.L","Toe.L"]
	var origin = walker.transform
	for clip in ["Idle","Walk_InPlace"]:
		var frames = data[clip].size()-1
		var length = anim.get_animation(clip).length
		print(clip, " duration ",length)
		check(abs(length-frames/30.0)<.00001, "duration")
		anim.play(clip)
		anim.seek(0,true)
		var error := 0.0
		var drift := 0.0
		for f in range(3*frames+1):
			if f:
				anim.advance(1.0/30)
			var pose = rig.get_bone_global_pose(rig.find_bone("Root"))
			drift = max(drift,pose.origin.length())
			for i in 4:
				var idx = rig.find_bone(bones[i])
				var delta = rig.get_bone_global_pose(idx)*rig.get_bone_global_rest(idx).affine_inverse()
				var actual = model.global_transform.affine_inverse()*rig.global_transform*delta*point(data.rest[i])
				error = max(error,actual.distance_to(point(data[clip][f%frames][i])))
		print(clip, " max contact error mm ", error*1000, " root drift m ", drift)
		check(error < .001 and drift < .00001 and walker.transform == origin, "contacts and root")
	if failed:
		quit(1)
		return
	var camera = Camera3D.new()
	grove.add_child(camera)
	camera.current = true
	walker.position = Vector3(-2.55,1.453253,15)
	walker.rotation.y = -.48
	model.show()
	for clip in ["Idle","Walk_InPlace"]:
		anim.play(clip)
		camera.fov = 42 if clip == "Idle" else 59
		var offset = Vector3(0,0,-2.7) if clip == "Idle" else Vector3(-1.82,.09,0)
		camera.global_position = model.to_global(Vector3.UP*.90+offset)
		camera.look_at(model.to_global(Vector3.UP*.90))
		for f in (9 if clip == "Idle" else 34):
			anim.seek(f*.5 if clip == "Idle" else (f%32)/30.0,true)
			for j in (14 if f == 0 else 2):
				await RenderingServer.frame_post_draw
			check(root.get_texture().get_image().save_png(folder+clip+"%02d.png"%f)==OK,"capture")
	if not failed:
		print("PASS live grove")
	quit(int(failed))
