"""V32 one-time repair of Turkish characters lost when eight V17/V18/V19 files were first committed.

The bytes of each Turkish letter were replaced by U+FFFD in those commits (no clean copy exists in git
history). Each damaged string is restored only when exactly one undamaged string elsewhere in this
folder's JSON files matches it letter for letter, with each U+FFFD standing for one Turkish letter.
Five strings that matched more than one word are restored from their own entry (English name or note)
and are listed in MANUAL with the reason. Nutrient values, food ids and grams are not touched.
Every replacement is written to encoding_repair_v32_log.json. Re-running is a no-op.
Research only; release_approved stays false.
"""
import json, re, glob
from pathlib import Path
HERE = Path(__file__).resolve().parent
BAD = "\ufffd"
TR = "[çğıöşüâîûÇĞİÖŞÜÂÎÛ]"
JSON_FILES = ["bilingual_alias_dictionary_v18.json", "bilingual_generic_v18.json",
              "source_alias_v17.json", "source_bilingual_v18.json"]
# Regenerated (not hand-edited) by run_all_v32.py: portion_v18_summary.json, portion_v19_summary.json.
MANUAL = {
    BAD + "am f" + BAD + "st" + BAD * 3: ("çam fıstığı", "generic entry translated as 'pine nuts' (şam fıstığı would be pistachio)"),
    BAD + "ubuk tar" + BAD * 2 + "n": ("çubuk tarçın", "generic entry translated as 'cinnamon stick'"),
    BAD * 2 + "rdan": ("şırdan", "alias entry 'sheep abomasum'"),
    BAD + "iri" + BAD: ("çiriş", "alias entry 'ciris or wild allium'"),
    "Ambiguous botanical identity; source calls it bald" + BAD + "ran, no substitution":
        ("Ambiguous botanical identity; source calls it baldıran, no substitution", "note text; only baldıran fits"),
}
PY_EDITS = {
    "build_bilingual_index_v18.py": [
        ('label=label.replace("' + BAD + '","i").replace("I","' + BAD + '").lower().strip()',
         'label=label.replace("İ","i").replace("I","ı").lower().strip()',
         "Turkish lower-casing: İ->i and I->ı (the damaged line turned every capital I into U+FFFD)"),
        ('{"k' + BAD * 3 + 'k boy ekmek kaday' + BAD + 'f' + BAD + '":"ekmek kaday' + BAD + 'f' + BAD + '", "miktar ' + BAD * 2 + 'rd' + BAD + 'k otu":"' + BAD * 2 + 'rd' + BAD + 'k otu"}',
         '{"küçük boy ekmek kadayıfı":"ekmek kadayıfı", "miktar çördük otu":"çördük otu"}',
         "label normalisation table; words restored from undamaged recipe labels"),
        ('def normalize(label):\n    return {',
         'def normalize(label):\n    label=label.replace("\u2019","\'")\n    return {',
         "typographic apostrophe in recipe label (\u2019er adet kofik) vs ASCII apostrophe in the alias key; without it the V18 builder stops on its own unresolved-alias check"),
    ],
    "portion_v17.py": [
        ("kaday" + BAD + "f rolls", "kadayıf rolls", "note text"),
        (BAD + "i b" + BAD + "rek", "çi börek", "note text"),
    ],
}
def trlower(s): return s.replace("İ", "i").replace("I", "ı").lower()
def corpus():
    whole, words = set(), set()
    def walk(x):
        if isinstance(x, str):
            if BAD not in x and len(x) < 120:
                for v in (x, trlower(x)):
                    whole.add(v.strip()); words.update(re.findall(r"[\wçğıöşüâîûÇĞİÖŞÜÂÎÛ]+", v))
        elif isinstance(x, dict):
            for k, v in x.items(): walk(k); walk(v)
        elif isinstance(x, list):
            for v in x: walk(v)
    for f in sorted(glob.glob(str(HERE / "*.json"))):
        try: walk(json.loads(Path(f).read_text(encoding="utf-8-sig")))
        except ValueError: pass
    return whole, words
def match(s, pool):
    pat = re.compile("^" + re.escape(s).replace(re.escape(BAD), TR) + "$")
    return sorted({c for c in pool if pat.match(c)})
def restore(s, whole, words):
    if s in MANUAL: return MANUAL[s][0], "manual: " + MANUAL[s][1]
    c = match(s, whole)
    if len(c) == 1: return c[0], "unique whole-string match in folder"
    out = []
    for tok in re.split(r"(\s+|[^\w" + BAD + "]+)", s):
        if BAD in tok:
            cw = match(tok, words)
            if len(cw) != 1: raise SystemExit(f"cannot restore {s!r}: {tok!r} -> {cw}")
            out.append(cw[0])
        else: out.append(tok)
    return "".join(out), "unique word-by-word match in folder"
def main():
    log_path = HERE / "encoding_repair_v32_log.json"
    log = json.loads(log_path.read_text(encoding="utf-8")) if log_path.exists() else {"version": 32, "release_approved": False, "replacements": []}
    whole, words = corpus(); n = 0
    for fn in JSON_FILES:
        p = HERE / fn; raw = p.read_text(encoding="utf-8-sig")
        if BAD not in raw: continue
        data = json.loads(raw)
        def fix(x, path):
            nonlocal n
            if isinstance(x, str):
                if BAD in x:
                    new, how = restore(x, whole, words); n += 1
                    log["replacements"].append({"file": fn, "path": path, "old": x, "new": new, "method": how})
                    return new
                return x
            if isinstance(x, dict):
                return {fix(k, path + "/<key>"): fix(v, path + "/" + str(k)) for k, v in x.items()}
            if isinstance(x, list):
                return [fix(v, f"{path}[{i}]") for i, v in enumerate(x)]
            return x
        new = fix(data, "")
        compact = raw.lstrip().startswith("{\"") and "\n" not in raw.strip()[:200]
        text = json.dumps(new, ensure_ascii=False, separators=(",", ":")) if compact else json.dumps(new, ensure_ascii=False, indent=2)
        p.write_text(text + "\n", encoding="utf-8")
    for fn, edits in PY_EDITS.items():
        p = HERE / fn; src = p.read_text(encoding="utf-8")
        for old, new, why in edits:
            if old in src:
                src = src.replace(old, new); n += 1
                log["replacements"].append({"file": fn, "path": "source", "old": old, "new": new, "method": "manual: " + why})
        p.write_text(src, encoding="utf-8")
    log["count"] = len(log["replacements"])
    log_path.write_text(json.dumps(log, ensure_ascii=False, indent=1), encoding="utf-8")
    left = [fn for fn in JSON_FILES + list(PY_EDITS) if BAD in (HERE / fn).read_text(encoding="utf-8-sig")]
    assert not left, left
    print("repaired", n, "strings this run; total logged", log["count"])
if __name__ == "__main__":
    main()
