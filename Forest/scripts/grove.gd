extends Node3D

@onready var woodland: Node3D = $Woodland
@onready var sun: DirectionalLight3D = $Morning
@onready var sky_world: WorldEnvironment = $Sky
@onready var walker = $Walker
@onready var soundscape = $Soundscape
@onready var eye: Camera3D = $Walker/Eye
var env: Environment
var options := {}
var views: Array
var test_mode := false
var quality := preload("res://scripts/quality.gd").new()
var pollen: MultiMeshInstance3D
var field: Image
var closing := false

func _ready() -> void:
	get_tree().auto_accept_quit=false
	for arg in OS.get_cmdline_user_args():
		var pieces := arg.split("=", true, 1)
		options[pieces[0].trim_prefix("--")] = pieces[1] if pieces.size() > 1 else "true"
	test_mode = options.has("capture") or options.has("benchmark") or options.has("verify") or options.has("audio-check")
	if not test_mode and not options.has("window") and not OS.get_cmdline_args().has("--windowed"):
		get_window().mode = Window.MODE_FULLSCREEN
	if options.has("size"):
		var dims := str(options["size"]).split("x")
		if dims.size()==2:
			get_window().size = Vector2i(int(dims[0]),int(dims[1]))
	print("Brackenwood | ",RenderingServer.get_video_adapter_name()," | ",get_viewport().get_visible_rect().size)
	views = woodland.get_meta("views")
	_setup_sky()
	_place(int(options.get("view","0")))
	if DisplayServer.get_name()!="headless":
		_make_motes()
		field=preload("res://assets/field/irradiance.png").get_image()
		env.tonemap_exposure = exposure_target()
		quality.configure(self)
	walker.testing = test_mode
	walker.enabled = not test_mode or options.has("verify") or options.has("audio-check")
	if not options.has("capture"):
		soundscape.start(walker,woodland.get_meta("creek"))
	if options.has("capture"):
		_photos()
	elif options.has("benchmark"):
		var harness:=preload("res://scripts/benchmark.gd").new()
		add_child(harness)
		harness.run.call_deferred(self)
	elif options.has("verify") or options.has("audio-check"):
		var verifier := preload("res://scripts/verification.gd").new()
		add_child(verifier)
		verifier.run.call_deferred(self)
	elif not test_mode:
		Input.mouse_mode = Input.MOUSE_MODE_CAPTURED

func _place(index: int) -> void:
	var point: Array = views[clampi(index,0,views.size()-1)]
	walker.position = point[1]+Vector3.UP*.035
	walker.rotation.y = point[2]
	eye.rotation.x = point[3]
	walker.reset_camera()
	if field:
		env.tonemap_exposure = exposure_target()

func exposure_target() -> float:
	var active := get_viewport().get_camera_3d()
	var pos := active.global_position
	var sky_access := field.get_pixel(clampi(roundi((pos.x+32.)*8.),0,512),clampi(roundi((pos.z+32.)*8.),0,512)).g
	var bright := clampf(-active.global_basis.z.y,0.,1.)
	return clampf(1.068-.115*sky_access-.28*bright,.74,1.07)

func _process(dt: float) -> void:
	if field and not test_mode:
		env.tonemap_exposure=lerpf(env.tonemap_exposure,exposure_target(),1.-exp(-1.36*dt))

func _make_motes() -> void:
	var fleck := QuadMesh.new()
	fleck.size = Vector2.ONE
	var material := ShaderMaterial.new()
	material.shader = preload("res://shaders/motes.gdshader")
	fleck.material = material
	var dust := MultiMesh.new()
	dust.transform_format = MultiMesh.TRANSFORM_3D
	dust.use_custom_data = true
	dust.mesh = fleck
	dust.instance_count = 1580
	var rand := RandomNumberGenerator.new()
	rand.seed = 10031
	for index in dust.instance_count:
		dust.set_instance_transform(index,Transform3D.IDENTITY)
		dust.set_instance_custom_data(index,Color(rand.randf(),rand.randf(),rand.randf(),rand.randf()))
	pollen = MultiMeshInstance3D.new()
	pollen.name = "Pollen"
	pollen.multimesh = dust
	pollen.custom_aabb = AABB(Vector3(-40,-12,-40),Vector3(80,38,80))
	pollen.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(pollen)

func _setup_sky() -> void:
	env = Environment.new()
	var sky := Sky.new()
	var material := ProceduralSkyMaterial.new()
	material.sky_top_color = Color("6c9ece")
	material.sky_horizon_color = Color("e3e7de")
	material.ground_bottom_color = Color("393c2a")
	material.ground_horizon_color = Color("9a9e77")
	material.sun_angle_max = 8.0
	material.sun_curve = .093
	material.sky_energy_multiplier = 1.74
	material.ground_energy_multiplier = .57
	sky.sky_material = material
	env.sky = sky
	env.background_mode = Environment.BG_SKY
	env.background_energy_multiplier = 1.
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color("dce8f4")
	env.ambient_light_sky_contribution = .14
	env.ambient_light_energy = 1.025
	env.reflected_light_source = Environment.REFLECTION_SOURCE_SKY
	env.tonemap_mode = Environment.TONE_MAPPER_ACES
	env.tonemap_exposure = 1.03
	env.tonemap_white = 5.0
	env.adjustment_enabled = true
	env.adjustment_saturation = .915
	env.adjustment_contrast = 1.018
	env.ssao_enabled = true
	env.ssao_radius = 1.08
	env.ssao_intensity = 2.28
	env.ssao_power = 1.57
	env.ssao_detail = .64
	env.ssao_light_affect = .26
	env.ssil_radius = 2.45
	env.ssil_intensity = .86
	env.ssil_sharpness = .89
	env.ssil_normal_rejection = 1.
	env.fog_enabled = true
	env.fog_density = .0045
	env.fog_light_color = Color("a3b8c4")
	env.fog_light_energy = .49
	env.fog_aerial_perspective = .07
	env.fog_sun_scatter = .06
	env.fog_sky_affect = .12
	env.volumetric_fog_enabled = true
	env.volumetric_fog_density = .0051
	env.volumetric_fog_albedo = Color("ccdade")
	env.volumetric_fog_length = 58.
	env.volumetric_fog_detail_spread = 1.55
	env.volumetric_fog_anisotropy = .51
	env.volumetric_fog_ambient_inject = .08
	env.volumetric_fog_sky_affect = .38
	env.volumetric_fog_temporal_reprojection_enabled = true
	env.volumetric_fog_temporal_reprojection_amount = .88
	env.glow_enabled = true
	env.glow_intensity = .34
	env.glow_strength = .86
	env.glow_hdr_threshold = 1.24
	env.glow_bloom = .015
	sky_world.environment = env
	var toward: Vector3 = woodland.get_meta("sun")
	sun.look_at(-toward,Vector3.UP)
	sun.light_color = Color("ffe2b7")
	sun.light_energy = 6.0
	sun.light_specular = .71
	sun.light_angular_distance = .0
	sun.light_volumetric_fog_energy = .88
	sun.shadow_enabled = true
	sun.directional_shadow_max_distance = 61.
	sun.directional_shadow_blend_splits = true
	sun.directional_shadow_split_1 = .096
	sun.directional_shadow_split_2 = .244
	sun.directional_shadow_split_3 = .489
	sun.directional_shadow_pancake_size = 60.
	sun.shadow_bias = .035
	sun.shadow_normal_bias = .78
	sun.shadow_blur = 1.31
	RenderingServer.environment_set_volumetric_fog_volume_size(144,88)
	RenderingServer.environment_set_ssao_quality(RenderingServer.ENV_SSAO_QUALITY_MEDIUM,true,.5,2,30.,55.)
	get_viewport().use_debanding = true

func _photos() -> void:
	var folder: String = options.capture
	if options.has("compare-pollen"):
		Engine.time_scale=0.
	DirAccess.make_dir_recursive_absolute(folder)
	var indices: Array = range(views.size()) if options.has("all") else [clampi(int(options.get("view","0")),0,views.size()-1)]
	if options.has("survey") or options.has("details"):
		var perimeter := [
			["07_North",5.125,-22.,8.,-2.],["08_South",-4.5,22.875,180.,-3.],
			["09_West",-22.625,7.375,-96.,0.],["10_East",23.,1.875,90.,0.],
			["11_Downstream",-21.25,-4.875,-91.,-4.],["12_Ridge",21.,20.,136.,-1.],
			["13_Outcrop",8.375,11.25,-44.,-12.],["14_NurseLog",-10.,-2.,-21.,-7.],
			["15_Shingle",-3.375,-4.875,70.,-12.],["16_Glade",2.,.75,9.,1.],
			["17_Morning",.25,8.625,10.,-8.],["18_Bend",10.25,-6.125,-69.,-6.],
			["19_Headwater",-14.,-9.,87.,-5.],["20_Roots",-3.4,18.7,-32.,-24.]]
		if options.has("details"):
			perimeter=[
				["21_Brackets",-1.25,-3.125,-64.,-15.],
				["22_Bark",-9.125,-1.50,-133.,-12.],
				["23_Fronds",-3.875,13.,-60.,-33.],
				["24_Shoals",1.125,-4.625,86.,-22.],
				["25_Duff",-3.375,16.125,15.,-52.]]
		indices=[]
		for loc in perimeter:
			var ground:=field.get_pixel(roundi((loc[1]+32.)*8.),roundi((loc[2]+32.)*8.)).a*10.-1.5
			indices.append(views.size())
			views.append([loc[0],Vector3(loc[1],ground,loc[2]),deg_to_rad(-loc[3]),deg_to_rad(loc[4])])
		if options.has("view"):
			indices=[clampi(int(options["view"]),indices[0],indices.back())]
	for index in indices:
		_place(index)
		for frame in int(options.get("frames","28")):
			await RenderingServer.frame_post_draw
		var img := get_viewport().get_texture().get_image()
		var path := folder.path_join(views[index][0]+".png")
		var err := img.save_png(path)
		print("Frame ",path," | ",error_string(err)," | ",img.get_size()," | ",Engine.get_frames_per_second()," fps | ",Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME)," draws | ",Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME)," prim")
		if err != OK:
			get_tree().quit(1)
			return
		if options.has("compare-pollen"):
			pollen.visible=false
			for frame in 25:
				await RenderingServer.frame_post_draw
			var reference := get_viewport().get_texture().get_image()
			reference.save_png(path.get_basename()+"_clear.png")
			pollen.visible=true
		if options.has("motion"):
			for frame in 19:
				await RenderingServer.frame_post_draw
			var second := get_viewport().get_texture().get_image()
			var err2 := second.save_png(path.get_basename()+"_later.png")
			if err2 != OK:
				get_tree().quit(1)
				return
	get_tree().quit()

func _unhandled_input(event: InputEvent) -> void:
	if event.is_action_pressed("ui_cancel"):
		exit_app()
	elif field and event is InputEventKey and event.pressed and not event.echo:
		if test_mode and (not options.has("verify") or event.device!=walker.TEST_DEVICE):
			return
		if event.keycode>=KEY_F1 and event.keycode<=KEY_F4:
			quality.apply(event.keycode-KEY_F1,not test_mode)

func _notification(what: int) -> void:
	if what == NOTIFICATION_WM_CLOSE_REQUEST:
		exit_app()

func exit_app(code:=0) -> void:
	if closing: return
	closing=true
	walker.enabled=false
	Input.mouse_mode=Input.MOUSE_MODE_VISIBLE
	if soundscape.ready_to_mix:
		await soundscape.close_mix()
	get_tree().quit(code)
