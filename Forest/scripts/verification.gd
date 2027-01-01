extends Node
## Opt-in exercise of the live scene. No debug input or overlay in the normal walk.
const TRAIL := [
	Vector2(-3.05,15),Vector2(-2.21,13),Vector2(-.53,11),Vector2(.75,9),
	Vector2(1.12,7),Vector2(.87,5),Vector2(.2,3),Vector2(-.57,1),Vector2(-.6,-1),
	Vector2(.67,-3),Vector2(2.2,-5),Vector2(2.92,-7),Vector2(3.4,-9),
	Vector2(4.33,-11),Vector2(5.4,-13),Vector2(6.18,-16),Vector2(4.5,-21)]
var world
var actor
var mixer
var failures := PackedStringArray()
var passed := 0

# Run with --fixed-fps 60 and an existing --review directory. Read back
# after drawing so the camera and rig are from the same rendered frame.
var sequence := ""
var remaining := 0

func review(label: String, count: int) -> void:
	if world.field and world.options.has("review"):
		sequence = label
		remaining = count

func save_review_frame() -> void:
	if remaining <= 0: return
	remaining -= 1
	var file := "%s-%05d.png" % [sequence,Engine.get_frames_drawn()]
	var path := str(world.options.review).path_join(file)
	if get_viewport().get_texture().get_image().save_png(path) != OK:
		remaining = 0
		check(false,"Save review frame "+path)

func check(ok: bool, note: String) -> void:
	if ok:
		passed += 1
	else:
		failures.append(note)
		push_error("CHECK FAILED | "+note)

func ticks(n: int) -> void:
	for i in n:
		await get_tree().physics_frame

func point() -> Vector2:
	return Vector2(actor.position.x,actor.position.z)

func key(code: Key, down: bool, echo := false) -> void:
	var event := InputEventKey.new()
	# Physical actions are bound to the default keyboard. Mark only the
	# synthetic display shortcuts that would otherwise store a preference.
	if code == KEY_V or (code>=KEY_F1 and code<=KEY_F4):
		event.device = actor.TEST_DEVICE
	event.keycode = code
	event.physical_keycode = code
	event.pressed = down
	event.echo = echo
	Input.parse_input_event(event)
	Input.flush_buffered_events()

func mouse(relative: Vector2) -> void:
	var event := InputEventMouseMotion.new()
	event.device = actor.TEST_DEVICE
	event.relative = relative
	event.screen_relative = relative
	Input.parse_input_event(event)
	Input.flush_buffered_events()

func switch_view(third: bool) -> void:
	var pose: Transform3D = actor.global_transform
	var velocity: Vector3 = actor.velocity
	var steps: int = mixer.step_count
	var pitch: float = world.eye.rotation.x
	var phase: float = actor.cycles
	key(KEY_V,true)
	key(KEY_V,true,true)
	check(actor.follow.current==third,"Ignore V auto-repeat")
	key(KEY_V,true)
	key(KEY_V,false)
	var expected: Camera3D = actor.follow if third else world.eye
	check(expected.current and get_viewport().get_camera_3d()==expected and world.eye.current!=actor.follow.current,"One camera after held V")
	check(actor.visual.visible==third,"Body visibility in clear space")
	check(actor.global_transform==pose and actor.velocity==velocity and mixer.step_count==steps and world.eye.rotation.x==pitch and actor.cycles==phase,"Continuous pose, motion and animation")

func camera_checks() -> void:
	check(world.eye.current and not actor.visual.visible,"Clear initial view")
	switch_view(true)
	var cam: Camera3D = actor.follow
	check(is_equal_approx(actor.arm,actor.FOLLOW_DISTANCE),"Full arm ignores Walker")
	for height in [-.08,1.98]:
		check(cam.is_position_in_frustum(actor.global_position+Vector3.UP*height),"Boot and head clearance "+str(height))
	switch_view(false)
	switch_view(true)
	review("switch",42)
	var heading: float = actor.rotation.y
	mouse(Vector2(90,55))
	await get_tree().process_frame
	await get_tree().process_frame
	check(is_equal_approx(actor.rotation.y,heading-.1944) and is_equal_approx(cam.rotation.x,atan(world.eye.rotation.x)-.11),"Follow mouse look")
	var start:=point()
	var forward := -cam.global_basis.z
	key(KEY_W,true)
	await ticks(15)
	check((point()-start).normalized().dot(Vector2(forward.x,forward.z).normalized())>.99,"Camera-relative walk")
	switch_view(false)
	await ticks(4)
	switch_view(true)
	key(KEY_W,false)
	await ticks(18)
	# A known solid behind the walker forces a repeatable close obstruction.
	var wall := StaticBody3D.new()
	var shape := CollisionShape3D.new()
	var box := BoxShape3D.new()
	box.size = Vector3(3,4,.2)
	shape.shape = box
	wall.add_child(shape)
	world.add_child(wall)
	wall.global_transform = actor.global_transform.translated_local(Vector3(0,1,.79))
	await ticks(3)
	await get_tree().process_frame
	check(cam.position.z>.3 and cam.position.z<.53 and not actor.visual.visible,"Retract before wall and hide close mesh")
	review("recovery",38)
	wall.free()
	var previous: float = actor.arm
	var smooth := true
	var intermediate := false
	for i in 180:
		await ticks(1)
		smooth = smooth and actor.arm>=previous
		intermediate = intermediate or (actor.arm>previous and actor.arm<actor.FOLLOW_DISTANCE-.01)
		previous = actor.arm
		if actor.arm>actor.FOLLOW_DISTANCE-.01: break
	check(smooth and intermediate and actor.arm>actor.FOLLOW_DISTANCE-.01 and actor.visual.visible,"Progressive recovery after obstruction")
	mouse(Vector2(0,-5000))
	await ticks(4)
	await get_tree().process_frame
	check(actor.arm<actor.FOLLOW_DISTANCE and touch(actor.global_position+Vector3.UP,cam.global_position,"soil").is_empty(),"Orbit retracts above terrain")
	switch_view(false)
	world._place(0)
	await ticks(14)

func display_checks() -> void:
	# Same input path as the normal walk, no writes to the player's preference.
	var quality = world.quality
	var first: int = quality.level
	var sample: MultiMeshInstance3D = world.woodland.get_node("Sedges").get_child(0)
	var initial := Vector2(sample.visibility_range_end, sample.multimesh.visible_instance_count)
	var view := get_viewport()
	for level in [0,3,1,2,first]:
		var code: Key = (KEY_F1+level) as Key
		key(code,true)
		key(code,false)
		await RenderingServer.frame_post_draw
		check(quality.level==level,"Preset key "+str(level+1))
		check(is_equal_approx(view.scaling_3d_scale,quality.SCALE[level]),"Render scale "+str(level))
		check(view.use_taa==(level<2) and world.env.ssao_enabled==(level>=1) and world.env.ssil_enabled==(level>=2),"Antialiasing and AO "+str(level))
		check(world.sun.directional_shadow_max_distance==quality.SHADOW_EXTENT[level],"Shadow distance "+str(level))
	var final_state := Vector2(sample.visibility_range_end, sample.multimesh.visible_instance_count)
	check(initial.is_equal_approx(final_state),"Restore original vegetation range and coverage")
	print("DISPLAY | tested F1, F4, F2, F3 and restored ",quality.NAMES[first])

func touch(from: Vector3, to: Vector3, only: String) -> Dictionary:
	var query := PhysicsRayQueryParameters3D.create(from,to)
	var excluded: Array[RID] = [actor.get_rid()]
	for category in world.woodland.get_node("Collision").get_children():
		if category.name!=only:
			excluded.append(category.get_rid())
	query.exclude = excluded
	query.hit_back_faces = true
	return actor.get_world_3d().direct_space_state.intersect_ray(query)

func place_at(xz: Vector2) -> void:
	var hit := touch(Vector3(xz.x,10,xz.y),Vector3(xz.x,-2,xz.y),"soil")
	check(hit.has("position"),"Ground under "+str(xz))
	if hit.has("position"):
		actor.position=hit.position+Vector3.UP*.037
		actor.reset_camera()
		actor.rotation.y=0.
	await ticks(15)

func record_mix() -> void:
	var recorder := AudioEffectRecord.new()
	recorder.format = AudioStreamWAV.FORMAT_16_BITS
	AudioServer.add_bus_effect(0,recorder)
	await ticks(12)
	recorder.set_recording_active(true)
	await ticks(96)
	actor.simulated_axes = Vector2.UP
	await ticks(240)
	actor.simulated_axes = Vector2.ZERO
	await ticks(80)
	recorder.set_recording_active(false)
	var mix := recorder.get_recording()
	var result := mix.save_to_wav(world.options["audio-check"])
	print("MIX | ",error_string(result)," | ",mix.get_length(),"s | ",mixer.surfaces)
	world.exit_app(0 if result==OK and mix.get_length()>4.0 else 1)

var traced_surfaces := {}
var trace_origin := 0.
var trace_steps := 0
var trace_start := 0
var trace_surface := ""

func begin_trace(surface := "") -> void:
	trace_origin = actor.travelled
	trace_steps = 0
	trace_start = mixer.step_count
	trace_surface = surface
	actor.step_taken.connect(trace_contact)

func trace_contact(surface: String, distance: float) -> void:
	trace_steps += 1
	var strike := trace_steps * .5
	var foot := "Left" if trace_steps % 2 else "Right"
	var player: AudioStreamPlayer = mixer.boots[(mixer.foot-1)%mixer.boots.size()]
	var offset: float = actor.cycles - strike
	print("CONTACT | %s | %s | %.3f m | target %.2f | sampled %.5f" % [foot,surface,distance-trace_origin,strike,actor.cycles])
	check(actor.is_on_floor() and offset>=0. and offset<=1./(actor.CYCLE_TIME*Engine.physics_ticks_per_second)+.0001 and absf(distance-trace_origin-strike*actor.CYCLE_DISTANCE)<.0001,"Grounded strike "+str(trace_steps))
	check((trace_surface.is_empty() or surface==trace_surface) and player.playing and player.stream in mixer.bank[surface] and mixer.step_count==trace_start+trace_steps,"One sound from "+surface)
	traced_surfaces[surface] = true

func end_trace() -> void:
	actor.step_taken.disconnect(trace_contact)
	var distance: float = actor.travelled-trace_origin
	check(trace_steps>0 and trace_steps==floori(distance/(actor.CYCLE_DISTANCE*.5)) and trace_steps==mixer.step_count-trace_start,"One sound per half stride")

func gait_checks() -> void:
	# Level lane outside the forest for steady speed, then a square-on stop.
	var lane := StaticBody3D.new()
	world.add_child(lane)
	for center in [Vector3(0,-.5,0), Vector3(0,1,-5.5)]:
		var shape := CollisionShape3D.new()
		var box := BoxShape3D.new()
		box.size = Vector3(6,1,14) if center.y<0 else Vector3(6,2,1)
		shape.shape = box
		lane.add_child(shape)
		shape.position = center
	var hz := Engine.physics_ticks_per_second
	var rig: Skeleton3D = actor.visual.find_child("Skeleton3D",true,false)
	check(is_equal_approx(actor.visual.player.get_animation("Walk_InPlace").length,actor.CYCLE_TIME),"Authored cycle duration")
	for mode in ["Eye","Follow","Water"]:
		var wet: bool = mode=="Water"
		var surface: String = {"Eye":"wood","Follow":"stone","Water":"water"}[mode]
		lane.set_meta("surface",surface)
		lane.position = Vector3(40,-.1 if wet else 2.,0)
		actor.position = lane.position + Vector3.UP*.04
		actor.rotation.y = 0.
		begin_trace(surface)
		actor.reset_camera()
		await ticks(12)
		check(actor.cycles==0. and mixer.step_count==trace_start,"Silent reset "+mode)
		if mode=="Follow": switch_view(true)
		var pace: float = actor.SPEED * (.81 if wet else 1.)
		actor.simulated_axes = Vector2.UP
		await ticks(3)
		check(-actor.velocity.z>0 and -actor.velocity.z<pace and actor.visual.walk_weight>0 and actor.visual.walk_weight<1,"Accelerate and blend "+mode)
		await ticks(12)
		var start := point()
		var initial: float = actor.cycles
		var duration := roundi(3.*actor.CYCLE_TIME*hz)
		var poses := []
		for t in [0, duration/2, duration/2]:
			if wet and t>0: switch_view(not actor.follow.current)
			await ticks(t)
			var pose := PackedVector3Array()
			for i in rig.get_bone_count():
				pose.append(rig.get_bone_global_pose(i).origin)
			poses.append(pose)
		var elapsed := float(duration)/hz
		var distance := start.distance_to(point())
		var cycles: float = actor.cycles-initial
		print("GAIT | %s | %.5f m | %.4f s | %.5f cycles" % [mode,distance,elapsed,cycles])
		check(absf(distance-pace*elapsed)<.001 and absf(cycles*actor.CYCLE_DISTANCE-distance)<.0001 and actor.visual.walk_weight==1.,"Steady pace "+mode)
		if not wet:
			var swing := 0.
			var drift := 0.
			for i in rig.get_bone_count():
				swing = maxf(swing,poses[0][i].distance_to(poses[1][i]))
				drift = maxf(drift,poses[0][i].distance_to(poses[2][i]))
			check(swing>.2 and drift<.001,"Rig moves and repeats after three strides "+mode)
			await ticks(hz)
			var blocked: float = actor.cycles
			var sounds: int = mixer.step_count
			await ticks(20)
			check(mixer.step_count==sounds,"Silent against wall "+mode)
			check(actor.is_on_wall() and actor.cycles==blocked and actor.visual.walk_weight==0.,"Blocked input settles to idle "+mode)
		actor.simulated_axes = Vector2.ZERO
		if wet:
			await ticks(2)
			check(-actor.velocity.z>0 and -actor.velocity.z<pace and actor.cycles>initial+cycles,"Brake with phase advance")
			await ticks(16)
			check(actor.visual.walk_weight==0.,"Blend back to idle")
		if mode=="Follow": switch_view(false)
		end_trace()
	lane.free()
	world._place(0)
	await ticks(14)

func trail_start() -> void:
	# Clear accumulated basis rounding from the previous exercise. Use the
	# same rigid transform and floor settling time before both input tapes.
	actor.basis = Basis.IDENTITY
	world._place(0)
	await ticks(16)

func replay_trail(inputs: PackedFloat64Array, positions: PackedVector3Array, phases: PackedFloat64Array, steps: int) -> void:
	await trail_start()
	switch_view(true)
	var start: int = mixer.step_count
	var error := 0.
	var phase_error := 0.
	var rig: Skeleton3D = actor.visual.rig
	var gaps := PackedFloat32Array()
	var plants := {}
	var slip := 0.
	var switched := false
	key(KEY_W,true)
	for i in inputs.size():
		actor.basis = Basis(Vector3.UP,inputs[i])
		await ticks(1)
		if error==0. and actor.position!=positions[i]:
			print("REPLAY | first difference at ",i," ",actor.position-positions[i])
		error = maxf(error,actor.position.distance_to(positions[i]))
		phase_error = maxf(phase_error,absf(actor.cycles-phases[i]))
		if not switched and actor.position.y<0 and fposmod(actor.cycles,.5)>.2:
			review("follow-ford",24)
			var pose := rig.get_bone_global_pose(rig.find_bone("Foot.R"))
			switch_view(false)
			switch_view(true)
			check(pose==rig.get_bone_global_pose(rig.find_bone("Foot.R")),"Continuous boot pose through ford switches")
			switched = true
		if not actor.is_on_floor() or actor.visual.walk_weight<1.: continue
		# Check the animated tread in world space, independently of the leg targets.
		for right in [true,false]:
			var t := fposmod(actor.cycles+(0. if right else .5),1.)
			if t>.59: continue
			var heel := t<.25
			var bone := rig.find_bone(("Foot" if heel else "Toe")+(".R" if right else ".L"))
			var marker := Vector3(.156 if right else -.156,0,.049 if heel else -.107)
			var p := rig.global_transform*rig.get_bone_global_pose(bone)*rig.get_bone_global_rest(bone).affine_inverse()*marker
			if t>=.125 and heel:
				var contact := floori(actor.cycles*2.)
				var xz := Vector2(p.x,p.z)
				if not plants.has(contact): plants[contact] = xz
				slip = maxf(slip,xz.distance_to(plants[contact]))
			var ray := PhysicsRayQueryParameters3D.create(p+Vector3.UP*.45,p+Vector3.DOWN*.55,1,[actor.get_rid()])
			var hit: Dictionary = actor.get_world_3d().direct_space_state.intersect_ray(ray)
			if hit: gaps.append(absf(p.y-hit.position.y))
	key(KEY_W,false)
	await ticks(20)
	gaps.sort()
	check(switched and error<.001 and phase_error<.0001 and mixer.step_count-start==steps,"Replay Eye steering in Follow through the ford")
	check(gaps.size()>inputs.size() and gaps[int(.95*gaps.size())]<.015 and gaps[-1]<.055,"Trail stance clearance")
	check(plants.size()>=steps and slip<.01,"Stationary flat heels over the trail lip")
	print("PLANT | ",plants.size()," heels | maximum horizontal drift ",slip)
	print("REPLAY | ",inputs.size()," ticks | position ",error," | cycles ",phase_error," | steps ",mixer.step_count-start)
	if gaps.size():
		print("STANCE | ",gaps.size()," samples | p95 ",gaps[int(.95*gaps.size())]," | max ",gaps[-1])
	switch_view(false)

func run(main) -> void:
	world=main
	actor=world.walker
	mixer=world.soundscape
	if world.field and world.options.has("review"):
		RenderingServer.frame_post_draw.connect(save_review_frame)
		review("opening",30)
	if world.options.has("audio-check"):
		await record_mix()
		return
	await ticks(32)
	if world.field:
		await display_checks()
	check(actor.is_on_floor(),"Grounded at spawn")
	check(mixer.step_count==0,"No steps while idle")
	await camera_checks()
	await gait_checks()
	check(mixer.bed.size()==3 and mixer.bank.size()==5,"All audio layers and surfaces")
	check(mixer.bed[0].stream.loop_mode==AudioStreamWAV.LOOP_FORWARD,"Wind loops")
	check(mixer.bed[2].stream.loop and mixer.stream.stream.loop,"Forest and water loops")
	for p in mixer.bed:
		check(p.playing,"Ambient layer playing")
	for surface in mixer.bank:
		for clip in mixer.bank[surface]:
			check(clip!=null and clip.get_length()>.06,"Decode "+str(surface))
		mixer.boots_sound(surface,0.)
		var previous: int = mixer.last[surface]
		mixer.boots_sound(surface,0.)
		check(mixer.last[surface]!=previous,"Vary samples on "+str(surface))
	mixer.surfaces.clear()
	mixer.step_count=0
	var yaw: float = actor.rotation.y
	mouse(Vector2(210,5000))
	check(absf(actor.rotation.y-yaw+.4536)<.001 and absf(world.eye.rotation.x+1.43)<.001,"Mouse yaw and downward clamp")
	mouse(Vector2(-210,-5000))
	check(absf(world.eye.rotation.x-1.49)<.001,"Upward clamp")
	for pair in [[KEY_W,Vector2.UP],[KEY_A,Vector2.LEFT],[KEY_S,Vector2.DOWN],[KEY_D,Vector2.RIGHT]]:
		world._place(0)
		actor.rotation.y=0.
		await ticks(12)
		var before:=point()
		key(pair[0],true)
		await ticks(29)
		key(pair[0],false)
		await ticks(15)
		var delta:=point()-before
		var expected: float = actor.SPEED*29./Engine.physics_ticks_per_second
		check(absf(delta.dot(pair[1])-expected)<.07 and delta.length()<expected+.05,"Physical key "+OS.get_keycode_string(pair[0])+" "+str(delta))
		check(-actor.visual.global_basis.z.dot(Vector3(pair[1].x,0,pair[1].y))>.99 and actor.rotation.y==0.,"Independent travel heading "+str(pair[1]))
	var stopped:=point()
	var previous_steps: int=mixer.step_count
	await ticks(53)
	check(point().distance_to(stopped)<.01 and mixer.step_count==previous_steps,"Brake, stand still, stop footsteps")
	world._place(0)
	actor.rotation.y=0.
	await ticks(14)
	var start:=point()
	key(KEY_W,true)
	key(KEY_D,true)
	await ticks(60)
	key(KEY_W,false)
	key(KEY_D,false)
	await ticks(15)
	check(absf(point().distance_to(start)-actor.SPEED*60./Engine.physics_ticks_per_second)<.08,"Diagonal speed")
	check(-actor.visual.global_basis.z.dot(Vector3(1,0,-1).normalized())>.99,"Diagonal heading")
	await trail_start()
	mixer.surfaces.clear()
	begin_trace()
	previous_steps=mixer.step_count
	var distance_before: float=actor.travelled
	var deepest := INF
	var hits := 0
	var frames := 0
	var inputs := PackedFloat64Array()
	var ford_seen := false
	var positions := PackedVector3Array()
	var phases := PackedFloat64Array()
	key(KEY_W,true)
	for waypoint in TRAIL:
		var budget := ceili((point().distance_to(waypoint)+.45)*Engine.physics_ticks_per_second/(actor.SPEED*actor.WATER_FACTOR))
		for i in budget:
			var direction: Vector2 = waypoint-point()
			if direction.length()<.14: break
			inputs.append(atan2(-direction.x,-direction.y))
			actor.basis = Basis(Vector3.UP,inputs[-1])
			await ticks(1)
			positions.append(actor.position)
			phases.append(actor.cycles)
			frames+=1
			if not ford_seen and actor.position.y<0:
				ford_seen = true
				review("eye-ford",24)
			deepest=minf(deepest,actor.position.y)
			if actor.is_on_floor(): hits+=1
		if point().distance_to(waypoint)>.2:
			check(false,"Blocked toward "+str(waypoint)+" at "+str(actor.position))
			break
	key(KEY_W,false)
	await ticks(20)
	var marched: float = actor.travelled-distance_before
	var steps: int = mixer.step_count-previous_steps
	print("WALK | %.2f m | %d steps | %.1f%% grounded | lowest %.3f | "%[marched,steps,100.*hits/frames,deepest],mixer.surfaces)
	check(marched>39.0 and point().distance_to(TRAIL.back())<.38,"Cross the valley on foot")
	check(deepest<-.02 and mixer.surfaces.has("water"),"Wet steps in the ford")
	end_trace()
	check(absf(actor.cycles*actor.CYCLE_DISTANCE-marched)<.0001 and steps==floori(actor.cycles*2.),"Trail contacts match gait")
	check(hits>.965*frames,"No airborne walk")
	await replay_trail(inputs,positions,phases,steps)
	check(not touch(Vector3(-2,3,15.18),Vector3(-7,3,15.18),"wood").is_empty(),"West cedar collision")
	check(not touch(Vector3(-.25,8,13.61),Vector3(-.25,-1,13.61),"stone").is_empty(),"Foreground boulder collision")
	for spot in [[-1.50,11.0,"grass"],[-3.375,18.75,"leaves"],[-1.125,7.875,"leaves"],[2.875,-5.75,"stone"],[2.625,-5.0,"water"]]:
		await place_at(Vector2(spot[0],spot[1]))
		var detected: String = actor.material_underfoot()
		check(detected==spot[2],"Expected %s on %s, got %s"%[spot[2],point(),detected])
		print("GROUND | ",point()," | ",detected)
	# The trail stays on leaf litter past the grass patch. Land a left heel on it.
	await place_at(Vector2(-1.5,11.66))
	begin_trace("grass")
	actor.simulated_axes=Vector2.UP
	await ticks(ceili(.8*Engine.physics_ticks_per_second/actor.SPEED))
	actor.simulated_axes=Vector2.ZERO
	await ticks(15)
	end_trace()
	check(traced_surfaces.size()==5,"Walked on all five sound banks")
	await place_at(Vector2(-3.4,15.18))
	actor.simulated_axes=Vector2.LEFT
	var struck:=false
	for i in 159:
		await ticks(1)
		for j in actor.get_slide_collision_count():
			var hit: Object=actor.get_slide_collision(j).get_collider()
			if hit and hit.get_meta("surface","")=="wood": struck=true
	actor.simulated_axes=Vector2.ZERO
	check(struck and actor.position.x>-5.91,"Walk blocked by trunk at "+str(point()))
	await place_at(Vector2(-2.16,13.61))
	actor.simulated_axes=Vector2.RIGHT
	struck=false
	for i in 83:
		await ticks(1)
		for j in actor.get_slide_collision_count():
			var hit: Object=actor.get_slide_collision(j).get_collider()
			if hit and hit.get_meta("surface","")=="stone": struck=true
	actor.simulated_axes=Vector2.ZERO
	check(struck,"Walk against the mossy boulder at "+str(point()))
	for dir in [Vector3.FORWARD,Vector3.BACK,Vector3.LEFT,Vector3.RIGHT]:
		var hit := touch(Vector3.UP*3.+dir*23.,Vector3.UP*3.+dir*26.,"boundary")
		check(hit.has("position") and absf(hit.position.dot(dir)-25.15)<.01,"Rim "+str(dir))
	for i in world.views.size():
		world._place(i)
		await ticks(20)
		check(actor.is_on_floor() and actor.position.distance_to(world.views[i][1])<.18,"Stable view "+str(i))
	print("VERIFY | ",passed," passed | ",failures.size()," failed | ",failures)
	if not failures.is_empty():
		world.exit_app(1)
		return
	print("VERIFY | sending Escape to the normal exit handler")
	key(KEY_ESCAPE,true)
	await ticks(40)
	push_error("Escape did not close the application")
	get_tree().quit(2)
