## GAME-007 sixth slice: the gap ledger's rules.
##
## Reads the text of gameplay/COVERAGE.md and the ledger (fixtures/gap_ledger.json)
## and says which rows qualify their status, which rows a ledger part points at,
## and what does not match. Pure functions on strings, arrays and dictionaries:
## no files, no state, no scene.

const KINDS := ["rows", "here", "pc", "art", "family", "design", "measure", "limit", "open"]
## The column a row's Linux headless status is in (ID, Rule, Source, Test, status, PC).
const STATUS_COLUMN := 4
const COLUMNS := 6


## The coverage rows: {"rows": {id: [cells]}, "order": [ids], "duplicates": [ids],
## "bad_width": [ids]}. A row is a table line whose first cell is an ID like G4B-07.
static func parse_coverage(text: String) -> Dictionary:
	var id_re := RegEx.create_from_string("^G\\d+[A-E]?-\\d+$")
	var rows := {}
	var order: Array = []
	var duplicates: Array = []
	var bad_width: Array = []
	for line in text.split("\n"):
		if not line.begins_with("| "):
			continue
		var inner := line.strip_edges()
		if inner.begins_with("|"):
			inner = inner.substr(1)
		if inner.ends_with("|"):
			inner = inner.substr(0, inner.length() - 1)
		var cells: Array = []
		for c in inner.split("|"):
			cells.append(c.strip_edges())
		if id_re.search(cells[0]) == null:
			continue
		if rows.has(cells[0]):
			duplicates.append(cells[0])
		if cells.size() != COLUMNS:
			bad_width.append(cells[0])
		rows[cells[0]] = cells
		order.append(cells[0])
	return {"rows": rows, "order": order, "duplicates": duplicates, "bad_width": bad_width}


## The package prefix and number of an ID: "G4B-07" gives ["G4B", 7].
static func split_id(id: String) -> Array:
	var i := id.rfind("-")
	return [id.substr(0, i), int(id.substr(i + 1))]


## IDs numbered 1, 2, 3 ... within each package, in file order; returns the IDs
## that break the run.
static func numbering_breaks(order: Array) -> Array:
	var next := {}
	var breaks: Array = []
	for id in order:
		var p: Array = split_id(id)
		var want: int = next.get(p[0], 1)
		if p[1] != want:
			breaks.append(id)
		next[p[0]] = p[1] + 1
	return breaks


## How a status reads: "pass", "method" (a pass with one of the method notes in
## brackets), "proposal" (a possible change not built) or "qualified".
static func status_class(status: String, method_notes: Array) -> String:
	if status == "pass":
		return "pass"
	if status.begins_with("proposal, not built"):
		return "proposal"
	if status.begins_with("pass (") and status.ends_with(")") and status.count("(") == 1:
		var note := status.substr(6, status.length() - 7)
		if method_notes.has(note):
			return "method"
	return "qualified"


## A reference or a range: "G4B-01..G4B-03" gives the three IDs; a range across
## packages gives an empty list.
static func expand(ref: String) -> Array:
	if not ref.contains(".."):
		return [ref]
	var ends := ref.split("..")
	var a: Array = split_id(ends[0])
	var b: Array = split_id(ends[1])
	if a[0] != b[0] or b[1] < a[1]:
		return []
	var width: int = ends[0].length() - ends[0].rfind("-") - 1
	var out: Array = []
	for n in range(a[1], b[1] + 1):
		out.append("%s-%s" % [a[0], str(n).pad_zeros(width)])
	return out


## Every row ID written anywhere in the text, with "A to B" ranges expanded.
static func mentioned_ids(text: String) -> Array:
	var re := RegEx.create_from_string("\\b(G\\d+[A-E]?)-(\\d+)(?: to (G\\d+[A-E]?)-(\\d+))?\\b")
	var out: Array = []
	for m in re.search_all(text):
		if m.get_string(3) != "":
			if m.get_string(1) != m.get_string(3):
				out.append(m.get_string(0))
				continue
			out.append_array(expand("%s-%s..%s-%s" % [m.get_string(1), m.get_string(2), m.get_string(3), m.get_string(4)]))
		else:
			out.append(m.get_string(0))
	return out


## Checks the ledger against the coverage rows. Returns a list of problems, each a
## short text; an empty list means the ledger accounts for every qualified row.
static func ledger_problems(ledger: Dictionary, coverage: Dictionary, test_names: Array) -> Array:
	var problems: Array = []
	var rows: Dictionary = coverage.rows
	var notes: Array = ledger.get("method_notes", [])
	var listed := {}
	for entry in ledger.get("rows", []):
		var id: String = entry.get("id", "")
		if listed.has(id):
			problems.append("%s listed twice" % id)
		listed[id] = true
		if not rows.has(id):
			problems.append("%s is not in COVERAGE" % id)
			continue
		var status: String = rows[id][STATUS_COLUMN]
		if entry.get("status", "") != status:
			problems.append("%s: the status changed" % id)
		if status_class(status, notes) != "qualified":
			problems.append("%s no longer qualifies its status" % id)
		var parts: Array = entry.get("parts", [])
		if parts.is_empty():
			problems.append("%s has no parts" % id)
		for part in parts:
			problems.append_array(part_problems(id, part, rows, notes, test_names))
	for id in coverage.order:
		if status_class(rows[id][STATUS_COLUMN], notes) == "qualified" and not listed.has(id):
			problems.append("%s qualifies its status but is not in the ledger" % id)
	return problems


static func part_problems(id: String, part: Dictionary, rows: Dictionary, notes: Array, test_names: Array) -> Array:
	var problems: Array = []
	var kind: String = part.get("kind", "")
	var what: String = "%s, %s" % [id, part.get("part", "")]
	if str(part.get("part", "")).strip_edges() == "":
		problems.append("%s: a part with no text" % id)
	if not KINDS.has(kind):
		problems.append("%s: unknown kind %s" % [what, kind])
		return problems
	if kind == "rows":
		var refs: Array = part.get("rows", [])
		if refs.is_empty():
			problems.append("%s: no rows named" % what)
		for ref in refs:
			var ids := expand(ref)
			if ids.is_empty():
				problems.append("%s: a bad range %s" % [what, ref])
			for r in ids:
				if r == id:
					problems.append("%s: points at itself" % what)
				elif not rows.has(r):
					problems.append("%s: %s does not exist" % [what, r])
				elif not rows[r][STATUS_COLUMN].begins_with("pass"):
					problems.append("%s: %s does not pass" % [what, r])
	elif kind == "here":
		if not test_names.has(part.get("test", "")):
			problems.append("%s: no test %s in this package" % [what, part.get("test", "")])
	elif str(part.get("note", "")).strip_edges() == "":
		problems.append("%s: no note" % what)
	return problems


## The counts the ledger records: rows by status class and parts by kind.
static func counts(ledger: Dictionary, coverage: Dictionary) -> Dictionary:
	var notes: Array = ledger.get("method_notes", [])
	var by_class := {"pass": 0, "method": 0, "proposal": 0, "qualified": 0}
	for id in coverage.order:
		by_class[status_class(coverage.rows[id][STATUS_COLUMN], notes)] += 1
	var by_kind := {}
	for k in KINDS:
		by_kind[k] = 0
	for entry in ledger.get("rows", []):
		for part in entry.get("parts", []):
			by_kind[part.get("kind", "")] = by_kind.get(part.get("kind", ""), 0) + 1
	return {"rows_in_coverage": coverage.order.size(), "by_status": by_class, "parts_by_kind": by_kind}
