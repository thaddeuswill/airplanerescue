extends Node
## Auto-update from GitHub Releases. On launch (installed builds only) it asks GitHub for the
## latest release of the game's repo; if its tag (v1.2.3) is newer than this build's
## application/config/version and it has a "*-setup.exe" (Windows) or "*-mac.zip" (macOS) attached,
## it offers to install it. Yes: download it into user://update/, then
##  - Windows: start the setup silently and quit.
##  - macOS: quit, and a small helper script swaps the .app for the new one and relaunches it.
## Saves are in user:// (AppData / Application Support), so an update never touches them.

signal available(version: String, notes: String)  # main shows the offer; call install() on yes

const LATEST := "https://api.github.com/repos/thaddeuswill/airplanerescue/releases/latest"
const ASSET_PREFIX := "https://github.com/thaddeuswill/airplanerescue/releases/download/"  # only ever run files from here

var setup_url := ""
var setup_name := ""
var _http: HTTPRequest


func check() -> void:
	if OS.has_feature("editor"):
		return  # running from the project, not an installed build
	_http = HTTPRequest.new()
	add_child(_http)
	_http.request_completed.connect(_on_latest)
	_http.request(LATEST, ["User-Agent: AirplaneRescue-updater", "Accept: application/vnd.github+json"])


func _on_latest(result: int, code: int, _headers: PackedStringArray, body: PackedByteArray) -> void:
	if result != HTTPRequest.RESULT_SUCCESS or code != 200:
		return  # offline, rate-limited or no releases yet: just play
	var data = JSON.parse_string(body.get_string_from_utf8())
	if not data is Dictionary:
		return
	var tag: String = str(data.get("tag_name", "")).trim_prefix("v")
	var mine: String = ProjectSettings.get_setting("application/config/version", "0.0.0")
	if not newer(tag, mine):
		return
	for a in data.get("assets", []):
		var url: String = str(a.get("browser_download_url", ""))
		if url.begins_with(ASSET_PREFIX) and url.ends_with(asset_suffix()):
			setup_url = url
			setup_name = str(a.get("name", "AirplaneRescue-setup.exe")).get_file()
			available.emit(tag, str(data.get("body", "")))
			return


static func asset_suffix() -> String:
	return "-mac.zip" if OS.get_name() == "macOS" else "-setup.exe"


## True if version a is newer than b ("1.10.0" > "1.9.3"). Missing parts count as 0.
static func newer(a: String, b: String) -> bool:
	var pa := a.split(".")
	var pb := b.split(".")
	for i in maxi(pa.size(), pb.size()):
		var x := int(pa[i]) if i < pa.size() else 0
		var y := int(pb[i]) if i < pb.size() else 0
		if x != y:
			return x > y
	return false


## Downloads the setup and hands over to it. done(ok, message) reports a failure (on success the game quits).
func install(done: Callable) -> void:
	DirAccess.make_dir_recursive_absolute("user://update")
	var path := ProjectSettings.globalize_path("user://update/" + setup_name)
	var dl := HTTPRequest.new()
	dl.download_file = path
	add_child(dl)
	dl.request_completed.connect(func(result, code, _h, _b):
		if result != HTTPRequest.RESULT_SUCCESS or code != 200 or not FileAccess.file_exists(path):
			done.call(false, "Download failed (%d). Try again later." % code)
			return
		if OS.get_name() == "macOS":
			var err := _swap_mac_app(path)  # quits the game on success
			if err != "":
				done.call(false, err)
			return
		# Silent install over this copy; the setup closes the game and relaunches it once itself.
		var pid := OS.create_process(path, ["/SILENT", "/SP-", "/CLOSEAPPLICATIONS"])
		if pid <= 0:
			done.call(false, "Couldn't start the installer.")
			return
		get_tree().quit())
	dl.request(setup_url, ["User-Agent: AirplaneRescue-updater"])


## macOS: the running .app can't replace itself, so hand a script the zip, quit, and let it swap
## the bundle once we've exited, then relaunch. Returns an error message (success quits the game).
func _swap_mac_app(zip_path: String) -> String:
	# .../Airplane Rescue.app/Contents/MacOS/<exe>  ->  .../Airplane Rescue.app
	var app := OS.get_executable_path().get_base_dir().get_base_dir().get_base_dir()
	if not app.ends_with(".app"):
		return "Not running from an app bundle, so it can't update itself."
	var dir := app.get_base_dir()
	var probe := dir.path_join(".ar_write_test")
	var f := FileAccess.open(probe, FileAccess.WRITE)
	if f == null:
		return "Can't write to %s. Move the game into Applications and try again." % dir
	f.close()
	DirAccess.remove_absolute(probe)
	var script := ProjectSettings.globalize_path("user://update/apply.sh")
	var sh := FileAccess.open(script, FileAccess.WRITE)
	if sh == null:
		return "Couldn't prepare the update."
	sh.store_string("""#!/bin/bash
# args: pid zip app
while kill -0 "$1" 2>/dev/null; do sleep 0.3; done
tmp="$(mktemp -d)"
if /usr/bin/ditto -x -k "$2" "$tmp" && [ -d "$tmp/Airplane Rescue.app" ]; then
  rm -rf "$3.old"
  mv "$3" "$3.old" && mv "$tmp/Airplane Rescue.app" "$3" && rm -rf "$3.old"
  xattr -dr com.apple.quarantine "$3" 2>/dev/null
fi
rm -rf "$tmp" "$2"
open "$3"
""")
	sh.close()
	var pid := OS.create_process("/bin/bash", [script, str(OS.get_process_id()), zip_path, app])
	if pid <= 0:
		return "Couldn't start the updater."
	get_tree().quit()
	return ""
