extends RefCounted
## Quality changes are reversible. Each preset starts with authored cell ranges
## and coverage, even after a sequence of upgrades and downgrades.
const NAMES := ["low","medium","high","epic"]
const DEFAULT := 2
const SCALE := [.625,.8,1.,1.]
const ATLAS := [2048,2048,4096,4096]
const SHADOW_EXTENT := [36.,43.,54.,63.]
const FOG_SIZE := [72,104,144,176]
const FOG_LAYERS := [48,64,88,104]
const PLANTS := ["Sedges","Sorrel","Tufts","Herbs","LeafFall","Shingle","Riverbed","Twig","Bryophytes"]
const SHRUBS := ["Fronds","Thicket","Buttress","Pebbles"]
const CONFIG := "user://display.cfg"
var world
var cells: Array = []
var level := -1
var atlas_size := 0

func configure(grove) -> void:
	world=grove
	var chosen:=DEFAULT
	if not grove.test_mode:
		var config:=ConfigFile.new()
		if config.load(CONFIG)==OK:
			chosen=clampi(int(config.get_value("display","quality",DEFAULT)),0,3)
	if grove.options.has("quality"):
		var index:=NAMES.find(str(grove.options["quality"]).to_lower())
		if index>=0: chosen=index
	for section in grove.woodland.get_children():
		var fine:=str(section.name) in PLANTS
		var middle:=str(section.name) in SHRUBS
		if not fine and not middle: continue
		for item in section.get_children():
			cells.append([item,item.visibility_range_end,item.cast_shadow,fine,str(section.name)])
	apply(chosen)

func apply(index: int, persist:=false) -> void:
	if index<0 or index>=NAMES.size(): return
	if level==index and not persist: return
	level=index
	var view: Viewport = world.get_viewport()
	var light: DirectionalLight3D = world.sun
	var scene: Environment = world.env
	# Native temporal resolve retains the small leaf edges on High and Epic.
	# On lower presets use the less costly spatial pass after TAA.
	view.use_taa = false
	view.scaling_3d_mode = Viewport.SCALING_3D_MODE_FSR2 if index>=2 else Viewport.SCALING_3D_MODE_FSR
	view.use_taa = index<2
	view.scaling_3d_scale = SCALE[index]
	view.fsr_sharpness = .25 if index>=2 else .13
	if world.test_mode and world.options.has("scaler"):
		var scaler := str(world.options["scaler"])
		view.scaling_3d_mode=Viewport.SCALING_3D_MODE_FSR if scaler=="fsr1" else Viewport.SCALING_3D_MODE_BILINEAR
		view.use_taa=scaler!="raw"
		view.scaling_3d_scale=clampf(float(world.options.get("scale",SCALE[index])),.5,1.)
	view.mesh_lod_threshold = [5.,3.5,1.95,1.1][index]
	view.use_debanding = index>0
	atlas_size=ATLAS[index]
	if world.test_mode and int(world.options.get("atlas",0)) in [2048,4096,8192]:
		atlas_size=int(world.options["atlas"])
	RenderingServer.directional_shadow_atlas_set_size(atlas_size,true)
	var filtering := [RenderingServer.SHADOW_QUALITY_SOFT_VERY_LOW,RenderingServer.SHADOW_QUALITY_SOFT_LOW,RenderingServer.SHADOW_QUALITY_SOFT_LOW,RenderingServer.SHADOW_QUALITY_SOFT_MEDIUM]
	RenderingServer.directional_soft_shadow_filter_set_quality(filtering[index])
	light.directional_shadow_mode=DirectionalLight3D.SHADOW_PARALLEL_4_SPLITS if index==3 else DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS
	light.directional_shadow_split_1 = [.24,.24,.217,.105][index]
	light.directional_shadow_max_distance=SHADOW_EXTENT[index]
	light.directional_shadow_blend_splits = index>=1
	light.shadow_normal_bias=[1.08,.92,.8,.78][index]
	light.shadow_blur=[1.08,1.16,1.38,1.72][index]
	RenderingServer.environment_set_volumetric_fog_volume_size(FOG_SIZE[index],FOG_LAYERS[index])
	scene.volumetric_fog_length=[36.,43.,54.,60.][index]
	scene.glow_enabled=index>=1
	scene.ssao_enabled=index>=1
	scene.ssil_enabled=index>=2
	RenderingServer.environment_set_ssil_quality(RenderingServer.ENV_SSIL_QUALITY_MEDIUM if index==3 else RenderingServer.ENV_SSIL_QUALITY_LOW,true,.5,2,15.,29.)
	var ao: Array=[RenderingServer.ENV_SSAO_QUALITY_LOW,RenderingServer.ENV_SSAO_QUALITY_LOW,RenderingServer.ENV_SSAO_QUALITY_MEDIUM,RenderingServer.ENV_SSAO_QUALITY_HIGH]
	RenderingServer.environment_set_ssao_quality(ao[index],true,.5,1 if index<3 else 2,19.,34.)
	if world.pollen:
		world.pollen.multimesh.visible_instance_count=[630,920,1330,-1][index]
	var creek_mat: ShaderMaterial=world.woodland.get_node("Water").get_child(0).multimesh.mesh.surface_get_material(0)
	creek_mat.set_shader_parameter("reflection_steps",[0,12,19,24][index])
	for cell in cells:
		var item: MultiMeshInstance3D=cell[0]
		var fine: bool=cell[3]
		var extent: float=[.65,.79,.92,1.][index] if fine else [.68,.81,.95,1.][index]
		item.visibility_range_end=cell[1]*extent
		item.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF if index==0 and cell[4] in ["Fronds","Pebbles"] else cell[2]
		var count:=item.multimesh.instance_count
		var coverage: float=[.52,.76,.94,1.][index] if fine else 1.
		item.multimesh.visible_instance_count=ceili(count*coverage) if coverage<1. else -1
	print("QUALITY | ",NAMES[level]," | scale ",view.scaling_3d_scale," | shadow atlas ",atlas_size)
	if persist:
		var config:=ConfigFile.new()
		config.set_value("display","quality",index)
		if config.save(CONFIG)!=OK:
			push_warning("Could not save the local graphics preset.")
