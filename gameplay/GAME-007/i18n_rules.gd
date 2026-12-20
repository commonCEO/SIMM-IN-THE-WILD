## GAME-007 fifth slice: how browser 0.6 turns its Estonian texts into English
## (src/i18n.js:523-545), as rules a Godot port can run.
##
## 0.6 writes every text in Estonian and keeps one table of Estonian phrases with
## their English text (584 phrases, src/i18n.js:1-522). tr() returns the text
## unchanged in Estonian. In English it cuts the text at HTML tags, keeps every
## piece that starts with '<', and in the other pieces replaces each phrase of
## the table by its English text:
## - longer phrases are tried first (the keys sorted by length, longest first,
##   with the table's own order kept between keys of the same length);
## - a phrase only counts when the character before it and the character after
##   it are not letters (Unicode \p{L}); digits, '_', '-', spaces and signs are
##   not letters;
## - matching is case-sensitive and goes left to right; after a phrase the scan
##   goes on after it, so a replaced text is never read again.
## tr`...${x}...` (an array of pieces and arguments) first joins the pieces and
## the arguments as JavaScript would, then translates the whole text, so an
## argument that is a phrase is translated too. localizedData() gives each string
## field of a record a getter that runs tr() at each read; other fields are the
## same objects as in the source record.
##
## The table is data, not code here: Table.new(pairs) takes the [Estonian,
## English] pairs, in the table's order, as fixtures/browser_i18n.json records
## them from 0.6's own table in Node. The language store and setLanguage are in
## options_rules.gd (read_language, set_language_value). The cache in 0.6
## (translations, cleared past 1,500 texts) only saves time; results are the
## same with it, so it is not modelled.
##
## Plain GDScript on RefCounted; no scene, no autoload. Non-ASCII text is written
## as \u escapes.

const Options := preload("res://options_rules.gd")

## The cache size past which 0.6 clears its cache (i18n.js:536). No effect on
## results.
const CACHE_LIMIT := 1500

## The Estonian letters the golden file looks for in an English result.
const ESTONIAN_LETTERS := "\u00f5\u00e4\u00f6\u00fc\u0161\u017e\u00d5\u00c4\u00d6\u00dc\u0160\u017d"


class Table:
	extends RefCounted
	## Estonian phrase to English text.
	var english := {}
	## The keys in the table's order (Object.keys).
	var keys: Array = []
	## The keys longest first; keys of the same length keep the table's order.
	var order: Array = []
	## First character's code to the keys that start with it, in `order`.
	var by_first := {}
	var _letter := RegEx.new()
	var _letter_cache := {}
	var _words := RegEx.new()
	var _tags := RegEx.new()
	var _english_words := {}

	func _init(pairs: Array) -> void:
		_letter.compile("^\\p{L}$")
		_words.compile("\\p{L}+")
		_tags.compile("<[^>]*>")
		for p in pairs:
			var k: String = p[0]
			if not english.has(k):
				keys.append(k)
			english[k] = p[1]
		var dec: Array = []
		for i in keys.size():
			dec.append([utf16_length(keys[i]), i])
		dec.sort_custom(func(a, b): return a[0] > b[0] or (a[0] == b[0] and a[1] < b[1]))
		for d in dec:
			order.append(keys[d[1]])
		for k in order:
			if k == "":
				continue
			var c: int = k.unicode_at(0)
			if not by_first.has(c):
				by_first[c] = []
			by_first[c].append(k)
		for v in english.values():
			for m in _words.search_all(str(v)):
				_english_words[m.get_string().to_lower()] = true

	## A JavaScript string's length: code points above U+FFFF count twice.
	static func utf16_length(s: String) -> int:
		var n := s.length()
		for i in s.length():
			if s.unicode_at(i) > 0xFFFF:
				n += 1
		return n

	func is_letter(code: int) -> bool:
		if not _letter_cache.has(code):
			_letter_cache[code] = _letter.search(String.chr(code)) != null
		return _letter_cache[code]

	## The pieces of a text cut at tags, as source.split(/(<[^>]*>)/g): text,
	## tag, text, ..., text. A '<' with no '>' after it is not a tag.
	static func split_tags(s: String) -> PackedStringArray:
		var parts := PackedStringArray()
		var pos := 0
		while true:
			var a := s.find("<", pos)
			if a < 0:
				break
			var b := s.find(">", a)
			if b < 0:
				break
			parts.append(s.substr(pos, a - pos))
			parts.append(s.substr(a, b - a + 1))
			pos = b + 1
		parts.append(s.substr(pos))
		return parts

	## One piece with no tags: each phrase of the table replaced by its English
	## text, as part.replace(phrasePattern, key => english[key]).
	func replace_phrases(text: String) -> String:
		var n := text.length()
		var out := PackedStringArray()
		var plain := 0
		var i := 0
		while i < n:
			var c := text.unicode_at(i)
			var hit := ""
			if by_first.has(c) and (i == 0 or not is_letter(text.unicode_at(i - 1))):
				for k in by_first[c]:
					var kl: int = k.length()
					if i + kl <= n and text.substr(i, kl) == k and (i + kl == n or not is_letter(text.unicode_at(i + kl))):
						hit = k
						break
			if hit == "":
				i += 1
				continue
			out.append(text.substr(plain, i - plain))
			out.append(str(english[hit]))
			i += hit.length()
			plain = i
		out.append(text.substr(plain))
		return "".join(out)

	## A whole text in English: tags and every piece that starts with '<' kept.
	func translate(source: String) -> String:
		var out := PackedStringArray()
		for part in split_tags(source):
			out.append(part if part.begins_with("<") else replace_phrases(part))
		return "".join(out)

	## tr(value) in a language ('et' returns the text unchanged). The value is
	## made a text as String(value ?? '') does: null gives "".
	func tr_text(value, lang: String) -> String:
		var source := value_text(value)
		return source if lang == "et" else translate(source)

	## tr`...` with its pieces and arguments: pieces and arguments joined as
	## parts.reduce((s, part, i) => s + part + (i < args.length ? args[i] : '')).
	func tr_parts(parts: Array, args: Array, lang: String) -> String:
		var s := ""
		for i in parts.size():
			s += str(parts[i]) + (arg_text(args[i]) if i < args.size() else "")
		return s if lang == "et" else translate(s)

	## localizedData(value) read in one language: a record's string fields through
	## tr, other fields the same objects; an array of records record by record.
	## 0.6 runs tr at each read, so read again after a language change.
	func localized(value, lang: String):
		if value is Array:
			var out: Array = []
			for v in value:
				out.append(localized(v, lang))
			return out
		var rec := {}
		for k in value:
			var item = value[k]
			rec[k] = tr_text(item, lang) if item is String else item
		return rec

	## The golden file's own look at a result: the same text with a letter in it,
	## an Estonian letter left, and the words of three letters or more kept from
	## the source that no English text of the table uses.
	func judge(source: String, result: String) -> Dictionary:
		var source_words := {}
		for m in _words.search_all(_tags.sub(source, " ", true)):
			source_words[m.get_string()] = true
		var left: Array = []
		for m in _words.search_all(_tags.sub(result, " ", true)):
			var w := m.get_string()
			if w.length() >= 3 and source_words.has(w) and not _english_words.has(w.to_lower()) and not left.has(w):
				left.append(w)
		var et := false
		for i in result.length():
			if ESTONIAN_LETTERS.contains(result.substr(i, 1)):
				et = true
				break
		return {"same": result == source and _words.search(source) != null, "et_letters": et, "left_words": left}

	## The [longer, shorter] pairs of keys where the longer one holds the shorter
	## one, in the table's order.
	func contained_pairs() -> Array:
		var out: Array = []
		for a in keys:
			for b in keys:
				if a != b and a.contains(b):
					out.append([a, b])
		return out

	## String(value ?? ''): null gives "", true and false their names, numbers as
	## JavaScript writes them.
	static func value_text(value) -> String:
		if value == null:
			return ""
		return arg_text(value)


	## An argument joined into a text by '+': null gives "null".
	static func arg_text(value) -> String:
		match typeof(value):
			TYPE_NIL:
				return "null"
			TYPE_BOOL:
				return "true" if value else "false"
			TYPE_INT:
				return str(value)
			TYPE_FLOAT:
				return Options.js_number_text(value)
			_:
				return str(value)
