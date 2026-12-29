extends SceneTree
## Use the installed engine's complete built-in notices, matching the release.

func _initialize() -> void:
	var folder := ProjectSettings.globalize_path("res://../Docs/").simplify_path()
	DirAccess.make_dir_recursive_absolute(folder)
	var out := FileAccess.open(folder.path_join("Godot-Notices.txt"),FileAccess.WRITE)
	if out == null:
		push_error("Cannot write the engine notices")
		quit(1)
		return
	out.store_line("Godot Engine " + Engine.get_version_info().string)
	out.store_line("https://godotengine.org/license/\n")
	out.store_line(Engine.get_license_text().strip_edges())
	out.store_line("\nCOMPONENT COPYRIGHT NOTICES")
	var components := Engine.get_copyright_info()
	for entry in components:
		out.store_line("\n" + entry.name)
		for part in entry.parts:
			out.store_line("  Files: " + ", ".join(part.files))
			for holder in part.copyright:
				out.store_line("  Copyright (c) " + holder)
			out.store_line("  License: " + part.license)
	out.store_line("\nCOMPONENT LICENSE TEXTS")
	var licenses := Engine.get_license_info()
	for key in licenses:
		out.store_line("\n---- " + key + " ----\n")
		out.store_line(licenses[key].strip_edges())
	out.close()
	print("NOTICES | ",components.size()," components | ",licenses.size()," licenses")
	quit()
