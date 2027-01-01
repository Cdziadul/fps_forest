extends Node3D

const Materials = preload("res://assets/character/materials.gd")
@onready var player: AnimationPlayer = $Lumberjack/AnimationPlayer
var gait: AnimationTree
var walk_weight := 0.
var settling := false

func _ready() -> void:
	var finishes := {}
	for part in find_children("*", "MeshInstance3D", true, false):
		for i in part.mesh.get_surface_count():
			var key: String = part.mesh.surface_get_material(i).resource_name
			if not finishes.has(key):
				finishes[key] = Materials.finish(key, _tile)
			part.set_surface_override_material(i, finishes[key])
	for clip in ["Idle", "Walk_InPlace"]:
		player.get_animation(clip).loop_mode = Animation.LOOP_LINEAR
	player.play("Idle")
	player.advance(0.0)

func sample_gait(delta: float, time: float, moving: bool) -> void:
	if gait == null:
		_setup_gait()
	settling = not moving
	walk_weight = move_toward(walk_weight, 1. if moving else 0., delta * (5.6 if settling else 7.))
	gait["parameters/Blend/blend_amount"] = walk_weight
	gait["parameters/Phase/seek_request"] = time
	gait.advance(delta)

func _setup_gait() -> void:
	# Walker owns the clock. Only Idle runs on elapsed time.
	player.stop()
	var graph := AnimationNodeBlendTree.new()
	for clip in ["Idle", "Walk_InPlace"]:
		var node := AnimationNodeAnimation.new()
		node.animation = clip
		graph.add_node(clip, node)
	graph.add_node("Phase", AnimationNodeTimeSeek.new())
	graph.add_node("Blend", AnimationNodeBlend2.new())
	graph.connect_node("Phase", 0, "Walk_InPlace")
	graph.connect_node("Blend", 0, "Idle")
	graph.connect_node("Blend", 1, "Phase")
	graph.connect_node("output", 0, "Blend")
	gait = AnimationTree.new()
	gait.callback_mode_process = AnimationMixer.ANIMATION_CALLBACK_MODE_PROCESS_MANUAL
	gait.tree_root = graph
	add_child(gait)
	gait.anim_player = gait.get_path_to(player)
	gait.active = true

func _tile(key: String) -> Texture2D:
	return load("res://assets/character/%s.png" % key)

# Sole markers in the GLB rest frame, shared with the Blender contact review.
# Fit only the rendered pose. Never move Walker or feed corrections into its clock.
@onready var rig: Skeleton3D = find_child("Skeleton3D",true,false)
var legs: Array[PackedInt32Array] = []
var lifts := [0.,0.]
var pitches := [0.,0.]
var full_stride := [Vector3.ZERO, Vector3.ZERO]
var plants := [Vector3.INF,Vector3.INF]

func reset_grounding() -> void:
	position.y = 0.
	lifts.fill(0.)
	pitches.fill(0.)
	full_stride.fill(Vector3.ZERO)
	plants.fill(Vector3.INF)

func _ground(point: Vector3) -> float:
	var ray := PhysicsRayQueryParameters3D.create(point+Vector3.UP*.24,
		point-Vector3.UP*.28,1,[get_parent().get_rid()])
	var hit := get_world_3d().direct_space_state.intersect_ray(ray)
	if hit.is_empty() or hit.normal.y < .6: return 0.
	return clampf(hit.position.y-get_parent().global_position.y,-.16,.16)

func fit_ground(delta: float, phase: float, grounded: bool) -> void:
	if legs.is_empty():
		for suffix in [".R",".L"]:
			var chain := PackedInt32Array()
			for part in ["Thigh","Shin","Foot","Toe"]:
				chain.append(rig.find_bone(part+suffix))
			legs.append(chain)
	var base := global_transform
	base.origin.y -= position.y
	var drop := 0.
	var targets: Array[Transform3D] = []
	for i in 2:
		var chain := legs[i]
		var t := fposmod(phase+i*.5,1.)
		var ankle := rig.get_bone_global_pose(chain[2])
		# Bring the trailing boot home first. Lift each tread through the
		# transition instead of dragging both soles across the ground.
		var shift := Vector3.ZERO
		if walk_weight == 1.:
			full_stride[i] = ankle.origin - Vector3(.134 if i==0 else -.134,.107,.015)
		elif walk_weight > 0.:
			var blend := walk_weight
			if settling:
				var delay := .39 if t<.5 else 0.
				blend = 1.-smoothstep(delay,delay+.61,1.-walk_weight)
				shift = full_stride[i]*(blend-walk_weight)
				shift.y = 0.
			if not settling:
				full_stride[i] = Vector3.ZERO
			shift.y = sin(PI*blend)*(.064 if settling else (.055 if t<.5 else .012))
			ankle.origin += shift
		var pivot := ankle.origin
		var lift := 0.
		var pitch := 0.
		if t<.10 or t>=.59 or walk_weight<1.:
			plants[i] = Vector3.INF
		if grounded or plants[i]!=Vector3.INF:
			# Follow the supporting tread through heel roll and toe-off.
			var heel := t < .25 or t > .8
			var id := chain[2 if heel else 3]
			var marker := Vector3(.156 if i==0 else -.156,0,.049 if heel else -.107)
			pivot = rig.get_bone_global_pose(id)*rig.get_bone_global_rest(id).affine_inverse()*marker
			pivot += shift
			pivot.y = 0.
			var back := pivot + Vector3.BACK*(0. if heel else .156)
			# Keep the supporting tread still when the capsule briefly loses
			# floor contact over a lip. Release gradually during toe-off.
			if walk_weight==1. and t>=.10 and t<.59:
				if plants[i]==Vector3.INF:
					plants[i] = base*back
				var offset: Vector3 = base.affine_inverse()*plants[i]-back
				offset.y = 0.
				offset = offset.limit_length(.15)*(1.-smoothstep(.35,.59,t))
				back += offset
				pivot += offset
				ankle.origin += offset
			var h := _ground(base*back)
			var toe := _ground(base*(back+Vector3.FORWARD*.156))
			var swing := smoothstep(.59,.72,t)*(1.-smoothstep(.76,.97,t))*walk_weight
			lift = lerpf(h if heel else toe,maxf(0.,maxf(h,toe)),swing)
			pitch = clampf(atan2(toe-h,.156),-.4,.4)*(1.-swing)
		lifts[i] = move_toward(lifts[i],lift,delta*1.7)
		pitches[i] = lerpf(pitches[i],pitch,1.-exp(-24.*delta))
		var tilt := Basis(Vector3.RIGHT,pitches[i])
		ankle.origin = pivot + tilt*(ankle.origin-pivot) + Vector3.UP*lifts[i]
		ankle.basis = tilt*ankle.basis
		targets.append(ankle)
		# Lower the hips only as far as the longer reach demands.
		var reach := rig.get_bone_rest(chain[1]).origin.length()+rig.get_bone_rest(chain[2]).origin.length()-.004
		var offset := rig.get_bone_global_pose(chain[0]).origin-ankle.origin
		drop = minf(drop,sqrt(maxf(0.,reach*reach-offset.x*offset.x-offset.z*offset.z))-offset.y)
	position.y = move_toward(position.y,maxf(-.16,drop),delta*(1.25 if drop<position.y else .52))
	for i in 2:
		targets[i].origin.y -= position.y
		_solve_leg(legs[i],targets[i])

func _solve_leg(chain: PackedInt32Array, target: Transform3D) -> void:
	var thigh := rig.get_bone_global_pose(chain[0])
	var shin := rig.get_bone_global_pose(chain[1])
	var foot := rig.get_bone_global_pose(chain[2])
	var upper := shin.origin-thigh.origin
	var lower := foot.origin-shin.origin
	var axis := thigh.origin.direction_to(target.origin)
	var d := minf(thigh.origin.distance_to(target.origin),upper.length()+lower.length()-.001)
	var along := (upper.length_squared()-lower.length_squared()+d*d)/(2.*d)
	var pole := Vector3.FORWARD.slide(axis).normalized()
	var knee := axis*along + pole*sqrt(maxf(0.,upper.length_squared()-along*along))
	thigh.basis = Basis(Quaternion(upper.normalized(),knee.normalized()))*thigh.basis
	shin.origin = thigh.origin+knee
	shin.basis = Basis(Quaternion(lower.normalized(),(axis*d-knee).normalized()))*shin.basis
	target.origin = thigh.origin+axis*d
	rig.set_bone_global_pose(chain[0],thigh)
	rig.set_bone_global_pose(chain[1],shin)
	rig.set_bone_global_pose(chain[2],target)
