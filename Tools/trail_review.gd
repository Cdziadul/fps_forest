extends SceneTree
## Offline review of the real Walker. Two physics ticks per captured frame.
const TRAIL = preload("res://scripts/verification.gd").TRAIL
var folder = ProjectSettings.globalize_path("res://../.build/review/character/2.13/")
var a
var rig: Skeleton3D
var side := Camera3D.new()
var tag: String
var trace: FileAccess
var frame := 0
var clips := {0:"start",86:"turn",226:"rise",306:"drop",553:"lip",606:"bank",635:"ford",675:"stone",1082:"reverse",1119:"stop"}

func _initialize():
	run.call_deferred()

func measure():
	for right in [true,false]:
		var phase = fposmod(a.cycles + (0. if right else .5),1.)
		if phase > .59: continue
		var heel = phase < .25
		var bone = rig.find_bone(("Foot" if heel else "Toe")+(".R" if right else ".L"))
		var rest = Vector3(.156 if right else -.156,0,.049 if heel else -.107)
		var p = rig.global_transform * rig.get_bone_global_pose(bone) * rig.get_bone_global_rest(bone).affine_inverse() * rest
		var ray = PhysicsRayQueryParameters3D.create(p+Vector3.UP*.45,p+Vector3.DOWN*.55,1,[a.get_rid()])
		var hit = a.get_world_3d().direct_space_state.intersect_ray(ray)
		if hit:
			trace.store_csv_line([frame,a.position.z,a.position.y,a.arm,right,phase,p.x,p.z,p.y-hit.position.y,a.material_underfoot()])

func capture(start, label):
	var target = a.global_position + Vector3.UP*.96
	for profile in [false,true]:
		if profile:
			side.global_position = target + a.global_basis.x*(-2.4 if label in ["rise","drop"] else 2.4)
			side.look_at(target)
			side.make_current()
		else:
			a.follow.make_current()
		await RenderingServer.frame_post_draw
		var im = root.get_texture().get_image()
		var path = folder+tag+"-"+label+("-side" if profile else "-rear")
		im.resize(1280,720,Image.INTERPOLATE_LANCZOS)
		im.get_region(Rect2i(390,0,500,720)).save_png(path+"-%02d.png"%(frame-start))
	a.follow.make_current()

func run():
	var grove = load("res://scenes/grove.tscn").instantiate()
	root.add_child(grove)
	tag = grove.options.tag
	DirAccess.make_dir_recursive_absolute(folder)
	trace = FileAccess.open(folder+tag+".csv",FileAccess.WRITE)
	trace.store_csv_line(["frame","z","y","arm","right","phase","xfoot","zfoot","gap","surface"])
	a = grove.walker
	a.testing = true
	a.set_physics_process(false)
	a.set_process(false)
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	rig = a.visual.find_child("Skeleton3D",true,false)
	root.content_scale_size = Vector2i(1280,720)
	grove.add_child(side)
	side.fov = 52
	a.follow.make_current()
	for i in 16:
		await physics_frame
		a._physics_process(1./60.)
	for waypoint in TRAIL:
		for i in 250:
			var direction = waypoint-Vector2(a.position.x,a.position.z)
			if direction.length()<.14: break
			a.rotation.y = atan2(-direction.x,-direction.y)
			await advance(Vector2.UP)
		print(frame," ",a.position)
	for i in 70:
		await advance(Vector2.DOWN if i<40 else Vector2.ZERO)
	trace.close()
	grove.exit_app()

func advance(axes):
	a.simulated_axes = axes
	for i in 2: a._physics_process(1./60.)
	a._update_follow(1./30.)
	measure()
	if DisplayServer.get_name()!="headless":
		for start in clips:
			if frame>=start and frame<start+16:
				await capture(start,clips[start])
				await physics_frame
	frame+=1
