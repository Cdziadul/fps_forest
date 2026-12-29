extends Node3D
## Footfalls are driven by actual grounded distance. The creek source follows
## the nearest reach of the watercourse without a chain of audible emitters.
const UNDERFOOT := ["leaves","grass","stone","wood","water"]
const GAIN := {"leaves":-13.,"grass":-11.2,"stone":-14.5,"wood":-13.5,"water":-12.}
var bed: Array[AudioStreamPlayer] = []
var boots: Array[AudioStreamPlayer] = []
var bank := {}
var last := {}
var stream: AudioStreamPlayer3D
var creek: PackedVector2Array
var actor: CharacterBody3D
var rng := RandomNumberGenerator.new()
var foot := 0
var time := 0.
var ready_to_mix := false
var step_count := 0
var surfaces := {}

func _bed(sound: AudioStream, gain: float, pitch: float, offset: float) -> void:
	var player := AudioStreamPlayer.new()
	player.stream = sound
	player.pitch_scale = pitch
	player.volume_db = gain
	add_child(player)
	bed.append(player)
	player.play(offset)

func start(walker: CharacterBody3D, points: PackedVector2Array) -> void:
	actor = walker
	creek = points
	rng.seed = 87233
	for terrain in UNDERFOOT:
		var clips: Array[AudioStream] = []
		for i in range(1,5):
			var clip := load("res://assets/sound/step_%s_%d.wav"%[terrain,i]) as AudioStream
			assert(clip != null and clip.get_length()>.06)
			clips.append(clip)
		bank[terrain] = clips
		last[terrain] = -1
	for i in 3:
		var player := AudioStreamPlayer.new()
		add_child(player)
		boots.append(player)
	var branches := preload("res://assets/sound/boughs.wav")
	var floor_wind := preload("res://assets/sound/forest.ogg")
	_bed(branches,-9.1,.96,3.64)
	_bed(branches,-12.7,.59,19.32)
	_bed(floor_wind,-17.4,.97,4.78)
	stream=AudioStreamPlayer3D.new()
	stream.stream=preload("res://assets/sound/amb_stream.ogg")
	stream.unit_size=2.8
	stream.max_distance=17.0
	stream.max_db=-10.5
	stream.volume_db=-11.5
	stream.panning_strength=.58
	stream.pitch_scale=.94
	stream.attenuation_filter_cutoff_hz=6400.0
	add_child(stream)
	stream.position=nearest()
	stream.play(7.35)
	walker.connect("step_taken", boots_sound)
	ready_to_mix=true

func boots_sound(material: String, _distance: float) -> void:
	var index := rng.randi_range(0,2)
	if index>=last[material]: index+=1
	if last[material]<0: index=rng.randi_range(0,3)
	last[material]=index
	var player := boots[foot%boots.size()]
	player.stream=bank[material][index]
	player.pitch_scale=rng.randf_range(.91,1.06)+(.017 if foot%2 else -.015)
	player.volume_db=GAIN[material]+rng.randf_range(-.9,.6)
	player.play()
	foot+=1
	step_count+=1
	surfaces[material]=int(surfaces.get(material,0))+1

func nearest() -> Vector3:
	var ear := Vector2(actor.global_position.x,actor.global_position.z)
	var nearest_point := ear
	var best := INF
	var start := clampi(int((ear.x+32.)*2.)-19,0,creek.size()-2)
	for i in range(start,mini(start+40,creek.size()-1)):
		var p := Geometry2D.get_closest_point_to_segment(ear,creek[i],creek[i+1])
		var d := ear.distance_squared_to(p)
		if d<best:
			best=d
			nearest_point=p
	return Vector3(nearest_point.x,.09,nearest_point.y)

func _process(dt: float) -> void:
	if not ready_to_mix: return
	time+=dt
	bed[0].volume_db=-9.1+1.8*sin(time*.203)+.88*sin(time*.457)
	bed[1].volume_db=-12.7+1.9*sin(time*.17+2.3)
	bed[2].volume_db=-17.4+2.3*cos(time*.119)
	stream.position=stream.position.lerp(nearest(),1.-exp(-4.7*dt))

func close_mix() -> void:
	ready_to_mix=false
	var fade:=create_tween().set_parallel()
	for player in bed+boots+[stream]:
		fade.tween_property(player,"volume_db",-65.,.085)
	await fade.finished
	for player in bed+boots+[stream]:
		player.stop()
	# The mixer runs in real time, even when --fixed-fps advances a whole
	# simulation second in a few milliseconds. Give it time to retire voices.
	var deadline := Time.get_ticks_msec() + 110
	while Time.get_ticks_msec() < deadline:
		if DisplayServer.get_name() == "headless":
			OS.delay_msec(4)
		await get_tree().process_frame
