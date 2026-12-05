extends Control
## The hangar toolbox: four painted drawers. Click a drawer to pull it open, then click a tool.
## An instrument goes in your hand (click it again to put it back); anything else says whether you
## have it. Pictures are textures/toolbox/drawer_*.png and the clickable rectangles come from
## data/toolbox_drawers.json, both written by tools/draw_toolbox_drawers.py.

signal close_requested

const Catalog := preload("res://scripts/catalog.gd")
const Work := preload("res://scripts/work.gd")
const ORDER := ["drawer_hand_tools", "drawer_wrenches", "drawer_test_instruments", "drawer_shop_supplies"]
const PIC := Vector2(1000, 600)
const CHEST_PX := 1024.0  # the chest texture is square; these are its drawer fronts in its own pixels
const CHEST_FACE_X := 28.0
const CHEST_TOP := 100.0
const CHEST_H := 198.0
const CHEST_GAP := 14.0
const SLIDE_TIME := 0.38  # seconds for a drawer to slide out or back in

var main  # the game: tools, inventory, held, INSTRUMENTS, SUPPLIES
var drawers := {}
var drawer := ""  # the open drawer, or "" for the closed stack
var message := ""
var _view: Control
var _tween: Tween


func setup(game) -> void:
	main = game
	drawers = JSON.parse_string(FileAccess.get_file_as_string("res://data/toolbox_drawers.json"))


func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_STOP
	var backdrop := ColorRect.new()
	backdrop.color = Catalog.BACKDROP
	backdrop.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(backdrop)
	resized.connect(_rebuild)
	_rebuild()


## Opens a drawer by name ("" shuts it). With `animate` the drawer slides out of the chest, or back in.
func open_drawer(name: String, animate := true) -> void:
	message = ""
	if name == "" and drawer != "" and animate:
		_slide_in()
		return
	drawer = name
	_rebuild(animate and name != "")


func _name(id: String) -> String:
	if main.SUPPLIES.has(id):
		return String(main.SUPPLIES[id].name)
	return String(Work.TOOLS.get(id, id))


func _is_tool(id: String) -> bool:
	return not main.SUPPLIES.has(id) or main.SUPPLIES[id].get("tool", false)


func owned(id: String) -> bool:
	return main.tools.has(id) if _is_tool(id) else int(main.inventory.get(id, 0)) > 0


func _rebuild(animate := false) -> void:
	if not is_inside_tree():
		return
	if is_instance_valid(_tween):
		_tween.kill()
	if is_instance_valid(_view):
		_view.queue_free()
	_view = Control.new()
	_view.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_view.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_view)
	var area := size if size.x >= 1 and size.y >= 1 else get_viewport_rect().size
	if drawer == "":
		_build_closed(area)
	else:
		_build_open(area, animate)
	Style.scale_text(_view)


func _heading(text: String, area: Vector2) -> void:
	var h := Style.label(text, "title", Style.SIZE_LG + 6, 800)
	h.add_theme_color_override("font_color", Catalog.CREAM)
	h.position = Vector2(40, 18)
	_view.add_child(h)
	var close := Button.new()
	close.text = "CLOSE (ESC)"
	close.focus_mode = Control.FOCUS_NONE
	Catalog._style_button(close, Catalog.INK, Catalog.CREAM, 20)
	close.custom_minimum_size = Vector2(150, 40)
	close.position = Vector2(area.x - 190, 14)
	close.pressed.connect(func(): close_requested.emit())
	_view.add_child(close)


## Where the chest picture sits on screen: a square, centred under the heading.
func _chest_rect(area: Vector2) -> Rect2:
	var side := maxf(120.0, minf(area.y - 140.0, area.x - 80.0))
	return Rect2(Vector2((area.x - side) / 2.0, 62.0), Vector2(side, side))


## One drawer front on the chest, in screen pixels.
func _front_rect(chest: Rect2, i: int) -> Rect2:
	var k := chest.size.x / CHEST_PX
	return Rect2(chest.position + Vector2(CHEST_FACE_X, CHEST_TOP + i * (CHEST_H + CHEST_GAP)) * k, Vector2(CHEST_PX - 2.0 * CHEST_FACE_X, CHEST_H) * k)


func _chest_picture(chest: Rect2) -> TextureRect:
	var pic := TextureRect.new()
	pic.texture = load("res://textures/toolbox/toolbox_drawers_texture.png")
	pic.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	pic.stretch_mode = TextureRect.STRETCH_SCALE
	pic.position = chest.position
	pic.size = chest.size
	pic.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return pic


## The closed toolbox: the chest, with a button over each of the four drawer fronts.
func _build_closed(area: Vector2) -> void:
	_heading("THE HANGAR TOOLBOX", area)
	var chest := _chest_rect(area)
	_view.add_child(_chest_picture(chest))
	for i in ORDER.size():
		var b := _hotspot(_front_rect(chest, i))
		b.tooltip_text = String(drawers[ORDER[i]].title)
		b.pressed.connect(open_drawer.bind(ORDER[i]))
		_view.add_child(b)
	_footer("Click a drawer to pull it open.", area)


## The drawer's picture, placed full-size.
func _drawer_rect(area: Vector2) -> Rect2:
	var s := minf((area.x - 60.0) / PIC.x, (area.y - 150.0) / PIC.y)
	return Rect2(Vector2((area.x - PIC.x * s) / 2.0, 62.0), PIC * s)


## Where a drawer's picture starts from (and goes back to): its own front, same width, on the chest.
func _drawer_home(area: Vector2) -> Rect2:
	var front := _front_rect(_chest_rect(area), ORDER.find(drawer))
	var k := front.size.x / PIC.x
	return Rect2(front.position, PIC * k)


func _drawer_picture() -> TextureRect:
	var pic := TextureRect.new()
	pic.texture = load("res://textures/toolbox/%s.png" % drawer)
	pic.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	pic.stretch_mode = TextureRect.STRETCH_SCALE
	pic.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return pic


## One drawer, pulled out: the picture with a button over every tool. With `animate` it first slides
## out of its slot in the chest (the chest fades back as the drawer comes toward you).
func _build_open(area: Vector2, animate: bool) -> void:
	_heading(String(drawers[drawer].title), area)
	var chest_pic := _chest_picture(_chest_rect(area))
	_view.add_child(chest_pic)
	var final := _drawer_rect(area)
	var pic := _drawer_picture()
	_view.add_child(pic)
	if animate:
		var home := _drawer_home(area)
		pic.position = home.position
		pic.size = home.size
		pic.modulate.a = 0.0
		chest_pic.modulate.a = 1.0
		_tween = create_tween().set_parallel(true).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_OUT)
		_tween.tween_property(pic, "position", final.position, SLIDE_TIME)
		_tween.tween_property(pic, "size", final.size, SLIDE_TIME)
		_tween.tween_property(pic, "modulate:a", 1.0, SLIDE_TIME * 0.5)
		_tween.tween_property(chest_pic, "modulate:a", 0.0, SLIDE_TIME)
		_tween.chain().tween_callback(_open_ready.bind(area))
	else:
		pic.position = final.position
		pic.size = final.size
		chest_pic.modulate.a = 0.0
		_open_ready(area)


## The tool buttons, tags and the way back: added once the drawer has finished sliding.
func _open_ready(area: Vector2) -> void:
	if drawer == "" or not is_instance_valid(_view):
		return
	var rect0 := _drawer_rect(area)
	var s := rect0.size.x / PIC.x
	var origin := rect0.position
	for r in drawers[drawer].rects:
		var id: String = r[0]
		var rect := Rect2(origin + Vector2(r[1], r[2]) * s, Vector2(r[3], r[4]) * s)
		var have := owned(id)
		if not have and _is_tool(id):
			_tag(rect, "NOT OWNED", Color("8A2A22"), Catalog.CREAM, 92.0)
		if main.held == id:
			var ring := Panel.new()
			ring.position = rect.position - Vector2(3, 3)
			ring.size = rect.size + Vector2(6, 6)
			ring.mouse_filter = Control.MOUSE_FILTER_IGNORE
			var sb := Catalog._flat(Color(0, 0, 0, 0), 6)
			sb.set_border_width_all(4)
			sb.border_color = Catalog.MUSTARD
			ring.add_theme_stylebox_override("panel", sb)
			_view.add_child(ring)
			_tag(rect, "IN HAND", Catalog.MUSTARD, Catalog.INK)
		elif not _is_tool(id):
			_tag(rect, "x%d" % int(main.inventory.get(id, 0)), Catalog.CREAM if have else Color("C9A59C"), Catalog.INK)
		var b := _hotspot(rect)
		b.pressed.connect(_click.bind(id))
		_view.add_child(b)
	var back := Button.new()
	back.text = "BACK TO DRAWERS"
	back.focus_mode = Control.FOCUS_NONE
	Catalog._style_button(back, Catalog.INK, Catalog.CREAM, 20)
	back.custom_minimum_size = Vector2(210, 40)
	back.position = Vector2(40, area.y - 52)
	back.pressed.connect(open_drawer.bind(""))
	_view.add_child(back)
	_footer(message if message != "" else "Click a tool. An instrument goes in your hand; click it again to put it back.", area, 270.0)
	Style.scale_text(_view)


## Slides the open drawer back into the chest, then shows the closed chest.
func _slide_in() -> void:
	var area := size if size.x >= 1 and size.y >= 1 else get_viewport_rect().size
	if is_instance_valid(_tween):
		_tween.kill()
	if is_instance_valid(_view):
		_view.queue_free()
	_view = Control.new()
	_view.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_view.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_view)
	_heading(String(drawers[drawer].title), area)
	var chest_pic := _chest_picture(_chest_rect(area))
	chest_pic.modulate.a = 0.0
	_view.add_child(chest_pic)
	var pic := _drawer_picture()
	var final := _drawer_rect(area)
	pic.position = final.position
	pic.size = final.size
	_view.add_child(pic)
	var home := _drawer_home(area)
	_tween = create_tween().set_parallel(true).set_trans(Tween.TRANS_CUBIC).set_ease(Tween.EASE_IN)
	_tween.tween_property(pic, "position", home.position, SLIDE_TIME)
	_tween.tween_property(pic, "size", home.size, SLIDE_TIME)
	_tween.tween_property(pic, "modulate:a", 0.0, SLIDE_TIME)
	_tween.tween_property(chest_pic, "modulate:a", 1.0, SLIDE_TIME)
	_tween.chain().tween_callback(func():
		drawer = ""
		_rebuild())


func _footer(text: String, area: Vector2, left := 40.0) -> void:
	var l := Style.label(text, "title", Style.SIZE_MD, 700)
	l.add_theme_color_override("font_color", Catalog.CREAM)
	l.position = Vector2(left, area.y - 46)
	l.size = Vector2(area.x - left - 40, 36)
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_view.add_child(l)


func _tag(rect: Rect2, text: String, bg: Color, fg: Color, width := 56.0) -> void:
	var l := Style.label(text, "title", Style.SIZE_SM, 800)
	l.add_theme_color_override("font_color", fg)
	var p := PanelContainer.new()
	p.add_theme_stylebox_override("panel", Catalog._flat(bg, 4))
	p.add_child(l)
	p.position = Vector2(rect.end.x - width, rect.end.y - 24)
	p.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_view.add_child(p)


## A see-through button over a tool or a drawer front; it lights a mustard outline when the mouse is on it.
func _hotspot(rect: Rect2) -> Button:
	var b := Button.new()
	b.flat = true
	b.focus_mode = Control.FOCUS_NONE
	b.position = rect.position
	b.size = rect.size
	b.mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND
	var none := StyleBoxEmpty.new()
	var lit := Catalog._flat(Color(1, 1, 1, 0.06), 6)
	lit.set_border_width_all(3)
	lit.border_color = Catalog.MUSTARD
	b.add_theme_stylebox_override("normal", none)
	b.add_theme_stylebox_override("focus", none)
	b.add_theme_stylebox_override("hover", lit)
	b.add_theme_stylebox_override("pressed", lit)
	return b


func _click(id: String) -> void:
	var nm := _name(id)
	if id in main.INSTRUMENTS:
		if not main.tools.has(id):
			message = "%s: not in the box. Buy one at a parts counter, or order it at the hangar parts table." % nm
		elif main.held == id:
			main._take_in_hand("")
			message = "Put the %s back." % nm.to_lower()
		else:
			main._take_in_hand(id)
			message = "You've got the %s in your hand. Its tests show up on the parts it fits." % nm.to_lower()
	elif _is_tool(id):
		message = ("%s: in your roll, ready for the work scenes." % nm) if main.tools.has(id) \
			else ("%s: not yours yet. Buy it at a parts counter, or order it at the hangar parts table." % nm)
	else:
		var n := int(main.inventory.get(id, 0))
		message = "%s: %d on the shelf." % [nm, n] if n > 0 else "%s: none left. Buy more at a parts counter, or order it at the hangar parts table." % nm
	_rebuild()
