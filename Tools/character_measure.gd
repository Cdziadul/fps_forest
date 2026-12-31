extends SceneTree

const EPS := 0.0001

func _initialize() -> void:
    measure.call_deferred()

func measure() -> void:
    var packed := load("res://gauge.glb") as PackedScene
    if not packed:
        quit(1)
        return
    var scene := packed.instantiate()
    root.add_child(scene)
    var points := PackedVector3Array()
    for node in scene.find_children("*", "MeshInstance3D", true, false):
        if not node.is_inside_tree():
            quit(1)
            return
        for vertex in node.mesh.get_faces():
            points.append(node.global_transform * vertex)
    if points.is_empty():
        quit(1)
        return
    var bounds := AABB(points[0], Vector3.ZERO)
    var tip := false
    var rear := false
    for p in points:
        bounds = bounds.expand(p)
        tip = tip or p.distance_to(Vector3(0, 0, -0.60)) < EPS
        rear = rear or p.distance_to(Vector3(0.30, 0, 0.20)) < EPS
    print("Godot XYZ (m) ", bounds.size, " min ", bounds.position, " max ", bounds.end)
    if (bounds.size.distance_to(Vector3(0.60, 1.77, 0.80)) > EPS
            or absf(bounds.position.y) > EPS or not tip or not rear):
        push_error("Unexpected dimensions, floor or facing")
        quit(1)
        return
    print("PASS | forward -Z | floor Y = 0 | dimensions within 0.1 mm")
    quit()
