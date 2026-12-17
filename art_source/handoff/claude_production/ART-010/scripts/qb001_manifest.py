"""ART-010 QB001: SHA-256 manifest of the packet.

Usage: python3 qb001_manifest.py <packet dir>

Fails (exit 1, writes nothing) when a named part is missing, a file is not a named part, two parts have the same
bytes, the check report is not PASS, or the check report was made on other icon bytes. Otherwise writes
<packet dir>/qb001_manifest.json with each part's path, role, size and SHA-256 and the script hashes.
"""
import hashlib
import json
import os
import sys

NAMES = ["hand", "axe", "pickaxe", "bow", "torch", "rod"]
PARTS = {}
for n in NAMES:
    PARTS["icons/%s.png" % n] = "icon, 256 by 256 sRGB straight alpha RGBA"
    PARTS["source/%s.svg" % n] = "editable passive vector source"
PARTS["source/qb001_fit.json"] = "scale and offset each source was fitted with"
PARTS["check_qb001.json"] = "measures against the declared thresholds"
PARTS["qb001_contact_sheet.png"] = "contact sheet at 256, 40, 49 and 55 px"
PARTS["QB001_NOTES.md"] = "notes, provenance and issue list"
SCRIPTS = ["qb001_icons.py", "qb001_render.cjs", "qb001_finish.py", "qb001_check.py", "qb001_sheet.py",
           "qb001_manifest.py"]
OUT = "qb001_manifest.json"


def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


def main():
    pk = sys.argv[1]
    scripts = os.path.join(os.path.dirname(os.path.abspath(pk)), "scripts")
    problems = []
    found = []
    for root, _, files in os.walk(pk):
        for f in files:
            rel = os.path.relpath(os.path.join(root, f), pk).replace(os.sep, "/")
            if rel != OUT:
                found.append(rel)
    for rel in sorted(set(found) - set(PARTS)):
        problems.append("not a named part: " + rel)
    for rel in sorted(set(PARTS) - set(found)):
        problems.append("missing part: " + rel)
    entries, seen = [], {}
    for rel in sorted(set(PARTS) & set(found)):
        p = os.path.join(pk, rel)
        h = sha(p)
        if h in seen:
            problems.append("same bytes: %s and %s" % (seen[h], rel))
        seen[h] = rel
        entries.append({"path": rel, "role": PARTS[rel], "bytes": os.path.getsize(p), "sha256": h})
    chk_path = os.path.join(pk, "check_qb001.json")
    if os.path.exists(chk_path):
        chk = json.load(open(chk_path))
        if chk.get("result") != "PASS":
            problems.append("check is not PASS: %s" % chk.get("rules"))
        for n in NAMES:
            ip = os.path.join(pk, "icons", n + ".png")
            if os.path.exists(ip) and chk.get("icons", {}).get(n, {}).get("sha256") != sha(ip):
                problems.append("check was made on other bytes of %s.png" % n)
    script_entries = []
    for s in SCRIPTS:
        p = os.path.join(scripts, s)
        if not os.path.exists(p):
            problems.append("missing script: " + s)
            continue
        script_entries.append({"path": "../scripts/" + s, "bytes": os.path.getsize(p), "sha256": sha(p)})
    if problems:
        for q in problems:
            print("MANIFEST FAIL:", q)
        sys.exit(1)
    man = {"packet": "ART-010 QB001 adventure quickbar icons", "parts": entries, "scripts": script_entries,
           "check_result": "PASS"}
    with open(os.path.join(pk, OUT), "w", encoding="utf-8", newline="\n") as fh:
        json.dump(man, fh, indent=1)
        fh.write("\n")
    print("MANIFEST OK %d parts, %d scripts" % (len(entries), len(script_entries)))


if __name__ == "__main__":
    main()
