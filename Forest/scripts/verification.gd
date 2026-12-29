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

func key(code: Key, down: bool) -> void:
	var event := InputEventKey.new()
	# Physical actions are bound to the default keyboard. Mark only the
	# synthetic display shortcuts that would otherwise store a preference.
	if code>=KEY_F1 and code<=KEY_F4:
		event.device = actor.TEST_DEVICE
	event.keycode = code
	event.physical_keycode = code
	event.pressed = down
	Input.parse_input_event(event)
	Input.flush_buffered_events()

func mouse(relative: Vector2) -> void:
	var event := InputEventMouseMotion.new()
	event.device = actor.TEST_DEVICE
	event.relative = relative
	event.screen_relative = relative
	Input.parse_input_event(event)
	Input.flush_buffered_events()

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

func run(main) -> void:
	world=main
	actor=world.walker
	mixer=world.soundscape
	if world.options.has("audio-check"):
		await record_mix()
		return
	await ticks(32)
	if world.field:
		await display_checks()
	check(actor.is_on_floor(),"Grounded at spawn")
	check(mixer.step_count==0,"No steps while idle")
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
		check(delta.dot(pair[1])>.68 and delta.length()<.96,"Physical key "+OS.get_keycode_string(pair[0])+" "+str(delta))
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
	check(point().distance_to(start)>1.57 and point().distance_to(start)<1.89,"Diagonal speed")
	world._place(0)
	await ticks(16)
	previous_steps=mixer.step_count
	var distance_before: float=actor.travelled
	var deepest := INF
	var hits := 0
	var frames := 0
	key(KEY_W,true)
	for waypoint in TRAIL:
		for i in 255:
			var direction: Vector2 = waypoint-point()
			if direction.length()<.14: break
			actor.rotation.y=atan2(-direction.x,-direction.y)
			await ticks(1)
			frames+=1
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
	check(steps>0 and absf(marched/steps-.78)<.04,"Distance cadence")
	check(hits>.965*frames,"No airborne walk")
	check(not touch(Vector3(-2,3,15.18),Vector3(-7,3,15.18),"wood").is_empty(),"West cedar collision")
	check(not touch(Vector3(-.25,8,13.61),Vector3(-.25,-1,13.61),"stone").is_empty(),"Foreground boulder collision")
	for spot in [[-1.50,11.0,"grass"],[-3.375,18.75,"leaves"],[-1.125,7.875,"leaves"],[2.875,-5.75,"stone"],[2.625,-5.0,"water"]]:
		await place_at(Vector2(spot[0],spot[1]))
		var detected: String = actor.material_underfoot()
		check(detected==spot[2],"Expected %s on %s, got %s"%[spot[2],point(),detected])
		print("GROUND | ",point()," | ",detected)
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
