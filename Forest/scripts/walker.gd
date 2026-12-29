extends CharacterBody3D
## Camera carrier. The origin is the point between the feet. There is no body mesh.
signal step_taken(surface: String, distance: float)
const SPEED := 1.78
const ACCEL := 8.8
const BRAKE := 11.5
const EYE_LEVEL := 1.64
const SENSITIVITY := .00216
const TEST_DEVICE := -53
const INPUT_KEYS := {"west":KEY_A,"east":KEY_D,"north":KEY_W,"south":KEY_S}
const FOOT_MASK := preload("res://assets/field/surfaces.png")
var footmap: Image
var enabled := false
var testing := false
var stride := .29
var travelled := 0.
var view_height := 0.
var prior_eye := Vector3.ZERO
var current_eye := Vector3.ZERO
var last_ground := "leaves"
var grounded_frames := 0
var simulated_axes := Vector2.ZERO
@onready var camera: Camera3D = $Eye

func _ready() -> void:
	for action in INPUT_KEYS:
		if not InputMap.has_action(action):
			InputMap.add_action(action)
			var binding := InputEventKey.new()
			binding.physical_keycode = INPUT_KEYS[action]
			InputMap.action_add_event(action,binding)
	footmap = FOOT_MASK.get_image()
	safe_margin = .004
	max_slides = 5
	floor_stop_on_slope = true
	Input.use_accumulated_input = false
	reset_camera()

func reset_camera() -> void:
	view_height = global_position.y+EYE_LEVEL
	current_eye = global_position+Vector3.UP*EYE_LEVEL
	prior_eye = current_eye
	camera.position = Vector3.UP*EYE_LEVEL
	stride = .29
	velocity = Vector3.ZERO
	grounded_frames = 0

func look(delta_pixels: Vector2) -> void:
	rotation.y = wrapf(rotation.y-delta_pixels.x*SENSITIVITY,-PI,PI)
	camera.rotation.x = clampf(camera.rotation.x-delta_pixels.y*SENSITIVITY,-1.43,1.49)

func _input(event: InputEvent) -> void:
	if not enabled or (testing and event.device!=TEST_DEVICE):
		return
	if event is InputEventMouseMotion and (testing or Input.mouse_mode == Input.MOUSE_MODE_CAPTURED):
		look(event.screen_relative)
	if not testing and event is InputEventMouseButton and event.pressed and Input.mouse_mode != Input.MOUSE_MODE_CAPTURED:
		Input.mouse_mode = Input.MOUSE_MODE_CAPTURED

func _notification(what: int) -> void:
	if what == NOTIFICATION_APPLICATION_FOCUS_OUT and enabled and not testing:
		Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
		velocity = Vector3.ZERO
	if what == NOTIFICATION_APPLICATION_FOCUS_IN and enabled and not testing:
		Input.mouse_mode = Input.MOUSE_MODE_CAPTURED

func material_underfoot() -> String:
	if global_position.y < .002:
		return "water"
	if last_ground in ["stone","wood"]:
		return last_ground
	var u := clampi(roundi((global_position.x+32.)*8.),0,512)
	var v := clampi(roundi((global_position.z+32.)*8.),0,512)
	var mask := footmap.get_pixel(u,v)
	if mask.a>.72 and global_position.y<.17: return "stone"
	return "leaves" if mask.r>.36 or mask.b>mask.g else "grass"

func _step_over(delta: float) -> void:
	# Clear a low lip without climbing tall logs, trunks or vertical slopes.
	if not is_on_floor() or velocity.length_squared()<.04:
		return
	var move := Vector3(velocity.x,0.,velocity.z)*delta
	var obstacle := KinematicCollision3D.new()
	if not test_move(global_transform,move,obstacle,.002):
		return
	if obstacle.get_normal().y>.60:
		return
	var lifted := global_transform
	var rise := .205
	if test_move(lifted,Vector3.UP*rise,null,.002):
		return
	lifted.origin.y += rise
	if test_move(lifted,move,null,.002):
		return
	lifted.origin += move
	var down := KinematicCollision3D.new()
	if not test_move(lifted,Vector3.DOWN*(rise+.022),down,.002) or down.get_normal().y<.65:
		return
	var gain := rise + down.get_travel().y
	if gain>.007 and gain<rise:
		position.y += gain+.004

func _physics_process(delta: float) -> void:
	if not enabled: return
	var axes := Input.get_vector("west","east","north","south")
	if testing and not simulated_axes.is_zero_approx(): axes = simulated_axes.limit_length()
	if not testing and Input.mouse_mode!=Input.MOUSE_MODE_CAPTURED: axes=Vector2.ZERO
	var wish := basis*Vector3(axes.x,0.,axes.y)
	var prior := global_position
	var speed := SPEED*(.81 if prior.y<.008 else 1.)
	var horizontal := Vector3(velocity.x,0.,velocity.z)
	horizontal = horizontal.move_toward(wish*speed,(BRAKE if axes.is_zero_approx() else ACCEL)*delta)
	velocity.x = horizontal.x
	velocity.z = horizontal.z
	if is_on_floor():
		velocity.y = -.17
	else:
		velocity.y = maxf(velocity.y - 18.0*delta,-21.)
	_step_over(delta)
	move_and_slide()
	if is_on_floor():
		grounded_frames += 1
		var measured := Vector2(global_position.x-prior.x,global_position.z-prior.z).length()
		var best := -.1
		for i in get_slide_collision_count():
			var hit := get_slide_collision(i)
			if hit.get_normal().y > best:
				var other := hit.get_collider()
				if other:
					best = hit.get_normal().y
					last_ground = other.get_meta("surface","soil")
		if measured>.0006 and horizontal.length_squared()>.04:
			travelled += measured
			stride += measured
			var length_per_step := .785 if global_position.y>.0 else .691
			if stride >= length_per_step:
				stride -= length_per_step
				step_taken.emit(material_underfoot(),travelled)
		else:
			stride = minf(stride,.43)
	else:
		grounded_frames = 0
	var target := global_position.y+EYE_LEVEL
	view_height = clampf(lerpf(view_height,target,1.-exp(-13.2*delta)),target-.19,target+.15)
	prior_eye = current_eye
	current_eye = Vector3(global_position.x,view_height,global_position.z)

func _process(_delta: float) -> void:
	if not enabled: return
	# Interpolate only translation. The capsule and footsteps advance at
	# physics rate, while mouse rotation remains immediate on fast displays.
	camera.global_position = prior_eye.lerp(current_eye,Engine.get_physics_interpolation_fraction())
