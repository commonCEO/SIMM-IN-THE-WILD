extends RefCounted
## FIXTURE. Eight hand-made 12 by 12 maps. Each one shows one group of browser
## 0.6 cases. Levels and marks follow fixtures/terrain.gd. None of these is a
## slice of the real browser map.

const Terrain := preload("res://fixtures/terrain.gd")
const Policy := preload("res://step_policy.gd")

const ORDER := ["ledges", "second_rise", "walk_down", "targets", "water", "boat", "corner", "cave"]

const TITLE := {
	"et": {
		"ledges": "Astmed 1, 2, 3 ja 4 taset kõrgemal",
		"second_rise": "Teine tõus samas hüppes",
		"walk_down": "Kõnd ja laskumine",
		"targets": "Puu jalamil, põõsas astme peal",
		"water": "Vesi, hütt, puud ja kaardi serv",
		"boat": "Paat merel",
		"corner": "Diagonaal ja telgede järjekord",
		"cave": "Koobas: astmeid ei kontrollita",
	},
	"en": {
		"ledges": "Ledges 1, 2, 3 and 4 levels higher",
		"second_rise": "Second rise in one jump",
		"walk_down": "Walking and descent",
		"targets": "Tree at the foot, bush on top",
		"water": "Water, hut, trees and map edge",
		"boat": "Boat on the sea",
		"corner": "Diagonal and axis order",
		"cave": "Cave: levels are not checked",
	},
}

## Target labels as browser 0.6 shows them (src/i18n.js:144 and :147).
const LABEL := {
	"et": {"tree": "Raiu puud", "berries": "Korja marju"},
	"en": {"tree": "Chop tree", "berries": "Gather berries"},
}

const FREE_12 := [
	"............", "............", "............", "............",
	"............", "............", "............", "............",
	"............", "............", "............", "............",
]

const SPEC := {
	"ledges": {
		"levels": [
			"000000000000", "000001111111", "000001111111", "000000000000",
			"000002222222", "000002222222", "000000000000", "000003333333",
			"000003333333", "000000000000", "000004444444", "000004444444",
		],
		"marks": FREE_12,
		"start": Vector2(2.5, 6.5),
	},
	"second_rise": {
		"levels": [
			"000000000000", "000001222222", "000001222222", "000001222222",
			"000000000000", "000000000000", "000001233333", "000001233333",
			"000001233333", "000000000000", "000000000000", "000000000000",
		],
		"marks": FREE_12,
		"start": Vector2(2.5, 2.5),
	},
	"walk_down": {
		"levels": [
			"222222000000", "222222000000", "222222000110", "222222000110",
			"222222000110", "222222000110", "222222000110", "222222000110",
			"233222000110", "233222000110", "222222000000", "222222000000",
		],
		"marks": FREE_12,
		"start": Vector2(3.5, 4.5),
	},
	"targets": {
		"levels": [
			"000000011111", "000000011111", "000000011111", "000000011111",
			"000000011111", "000000011111", "000000011111", "000000011111",
			"000000011111", "000000011111", "000000011111", "000000011111",
		],
		"marks": [
			"............", "............", "............", "......t.....",
			"............", "............", "............", "............",
			".......b....", "............", "............", "............",
		],
		"start": Vector2(3.5, 5.5),
	},
	"water": {
		"levels": [
			"000000000000", "000000000000", "000000001100", "000000001100",
			"000000000000", "000000000000", "000000000000", "000000000000",
			"000000000000", "000000000000", "000000000000", "000000000000",
		],
		"marks": [
			"............", "............", "........##..", "........##..",
			"...www......", "...www......", "...www......", "...www......",
			"........tt..", "............", "............", "............",
		],
		"start": Vector2(1.5, 1.5),
	},
	"boat": {
		"levels": [
			"000000000011", "000000000011", "000000000011", "000000000011",
			"000000000000", "000000000000", "000000000000", "000000000000",
			"000000000000", "000000000000", "000000000000", "000000000000",
		],
		"marks": [
			"sssssss.....", "sssssss.....", "sssssss.....", "sssssss.....",
			"sssssss.....", "sssssss.....", "sssssss.....", "sssssss.....",
			"sssssss.....", "sssssss..w..", "sssssss..w..", "sssssss.....",
		],
		"start": Vector2(3.5, 5.5),
		"boat": true,
	},
	"corner": {
		"levels": [
			"000000000000", "000000000000", "000000010000", "001000000000",
			"000000000010", "000000000100", "000000001000", "000000010000",
			"000000100000", "000001000000", "000010000000", "000000000000",
		],
		"marks": FREE_12,
		"start": Vector2(2.5, 2.5),
	},
	"cave": {
		"levels": [
			"000000000000", "000000000000", "000000000000", "000000000000",
			"000000000000", "000000000000", "000000000000", "000000000000",
			"000000000000", "000000000000", "000000000000", "000000000000",
		],
		"marks": [
			"......#.....", "......#.....", "......#.....", "...##.#.....",
			"...##.#.....", "............", "............", ".......##...",
			".......##...", "............", "............", "............",
		],
		"start": Vector2(1.5, 1.5),
		"place": "cave",
	},
}


static func terrain(id: String) -> RefCounted:
	var s: Dictionary = SPEC[id]
	return Terrain.new(s.levels, s.marks)


static func body(id: String) -> Dictionary:
	var s: Dictionary = SPEC[id]
	return Policy.new_body(s.start, s.get("place", Policy.OUTSIDE), s.get("boat", false))
