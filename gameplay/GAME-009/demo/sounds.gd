extends Node
# Short sounds made from numbers, so the folder needs no sound files. Pitches of making things, wood, stone, leaves and
# the melody come from browser 0.6 (src/audio.js). Nobody has listened to this version yet: it was made without speakers.
const RATE := 22050
const MELODY := [0, 7, 12, 7, 4, 7, 14, 12, 2, 9, 12, 9, 5, 9, 16, 14]      # half tones over 261.63 Hz, one every 0.85 s

var on := true:
	set(x):
		on = x
		if not on and _music: _music.stop()
		elif on and _music and not _music.playing: _music.play()
var _made := {}
var _voices: Array[AudioStreamPlayer] = []
var _next := 0
var _music: AudioStreamPlayer
var _rng := RandomNumberGenerator.new()


func _ready() -> void:
	_rng.seed = 3
	for i in 8:
		var p := AudioStreamPlayer.new()
		add_child(p)
		_voices.append(p)
	_music = AudioStreamPlayer.new()
	_music.volume_db = -17.0
	add_child(_music)
	if DisplayServer.get_name() == "headless": return
	_music.stream = _tune()
	if on: _music.play()


func play(id: String) -> void:
	if not on or DisplayServer.get_name() == "headless": return
	if not _made.has(id): _made[id] = _make(id)
	var p := _voices[_next]
	_next = (_next + 1) % _voices.size()
	p.stream = _made[id]
	p.pitch_scale = _rng.randf_range(0.95, 1.06) if id in ["step", "wood", "stone", "chop", "mine", "leaf", "swing"] else 1.0
	p.volume_db = {"step": -20.0, "tick": -16.0, "swing": -14.0}.get(id, -8.0)
	p.play()


func _make(id: String) -> AudioStreamWAV:
	# tones: [Hz, start, length, loudness]; noise: [cut Hz, start, length, loudness]
	var tones := []
	var noise := []
	match id:
		"step": noise = [[420, 0.0, 0.07, 0.5]]
		"tick": tones = [[880, 0.0, 0.05, 0.4]]
		"open": tones = [[440, 0.0, 0.09, 0.4], [660, 0.06, 0.12, 0.4]]
		"close": tones = [[660, 0.0, 0.08, 0.35], [440, 0.05, 0.10, 0.35]]
		"no": tones = [[196, 0.0, 0.12, 0.5], [165, 0.10, 0.16, 0.5]]
		"wood":
			tones = [[180, 0.0, 0.10, 0.6]]
			noise = [[650, 0.0, 0.09, 0.7]]
		"chop":
			tones = [[180, 0.0, 0.14, 0.7]]
			noise = [[650, 0.0, 0.14, 0.9]]
		"stone": tones = [[750, 0.0, 0.05, 0.5], [1140, 0.01, 0.05, 0.4]]
		"mine":
			tones = [[750, 0.0, 0.09, 0.6], [1140, 0.0, 0.07, 0.5]]
			noise = [[3000, 0.0, 0.05, 0.4]]
		"leaf":
			tones = [[520, 0.0, 0.07, 0.3]]
			noise = [[2500, 0.0, 0.10, 0.6]]
		"fall": noise = [[900, 0.0, 0.5, 0.35], [320, 0.72, 0.35, 1.0]]
		"crack": noise = [[1800, 0.0, 0.18, 0.8], [500, 0.05, 0.25, 0.8]]
		"swing": noise = [[1500, 0.0, 0.12, 0.35]]
		"craft": tones = [[440, 0.0, 0.14, 0.5], [554, 0.09, 0.14, 0.5], [660, 0.18, 0.22, 0.5]]
		"place":
			tones = [[220, 0.0, 0.10, 0.6]]
			noise = [[500, 0.0, 0.12, 0.7]]
		"lift": tones = [[330, 0.0, 0.09, 0.4], [494, 0.07, 0.12, 0.4]]
		"eat": noise = [[1400, 0.0, 0.07, 0.7], [1400, 0.13, 0.07, 0.6], [1400, 0.26, 0.07, 0.5]]
		"find": tones = [[784, 0.05, 0.12, 0.35], [1046, 0.14, 0.22, 0.35]]
		"level", "good": tones = [[523, 0.0, 0.18, 0.4], [659, 0.10, 0.18, 0.4], [784, 0.20, 0.18, 0.4], [1046, 0.30, 0.4, 0.4]]
		"star": tones = [[1046, 0.0, 0.3, 0.3], [784, 0.15, 0.3, 0.3], [659, 0.3, 0.3, 0.3], [523, 0.45, 0.5, 0.35]]
		"nups": tones = [[988, 0.0, 0.10, 0.35], [1318, 0.10, 0.10, 0.35], [1175, 0.20, 0.18, 0.35]]
		"purr": tones = [[1175, 0.0, 0.08, 0.25], [1318, 0.09, 0.08, 0.25], [1480, 0.18, 0.16, 0.25], [70, 0.0, 0.7, 0.3], [74, 0.0, 0.7, 0.3]]
		"sleep": tones = [[392, 0.0, 0.4, 0.3], [330, 0.25, 0.4, 0.3], [262, 0.5, 0.7, 0.3]]
		"warn": tones = [[392, 0.0, 0.16, 0.45], [494, 0.20, 0.16, 0.45], [587, 0.40, 0.30, 0.5]]
		"strike":
			tones = [[82, 0.0, 0.30, 0.8]]
			noise = [[380, 0.0, 0.30, 0.9]]
		"ouch": tones = [[330, 0.0, 0.12, 0.5], [247, 0.10, 0.20, 0.5]]
		"wake":
			tones = [[110, 0.0, 0.5, 0.6], [138, 0.35, 0.6, 0.6]]
			noise = [[260, 0.0, 0.7, 0.4]]
		"hello_leina": tones = [[587, 0.0, 0.09, 0.3], [740, 0.10, 0.12, 0.3]]
		"hello_bronkings": tones = [[220, 0.0, 0.10, 0.4], [262, 0.12, 0.14, 0.4]]
	return _mix(tones, noise)


func _mix(tones: Array, noise: Array) -> AudioStreamWAV:
	var long := 0.05
	for e in tones + noise: long = maxf(long, e[1] + e[2] * 2.2)
	var n := int(long * RATE)
	var x := PackedFloat32Array()
	x.resize(n)
	for e in tones:
		var from := int(e[1] * RATE)
		for i in range(from, n):
			var t := float(i - from) / RATE
			# 15 ms up, then dying away, as tone() in audio.js
			x[i] += e[3] * minf(1.0, t / 0.015) * exp(-t * 4.6 / e[2]) * (sin(TAU * e[0] * t) + 0.22 * sin(TAU * 2.0 * e[0] * t))
	for e in noise:
		var from := int(e[1] * RATE)
		var low := 0.0
		var k: float = 1.0 - exp(-TAU * e[0] / RATE)
		for i in range(from, n):
			var t := float(i - from) / RATE
			low += (_rng.randf_range(-1.0, 1.0) - low) * k
			x[i] += e[3] * low * minf(1.0, t / 0.004) * exp(-t * 4.6 / e[2]) * 1.6
	return _wav(x)


func _wav(x: PackedFloat32Array) -> AudioStreamWAV:
	var b := PackedByteArray()
	b.resize(x.size() * 2)
	for i in x.size(): b.encode_s16(i * 2, int(clampf(x[i] * 0.55, -1.0, 1.0) * 32000.0))
	var w := AudioStreamWAV.new()
	w.format = AudioStreamWAV.FORMAT_16_BITS
	w.mix_rate = RATE
	w.data = b
	return w


func _tune() -> AudioStreamWAV:
	# the melody of 0.6, once round, then it starts again
	var each := int(0.85 * RATE)
	var x := PackedFloat32Array()
	x.resize(each * MELODY.size())
	for j in MELODY.size():
		var f := 261.63 * pow(2.0, MELODY[j] / 12.0)
		for i in int(2.2 * RATE):
			var t := float(i) / RATE
			var q := (j * each + i) % x.size()
			x[q] += 0.5 * minf(1.0, t / 0.015) * exp(-t * 2.4) * (sin(TAU * f * t) + 0.18 * sin(TAU * 2.0 * f * t))
	var w := _wav(x)
	w.loop_mode = AudioStreamWAV.LOOP_FORWARD
	w.loop_end = x.size()
	return w
