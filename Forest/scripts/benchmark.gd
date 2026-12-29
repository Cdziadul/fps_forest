extends Node
## Explicit, offline test mode. Sample unscaled wall time after loading and
## warmup. Frame data stays in RAM until after the last measured frame.
const TestRoute := preload("res://scripts/verification.gd")
const HEADINGS := [15.5,21.,36.,27.,14.,-4.,-19.,-23.,-12.,17.,42.,58.,43.,25.,24.,13.,-4.,-23.]
const TILT := [-3.,4.,6.,3.,-2.,-6.,-2.,-1.,-5.,-8.,-12.,-14.,-9.,-5.,0.,5.,7.,0.]
var world
var viewport: Viewport
var output: String
var points := PackedVector3Array()
var lengths := PackedFloat32Array()
var samples: Array = []
var fixed_view := -1
var segments := ["Trailhead","Low grove","Ford","Far bank"]
var maximum_memory := 0.
var maximum_textures := 0.
var maximum_buffers := 0.
var started_utc := ""

func _path() -> void:
	var coords := [Vector2(-3.4,18.7)]+TestRoute.TRAIL
	for c in coords:
		var field: Image=world.field
		var ground:=field.get_pixel(roundi((c.x+32.)*8.),roundi((c.y+32.)*8.)).a*10.-1.5
		var p := Vector3(c.x,ground+.035,c.y)
		lengths.append(0.0 if points.is_empty() else lengths[-1]+p.distance_to(points[-1]))
		points.append(p)

func _pose(t: float) -> void:
	if fixed_view>=0: return
	var d:=clampf(t,0.,1.)*lengths[-1]
	var i:=0
	while i+2<points.size() and lengths[i+1]<d: i+=1
	var k:=maxi(i-1,0)
	var j:=mini(points.size()-1,i+2)
	var f: float=(d-lengths[i])/(lengths[i+1]-lengths[i])
	world.walker.position=points[i].cubic_interpolate(points[i+1],points[k],points[j],f)
	world.walker.rotation.y=-deg_to_rad(cubic_interpolate(HEADINGS[i],HEADINGS[i+1],HEADINGS[k],HEADINGS[j],f))
	world.eye.rotation.x=deg_to_rad(cubic_interpolate(TILT[i],TILT[i+1],TILT[k],TILT[j],f))
	world.env.tonemap_exposure=world.exposure_target()

func _pct(ordered: Array, p: float) -> float:
	return ordered[clampi(ceili(p*ordered.size())-1,0,ordered.size()-1)]

func _stats(rows: Array) -> Dictionary:
	if rows.is_empty(): return {}
	var times := []
	var gpu := []
	var cpu := []
	var total := 0.
	var draws := 0.
	var primitives := 0.
	var shadow := 0.
	var over_budget := 0
	for r in rows:
		times.append(r[1])
		if r[1]>1000./60.: over_budget+=1
		total+=r[1]
		if r[2]>0.: gpu.append(r[2])
		if r[3]>0.: cpu.append(r[3])
		draws+=r[4]
		primitives+=r[5]
		shadow+=r[6]
	times.sort()
	gpu.sort()
	cpu.sort()
	var slow_count:=maxi(1,ceili(.01*rows.size()))
	var slow:=0.
	for i in slow_count: slow+=times[-i-1]
	return {"frames":times.size(),"duration_s":total*.001,"fps":times.size()*1000./total,
		"slowest_1pct_fps":1000.*slow_count/slow,
		"median_ms":_pct(times,.5),"p95_ms":_pct(times,.95),"p99_ms":_pct(times,.99),
		"max_ms":times[-1],"over_60hz_budget":over_budget,
		"gpu_median_ms":_pct(gpu,.5) if gpu.size() else null,
		"cpu_render_median_ms":_pct(cpu,.5) if cpu.size() else null,
		"mean_draws":roundi(draws/times.size()),"mean_primitives":roundi(primitives/times.size()),
		"mean_shadow_primitives":roundi(shadow/times.size())}

func _save() -> bool:
	var stats:=_stats(samples)
	if stats.is_empty(): return false
	var report: Dictionary={"project":"Brackenwood","os":OS.get_name(),"os_version":OS.get_version(),
		"engine":Engine.get_version_info().string,"packaged":OS.has_feature("template"),
		"debug_build":OS.is_debug_build(),"cpu":OS.get_processor_name(),"audio":AudioServer.get_driver_name(),
		"renderer":RenderingServer.get_current_rendering_method(),"driver":RenderingServer.get_current_rendering_driver_name(),
		"vsync":DisplayServer.window_get_vsync_mode(),"shadow_atlas":world.quality.atlas_size,
		"shadow_distance_m":world.sun.directional_shadow_max_distance,
		"ssao":world.env.ssao_enabled,"ssil":world.env.ssil_enabled,"glow":world.env.glow_enabled,
		"device":RenderingServer.get_video_adapter_name(),"api":RenderingServer.get_video_adapter_api_version(),
		"resolution":[roundi(viewport.get_visible_rect().size.x),roundi(viewport.get_visible_rect().size.y)],
		"scale":viewport.scaling_3d_scale,"upscaler":viewport.scaling_3d_mode,"taa":viewport.use_taa,
		"preset":world.quality.NAMES[world.quality.level],"fixed_view":fixed_view,
		"started_utc":started_utc,"excluded":world.options.get("exclude",""),
		"video_alloc_peak_mib":maximum_memory,"texture_peak_mib":maximum_textures,"buffer_peak_mib":maximum_buffers,
		"overall":stats,"sections":{}}
	if fixed_view<0:
		for segment in 4:
			var rows:=samples.filter(func(r): return r[7]==segment)
			report.sections[segments[segment]]=_stats(rows)
	var log_file:=FileAccess.open(output.path_join("frames.csv"),FileAccess.WRITE)
	if log_file==null: return false
	log_file.store_line("elapsed_s,frame_ms,gpu_ms,render_cpu_ms,draw_calls,primitives,shadow_primitives,section")
	for r in samples:
		log_file.store_line("%.6f,%.4f,%.4f,%.4f,%d,%d,%d,%d"%r)
	log_file.close()
	log_file=FileAccess.open(output.path_join("benchmark.json"),FileAccess.WRITE)
	if log_file==null: return false
	log_file.store_string(JSON.stringify(report,"\t")+"\n")
	log_file.close()
	print("PROFILE | ",JSON.stringify(stats))
	return true

func _diagnose() -> void:
	# Isolate expensive passes during development. Never selected by a preset.
	for section in str(world.options.get("exclude","")).split(",",false):
		if section=="shadows": world.sun.shadow_enabled=false
		elif section=="fog": world.env.volumetric_fog_enabled=false
		elif section=="ssao": world.env.ssao_enabled=false
		elif section=="ssil": world.env.ssil_enabled=false
		elif section=="upscale": viewport.scaling_3d_mode=Viewport.SCALING_3D_MODE_BILINEAR
		elif section=="glow": world.env.glow_enabled=false
		elif world.woodland.has_node(section): world.woodland.get_node(section).hide()

func run(main) -> void:
	world=main
	viewport=get_viewport()
	if DisplayServer.get_name()=="headless":
		push_error("Real video output is required for benchmarking.")
		get_tree().quit(1)
		return
	output=str(main.options.benchmark)
	if DirAccess.make_dir_recursive_absolute(output)!=OK:
		push_error("Cannot open benchmark directory.")
		get_tree().quit(1)
		return
	var rid:=viewport.get_viewport_rid()
	RenderingServer.viewport_set_measure_render_time(rid,true)
	var seconds:=clampf(float(main.options.get("seconds",24.)),3.,600.)
	var warm:=clampf(float(main.options.get("warmup",3.)),1.,20.)
	fixed_view=int(main.options.get("fixed-view",-1))
	_path()
	_diagnose()
	if fixed_view<0:
		for view in [1,3,4,0]:
			for frame in 4:
				world._place(view)
				await RenderingServer.frame_post_draw
	else:
		world._place(fixed_view)
	_pose(0.)
	var start:=Time.get_ticks_usec()
	while (Time.get_ticks_usec()-start)*.000001<warm:
		await RenderingServer.frame_post_draw
	print("PROFILE | starting timed sample")
	var flag:=FileAccess.open(output.path_join("timing.txt"),FileAccess.WRITE)
	if flag!=null:
		flag.store_line(str(OS.get_process_id()))
		flag.close()
	started_utc=Time.get_datetime_string_from_system(true,false)
	start=Time.get_ticks_usec()
	var previous:=start
	var elapsed:=0.
	while elapsed<seconds:
		_pose(elapsed/seconds)
		await RenderingServer.frame_post_draw
		var now:=Time.get_ticks_usec()
		var frame_time:=(now-previous)*.001
		previous=now
		elapsed=(now-start)*.000001
		maximum_memory=maxf(maximum_memory,Performance.get_monitor(Performance.RENDER_VIDEO_MEM_USED)/1048576.)
		maximum_textures=maxf(maximum_textures,Performance.get_monitor(Performance.RENDER_TEXTURE_MEM_USED)/1048576.)
		maximum_buffers=maxf(maximum_buffers,Performance.get_monitor(Performance.RENDER_BUFFER_MEM_USED)/1048576.)
		samples.append([elapsed,frame_time,
			RenderingServer.viewport_get_measured_render_time_gpu(rid),RenderingServer.viewport_get_measured_render_time_cpu(rid),
			int(Performance.get_monitor(Performance.RENDER_TOTAL_DRAW_CALLS_IN_FRAME)),
			int(Performance.get_monitor(Performance.RENDER_TOTAL_PRIMITIVES_IN_FRAME)),
			viewport.get_render_info(Viewport.RENDER_INFO_TYPE_SHADOW,Viewport.RENDER_INFO_PRIMITIVES_IN_FRAME),
			mini(int(elapsed/seconds*4.),3)])
	if flag!=null:
		DirAccess.remove_absolute(output.path_join("timing.txt"))
	world.exit_app(0 if _save() else 1)
