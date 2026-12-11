"""Builds the research-only V10 inputs (supplementary_profiles_v10.json, gap_resolution_v10.json).

Every number below is either read from the repo core CSV, the reference catalog, the handoff
files, or copied from a cited public source (URL next to it). Nothing here edits the core CSV.
Run from this folder: python3 build_v10.py
"""
import csv, json, math
from pathlib import Path
import audit
import integrated_handoff_audit as ia

HERE = Path(__file__).resolve().parent
KEYS = None

def core():
    global KEYS
    with audit.CSV.open(encoding="utf-8-sig", newline="") as fp:
        r = csv.DictReader(fp); f = r.fieldnames
        KEYS = f[f.index("enerji_kcal"):]
        return f, {f'{x["kaynak"]}:{x["kaynak_id"]}': x for x in r}

FIELDS, FOODS = core()
def num(fid, k):
    v = audit.value(FOODS[fid][k]); assert v is not None, (fid, k); return v

SRC = {
    "matvaretabellen_yeast": "https://www.matvaretabellen.no/en/bakers-yeast-compressed/",
    "droetker_kabartma": "https://www.droetker.com.tr/urunler/p/hamur-kabartma-tozu",
    "tat_tatli": "https://www.migros.com.tr/tat-tatli-biber-salcasi-550-g-p-897f3e",
    "tat_aci": "https://www.migros.com.tr/tat-aci-biber-salcasi-550-g-p-897f41",
    "tamek_tatli": "https://www.migros.com.tr/tamek-tatli-biber-salcasi-540-g-p-89809f",
    "faria_2017": "https://www.scielo.br/j/bjps/a/rN6SBnRTT6Ptwm56BmwN7bM/?lang=en",
    "eu_1169_salt": "https://eur-lex.europa.eu/eli/reg/2011/1169/oj",
    "iupac_atomic_weights": "https://iupac.qmul.ac.uk/AtWt/",
}

def blank():
    return {k: None for k in KEYS}

# 1) Fresh (compressed) baker's yeast: Matvaretabellen food 12.007, values per 100 g as published
#    (the table cites USDA SR25 for most rows; zeros marked "estimated naturally occurring zero").
#    Vitamin K is not listed there -> left None (unknown is not zero).
yeast = blank(); yeast.update({
    "enerji_kcal":107, "su_g":72, "protein_g":8.4, "yag_g":1.9, "doymus_yag_g":0.2, "tekli_doymamis_g":1.1,
    "coklu_doymamis_g":0, "kolesterol_mg":0, "karbonhidrat_g":10, "seker_g":0, "lif_g":8, "sodyum_mg":30,
    "potasyum_mg":601, "kalsiyum_mg":19, "magnezyum_mg":40, "fosfor_mg":336, "demir_mg":3.3, "cinko_mg":10,
    "vit_a_ug_rae":0, "vit_d_ug":0, "vit_e_mg":0, "vit_c_mg":0, "tiamin_mg":1.88, "riboflavin_mg":1.13,
    "niasin_mg":12.3, "vit_b6_mg":0.43, "vit_b12_ug":0, "folat_ug_dfe":785})

# 2) Baking powder (TR retail): Dr. Oetker TR label per 100 g for energy, fat, saturated fat, carbohydrate,
#    sugar, protein and salt (Na = salt / 2.5, EU 1169/2011 Annex XIV); every other field kept from the
#    existing BLS R421100 row (blanks stay blank). Label salt 48.7 g/100 g must be checked on a package.
bp = {k: audit.value(FOODS["BLS_4_0:R421100"][k]) for k in KEYS}
bp.update({"enerji_kcal":85, "yag_g":0.3, "doymus_yag_g":0.1, "karbonhidrat_g":21, "seker_g":0,
           "protein_g":0.1, "sodyum_mg":round(48.7/2.5*1000, 1)})

# 3) Sodium bicarbonate (yemek karbonatı, NaHCO3, E500(ii)): stoichiometric composition of the pure
#    compound; Na mass fraction = 22.990 / 84.006 (IUPAC standard atomic weights). Not ammonium carbonate.
soda = {k: 0.0 for k in KEYS}
soda["sodyum_mg"] = round(22.990 / (22.990 + 1.008 + 12.011 + 3 * 15.999) * 100000, 1)

# 4) Pepper paste (biber salçası): derived from core red pepper (BLS G543100) and TR labels.
P, TP, TR = "BLS_4_0:G543100", "BLS_4_0:R160000", "BLS_4_0:G561100"
k = 3.7 / num(P, "protein_g")                      # concentration factor by protein (Tat label 3.7 g)
kt = num(TP, "protein_g") / num(TR, "protein_g")   # tomato paste vs raw tomato, same basis
def retention(n):
    return min(1.0, (num(TP, n) / num(TR, n)) / kt) if num(TR, n) else 1.0
paste = blank()
paste.update({"enerji_kcal":84, "protein_g":3.7, "yag_g":0.8, "doymus_yag_g":0.2, "karbonhidrat_g":14.5,
              "seker_g":11.0, "sodyum_mg":400.0, "lif_g":6.2, "kolesterol_mg":0.0})
fat_p = num(P, "yag_g")
paste["tekli_doymamis_g"] = round(0.8 * num(P, "tekli_doymamis_g") / fat_p, 4)
paste["coklu_doymamis_g"] = round(0.8 * num(P, "coklu_doymamis_g") / fat_p, 4)
minerals = ["potasyum_mg", "kalsiyum_mg", "magnezyum_mg", "fosfor_mg", "demir_mg", "cinko_mg"]
for n in minerals:
    paste[n] = round(num(P, n) * k, 4)
vit = ["vit_a_ug_rae", "vit_d_ug", "vit_e_mg", "vit_k_ug", "vit_c_mg", "tiamin_mg", "riboflavin_mg",
       "niasin_mg", "vit_b6_mg", "vit_b12_ug", "folat_ug_dfe"]
ret = {}
for n in vit:
    ret[n] = round(retention(n), 4)
    paste[n] = round(num(P, n) * k * ret[n], 4)
ash = 1.0 + sum(paste[n] for n in minerals) / 1000      # label salt + concentrated pepper minerals
paste["su_g"] = round(100 - 3.7 - 0.8 - 14.5 - 6.2 - ash, 2)

def row(fid, name_en, name_tr, values):
    r = {f: "" for f in FIELDS}
    r.update({"kaynak":"RES_V10", "kaynak_id":fid, "ad_en":name_en, "ad_tr":name_tr, "durum":"cig", "gizli":"True",
              "markali":"False", "veri_kokeni":"research_v10_derived", "karbonhidrat_yontemi":"label_or_source"})
    for kk in KEYS:
        r[kk] = "" if values[kk] is None else values[kk]
    return r

profiles = {
 "RES_V10:YEAST_FRESH": {"tier":"source_profile", "replaces":"BLS_4_0:R459000",
   "row":row("YEAST_FRESH","Baker's yeast, compressed (Matvaretabellen 12.007)","Yaş maya (pres maya)",yeast),
   "sources":[SRC["matvaretabellen_yeast"]],
   "reason":"R459000 was blocked because water+protein+fat+carbohydrate+fibre = 115 g/100 g. Matvaretabellen 12.007 sums to 100.3 g. Vitamin K is not published and stays unknown."},
 "RES_V10:BAKING_POWDER_TR": {"tier":"proxy", "replaces":"BLS_4_0:R421100",
   "row":row("BAKING_POWDER_TR","Baking powder, TR retail label + BLS R421100 minerals","Kabartma tozu",bp),
   "sources":[SRC["droetker_kabartma"], SRC["eu_1169_salt"]],
   "reason":"Macros, sugar and salt from the Dr. Oetker TR label (10 g sachet); minerals and blanks kept from BLS R421100. The old block reason (sugar > carbohydrate) does not reproduce in the current CSV. Label salt 48.7 g/100 g (Na 19.5 g) is far above BLS Na 11.8 g and needs a package check."},
 "RES_V10:SODIUM_BICARBONATE": {"tier":"stoichiometric",
   "row":row("SODIUM_BICARBONATE","Sodium bicarbonate (baking soda), pure compound","Yemek karbonatı (sodyum bikarbonat)",soda),
   "sources":[SRC["iupac_atomic_weights"]],
   "reason":"Pure NaHCO3: Na 27.37 g/100 g, no energy, water, protein, fat, carbohydrate or vitamins. Spoon masses for karbonat have no cited source yet, so no recipe row uses this profile in V10."},
 "RES_V10:PEPPER_PASTE": {"tier":"proxy",
   "row":row("PEPPER_PASTE","Red pepper paste, derived (BLS G543100 x protein factor + TR labels)","Biber salçası (türetilmiş)",paste),
   "sources":[SRC["tat_tatli"], SRC["tat_aci"], SRC["tamek_tatli"], SRC["eu_1169_salt"]],
   "derivation":{"concentration_factor_k":round(k,4),"tomato_paste_protein_factor":round(kt,4),"vitamin_retention":ret,"ash_estimate_g":round(ash,3)},
   "reason":"Energy, protein, fat, saturated fat, carbohydrate, sugar and salt from the Tat tatlı biber salçası label (Tat acı biber salçası declares the same values); fibre from the Tamek tatlı biber salçası label; MUFA/PUFA split, minerals and vitamins from core red pepper scaled by k = 3.7/1.025; vitamins also scaled by the BLS tomato paste/raw tomato retention, capped at 1; water by difference. Vitamins are model estimates, vitamin C most of all."},
}
SPEARMINT = "USDA_SR:173475"
mint_k = {"value":364.0, "unit":"ug/100 g", "source":"Faria SAdSC, Arruda VASd, Araujo EdS, Penteado MDVC. Vitamin K: content in food consumed in Sao Paulo, Brazil. Braz J Pharm Sci 2017;53(2):e15197. doi:10.1590/s2175-97902017000215197; Table I, mint (Mentha longifolia), mean of 348-380",
          "url":SRC["faria_2017"], "reason":"species proxy: M. longifolia measured by HPLC, used for spearmint (M. spicata); the table groups fresh and processed vegetables and does not mark the mint row as fresh or dried"}
assert audit.value(FOODS[SPEARMINT]["vit_k_ug"]) is None

# ---- recipe rows -----------------------------------------------------------
H = {}
for n in ["handoff_MEB1.json", "handoff_MEB2.json", "handoff_MEB3.json", "handoff_TEZ6.json"]:
    d = ia.read(n); rows = d if isinstance(d, list) else next(v for v in d.values() if isinstance(v, list))
    for h in rows: H[(h["recipe_id"], h["row"])] = h
C = ia.read("handoff_reference_catalog.json")
RU, V, D = C["rules"], C["volumes"], C["density"]
recipes = {r["id"]: {x["row"]: x for x in r["rows"]} for f in audit.load("manifest.json")["recipe_files"] for r in audit.load(f)}

def spec(rid, r, ing, g, unit, qr, food, proxy, method, src, url, reason):
    h = H[(rid, r)]; line = recipes[rid][r]
    assert line["status"] == h["status"] and line["status"] in ("missing_quantity", "missing_food_match"), (rid, r, line["status"])
    if line["status"] == "missing_food_match": assert line["g"] == g, (rid, r, line["g"], g)
    return {"ingredient":ing, "g":round(g,4), "quantity_range":qr, "mass_range_g":[round(g,4)]*2, "unit":unit, "food_id":food,
            "proxy":proxy, "quantity_method":method, "source":src, "source_url":url, "reason":reason,
            "expected_status":h["status"], "recipe_source_url":h["source_url"], "source_row_sha256":h["source_sha256"],
            "handoff_label":h["food_label_candidates"], "handoff_measure_tokens":[[t["quantity_token"], t["unit_token"]] for t in h.get("measure_tokens", [])]}

tiers = {"paste":{}, "cheese":{}, "fincan_assumption":{}}
def put(t, rid, r, s): tiers[t].setdefault(rid, {})[str(r)] = s

# Pepper paste rows: single spoon token, label is plain/hot pepper paste; grams from catalog biber salçası rule.
SPOON = {"yemek kaşığı":"yk", "yemekkaşığı":"yk", "çorba kaşığı":"yk", "tatlı kaşığı":"tk", "çay kaşığı":"ck"}
for (rid, r), h in sorted(H.items()):
    lab = h["food_label_candidates"]
    if lab not in (["biber salçası"], ["biber salça"], ["acı biber salçası"]) or len(h["measure_tokens"]) != 1: continue
    t = h["measure_tokens"][0]; u = SPOON.get((t["unit_token"] or "").strip())
    if not u or t["quantity_token"] not in ("1", "2"): continue
    q = float(t["quantity_token"])
    if u == "ck":
        g = RU["domates salçası"]["ck"]["g"]; how = "catalog has no biber salçası ck rule; domates salçası ck 2.5 g (tez, half of dessert spoon) reused"
    else:
        g = RU["biber salçası"][u]["g"]; how = f"catalog biber salçası {u} {g} g (tez)"
    put("paste", rid, r, spec(rid, r, lab[0], q * g, u, [q, q], "RES_V10:PEPPER_PASTE", True, "rule", "tez", C["sources"]["tez"],
        f"{t['quantity_token']} x {how}; food is the V10 derived pepper paste profile" + ("; hot pepper paste: Tat acı label declares the same macros" if "acı" in lab[0] else "")))

CHEESE = {
 ("MEB2-259",2):("USDA_SR:167735","unsalted pasta-filata cheese -> USDA 'Cheese, mozzarella, low sodium' (Na 16 mg)"),
 ("MEB2-263",1):("USDA_SR:167735","unsalted fresh cheese for a dessert -> USDA 'Cheese, mozzarella, low sodium'; water 49.9 g may be lower than fresh unsalted curd"),
 ("MEB3-147",3):("BLS_4_0:M410700","kelle peyniri (sheep, semi-hard) -> BLS 'Semi-hard cheese made from sheep's milk, min. 50 % fat in dry matter'; Na 517 mg is likely low for a brined cheese"),
 ("MEB3-197",2):("BLS_4_0:M410700","tulum peyniri (sheep, ripened) -> BLS semi-hard sheep cheese 50 % FDM; Na 517 mg is likely low for tulum"),
 ("MEB3-063",1):("BLS_4_0:M713100","çökelek (acid/heat curd from ayran or skim milk) -> BLS 'Quark < 10 % fat in dry matter'; salt level of çökelek varies and BLS Na is 34 mg"),
}
for (rid, r), (food, why) in CHEESE.items():
    put("cheese", rid, r, spec(rid, r, recipes[rid][r]["ingredient"], recipes[rid][r]["g"], "g", [recipes[rid][r]["g"]]*2,
        food, True, "explicit_mass", "source_recipe", H[(rid, r)]["source_url"], "explicit mass in source; proxy food: " + why))

# Bare 'fincan': assumption only (kahve fincanı 60 mL), pending an MEB measure definition.
FINCAN = {"sıvı yağ":("BLS_4_0:Q320000", D["sıvı yağ"]["g_ml"], "vegetable oil 0.92 g/mL (catalog, FAO); sıvı yağ -> ayçiçek yağı"),
          "fındık yağı":("BLS_4_0:Q140000", D["bitkisel yağ"]["g_ml"], "vegetable oil 0.92 g/mL (catalog, FAO); BLS 'Hazelnut oil'"),
          "tereyağı":("USDA_SR:173430", RU["tereyağı"]["yk"]["g"] / V["yk"], "butter 14.3 g per 15 mL (catalog tereyağı yk, TUBA)")}
for (rid, r), h in sorted(H.items()):
    if [(t["quantity_token"], t["unit_token"]) for t in h["measure_tokens"]] != [("1", "fincan")]: continue
    lab = h["food_label_candidates"][0]
    if lab not in FINCAN: continue
    food, dens, why = FINCAN[lab]
    put("fincan_assumption", rid, r, spec(rid, r, lab, V["kf"] * dens, "fincan", [1, 1], food, True, "volume_x_density_assumed_unit",
        "assumption", C["sources"]["fao_density"], f"ASSUMPTION: bare 'fincan' read as kahve fincanı {V['kf']} mL (catalog kf) x {why}; needs the MEB book's own measure table"))

# Keep only rows that are still open after V9 (all tiers) and do not overlap earlier layers.
v7 = ia.read("handoff_v7_rows.json"); v8 = ia.read("reference_portions_v8.json")["rows"]
f = ia.read("handoff_formula_layers.json"); t9 = ia.read("gap_resolution_v9.json")["tiers"]
broad = ia.combine(v7, v8, f["existing_rule_and_food"], f["assumed_spoon"], f["documented_alternative"], t9["strict"], t9["alternative"], t9["proxy"])
res = {x["id"]: set(x["missing_rows"]) for x in ia.simulate(broad)}
dropped = []
for t, layer in tiers.items():
    for rid in list(layer):
        for r in list(layer[rid]):
            if int(r) not in res[rid] or r in broad.get(rid, {}):
                dropped.append((t, rid, r)); del layer[rid][r]
        if not layer[rid]: del layer[rid]

out_p = {"version":10, "release_approved":False, "note":"Research-only supplementary food profiles. Not part of the core CSV; loaded only by integrated_handoff_audit.v10_scenarios.",
         "profiles":profiles, "literature":{SPEARMINT:{"vit_k_ug":mint_k}}}
out_g = {"version":10, "release_approved":False, "note":"Research-only overlay on top of V9 all tiers. Tiers: paste = V10 derived pepper paste; cheese = proxy cheese profiles; fincan_assumption = bare fincan read as 60 mL (sensitivity only).",
         "tiers":tiers, "dropped_as_already_resolved_or_overlapping":dropped}
for name, obj in (("supplementary_profiles_v10.json", out_p), ("gap_resolution_v10.json", out_g)):
    (HERE / name).write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
print({t: sum(len(v) for v in l.values()) for t, l in tiers.items()}, "dropped", dropped)
print(json.dumps({k2: paste[k2] for k2 in KEYS}, ensure_ascii=False))
