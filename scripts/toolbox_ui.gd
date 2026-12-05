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
const FRONT_H := 96.0  # the painted drawer front along the top of every picture

var main  # the game: tools, inventory, held, INSTRUMENTS, SUPPLIES
var drawers := {}
var drawer := ""  # the open drawer, or "" for the closed stack
var message := ""
var _view: Control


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


## Opens a drawer by name (used by the tests); "" shuts it.
func open_drawer(name: String) -> void:
	drawer = name
	message = ""
	_rebuild()


func _name(id: String) -> String:
	if main.SUPPLIES.has(id):
		return String(main.SUPPLIES[id].name)
	return String(Work.TOOLS.get(id, id))


func _is_tool(id: String) -> bool:
	return not main.SUPPLIES.has(id) or main.SUPPLIES[id].get("tool", false)


func owned(id: String) -> bool:
	return main.tools.has(id) if _is_tool(id) else int(main.inventory.get(id, 0)) > 0


func _rebuild() -> void:
	if not is_inside_tree():
		return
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
		_build_open(area)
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


## The closed toolbox: the four drawer fronts stacked, each one a button.
func _build_closed(area: Vector2) -> void:
	_heading("THE HANGAR TOOLBOX", area)
	var w := minf(area.x - 120.0, 880.0)
	var h := w * FRONT_H / PIC.x
	h = minf(h, (area.y - 150.0) / 4.0 - 14.0)
	w = h * PIC.x / FRONT_H
	var left := (area.x - w) / 2.0
	var top := 70.0 + maxf(0.0, (area.y - 150.0 - 4.0 * (h + 14.0)) / 2.0)
	for i in ORDER.size():
		var name: String = ORDER[i]
		var tex := load("res://textures/toolbox/%s.png" % name) as Texture2D
		var front := AtlasTexture.new()
		front.atlas = tex
		front.region = Rect2(0, 0, PIC.x, FRONT_H)
		var pic := TextureRect.new()
		pic.texture = front
		pic.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		pic.stretch_mode = TextureRect.STRETCH_SCALE
		pic.position = Vector2(left, top + i * (h + 14.0))
		pic.size = Vector2(w, h)
		pic.mouse_filter = Control.MOUSE_FILTER_IGNORE
		_view.add_child(pic)
		var b := _hotspot(Rect2(pic.position, pic.size))
		b.tooltip_text = String(drawers[name].title)
		b.pressed.connect(open_drawer.bind(name))
		_view.add_child(b)
	_footer("Click a drawer to pull it open.", area)


## One drawer, pulled out: the picture with a button over every tool.
func _build_open(area: Vector2) -> void:
	_heading(String(drawers[drawer].title), area)
	var s := minf((area.x - 60.0) / PIC.x, (area.y - 150.0) / PIC.y)
	var origin := Vector2((area.x - PIC.x * s) / 2.0, 62.0)
	var pic := TextureRect.new()
	pic.texture = load("res://textures/toolbox/%s.png" % drawer)
	pic.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	pic.stretch_mode = TextureRect.STRETCH_SCALE
	pic.position = origin
	pic.size = PIC * s
	pic.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_view.add_child(pic)
	for r in drawers[drawer].rects:
		var id: String = r[0]
		var rect := Rect2(origin + Vector2(r[1], r[2]) * s, Vector2(r[3], r[4]) * s)
		var have := owned(id)
		if not have:
			var dim := ColorRect.new()  # not owned: greyed out
			dim.color = Color(0.1, 0.11, 0.13, 0.58)
			dim.position = rect.position
			dim.size = rect.size
			dim.mouse_filter = Control.MOUSE_FILTER_IGNORE
			_view.add_child(dim)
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


func _footer(text: String, area: Vector2, left := 40.0) -> void:
	var l := Style.label(text, "title", Style.SIZE_MD, 700)
	l.add_theme_color_override("font_color", Catalog.CREAM)
	l.position = Vector2(left, area.y - 46)
	l.size = Vector2(area.x - left - 40, 36)
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_view.add_child(l)


func _tag(rect: Rect2, text: String, bg: Color, fg: Color) -> void:
	var l := Style.label(text, "title", Style.SIZE_SM, 800)
	l.add_theme_color_override("font_color", fg)
	var p := PanelContainer.new()
	p.add_theme_stylebox_override("panel", Catalog._flat(bg, 4))
	p.add_child(l)
	p.position = Vector2(rect.end.x - 56, rect.end.y - 24)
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
