"""V13 (research only): method classes, oil tiers, scenario rows and cooking yields.

Starts from method_classes_v12.json and applies the source checks in AUDIT_12_V13_SOURCE_CHECK.md and
tez_v12_verified_method_facts.json (both written by an outside reviewer and read here as data). Every change
is written to the 'changes' list with its reason. Notes are in our own words; no thesis or MEB text is copied.
Writes method_classes_v13.json. Run: python3 build_v13.py
"""
import json, copy
from pathlib import Path
HERE = Path(__file__).resolve().parent
V12 = json.loads((HERE / "method_classes_v12.json").read_text(encoding="utf-8"))
FACTS = json.loads((HERE / "tez_v12_verified_method_facts.json").read_text(encoding="utf-8"))
ROWS = {x["id"]: {t["row"]: t for t in x["rows"]} for x in json.loads((HERE / "cooked_v12_results.json").read_text(encoding="utf-8"))}
T = "TEZ656367-"
BOGNAR = "https://www.fao.org/uploads/media/bognar_bfe-r-02-03.pdf"
AUDIT12 = "AUDIT_12_V13_SOURCE_CHECK.md"
FACTS_F = "tez_v12_verified_method_facts.json"

out = copy.deepcopy(V12); out["version"] = 13; out["release_approved"] = False
out["scope"] = ("Cooking-method classes for the 154 recipes with complete raw inputs. MEB methods were read on the original MEB pages. "
                "TEZ656367 methods follow the appendix method summaries in tez_v12_verified_method_facts.json (outside review, pp. 88-182); "
                "this session did not re-read the thesis pages itself. Notes are in our own words.")
C = out["recipes"]; changes = []

def log(rid, what, before, after, why, src):
    changes.append(dict(recipe=rid, change=what, before=before, after=after, reason=why, source=src))

def set_default(rid, new, why, src=FACTS_F):
    old = C[rid]["default"]
    if old != new: C[rid]["default"] = new; log(rid, "default_method", old, new, why, src)

def set_row(rid, row, new, why, src=FACTS_F):
    old = C[rid]["rows"].get(str(row), C[rid]["default"])
    if old != new: C[rid]["rows"][str(row)] = new; log(rid, f"row_{row}_method", old, new, why, src)

def drop(rid, field, name, why, src):
    if name in C[rid][field]: C[rid][field].remove(name); log(rid, f"remove_{field[:-1]}", name, None, why, src)

def warn(rid, name, why, src):
    if name not in C[rid]["warnings"]: C[rid]["warnings"].append(name); log(rid, "add_warning", None, name, why, src)

# ---------- 1. TEZ: method source and confidence ----------
facts = {r["recipe_id"]: r for r in FACTS["records"]}
assert len(facts) == 90
for rid, cls in C.items():
    if not rid.startswith(T): continue
    f = facts[rid]
    cls["method_source"] = dict(file=FACTS_F, pdf_pages=f["pdf_pages"], summary=f["method_summary"], variant=f["variant"])
    log(rid, "confidence", cls["confidence"], "thesis_appendix_checked_external", "method now taken from the appendix method summary, not from the dish name", FACTS_F)
    cls["confidence"] = "thesis_appendix_checked_external"

# ---------- 2. TEZ: method corrections (V12 had guessed from dish names) ----------
B = "appendix says the modified version is baked, not fried"
for n in ("002", "003"):
    set_default(T+n, "bake", B)
    for r in ("3", "4", "5"): C[T+n]["rows"].pop(r, None)
    log(T+n, "rows_3_4_5_method", "raw", "bake (default)", "rocket, radish and carrot are listed with the baked items", FACTS_F)
    warn(T+n, "rocket_listed_with_baked_items_ambiguous", "the appendix lists rocket among baked items; a raw garnish is also possible", FACTS_F)
for n in ("029", "030", "032", "033", "035", "036", "072"): set_default(T+n, "bake", B)
for n in ("038", "039"): set_row(T+n, 1, "bake", "aubergine is baked in the modified version")
for n in ("002", "003", "029", "030", "032", "033", "035", "036", "072"):
    for w in ("pan_oil_assumed_absorbed", "pan_oil_assumed_absorbed_or_baked"): drop(T+n, "warnings", w, "dish is baked; its oil is an ingredient and is counted in full", FACTS_F)
    warn(T+n, "baking_oil_counted_in_full", "oil used in baking stays in the dish", FACTS_F)
# 004: meat boiled, vegetables deep fried, onion and paste sauteed, finished in the oven
set_default(T+"004", "bake", "appendix: boil + deep fry vegetables + bake")
set_row(T+"004", 1, "simmer", "veal is boiled first")
for r in (2, 3, 4, 5): set_row(T+"004", r, "fry", "courgette, aubergine, potato and carrot are deep fried")
for r in (7, 8): set_row(T+"004", r, "saute", "onion and paste are sauteed for the sauce")
for n in ("010", "011", "012"):
    set_default(T+n, "braise", "appendix: meat boiled/seared, cooked in sauce, then baked; moist heat")
    drop(T+n, "warnings", "roast_or_pot_roast_unknown", "method now known from the appendix", FACTS_F)
set_row(T+"064", 1, "fry", "aubergine is deep fried in the standard version")
set_row(T+"082", 2, "fry", "potato is deep fried in the standard version")
set_row(T+"083", 2, "bake", "potato is baked in the modified version")
set_row(T+"084", 2, "bake", "potato is baked in the modified version")
set_row(T+"084", 4, "bake", "celeriac is baked in the modified version")
assert ROWS[T+"084"][4]["food_id"] == "BLS_4_0:G660100" and ROWS[T+"064"][1]["food_id"] == "BLS_4_0:G510100"
warn(T+"031", "vegetables_boiled_before_frying_fry_retention_only", "the appendix boils the vegetables before frying; only the frying retention is applied", FACTS_F)

# ---------- 3. TEZ: oil the thesis gives as absorbed ----------
# The thesis gives a listed frying oil and a net absorbed amount for nine recipes. Our recipe rows already hold
# the absorbed amount, so nothing is added; we check that here so oil is never counted twice.
OIL_ROWS = {"001": [3], "004": [6], "028": [11], "031": [7], "034": [5], "037": [2], "064": [2], "070": [5], "082": [3, 7]}
oil_tiers = {}
for n, rows in OIL_ROWS.items():
    rid = T+n; fo = facts[rid]["frying_oil"]; got = sum(ROWS[rid][r]["g"] for r in rows)
    want = fo["source_net_absorbed_g"]
    # 082: two 5 g oil rows; the absorbed 5 g is one of them, the other is cooking oil
    ok = abs(got - want) < 0.05 or (n == "082" and abs(ROWS[rid][3]["g"] - want) < 0.05)
    assert ok, (rid, got, want)
    oil_tiers[rid] = dict(rows=rows, listed_g=fo["listed_g"], absorbed_g=want, base_g=fo["ready_to_fry_edible_base_g"],
                          tier="thesis_specified_absorbed_oil", added_again=False)
    if "fry_oil_uptake_unknown" in C[rid]["blockers"]:
        drop(rid, "blockers", "fry_oil_uptake_unknown", "thesis gives the absorbed oil and our row already equals it", FACTS_F)
    warn(rid, "thesis_specified_absorbed_oil", "oil row is the thesis's net absorbed amount, not measured by us", FACTS_F)
out["oil_tiers"] = oil_tiers
for n in ("062", "071"): assert T+n not in C  # partial inputs, outside the 154

# ---------- 4. MEB: the eleven checked recipes ----------
SRC = AUDIT12 + " (MEB page re-read by outside reviewer)"
drop("MEB1-193", "blockers", "oil_use_unclear", "the 210 g oil is for sauteing the filling; the basic recipe boils and drains the köfte, frying is optional", SRC)
set_row("MEB1-193", 6, "saute", "oil is used for the filling saute", SRC)
warn("MEB1-193", "frying_optional_not_counted", "the optional frying variant is not computed", SRC)
warn("MEB1-193", "boiling_water_and_yield_unknown", "boiling water is drained and not listed", SRC)
drop("MEB2-147", "blockers", "pan_oil_not_in_list", "non-stick pan, no oil; the butter goes into the syrup", SRC)
warn("MEB2-147", "syrup_uptake_and_yield_unknown", "how much syrup is taken up is not stated", SRC)
drop("MEB2-181", "blockers", "fry_oil_uptake_unknown", "all the oil goes into the pot mixture and stays in the dish", SRC)
set_default("MEB2-181", "saute", "the mixture is cooked and toasted in the pot, not deep fried", SRC)
drop("MEB2-259", "blockers", "butter_use_partly_stated", "replaced by a labelled scenario row", SRC)
drop("MEB3-147", "blockers", "fry_oil_uptake_unknown", "replaced by a labelled low-confidence scenario row", SRC)
warn("MEB2-259", "butter_scenario_83g_stated_use", "only 83.33 g of the 250 g butter has a stated use; the rest may be for greasing", SRC)
warn("MEB3-147", "oil_scenario_bognar_breaded_veg_5g_per_100g", "pan-frying oil uptake estimated from Bognár breaded vegetables (5 g per 100 g ready-to-fry base)", SRC)
for rid, w, why in [("MEB1-251", "drained_liquid_unquantified", "strained liquid is not quantified; source says 6 servings"),
                    ("MEB2-083", "topping_still_missing", "topping mince and paste are not in the list"),
                    ("MEB2-207", "oil_and_syrup_retention_unknown", "oil and syrup retention unknown"),
                    ("MEB2-191", "only_retained_syrup_eaten", "only the syrup that stays on the fruit is eaten"),
                    ("MEB2-257", "juice_concentration_unknown", "about 1000 mL juice is pressed and the pulp thrown away; concentration unknown"),
                    ("MEB3-233", "fried_aubergine_oil_separate", "the coffee cup of olive oil is for the sauce; frying oil for the aubergine is not listed"),
                    ("MEB2-109", "rice_cooking_water_not_quantified", "water for the rice is not quantified")]:
    warn(rid, w, why, SRC)
warn("MEB2-221", "serving_size_conflict_4_servings_vs_3x100g", "page gives 4 servings for the batch and also about 100 g per piece, 3 pieces per serving (300 g); both kept, portion values use the batch/4 count", SRC)
C["MEB2-221"]["source_facts"] = {"servings_stated": 4, "piece_g_approx": 100, "pieces_per_serving": 3, "serving_g_approx": 300}
warn("MEB1-021", "strawberry_cooking_water_fate_not_stated", "strawberry water use not stated", SRC)

SCEN = {
 "MEB2-259": {"1": dict(g=83.33, from_g=250.0, conf="medium", why="stated use of the butter is 83.33 g; full 250 g kept as an alternative",
                       alternatives={"butter_full_250g": 250.0})},
 "MEB3-147": {"4": dict(g=45.4, from_g=420.0, conf="low", why="5 g oil per 100 g ready-to-fry base (aubergine 558 + egg 150 + cheese 200 = 908 g), Bognár 2002 breaded vegetables, pan frying",
                       src=BOGNAR + " (Table 29, PDF p72, as cited in " + AUDIT12 + ")", alternatives={})},
}
assert abs(ROWS["MEB3-147"][4]["g"] - 420) < 0.01 and abs(sum(ROWS["MEB3-147"][r]["g"] for r in (1, 2, 3)) - 908) < 0.6
assert abs(ROWS["MEB2-259"][1]["g"] - 250) < 0.01
out["scenario_rows"] = SCEN
for rid, rows in SCEN.items():
    for r, s in rows.items(): log(rid, f"row_{r}_grams_scenario", s["from_g"], s["g"], s["why"], s.get("src", SRC))
out["high_energy_flag"] = "diagnostic only from V13: the six recipes over 1000 kcal per portion really say 4 servings (outside page check)"

# ---------- 5. Yields ----------
def Y(d, table, row, match, why, **kw):
    return dict(d=d, source=(f"Bognár 2002, Table {table}: {row}" if table else f"Bognár 2002: {row}"), url=BOGNAR, match=match, why=why, **kw)
STEW = lambda why: Y(0.87, 16, "vegetable stew with beef, boiled", "analog", why)
yields = {
 "MEB2-007": Y(0.90, 31, "breads", "analog", "griddle flat bread compared with oven bread", water_in_U=True),
 "MEB2-045": Y(0.90, 31, "breads", "analog", "oiled griddle flat bread compared with oven bread", water_in_U=True),
 "MEB2-155": Y(0.86, 31, "pizza", "analog", "baked dough with potato filling compared with pizza", water_in_U=True),
 "MEB2-223": Y(0.89, 30, "pancake, pan fried", "analog", "egg-rich batter fried in a pan; grape syrup added after cooking", water_in_U=True),
 "MEB1-277": Y(0.81, 7, "cevapcici, pan fried", "analog", "grilled beef mince köfte compared with pan-fried mince rolls"),
 T+"001": Y(0.81, 13, "trout 'Müllerin', pan fried", "analog", "floured trout; thesis deep fries, Bognár pan fries; absorbed oil is inside the measured cooked weight", fry_fat_rows=[3]),
 "MEB1-155": STEW("lamb with tomato and pepper braised"), "MEB1-285": STEW("lamb with mixed vegetables braised"),
 "MEB1-289": STEW("lamb with tomato and pepper braised"), "MEB1-243": STEW("lamb with fennel braised"),
 "MEB3-033": Y(0.92, 16, "green peas, stewed", "analog", "peas stewed with a little rice"),
 "MEB3-169": Y(0.96, 22, "stuffed cabbage leaf (leaf part)", "analog", "chard leaves stuffed with bulgur and curd, braised"),
}
for n in ("004", "005", "006"): yields[T+n] = STEW("veal and vegetables cooked in sauce and baked")
for n in ("049", "050", "051"): yields[T+n] = STEW("mince with leek and rice simmered")
for n in ("052", "053", "054"): yields[T+n] = STEW("mince with purslane and rice simmered")
for n in ("040", "041", "042"): yields[T+n] = Y(0.79, 22, "filled paprika, stewed", "analog", "stuffed courgette compared with stuffed pepper")
for n in ("043", "044", "045"): yields[T+n] = Y(0.96, 22, "stuffed cabbage leaf (leaf part)", "analog", "stuffed cabbage rolls; sauce part has its own lower Bognár yield, not applied")
for n in ("055", "056", "057"): yields[T+n] = Y(0.96, 22, "stuffed cabbage leaf (leaf part)", "analog", "stuffed grape leaves compared with stuffed cabbage")
for n in ("010", "011", "012"): yields[T+n] = Y(0.70, None, "veal, boiled", "analog", "veal cooked in liquid and sauce, then baked")
for n in ("076", "077", "078"): yields[T+n] = Y(0.95, 1, "blancmange, boiled", "analog", "starch-thickened milk pudding with cocoa", water_in_U=True)
for n in ("025", "026", "027"): yields[T+n] = Y(0.88, 30, "semolina pudding", "analog_weak", "semolina halva is drier than a semolina pudding", water_in_U=True)
# ingredient-level yields: only the named row changes mass; rows served raw are exact; other rows kept at raw mass (stated assumption)
PASTA = dict(row=2, d=2.46, source="Bognár 2002, Table 30: small pasta, dried, boiled", match="direct")
for n in ("046", "047", "048", "061", "063", "073", "074", "075"):
    yields[T+n] = dict(mode="ingredient", rows={"2": PASTA}, drained_rows=[1], url=BOGNAR, match="analog",
                       why="pasta weighed dry and boiled; boiling water drained; sauce kept at raw mass (assumption)")
for rid, r, d, src, why in [("MEB3-019", 1, 2.50, "Bognár 2002: beans, dried, boiled", "dried broad beans boiled, then mashed with raw ingredients"),
                            ("MEB3-105", 1, 0.95, "Bognár 2002: spinach, boiled", "mustard greens boiled and drained, dressed raw"),
                            ("MEB3-269", 1, 0.95, "Bognár 2002: spinach, boiled", "dandelion greens boiled briefly, dressed raw")]:
    yields[rid] = dict(mode="ingredient", rows={str(r): dict(row=r, d=d, source=src, match="analog")}, drained_rows=[], url=BOGNAR, match="analog", why=why)
for rid, y in yields.items():
    assert rid in C, rid
    y.setdefault("mode", "recipe")
    if rid not in V12["yields"]: log(rid, "yield", None, f'{y["mode"]}:{y.get("d", "rows")}', y["why"], y["url"])
out["yields"] = yields
out["yield_rules"] = [
 "Bognár: yield factor d = cooked dish weight / U. U is the raw ingredient weight without water used for boiling, steaming or stewing and without frying fat.",
 "Recipe-level: cooked mass = d x U + rows served raw (added after cooking, unchanged). Dough, batter and pudding water is an ingredient and stays in U (water_in_U).",
 "Fried with a frying yield: the absorbed oil row is left out of U because Bognár's cooked weight already holds the absorbed fat.",
 "Ingredient-level: only the named row's mass changes (d x row g); drained cooking water leaves the dish; other cooked rows stay at raw mass, which is an assumption.",
 "Cooked water = raw water - (raw mass with all listed water - cooked mass): all lost mass is taken as water.",
 "A yield is rejected if it gives negative water, or if it gives more mass than all listed ingredients and water when no outside water is involved.",
 "Without an accepted yield per 100 g uses raw ingredient mass and is labelled raw_mass_proxy.",
]
out["changes"] = changes
(HERE / "method_classes_v13.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
print(len(changes), "changes;", len(yields), "yields;", len(oil_tiers), "oil tiers")
