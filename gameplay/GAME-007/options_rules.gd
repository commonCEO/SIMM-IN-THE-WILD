## GAME-007 second slice: the pause menu, the language picker and the options
## (zoom, sound, fullscreen, help) of browser 0.6.
##
## A portable copy of what 0.6 does with them:
## - the language read at load and setLanguage (src/i18n.js:523-529) and
##   changeLanguage (src/game.js:22-23); the title's English and Eesti buttons and
##   the language list (game.js:25, :289);
## - the zoom read at load (game.js:11), setZoom (:12) with the view size of
##   resize (:872-873), the zoom keys (:532), the wheel (:537), the HUD buttons
##   (:538), R3 with the right stick (:573) and the pause menu's three buttons
##   (:290);
## - the sound button and the volume slider (:128-129, src/audio.js setVolume),
##   the fullscreen button (:130);
## - the pause menu (:290), the help page (:310), the menu headings and hints
##   (:287-288, :338), the menu moves (:173-188), closeModal (:132),
##   activateMenu (:189), changeTab (:58);
## - the input dispatch of readPad (:542-575) and of the keydown listener
##   (:526-532): which press calls what, in which state.
## Texts are 0.6's own, in Estonian and in English as src/i18n.js gives them.
##
## One object per page load. The caller gives what localStorage holds; then
## feeds pad frames (held buttons, axes, the frame time in ms), keys, wheel
## steps, clicks and the volume; view() reads the screen and the store. The
## game actions this slice does not own (interact, the bag, building, tools,
## Nups' command, the camera) are recorded in events by the names 0.6 uses;
## with actions_run on, openMain opens the bag as 0.6 does.
extends RefCounted

const TitleScreen := preload("res://title_rules.gd")

# Constants as 0.6 writes them, made by division so the doubles are exact.
const ZOOM_MIN := 55.0 / 100.0         # game.js:11-12
const ZOOM_MAX := 150.0 / 100.0
const ZOOM_DEFAULT := 85.0 / 100.0
const ZOOM_STEP := 1.0 / 10.0          # :532, :538, :290
const WHEEL_STEP := 75.0 / 1000.0      # :537
const STICK_RATE := 6.0 / 10.0         # :573, zoom per second at full stick
const PAD_DT_MAX := 5.0 / 100.0        # :543
const STICK_DEAD := 25.0 / 100.0       # :573 and the menu scroll at :551
const MENU_STICK := 40.0 / 100.0       # :554
const MOVE_STICK := 18.0 / 100.0       # :574
const AIM_STICK := 2.0 / 10.0          # :573
const MENU_FIRST_REPEAT_MS := 260.0    # :556
const MENU_REPEAT_MS := 85.0           # :557
const MENU_SCROLL := 110.0             # :556, a d-pad step in a menu with no buttons
const STICK_SCROLL := 12.0             # :551, per frame at full stick
const VOLUME_DEFAULT := 80             # index.html

const PAD_A := 0
const PAD_B := 1
const PAD_X := 2
const PAD_Y := 3
const PAD_LB := 4
const PAD_RB := 5
const PAD_LT := 6
const PAD_RT := 7
const PAD_VIEW := 8
const PAD_MENU := 9
const PAD_R3 := 11
const PAD_UP := 12
const PAD_DOWN := 13
const PAD_LEFT := 14
const PAD_RIGHT := 15

const PAUSE_BUTTONS := ["resumeGame", "pauseSkills", "pauseHelp", "pauseNew", "pauseJournal", "pauseLanguage", "pauseZoomOut", "pauseZoomIn", "pauseZoomReset"]
const LANGUAGE_BUTTONS := ["en", "et"]
const NEWGAME_BUTTONS := ["cancelNewGame", "confirmNewGame"]
const MAIN_TABS := ["bag", "journal", "craft", "build", "skills", "map"]      # game.js:51
const WORKBENCH_KINDS := ["craft", "build", "fire", "furnace"]               # game.js:221
const MODELLED_MENUS := ["pause", "language", "help", "newgame"]

## Texts of this slice in each language: src/index.html run through tr() and the
## tr() strings of game.js:23, :128, :130, :287-290, :310, :338 and :545-546.
const TEXT := {
	"et": {
		"hud_zoom_out": "\u2212",
		"hud_zoom_in": "+",
		"label_zoom_out": "V\u00e4henda suumi",
		"label_zoom_in": "Suurenda suumi",
		"label_volume": "Helitugevus",
		"volume_text": "Heli ",
		"audio_on": "\u266b Heli sees",
		"audio_off": "\u266b Heli v\u00e4ljas",
		"hud_fullscreen": "\u26f6 T\u00e4isekraan",
		"hud_help": "? Abi",
		"hud_language": "EN / ET",
		"label_language": "Keel",
		"hud_pause": "\u2630 Paus",
		"label_close": "Sulge",
		"status_keyboard": "KLAVIATUUR + HIIR",
		"status_pad": "XBOX \u00b7 VIEW KOTT \u00b7 Y EHITA \u00b7 RT T\u00d6\u00d6RIIST",
		"audio_failed": "Brauser ei saanud heli k\u00e4ivitada.",
		"fullscreen_failed": "Kasuta brauseri t\u00e4isekraani klahvi F11.",
		"pause_eyebrow": "V\u00d5TA HETK ENDALE",
		"pause_title": "Seiklus ootab sind",
		"language_eyebrow": "Keele valik",
		"language_title": "Vali m\u00e4ngu keel",
		"help_eyebrow": "V\u00c4IKE SPIKKER",
		"help_title": "Seiklus algab siit",
		"pause_notes": [
			"M\u00e4ng on pausil ja sinu seiklus salvestatud.",
			"Hiirerullik v\u00f5i hoia R3 ja liiguta paremat kangi \u00fcles/alla.",
		],
		"language_notes": [
			"Tekstid ja subtiitrid kasutavad valitud keelt. Tulevane r\u00e4\u00e4gitud dialoog on inglise keeles.",
		],
		"help_notes": [
			"Liikumine \u00b7 WASD / vasak kang \u00b7 A / E suhtle v\u00f5i h\u00fcppa \u00b7 F h\u00fcppa \u00b7 Z / V p\u00f6\u00f6ra kaamerat.",
			"Suum \u00b7 Hiirerullik v\u00f5i hoia R3 ja liiguta paremat kangi \u00fcles/alla. Suumi nupud on ka HUD-is ja pausimen\u00fc\u00fcs.",
			"Men\u00fc\u00fc \u00b7 I / View \u00b7 LB / RB vaheta vahelehte \u00b7 vasak kang / D-pad vali \u00b7 A / Enter kinnita \u00b7 B / Esc tagasi. Parem kang kerib.",
			"T\u00f6\u00f6riistad \u00b7 LB / RB vali \u00b7 RT / Space / hiir kasuta. Vibu laeb hoides ja laseb vabastades. Sihtm\u00e4rk ilmub ainult laadimisel.",
			"Kodu \u00b7 Vii materjalid Bronkingsile laagris. Bronkings ehitab ja uuendab sinu kodu. T\u00f6\u00f6 kestab kolm m\u00e4ngup\u00e4eva. Valmis kodu on laagrist edelas. Sees ootavad voodi ja hoiukast; suuremas kodus ka trepp.",
			"Sisustus \u00b7 B / Y avab ehitamise. Parem kang / ristnupud valivad ruudu. A paigaldab. B l\u00f5petab. Laud, kast, peenar ja lambid j\u00e4\u00e4vad vabalt paigutatavaks.",
			"Seljakott \u00b7 Vali ese, siis vali tegevus. Joo vett / S\u00f6\u00f6 / Kasuta on eraldi tegevused maha panemisest.",
			"Maailm \u00b7 Vihje: Karjon tunneb koopaid. D\u017eungel l\u00f5unas, lumem\u00e4ed kirdes, k\u00f5rb idas, meri kaugel idas. Vulkaan asub kagus. Enne purset hoiatab kraater; h\u00f5\u00f5guv laava p\u00f5letab.",
			"Koopad \u00b7 Vajad kirkat ja t\u00f5rvikut. Uuri \u00fchendatud saale, otsi maaki ning leia kaugest saalist kristall. V\u00e4ljap\u00e4\u00e4s on valguskaare juures.",
		],
		"button_resumeGame": "J\u00e4tka seiklust",
		"button_pauseSkills": "\u2726 Minu oskused",
		"button_pauseHelp": "? Kuidas m\u00e4ngida",
		"button_pauseNew": "Uus m\u00e4ng",
		"button_pauseJournal": "\u2691 Seiklusp\u00e4evik",
		"button_pauseLanguage": "English / Eesti",
		"button_pauseZoomOut": "\u2212 Suum",
		"button_pauseZoomIn": "+ Suum",
		"button_pauseZoomReset": "Vaikesuum",
		"button_en": "English",
		"button_et": "Eesti",
		"hint_select": "Vasak kang / ristnupud: vali \u00b7 A: kinnita \u00b7 B: tagasi",
		"hint_scroll": "Parem kang / hiireratas: keri \u00b7 B: tagasi",
		"hint_tabs": "LB/RB v\u00f5i [ / ]: vaheleht \u00b7 A: kinnita \u00b7 B: tagasi",
		"hint_skills": "Vasak kang / ristnupud: vali \u00b7 A: \u00f5pi \u00b7 LB/RB: vaheleht \u00b7 B: tagasi",
		"hint_workbench": "Kang / ristnupud \u00b7 Vali   A \u00b7 Valmista v\u00f5i ehita   LT/RT \u00b7 Kategooria   LB/RB \u00b7 Vaheleht   B \u00b7 Tagasi",
	},
	"en": {
		"hud_zoom_out": "\u2212",
		"hud_zoom_in": "+",
		"label_zoom_out": "Zoom out",
		"label_zoom_in": "Zoom in",
		"label_volume": "Volume",
		"volume_text": "Sound ",
		"audio_on": "\u266b Sound on",
		"audio_off": "\u266b Sound off",
		"hud_fullscreen": "\u26f6 Fullscreen",
		"hud_help": "? Help",
		"hud_language": "EN / ET",
		"label_language": "Language",
		"hud_pause": "\u2630 Pause",
		"label_close": "Close",
		"status_keyboard": "KEYBOARD + MOUSE",
		"status_pad": "XBOX \u00b7 VIEW BAG \u00b7 Y BUILD \u00b7 RT TOOL",
		"audio_failed": "The browser could not start audio.",
		"fullscreen_failed": "Press F11 for browser fullscreen.",
		"pause_eyebrow": "TAKE A MOMENT",
		"pause_title": "Your adventure awaits",
		"language_eyebrow": "Language selection",
		"language_title": "Choose game language",
		"help_eyebrow": "A LITTLE HELP",
		"help_title": "Your adventure starts here",
		"pause_notes": [
			"The game is paused and your adventure is saved.",
			"Mouse wheel, or hold R3 and move the right stick up/down.",
		],
		"language_notes": [
			"Text and subtitles use your selected language. Future spoken dialogue will be in English.",
		],
		"help_notes": [
			"Liikumine \u00b7 WASD / left stick \u00b7 A / E interact or jump \u00b7 F jump \u00b7 Z / V rotate camera.",
			"Zoom \u00b7 Mouse wheel, or hold R3 and move the right stick up/down. Zoom buttons are also available on the HUD and in the pause menu.",
			"Menu \u00b7 I / View \u00b7 LB / RB change tab \u00b7 left stick / D-pad select \u00b7 A / Enter confirm \u00b7 B / Esc back. The right stick scrolls.",
			"Tools \u00b7 LB / RB select \u00b7 RT / Space / mouse use. Hold to charge the bow, release to fire. The aiming marker appears only while charging.",
			"Home \u00b7 Bring the materials to Bronkings at camp. Bronkings builds and upgrades your home. Construction takes three game days. Your home is southwest of camp. It includes a bed and chest; upgraded homes also have stairs.",
			"Furniture \u00b7 B / Y opens building. Right stick / D-pad selects a tile. A places. B finishes. Tables, chests, garden beds and lamps can be placed freely.",
			"Seljakott \u00b7 Select an item, then choose an action. Drink water / Eat / Use are separate actions from dropping an item.",
			"World \u00b7 Hint: Karjon knows the caves. Jungle south, snowy mountains northeast, desert east, sea far east. The volcano lies southeast. The crater warns you before an eruption; glowing lava burns.",
			"Dungeons \u00b7 Bring a pickaxe and torch. Explore connected rooms, mine ore and find the crystal in a distant chamber. A ring of light marks the exit.",
		],
		"button_resumeGame": "Continue adventure",
		"button_pauseSkills": "\u2726 My skills",
		"button_pauseHelp": "? How to play",
		"button_pauseNew": "New game",
		"button_pauseJournal": "\u2691 Adventure journal",
		"button_pauseLanguage": "English / Eesti",
		"button_pauseZoomOut": "\u2212 Zoom",
		"button_pauseZoomIn": "+ Zoom",
		"button_pauseZoomReset": "Default zoom",
		"button_en": "English",
		"button_et": "Eesti",
		"hint_select": "Left stick / D-pad: select \u00b7 A: confirm \u00b7 B: back",
		"hint_scroll": "Right stick / mouse wheel: scroll \u00b7 B: back",
		"hint_tabs": "LB/RB or [ / ]: tab \u00b7 A: confirm \u00b7 B: back",
		"hint_skills": "Left stick / D-pad: select \u00b7 A: learn \u00b7 LB/RB: tab \u00b7 B: back",
		"hint_workbench": "Stick / D-pad \u00b7 Select   A \u00b7 Craft or build   LT/RT \u00b7 Category   LB/RB \u00b7 Tab   B \u00b7 Back",
	},
}

# ---------- The language, i18n.js:523-529 ----------

## The language read at load: what localStorage holds under 'simm-language' if it
## is exactly "et" or "en", else English. A storage that throws reads as English.
static func read_language(stored) -> String:
	if stored is String and (stored == "et" or stored == "en"):
		return stored
	return "en"


## setLanguage(value): "et" for exactly "et", English for anything else. The
## result is also what is stored.
static func set_language_value(value) -> String:
	return "et" if (value is String and value == "et") else "en"


# ---------- The zoom, game.js:11-12 ----------

## The zoom read at load: Number(localStorage.getItem('simm-zoom')) if it is from
## 0.55 to 1.5, else 0.85. A missing value is Number(null), which is 0.
static func read_zoom(stored) -> float:
	var z := js_number(stored)
	if not is_nan(z) and z >= ZOOM_MIN and z <= ZOOM_MAX:
		return z
	return ZOOM_DEFAULT


## setZoom's hold: Math.max(.55, Math.min(1.5, value)).
static func clamp_zoom(value: float) -> float:
	if is_nan(value):
		return NAN
	return maxf(ZOOM_MIN, minf(ZOOM_MAX, value))


## The HUD text: Math.round(zoom * 100) + '%'.
static func zoom_text(zoom: float) -> String:
	return str(int(floor(zoom * 100.0 + 0.5))) + "%"


## resize (:872-873): the canvas scale is (height >= 1400 ? 3 : 2) * zoom and
## the view in world pixels is the canvas size over that scale.
static func view_size(canvas_width: float, canvas_height: float, zoom: float) -> Dictionary:
	var scale := (3.0 if canvas_height >= 1400.0 else 2.0) * zoom
	return {"width": maxf(1.0, canvas_width / scale), "height": maxf(1.0, canvas_height / scale), "zoom": scale}


## The hint line under a menu (game.js:338).
static func hint_key(kind: String) -> String:
	if kind in WORKBENCH_KINDS:
		return "hint_workbench"
	if kind == "skills":
		return "hint_skills"
	if kind == "help" or kind == "journal":
		return "hint_scroll"
	if kind in MAIN_TABS:
		return "hint_tabs"
	return "hint_select"


# ---------- The menu moves, game.js:173-188 ----------

## The button a d-pad press moves to: of the buttons ahead in that direction
## (centre more than 2 px ahead), the one with the least distance ahead plus 2.8
## times the distance to the side; none ahead keeps the focus. rects are
## [left, top, width, height] in screen pixels. The skill tree's own vertical
## rule (:175-180) is GAME-004C's and is not here.
static func move_menu(rects: Array, index: int, dx: int, dy: int) -> int:
	if rects.is_empty():
		return index
	var a: Array = rects[index]
	var ax := float(a[0]) + float(a[2]) / 2.0
	var ay := float(a[1]) + float(a[3]) / 2.0
	var best := -1
	var score := INF
	for i in rects.size():
		if i == index:
			continue
		var b: Array = rects[i]
		var vx := (float(b[0]) + float(b[2]) / 2.0) - ax
		var vy := (float(b[1]) + float(b[3]) / 2.0) - ay
		var forward := dx * vx + dy * vy
		var side := absf(vy if dx != 0 else vx)
		if forward <= 2.0:
			continue
		var value := forward + side * 2.8
		if value < score:
			best = i
			score = value
	return best if best >= 0 else index


# ---------- JavaScript number text ----------
# 0.6 stores the zoom as String(cameraZoom) and reads it back with Number().
# Godot's own float text is not JavaScript's, and its text-to-float parse can
# miss by one bit for 16- and 17-digit numbers, so both are done here exactly
# with decimal digit lists.

## Number(text) for a string (or null, which is 0), as ECMAScript's
## StringToNumber: white space trimmed, "" is 0, Infinity, 0x / 0o / 0b
## integers, decimals with an exponent; anything else is NaN.
static func js_number(text) -> float:
	if text == null:
		return 0.0
	if not (text is String):
		return NAN
	var s := _js_trim(text)
	if s == "":
		return 0.0
	if s == "Infinity" or s == "+Infinity":
		return INF
	if s == "-Infinity":
		return -INF
	if s.length() > 2 and s[0] == "0" and "xXoObB".contains(s[1]):
		var radix := 16 if "xX".contains(s[1]) else (8 if "oO".contains(s[1]) else 2)
		var value := 0.0
		for c in s.substr(2):
			var d := "0123456789abcdef".find(c.to_lower())
			if d < 0 or d >= radix:
				return NAN
			value = value * radix + d
		return value
	var re := RegEx.create_from_string("^([+-]?)(\\d*)(?:\\.(\\d*))?(?:[eE]([+-]?\\d+))?$")
	var m := re.search(s)
	if m == null:
		return NAN
	var int_part := m.get_string(2)
	var frac_part := m.get_string(3)
	if int_part == "" and frac_part == "":
		return NAN
	var negative := m.get_string(1) == "-"
	var exp10 := int(m.get_string(4)) if m.get_string(4) != "" else 0
	var digits := (int_part + frac_part).lstrip("0")
	var value := 0.0
	if digits != "":
		value = _decimal_to_double(digits, exp10 - frac_part.length())
	return -value if negative else value


## String(x) for a finite number, as JavaScript prints it: the shortest digits
## that read back as x, nearest to x when there are several; no exponent from
## 1e-6 to below 1e21.
static func js_number_text(x: float) -> String:
	if is_nan(x):
		return "NaN"
	if is_inf(x):
		return "Infinity" if x > 0 else "-Infinity"
	if x == 0.0:
		return "0"
	if x < 0.0:
		return "-" + js_number_text(-x)
	var sd := _shortest_digits(x)
	var digits: String = sd[0]
	var n: int = sd[1]           # x = 0.digits * 10^n
	var k := digits.length()
	if k <= n and n <= 21:
		return digits + "0".repeat(n - k)
	if 0 < n and n <= 21:
		return digits.substr(0, n) + "." + digits.substr(n)
	if -6 < n and n <= 0:
		return "0." + "0".repeat(-n) + digits
	var e := n - 1
	var mant := digits[0] + ("." + digits.substr(1) if k > 1 else "")
	return mant + "e" + ("+" if e >= 0 else "-") + str(absi(e))


static func _js_trim(s: String) -> String:
	var ws := [0x09, 0x0A, 0x0B, 0x0C, 0x0D, 0x20, 0xA0, 0x1680, 0x2028, 0x2029, 0x202F, 0x205F, 0x3000, 0xFEFF]
	for c in range(0x2000, 0x200B):
		ws.append(c)
	var a := 0
	var b := s.length()
	while a < b and s.unicode_at(a) in ws:
		a += 1
	while b > a and s.unicode_at(b - 1) in ws:
		b -= 1
	return s.substr(a, b - a)


static func _bits(x: float) -> int:
	var b := PackedByteArray()
	b.resize(8)
	b.encode_double(0, x)
	return b.decode_s64(0)


static func _from_bits(bits: int) -> float:
	var b := PackedByteArray()
	b.resize(8)
	b.encode_s64(0, bits)
	return b.decode_double(0)


# A non-negative decimal as a digit list (most significant first) and an
# exponent: value = digits * 10^exp.
static func _mul_small(digits: PackedByteArray, f: int) -> PackedByteArray:
	var out := PackedByteArray()
	out.resize(digits.size())
	var carry := 0
	for i in range(digits.size() - 1, -1, -1):
		var v := digits[i] * f + carry
		out[i] = v % 10
		carry = v / 10
	while carry > 0:
		out.insert(0, carry % 10)
		carry /= 10
	return out


static func _int_digits(v: int) -> PackedByteArray:
	var out := PackedByteArray()
	if v == 0:
		out.append(0)
	while v > 0:
		out.insert(0, v % 10)
		v /= 10
	return out


## The exact decimal of m * 2^e2 (m >= 0) as [digits, exp10].
static func _exact_decimal(m: int, e2: int) -> Array:
	var d := _int_digits(m)
	if e2 >= 0:
		for i in e2:
			d = _mul_small(d, 2)
		return [d, 0]
	for i in -e2:
		d = _mul_small(d, 5)
	return [d, e2]


## Compares two decimals [digits, exp10]: -1, 0 or 1.
static func _cmp_decimal(a: Array, b: Array) -> int:
	var ad: PackedByteArray = a[0]
	var bd: PackedByteArray = b[0]
	var ae: int = a[1]
	var be: int = b[1]
	# strip leading zeros
	var ai := 0
	while ai < ad.size() - 1 and ad[ai] == 0:
		ai += 1
	var bi := 0
	while bi < bd.size() - 1 and bd[bi] == 0:
		bi += 1
	var a_zero := ad.size() == 0 or (ai == ad.size() - 1 and ad[ai] == 0)
	var b_zero := bd.size() == 0 or (bi == bd.size() - 1 and bd[bi] == 0)
	if a_zero or b_zero:
		return 0 if a_zero and b_zero else (-1 if a_zero else 1)
	# magnitude: number of digits before the point
	var amag := (ad.size() - ai) + ae
	var bmag := (bd.size() - bi) + be
	if amag != bmag:
		return -1 if amag < bmag else 1
	var n := maxi(ad.size() - ai, bd.size() - bi)
	for k in n:
		var x := ad[ai + k] if ai + k < ad.size() else 0
		var y := bd[bi + k] if bi + k < bd.size() else 0
		if x != y:
			return -1 if x < y else 1
	return 0


## [low, high, inclusive] bounds of the decimals that round to the positive
## double x (round half to even).
static func _round_interval(x: float) -> Array:
	var bits := _bits(x)
	var exp := (bits >> 52) & 0x7FF
	var frac := bits & ((1 << 52) - 1)
	var m := frac | (1 << 52) if exp != 0 else frac
	var e2 := (exp - 1075) if exp != 0 else -1074
	# x = m * 2^e2; the neighbours' midpoints are (2m -/+ 1) * 2^(e2 - 1),
	# except at a power of two where the gap below is half as wide.
	var low: Array
	if frac == 0 and exp > 1:
		low = _exact_decimal(4 * m - 1, e2 - 2)
	else:
		low = _exact_decimal(2 * m - 1, e2 - 1)
	var high := _exact_decimal(2 * m + 1, e2 - 1)
	return [low, high, m % 2 == 0]


static func _in_interval(d: Array, iv: Array) -> bool:
	var lo := _cmp_decimal(d, iv[0])
	var hi := _cmp_decimal(d, iv[1])
	if iv[2]:
		return lo >= 0 and hi <= 0
	return lo > 0 and hi < 0


## The double nearest to digits * 10^exp10 (digits a string with no leading zeros).
static func _decimal_to_double(digits: String, exp10: int) -> float:
	var target := [PackedByteArray(), exp10]
	for c in digits:
		target[0].append(int(c))
	var guess := ("0." + digits + "e" + str(exp10 + digits.length())).to_float()
	if guess == 0.0 or is_inf(guess):
		return guess
	var bits := _bits(guess)
	for delta in [0, 1, -1, 2, -2]:
		var c := _from_bits(bits + delta)
		if _in_interval(target, _round_interval(c)):
			return c
	return guess


## The shortest digits of positive x, nearest to x among them: [digits, n] with
## x close to 0.digits * 10^n. At each length only the two decimals next to x
## (cut and cut plus one) can lie in the interval that rounds to x.
static func _shortest_digits(x: float) -> Array:
	var bits := _bits(x)
	var exp := (bits >> 52) & 0x7FF
	var frac := bits & ((1 << 52) - 1)
	var m := frac | (1 << 52) if exp != 0 else frac
	var e2 := (exp - 1075) if exp != 0 else -1074
	var exact := _exact_decimal(m, e2)
	var d: PackedByteArray = exact[0]
	var start := 0
	while start < d.size() - 1 and d[start] == 0:
		start += 1
	d = d.slice(start)
	var n: int = d.size() + int(exact[1])
	var iv := _round_interval(x)
	for p in range(1, d.size() + 1):
		var cut := d.slice(0, p)
		var rest_zero := true
		for i in range(p, d.size()):
			if d[i] != 0:
				rest_zero = false
				break
		if rest_zero:
			return [_digit_text(cut), n]
		var up := _bump(cut)
		var up_n := n
		if up.size() > p:
			up.resize(p)
			up_n += 1
		var cut_in := _in_interval([cut, n - p], iv)
		var up_in := _in_interval([up, up_n - p], iv)
		if cut_in and up_in:
			# the nearer one: the digits after the cut against one half
			var half := PackedByteArray([5])
			half.resize(d.size() - p)
			var against := _cmp_decimal([d.slice(p), 0], [half, 0])
			if against < 0 or (against == 0 and cut[p - 1] % 2 == 0):
				return [_digit_text(cut), n]
			return [_digit_text(up), up_n]
		if cut_in:
			return [_digit_text(cut), n]
		if up_in:
			return [_digit_text(up), up_n]
	return [_digit_text(d), n]


static func _digit_text(d: PackedByteArray) -> String:
	var s := ""
	for v in d:
		s += str(v)
	s = s.rstrip("0")
	return s if s != "" else "0"


static func _bump(head: PackedByteArray) -> PackedByteArray:
	var c := head.duplicate()
	var i := c.size() - 1
	while i >= 0:
		if c[i] == 9:
			c[i] = 0
			i -= 1
		else:
			c[i] += 1
			return c
	c.insert(0, 1)
	return c


# ---------- One page load ----------

var canvas_width := 1280.0
var canvas_height := 720.0
var stored := {}               # localStorage: "simm-language", "simm-zoom", "simm-save-v1" (true when a save is there)
var storage_throws := false
var lang := "en"
var zoom := ZOOM_DEFAULT
var assets_ready := true
var save_found := false
var started := false
var paused := false
var death := false
var build_type = null
var menu_kind := ""
var menu_buttons: Array = []   # ids of the open menu's buttons, [] when 0.6 has none or they are not modelled
var menu_index := 0
var menu_direction := ""
var menu_repeat_at := 0.0
var menu_rects := {}           # kind -> [[left, top, width, height], ...] from the caller, for the moves
var scroll := 0.0              # the open menu's content scroll, for the help page
var scroll_max := {}           # kind -> the content's scroll height less its box, from the caller
var focus := "BODY"
var input_mode := "mouse"
var keys := {}
var pad_previous := {}
var pad_read_at := 0.0
var audio_on := false
var audio_pressed := false
var audio_available := true    # a browser with an AudioContext that starts
var audio_volume := float(VOLUME_DEFAULT) / 100.0
var volume := VOLUME_DEFAULT
var fullscreen := false
var fullscreen_fails := false
var tool_is_bow := false
var whale_playing := false     # the whale menu's game is running (whaleGame.status 'playing'); fourth slice
var whale_held := false        # 0.6's whaleHeld; fourth slice
var actions_run := true        # false: game actions are only recorded, as in browser_options.mjs
var events: Array = []


func _init(stored_values: Dictionary = {}, width := 1280.0, height := 720.0) -> void:
	canvas_width = width
	canvas_height = height
	stored = stored_values.duplicate()
	load_page()


## What a page load reads: the language, the zoom and whether a save is there.
## Nothing is written.
func load_page() -> void:
	lang = "en" if storage_throws else read_language(stored.get("simm-language"))
	zoom = ZOOM_DEFAULT if storage_throws else read_zoom(stored.get("simm-zoom"))
	save_found = bool(stored.get("simm-save-v1", false))
	started = false
	paused = false
	death = false
	build_type = null
	menu_kind = ""
	menu_buttons = []
	menu_index = 0
	menu_direction = ""
	menu_repeat_at = 0.0
	focus = "BODY"
	keys = {}
	pad_previous = {}
	audio_on = false
	audio_pressed = false
	audio_volume = float(VOLUME_DEFAULT) / 100.0
	volume = VOLUME_DEFAULT
	fullscreen = false


## A reload: 0.6 saves on pagehide (:535), so the next load finds a save.
func reload() -> void:
	stored["simm-save-v1"] = true
	load_page()


func t(key: String) -> String:
	return TEXT[lang][key]


# ---------- What the screen shows ----------

func view() -> Dictionary:
	var size := view_size(canvas_width, canvas_height, zoom)
	var v := {
		"language": lang, "html_lang": lang, "started": started, "paused": paused,
		"menu": menu_kind if menu_kind != "" else null, "death": death, "build": build_type,
		"zoom": zoom, "zoom_text": zoom_text(zoom), "canvas_zoom": js_number_text(zoom), "viewport": size,
		"stored_language": stored.get("simm-language"), "stored_zoom": stored.get("simm-zoom"), "stored_save": bool(stored.get("simm-save-v1", false)),
		"hud": {
			"zoomOut": t("hud_zoom_out"), "zoomValue": zoom_text(zoom), "zoomIn": t("hud_zoom_in"),
			"audioButton": t("audio_on") if audio_pressed else t("audio_off"),
			"fullscreenButton": t("hud_fullscreen"), "helpButton": t("hud_help"), "languageButton": t("hud_language"),
			"pauseButton": t("hud_pause"), "controllerStatus": t("status_pad"),
		},
		"aria": {"zoomOut": t("label_zoom_out"), "zoomIn": t("label_zoom_in"), "volume": t("label_volume"),
			"languageButton": t("label_language"), "closeModal": t("label_close"), "audio_pressed": "true" if audio_pressed else "false"},
		"title_lang": [["en", "English", "true" if lang == "en" else "false"], ["et", "Eesti", "true" if lang == "et" else "false"]],
		"volume": str(volume), "audio_volume": audio_volume, "fullscreen": fullscreen,
		"start_text": TitleScreen.TEXT[lang]["continue" if save_found else "start"],
		"intro": TitleScreen.TEXT[lang]["intro_found" if save_found else "intro"],
		"load_status": TitleScreen.TEXT[lang]["ready"],
		"pad_focused": null, "modal": null,
	}
	if menu_kind != "":
		var m := {"hint": t(hint_key(menu_kind)), "tabs_hidden": not (menu_kind in MAIN_TABS)}
		if menu_kind in MODELLED_MENUS:
			m["eyebrow"] = t(menu_kind + "_eyebrow") if menu_kind != "newgame" else TitleScreen.TEXT[lang]["newgame_eyebrow"]
			m["title"] = t(menu_kind + "_title") if menu_kind != "newgame" else TitleScreen.TEXT[lang]["newgame_title"]
			var buttons := []
			for id in menu_buttons:
				var label: String
				if menu_kind == "newgame":
					label = TitleScreen.TEXT[lang][id]
				else:
					label = t("button_" + id)
				buttons.append([id, label, ("true" if id == lang else "false") if menu_kind == "language" else null])
			m["buttons"] = buttons
			# The new game question's own text is slice 1's (title_rules.gd) and is not repeated here.
			m["notes"] = TEXT[lang][menu_kind + "_notes"] if TEXT[lang].has(menu_kind + "_notes") else []
			m["scroll"] = scroll
		v["modal"] = m
		# The pad focus mark sits on a menu button; a menu with none (help) has no mark.
		v["pad_focused"] = menu_buttons[menu_index] if not menu_buttons.is_empty() else null
	return v


# ---------- Zoom ----------

func set_zoom(value: float) -> void:
	zoom = clamp_zoom(value)
	stored["simm-zoom"] = js_number_text(zoom)
	events.append(["set_zoom", zoom])


# ---------- Menus ----------

func open_modal(kind: String) -> void:
	if death:
		return
	paused = true
	keys = {}
	menu_kind = kind
	menu_direction = ""
	menu_repeat_at = 0.0
	scroll = 0.0
	events.append(["openModal", kind])
	match kind:
		"pause":
			menu_buttons = PAUSE_BUTTONS.duplicate()
			stored["simm-save-v1"] = true      # the pause menu saves (:290)
		"language":
			menu_buttons = LANGUAGE_BUTTONS.duplicate()
		"newgame":
			menu_buttons = NEWGAME_BUTTONS.duplicate()
		_:
			menu_buttons = []
	# None of these buttons has a data-key, so a menu opens on its first button (:338).
	menu_index = 0
	focus = menu_buttons[0] if not menu_buttons.is_empty() else "closeModal"


func close_modal() -> void:
	paused = false
	menu_kind = ""
	menu_buttons = []
	menu_direction = ""
	focus = "game"


func change_tab(direction: int) -> void:
	if not (menu_kind in MAIN_TABS):
		return
	open_modal(MAIN_TABS[(MAIN_TABS.find(menu_kind) + direction + 6) % 6])


func move_menu_focus(dx: int, dy: int) -> void:
	events.append(["moveMenu", dx, dy])
	if menu_buttons.is_empty():
		return
	var rects: Array = menu_rects.get(menu_kind, [])
	if rects.size() != menu_buttons.size():
		return
	menu_index = move_menu(rects, menu_index, dx, dy)
	focus = menu_buttons[menu_index]


func scroll_content(panel: String, delta: float) -> void:
	events.append(["scroll", panel, delta])
	if panel == "modalContent":
		scroll = clampf(scroll + delta, 0.0, float(scroll_max.get(menu_kind, 0.0)))


func activate_menu() -> void:
	events.append(["activateMenu"])
	if not actions_run:
		return
	if menu_buttons.is_empty():
		if focus == "closeModal":
			close_modal()
		return
	press_button(menu_buttons[menu_index])


## A click (or A) on one of this slice's menu buttons.
func press_button(id: String) -> void:
	match id:
		"resumeGame", "cancelNewGame":
			close_modal()
		"pauseSkills":
			open_modal("skills")
		"pauseHelp":
			open_modal("help")
		"pauseNew":
			open_modal("newgame")
		"pauseJournal":
			open_modal("journal")
		"pauseLanguage":
			open_modal("language")
		"pauseZoomOut":
			set_zoom(zoom - ZOOM_STEP)
		"pauseZoomIn":
			set_zoom(zoom + ZOOM_STEP)
		"pauseZoomReset":
			set_zoom(ZOOM_DEFAULT)
		"en", "et":
			change_language(id)
		"confirmNewGame":
			events.append(["startNewGame"])


# ---------- The language, game.js:23 ----------

func change_language(value) -> void:
	lang = set_language_value(value)
	if not storage_throws:
		stored["simm-language"] = lang
	events.append(["applyStaticLanguage"])
	events.append(["refresh"])
	# questTrackerCache='' and targetLock=null: the journal tracker and the
	# locked target are worked out again in the new language.
	if menu_kind != "":
		open_modal(menu_kind)
	events.append(["updateHUD"])
	events.append(["draw"])


# ---------- Sound and fullscreen, game.js:128-130 ----------

## The sound button. toggleAudio flips sound on and off where the browser has
## an AudioContext; a browser without one leaves it off; one that fails to start
## shows the toast and leaves the button as it was.
func click_audio(fails := false) -> void:
	if fails:
		events.append(["toast", t("audio_failed")])
		return
	audio_on = (not audio_on) if audio_available else false
	audio_volume = clampf(float(volume) / 100.0, 0.0, 1.0)
	events.append(["setVolume", float(volume) / 100.0])
	audio_pressed = audio_on


func set_volume(value: int) -> void:
	volume = value
	audio_volume = clampf(float(value) / 100.0, 0.0, 1.0)
	events.append(["setVolume", float(value) / 100.0])


func click_fullscreen() -> void:
	events.append(["exit_fullscreen" if fullscreen else "request_fullscreen"])
	if fullscreen_fails:
		events.append(["toast", t("fullscreen_failed")])
		return
	fullscreen = not fullscreen


# ---------- Clicks ----------

func click(selector: String) -> void:
	match selector:
		".language-choices [data-language=\"et\"]":
			focus = "et"
			change_language("et")
		".language-choices [data-language=\"en\"]":
			focus = "en"
			change_language("en")
		"#modalContent [data-language=\"en\"]":
			change_language("en")
		"#modalContent [data-language=\"et\"]":
			change_language("et")
		"#zoomIn":
			focus = "zoomIn"            # a clicked button keeps the focus
			set_zoom(zoom + ZOOM_STEP)
		"#zoomOut":
			focus = "zoomOut"
			set_zoom(zoom - ZOOM_STEP)
		"#helpButton":
			open_modal("help")
		"#languageButton":
			open_modal("language")
		"#pauseButton":
			open_modal("pause")
		"#closeModal":
			close_modal()
		"#audioButton":
			focus = "audioButton"
			click_audio()
		"#fullscreenButton":
			focus = "fullscreenButton"
			click_fullscreen()
		_:
			if selector.begins_with("#") and selector.substr(1) in PAUSE_BUTTONS:
				press_button(selector.substr(1))
			else:
				push_error("click: not modelled: " + selector)


## The wheel over the game canvas (:537).
func wheel(delta_y: float) -> bool:
	if not started or paused or death:
		return false
	set_zoom(zoom - signf(delta_y) * WHEEL_STEP)
	return true


## start() (:125) returns at once until the art has loaded.
func start() -> void:
	events.append(["start"])
	if not assets_ready:
		return
	started = true
	focus = "game"


# ---------- The keyboard, game.js:526-532 ----------

## Returns whether 0.6 calls preventDefault.
func key(code: String, repeat := false, modifier := false) -> bool:
	if modifier:
		return false
	var prevented := code in ["Space", "ArrowUp", "ArrowDown", "ArrowLeft", "ArrowRight", "Escape"]
	if repeat:
		return prevented
	keys[code] = true
	if paused:
		if menu_kind in WORKBENCH_KINDS and code in ["PageUp", "PageDown"]:
			events.append(["changeRecipeFilter", -1 if code == "PageUp" else 1])
			return prevented
		# :529, fourth slice: Space during the whale game holds the marker and does nothing else.
		if menu_kind == "whale" and whale_playing and code == "Space":
			whale_held = true
			return true
		if code == "BracketLeft":
			change_tab(-1)
			return prevented
		if code == "BracketRight" or code == "Tab":
			change_tab(1)
			return true
		if code == "Escape":
			close_modal()
		elif code in ["ArrowDown", "KeyS"]:
			move_menu_focus(0, 1)
		elif code in ["ArrowUp", "KeyW"]:
			move_menu_focus(0, -1)
		elif code in ["ArrowLeft", "KeyA"]:
			move_menu_focus(-1, 0)
		elif code in ["ArrowRight", "KeyD"]:
			move_menu_focus(1, 0)
		elif code == "Enter" or code == "Space":
			prevented = true
			activate_menu()
		return prevented
	if code == "Escape":
		if build_type != null:
			build_type = null
		elif started:
			open_modal("pause")
		return prevented
	if not started:
		if code == "Enter" and focus not in ["en", "et", "startButton", "newGameButton"]:
			start()
		return prevented
	if death:
		return prevented
	if code.begins_with("Digit") and code.length() == 6 and "123456".contains(code[5]):
		events.append(["selectTool", int(code[5]) - 1])
		return prevented
	match code:
		"Equal", "NumpadAdd":
			set_zoom(zoom + ZOOM_STEP)
		"Minus", "NumpadSubtract":
			set_zoom(zoom - ZOOM_STEP)
		"KeyE":
			events.append(["interact"])
		"Space":
			events.append(["beginAction"])
		"KeyR":
			events.append(["eat"])
		"KeyC", "KeyK", "KeyI", "KeyJ":
			_open_main()
		"KeyB":
			open_modal("build")
		"KeyT":
			events.append(["alienCommand"])
		"KeyZ":
			events.append(["rotateCamera", -1])
		"KeyV":
			events.append(["rotateCamera", 1])
		"KeyF":
			events.append(["jump"])
		"KeyQ":
			events.append(["rotateBuild"])
	return prevented


func _open_main() -> void:
	events.append(["openMain"])
	if actions_run:
		open_modal("bag")


# ---------- The pad, game.js:542-575 ----------

## One readPad call: the held buttons, the axes [lx, ly, rx, ry] and the frame
## time in ms. Returns {x, y, aimed}.
func pad_frame(down: Array, axes: Array, now_ms: float) -> Dictionary:
	var dt := minf(PAD_DT_MAX, (now_ms - pad_read_at) / 1000.0)
	pad_read_at = now_ms
	var held := {}
	for i in down:
		held[int(i)] = true
	var pressed := func(i: int) -> bool: return held.has(i) and not pad_previous.get(i, false)
	var released := func(i: int) -> bool: return not held.has(i) and pad_previous.get(i, false)
	var lx := float(axes[0])
	var ly := float(axes[1])
	var rx := float(axes[2])
	var ry := float(axes[3])
	if not assets_ready:
		pad_previous = held
		return {"x": 0.0, "y": 0.0}
	if paused:
		# :550, fourth slice: in any menu the marker is held while RT or Space is down.
		whale_held = held.has(PAD_RT) or bool(keys.get("Space", false))
		if pressed.call(PAD_B) or pressed.call(PAD_MENU):
			close_modal()
		else:
			if absf(ry) > STICK_DEAD:
				var panel := "modalDetail" if menu_kind == "skills" else ("recipeDetail" if menu_kind in WORKBENCH_KINDS else "modalContent")
				scroll_content(panel, ry * STICK_SCROLL)
			var dir := Vector2i.ZERO
			var has_dir := true
			if held.has(PAD_UP):
				dir = Vector2i(0, -1)
			elif held.has(PAD_DOWN):
				dir = Vector2i(0, 1)
			elif held.has(PAD_LEFT):
				dir = Vector2i(-1, 0)
			elif held.has(PAD_RIGHT):
				dir = Vector2i(1, 0)
			elif maxf(absf(lx), absf(ly)) > MENU_STICK:
				dir = Vector2i(0, int(signf(ly))) if absf(ly) >= absf(lx) else Vector2i(int(signf(lx)), 0)
			else:
				has_dir = false
			var key_text := ("%d,%d" % [dir.x, dir.y]) if has_dir else ""
			if has_dir and key_text != menu_direction:
				_menu_step(dir)
				menu_repeat_at = now_ms + MENU_FIRST_REPEAT_MS
			elif has_dir and now_ms >= menu_repeat_at:
				_menu_step(dir)
				menu_repeat_at = now_ms + MENU_REPEAT_MS
			menu_direction = key_text
			if not has_dir:
				menu_repeat_at = 0.0
			if pressed.call(PAD_A):
				input_mode = "pad"
				# :561, fourth slice: A does not press a button during the whale game.
				if not (menu_kind == "whale" and whale_playing):
					activate_menu()
			if menu_kind in WORKBENCH_KINDS:
				if pressed.call(PAD_LT):
					events.append(["changeRecipeFilter", -1])
				if pressed.call(PAD_RT):
					events.append(["changeRecipeFilter", 1])
			if menu_kind == "chest" and pressed.call(PAD_X):
				events.append(["transferFocusedStack"])
			if pressed.call(PAD_LB):
				change_tab(-1)
			if pressed.call(PAD_RB):
				change_tab(1)
	elif not started:
		if pressed.call(PAD_A):
			start()
		if pressed.call(PAD_Y):
			if save_found:
				open_modal("newgame")
			else:
				events.append(["startNewGame"])
	elif not death:
		if build_type != null:
			var d = null
			if held.has(PAD_UP):
				d = [0, -1]
			elif held.has(PAD_DOWN):
				d = [0, 1]
			elif held.has(PAD_LEFT):
				d = [-1, 0]
			elif held.has(PAD_RIGHT):
				d = [1, 0]
			elif maxf(absf(rx), absf(ry)) > 0.5:
				d = [int(signf(rx)), 0] if absf(rx) > absf(ry) else [0, int(signf(ry))]
			# The build cursor's repeat (280 ms, then 140 ms) is GAME-005C's; a first press moves once.
			if d != null:
				events.append(["moveBuildCursor", d[0], d[1]])
			if pressed.call(PAD_A) or pressed.call(PAD_RT):
				input_mode = "pad"
				events.append(["interact"])
		elif pressed.call(PAD_A):
			events.append(["interact"])
		if pressed.call(PAD_X):
			if build_type != null:
				events.append(["rotateBuild"])
			else:
				events.append(["beginAction"])
				if tool_is_bow:
					events.append(["endAction"])
		if pressed.call(PAD_Y):
			input_mode = "pad"
			open_modal("build")
		if pressed.call(PAD_VIEW):
			input_mode = "pad"
			_open_main()
		if pressed.call(PAD_MENU):
			open_modal("pause")
		if build_type == null:
			if pressed.call(PAD_UP):
				_open_main()
			if pressed.call(PAD_LEFT):
				events.append(["rotateCamera", -1])
			if pressed.call(PAD_RIGHT):
				events.append(["rotateCamera", 1])
		if pressed.call(PAD_B):
			if build_type != null:
				build_type = null
			else:
				events.append(["alienCommand"])
		if pressed.call(PAD_LB):
			events.append(["cycleTool", -1])
		if pressed.call(PAD_RB):
			events.append(["cycleTool", 1])
		if pressed.call(PAD_LT):
			events.append(["eat"])
		if pressed.call(PAD_RT) and build_type == null:
			events.append(["beginAction"])
		if released.call(PAD_RT) and build_type == null:
			events.append(["endAction"])
	pad_previous = held
	# R3 with the right stick zooms in every state but a menu or building: also on
	# the title screen and while Simm is down.
	var zooming: bool = held.has(PAD_R3) and not paused and build_type == null
	if zooming and absf(ry) > STICK_DEAD:
		set_zoom(zoom - ry * STICK_RATE * dt)
	var aimed: bool = not zooming and js_hypot(rx, ry) > AIM_STICK
	if absf(lx) > MOVE_STICK or absf(ly) > MOVE_STICK:
		input_mode = "pad"
		if build_type != null:
			events.append(["ensureBuildCursor"])
	return {"x": lx if absf(lx) > MOVE_STICK else 0.0, "y": ly if absf(ly) > MOVE_STICK else 0.0, "aimed": aimed}


## Math.hypot as V8 works it out: the sum of the squares over the largest, with
## Kahan compensation. Godot's Vector2 is single precision, and (0, 0.2) would
## come out above 0.2 there.
static func js_hypot(a: float, b: float) -> float:
	var m := maxf(absf(a), absf(b))
	if m == 0.0:
		return 0.0
	var sum := 0.0
	var compensation := 0.0
	for v in [absf(a), absf(b)]:
		var r: float = v / m
		var summand := r * r - compensation
		var preliminary := sum + summand
		compensation = (preliminary - sum) - summand
		sum = preliminary
	return sqrt(sum) * m


func _menu_step(dir: Vector2i) -> void:
	if menu_buttons.is_empty() and dir.y != 0 and not _has_unmodelled_buttons():
		scroll_content("modalContent", dir.y * MENU_SCROLL)
	else:
		move_menu_focus(dir.x, dir.y)


## Menus of other owners (the bag, skills, crafting) have buttons in 0.6 that
## this module does not list; a d-pad step there is a move, not a scroll.
var unmodelled_have_buttons := true
func _has_unmodelled_buttons() -> bool:
	return unmodelled_have_buttons and not (menu_kind in MODELLED_MENUS)
