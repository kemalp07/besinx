"""Builds the research-only V11 inputs (supplementary_profiles_v11.json, gap_resolution_v11.json)
from AUDIT_09_MEB_SOURCE_CHECK.md (MEB page check by Kemal/ChatGPT) plus Claude's own source checks.
Nothing here edits the core CSV. Run from this folder: python3 build_v11.py
"""
import csv, json
from pathlib import Path
import audit
import integrated_handoff_audit as ia

HERE = Path(__file__).resolve().parent
with audit.CSV.open(encoding="utf-8-sig", newline="") as fp:
    reader = csv.DictReader(fp); FIELDS = reader.fieldnames
    KEYS = FIELDS[FIELDS.index("enerji_kcal"):]
    FOODS = {f'{x["kaynak"]}:{x["kaynak_id"]}': x for x in reader}

SRC = {
    "fda_soda": "https://www.fda.gov/regulatory-information/search-fda-guidance-documents/small-entity-compliance-guide-serving-sizes-reference-amount-baking-powder-baking-soda-and-pectin",
    "tr_cuisine": "https://hsgm.saglik.gov.tr/depo/birimler/saglikli-beslenme-ve-hareketli-hayat-db/Dokumanlar/Ingilizce_Yayinlar/Turkish_Cuisisne.pdf#page=20",
    "usda_sr27_nuts": "https://www.ars.usda.gov/ARSUserFiles/80400525/Data/SR27/reports/sr27fg12.pdf#page=92",
    "usda_sr28_grape_leaf": "https://www.ars.usda.gov/ARSUserFiles/80400535/Data/SR/SR28/reports/sr28fg11.pdf#page=804",
    "usda_sr28_scallion": "https://www.ars.usda.gov/ARSUserFiles/80400535/Data/SR/SR28/reports/sr28fg11.pdf#page=1142",
    "sainsburys_spring_onion": "https://www.sainsburys.co.uk/groceries/browse/fruit-and-vegetables/fresh-salad/spring-onions-and-radishes/c%3A1054844",
    "howmuchisin_green_onion": "https://www.howmuchisin.com/produce_converters/green-onion",
}
AUDIT09 = "AUDIT_09_MEB_SOURCE_CHECK.md (MEB original pages checked by Kemal/ChatGPT, 2026-12-12)"

# Chestnuts weighed in shell: per 100 g as purchased = 0.80 x the edible profile (USDA SR NDB 12099,
# refuse 20 % shells, as cited in AUDIT_09; Claude could not re-read that PDF page from this environment).
CH = "USDA_SR:170576"
chest = {k: (None if audit.value(FOODS[CH][k]) is None else round(audit.value(FOODS[CH][k]) * 0.80, 6)) for k in KEYS}
row = {f: "" for f in FIELDS}
row.update({"kaynak":"RES_V11", "kaynak_id":"CHESTNUT_DRIED_IN_SHELL", "ad_en":"Chestnuts, european, dried, weighed with shell (0.80 x USDA SR 170576)",
            "ad_tr":"Kabuklu kuru kestane (kabukla tartılmış)", "durum":"cig", "gizli":"True", "markali":"False",
            "veri_kokeni":"research_v11_derived", "karbonhidrat_yontemi":"as_source"})
for k in KEYS: row[k] = "" if chest[k] is None else chest[k]
profiles = {"RES_V11:CHESTNUT_DRIED_IN_SHELL": {"tier":"cited_by_audit09", "row":row, "sources":[SRC["usda_sr27_nuts"]],
    "reason":"Source weighs 500 g whole chestnuts and shells them before soaking. Edible part = 80 % (USDA SR NDB 12099 refuse 20 % shells, cited in AUDIT_09; not re-read by Claude). Nutrients scaled once; per 100 g as purchased the components sum to about 80 g because the rest is shell. Sugar, vitamin E and vitamin K stay unknown as in 170576."}}

H = {}
for n in ["handoff_MEB1.json", "handoff_MEB2.json", "handoff_MEB3.json", "handoff_TEZ6.json"]:
    d = ia.read(n); rows = d if isinstance(d, list) else next(v for v in d.values() if isinstance(v, list))
    for h in rows: H[(h["recipe_id"], h["row"])] = h
C = ia.read("handoff_reference_catalog.json"); RU = C["rules"]
recipes = {r["id"]: {x["row"]: x for x in r["rows"]} for f in audit.load("manifest.json")["recipe_files"] for r in audit.load(f)}

def spec(rid, r, ing, g, unit, qr, food, proxy, method, src, url, reason, mr=None):
    h = H[(rid, r)]; line = recipes[rid][r]
    assert line["status"] == h["status"] and line["status"] in ("missing_quantity", "missing_food_match"), (rid, r)
    if line["status"] == "missing_food_match": assert line["g"] == g, (rid, r, line["g"], g)
    assert food in FOODS or food in profiles or food in ia.read("supplementary_profiles_v10.json")["profiles"], food
    return {"ingredient":ing, "g":round(g,4), "quantity_range":qr, "mass_range_g":mr or [round(g,4)]*2, "unit":unit, "food_id":food,
            "proxy":proxy, "quantity_method":method, "source":src, "source_url":url, "reason":reason, "audit09":True,
            "expected_status":h["status"], "recipe_source_url":h["source_url"], "source_row_sha256":h["source_sha256"],
            "handoff_label":h["food_label_candidates"], "handoff_measure_tokens":[[t["quantity_token"], t["unit_token"]] for t in h.get("measure_tokens", [])]}

tiers = {"reference":{}, "cited_by_audit09":{}, "alternative":{}, "scenario":{}}
def put(t, rid, r, s): tiers[t].setdefault(rid, {})[str(r)] = s

# Karbonat: FDA RACC 0.6 g = 1/8 tsp baking soda -> 4.8 g per teaspoon (level volume, nominal);
# Turkish tablespoon = 10 mL (Ministry of Health, Turkish Cuisine, Table 5) -> 9.6 g, 15 mL alternative 14.4 g.
TSP = 0.6 * 8
SODA = "RES_V10:SODIUM_BICARBONATE"
for rid, r, q, unit in [("MEB2-021",6,1,"ck"),("MEB2-033",7,1,"ck"),("MEB2-085",5,1,"ck"),("MEB2-203",3,1,"ck"),
                        ("MEB2-263",5,1.5,"ck"),("MEB3-021",5,0.5,"ck"),("MEB2-079",1,1,"yk")]:
    if unit == "ck":
        g = q * TSP; mr = None; why = f"{q} çay kaşığı x {TSP} g (FDA RACC: 0.6 g per 1/8 tsp baking soda; tsp taken as the Turkish 5 mL teaspoon)"
    else:
        g = 2 * TSP; mr = [round(2 * TSP, 4), round(3 * TSP, 4)]
        why = f"1 yemek kaşığı = 10 mL (Turkish Cuisine, Table 5) = 2 tsp x {TSP} g; 15 mL international tablespoon gives {3*TSP:.1f} g (mass_range)"
    put("reference", rid, r, spec(rid, r, "karbonat", g, unit, [q, q], SODA, False, "reference_volume_mass", "fda_racc", SRC["fda_soda"],
        why + "; level spoon assumed, source does not say heaped or level; sodium bicarbonate, not ammonium carbonate", mr))

# Flour: '2 su bardağı + 1 yemek kaşığı' -> catalog un sb 110 g, yk 6 g (level), existing flour food and swap.
g = 2 * RU["un"]["sb"]["g"] + RU["un"]["yk"]["g"]
put("reference", "MEB2-279", 4, spec("MEB2-279", 4, "un", g, "sb+yk", [1, 1], "BLS_4_0:C214100", False, "rule", "katalog", C["sources"]["katalog"],
    f"2 x {RU['un']['sb']['g']} g (catalog un sb) + {RU['un']['yk']['g']} g (catalog un yk, level); MEB page confirms '+ 1 yemek kaşığı un' (AUDIT_09); existing swap C214100 -> USDA 169761 applies"))

# Vine leaves, counted: 6-7 fresh leaves x 3 g (USDA SR28 NDB 11974, 1 leaf = 3 g, cited in AUDIT_09).
put("cited_by_audit09", "MEB1-079", 3, spec("MEB1-079", 3, "asma yaprağı", 6.5 * 3, "adet", [6, 7], "USDA_SR:168575", True, "count_x_unit_mass",
    "usda_sr28", SRC["usda_sr28_grape_leaf"], "6-7 leaves x 3 g (USDA SR28 NDB 11974 household weight, cited in AUDIT_09); leaves are boiled before use and salting is not stated, so the fresh profile is a scenario choice", [18.0, 21.0]))
# Chestnuts in shell.
put("cited_by_audit09", "MEB2-219", 1, spec("MEB2-219", 1, "kavşak yapılmış kestane", 500.0, "g", [500, 500], "RES_V11:CHESTNUT_DRIED_IN_SHELL", True, "explicit_mass_in_shell",
    "usda_sr27", SRC["usda_sr27_nuts"], "500 g whole roasted chestnuts, shelled before soaking (AUDIT_09); in-shell profile = 0.80 x USDA SR 170576 dried unpeeled; edible part about 400 g; no cooked yield"))
# Sütün çiği: source says 500 g süt kreması or kaymak; cream branch only (kaymak has no profile).
put("alternative", "MEB2-201", 1, spec("MEB2-201", 1, "süt kreması (sütün çiği)", 500.0, "g", [500, 500], "USDA_SR:170859", True, "explicit_mass_source_alternative",
    "source_recipe", H[("MEB2-201", 1)]["source_url"], "source allows süt kreması or kaymak, 500 g (AUDIT_09); cream branch -> USDA 'Cream, fluid, heavy whipping' (about 36 % fat); kaymak is fattier and not modelled"))
# Scenarios.
SPRING = "BLS_4_0:G482100"
for rid, r, q in [("MEB3-031",7,1),("MEB3-273",2,1),("MEB3-111",3,0.5),("MEB3-101",9,0.5)]:
    put("scenario", rid, r, spec(rid, r, "yeşil soğan", q * 96.0, "demet", [q, q], SPRING, True, "commercial_bunch_reference",
        "retail_bunch", SRC["sainsburys_spring_onion"], f"{q} demet x 100 g retail bunch (UK retailer; independent converter 105 g: {SRC['howmuchisin_green_onion']}) x 0.96 edible (USDA SR28 refuse 4 % rootlets, cited in AUDIT_09) = {q*96:g} g; not a Turkish standard" + ("; MEB3-101 '1\\2 bağ' read as half a bunch per AUDIT_09" if rid == "MEB3-101" else "")))
for rid, r in [("MEB3-051",4),("MEB3-257",1)]:
    put("scenario", rid, r, spec(rid, r, "asma yaprağı", recipes[rid][r]["g"], "g", [recipes[rid][r]["g"]]*2, "USDA_SR:168575", True, "explicit_mass_fresh_leaf_scenario",
        "source_recipe", H[(rid, r)]["source_url"], "explicit mass; fresh-leaf branch only (USDA 'Grape leaves, raw'); a brined leaf would carry sodium that is not modelled" +
        ("; the method adds oil, garlic, lemon, salt and water that are not in the ingredient list, so the recipe is not fully specified" if rid == "MEB3-257" else "; source also allows brined leaves after desalting")))

# Keep only rows still open after V10 (paste + cheese) and not overlapping any earlier layer.
v7 = ia.read("handoff_v7_rows.json"); v8 = ia.read("reference_portions_v8.json")["rows"]
f = ia.read("handoff_formula_layers.json"); t9 = ia.read("gap_resolution_v9.json")["tiers"]; t10 = ia.read("gap_resolution_v10.json")["tiers"]
every = ia.combine(v7, v8, f["existing_rule_and_food"], f["assumed_spoon"], f["documented_alternative"], t9["strict"], t9["alternative"], t9["proxy"],
                   t10["paste"], t10["cheese"], t10["fincan_assumption"])
for t, layer in tiers.items():
    for rid, rows in layer.items():
        assert not set(rows) & set(every.get(rid, {})), (t, rid, "overlap")
out_p = {"version":11, "release_approved":False, "note":"Research-only supplementary profile; loaded only by integrated_handoff_audit.v11_scenarios.",
         "basis":AUDIT09, "profiles":profiles}
out_g = {"version":11, "release_approved":False, "basis":AUDIT09,
         "note":"Research-only overlay on top of V10 (paste + cheese). reference = official reference amounts or catalog rules; cited_by_audit09 = USDA household/refuse values cited in AUDIT_09 that Claude could not re-read here; alternative = source-listed alternative; scenario = commercial bunch weight or fresh-leaf choice.",
         "tiers":tiers}
for name, obj in (("supplementary_profiles_v11.json", out_p), ("gap_resolution_v11.json", out_g)):
    (HERE / name).write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print({t: sum(len(v) for v in l.values()) for t, l in tiers.items()})
