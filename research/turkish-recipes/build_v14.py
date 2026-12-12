"""V14 (research only): fill the open quantity rows of the 371 partial recipes with standard household measures.

Agreed with the user on 2026-12-12: the main value is per portion (raw ingredient totals / servings);
missing amounts such as "1 kaşık", "1 demet" get standard household-measure grams; a row that cannot be
resolved is flagged, never counted as zero. Nothing earlier is overwritten: this only adds a new layer for
rows that no earlier layer filled.

Order of evidence for grams, best first:
  metric      the recipe itself gives g, kg, ml or litre
  catalog     food-specific rule in handoff_reference_catalog.json (thesis, TÜBER, FAO, USDA, photo catalogue)
  density     standard spoon or cup volume x food-specific density from the same catalogue
  category    standard volume x a broad category density (liquid, oil, syrup, grain, powder: cited);
              chopped vegetable and chopped herb densities are labelled assumptions without a source
  analog      a count unit (demet, adet) borrowed from a catalogue entry for a similar food, labelled
Food identity: earlier vetted mappings first, then a curated V14 mapping (each entry names its core food
and whether it is a proxy). Wild greens, regional products and foods with no core profile stay open.
"""
import collections, csv, json, math, re, sys
from pathlib import Path
import integrated_handoff_audit as ia
import cooked_v12 as v12

HERE = Path(__file__).resolve().parent
CAT = ia.read("handoff_reference_catalog.json")
SRC = dict(CAT["sources"])
SRC.update({"hsgm": "https://hsgm.saglik.gov.tr/depo/birimler/saglikli-beslenme-ve-hareketli-hayat-db/Dokumanlar/Ingilizce_Yayinlar/Turkish_Cuisisne.pdf#page=20",
            "physical": "water density 1 g/mL (standard physical constant)"})
VOL = dict(CAT["volumes"])            # sb 200, cb 100, yk 15, tk 10, ck 5, ml 1, lt 1000, kase 200, kf 60

def low(s): return s.replace("I", "ı").replace("İ", "i").lower().strip()

# ---------- units ----------
UNIT = {low(k): v for k, v in CAT["units"].items()}
UNIT.update({"kaşık": "yk", "fincan": "kf", "çorba kasesi": "kase", "kâse": "kase", "kg": "kg", "kilo": "kg", "kilogram": "kg",
             "gram": "g", "gr": "g", "g": "g", "litre": "lt", "lt": "lt", "l": "lt", "ml": "ml", "tutam": "tutam", "dal": "dal",
             "dilim": "dilim", "kök": "kok", "avuç": "avuc", "tane": "adet", "bağ": "demet", "bardak": "sb"})
METRIC = {"g", "kg", "ml", "lt"}
VOLUME = {"yk", "tk", "ck", "sb", "cb", "kase", "kf"}

WORDNUM = {"bir": 1, "iki": 2, "üç": 3, "dört": 4, "beş": 5, "altı": 6, "yedi": 7, "sekiz": 8, "dokuz": 9, "on": 10,
           "yarım": 0.5, "çeyrek": 0.25}
FRAC = {"½": 0.5, "¼": 0.25, "¾": 0.75, "⅓": 1 / 3, "⅔": 2 / 3}

def one_number(s):
    s = s.strip().replace(",", ".")
    if s in WORDNUM: return float(WORDNUM[s])
    m = re.fullmatch(r"(\d+)?\s*([½¼¾⅓⅔])", s)
    if m: return (float(m.group(1)) if m.group(1) else 0.0) + FRAC[m.group(2)]
    m = re.fullmatch(r"(\d+)/(\d+)", s)
    if m: return float(m.group(1)) / float(m.group(2))
    try: return float(s)
    except ValueError: return None

def parse_q(tok):
    if tok is None: return None
    t = low(str(tok))
    parts = re.split(r"\s*[-–]\s*|\s+ya da\s+|\s+veya\s+", t)
    vals = [one_number(p) for p in parts if p]
    if not vals or any(v is None for v in vals): return None
    return (min(vals), max(vals))

# ---------- label normalisation ----------
UNIT_PREFIX = [("yemek kaşığı", "yk"), ("yemek kaşık", "yk"), ("çorba kaşığı", "yk"), ("tatlı kaşığı", "tk"), ("çay kaşığı", "ck"),
               ("kahve kaşığı", "ck"), ("su bardağı", "sb"), ("çay bardağı", "cb"), ("bardaktan az", "cb"), ("bardak", "sb")]
DROP = ["ince kıyılmış", "iri kıyılmış", "kıyılmış", "ince doğranmış", "doğranmış", "rendelenmiş", "orta boy", "büyük boy", "küçük boy",
        "orta büyüklükte", "orta", "büyük", "küçük", "iri", "ince", "miktar", "biraz"]
OPTIONAL = ["arzu edilirse", "isteğe göre", "isteğe bağlı"]
ALIASES = {low(k): low(v) for k, v in CAT["aliases"].items()}

def normalize(label):
    s = re.sub(r"\s+", " ", low(label).replace("â", "a").replace("î", "i").replace("û", "u")).strip(" ,;:.()")
    unit = None; opt = False
    for p in OPTIONAL:
        if s.startswith(p + " "): s = s[len(p) + 1:]; opt = True
    for p, u in UNIT_PREFIX:
        if s.startswith(p + " "): s = s[len(p) + 1:]; unit = u; break
    changed = True
    while changed:
        changed = False
        for d in DROP:
            if s.startswith(d + " "): s = s[len(d) + 1:]; changed = True
        for d in (" ince kıyılmış", " kıyılmış", " doğranmış", " rendelenmiş"):
            if s.endswith(d): s = s[: -len(d)]; changed = True
    return ALIASES.get(s, s), unit, opt

SALT = {"tuz", "kaya tuzu", "kalın tuz", "iri tuz", "limon tuzu", "deniz tuzu"}
WATER = {"su", "sıcak su", "ılık su", "kaynar su", "kaynamış su", "soğuk su", "kadar su"}
SPICE = {"karabiber", "pul biber", "kırmızı pul biber", "kırmızı toz biber", "kimyon", "nane", "kuru nane", "kekik", "tarçın", "yenibahar",
         "baharat", "baharatlar", "sumak", "çörek otu", "zerdeçal", "karanfil", "defne yaprağı", "kişniş", "safran", "biber", "acı", "tatlı",
         "sumak tanesi", "tane karabiber", "kurutulmuş kırmızıbiber", "kuru kırmızıbiber", "kurutulmuş kırmızı acı biber", "tatlı toz biber",
         "vanilya", "çemen", "kuru maydanoz", "toz biber", "kırmızıbiber", "kurutulmuş nane"}

# ---------- curated V14 food identity (label -> core food) ----------
# proxy=True: nearest core profile, not the same food. Each choice is a plain match on the core English name.
V14_FOODS = {
    "çarliston biber": ("USDA_SR:170427", True, "Peppers, sweet, green, raw (çarliston is a long sweet green pepper)"),
    "dolmalık biber": ("USDA_SR:170427", False, "Peppers, sweet, green, raw"),
    "taze biber": ("BLS_4_0:G541100", True, "same core food as earlier 'yeşil biber' mapping"),
    "acı biber": ("USDA_SR:170497", False, "Peppers, hot chili, green, raw"),
    "kuşbaşı et": ("BLS_4_0:U371100", True, "same core food as earlier 'dana eti' mapping"),
    "dana kuşbaşı": ("BLS_4_0:U371100", True, "same core food as earlier 'dana eti' mapping"),
    "az yağlı kıyma": ("USDA_SR:174030", False, "Beef, ground, 90% lean / 10% fat, raw"),
    "sarımsaklı yoğurt": ("USDA_SR:171284", True, "earlier 'yoğurt' core food; garlic share ignored"),
    "kesme şeker": ("USDA_SR:169655", False, "same core food as earlier 'şeker' mapping"),
    "erişte": ("USDA_SR:169755", True, "Noodles, egg, dry, unenriched"),
    "köy eriştesi": ("USDA_SR:169755", True, "Noodles, egg, dry, unenriched"),
    "karalahana": ("USDA_SR:170406", True, "Collards, raw (closest dark cabbage profile)"),
    "kara lahana": ("USDA_SR:170406", True, "Collards, raw (closest dark cabbage profile)"),
    "beyaz lahana": ("USDA_SR:169975", False, "same core food as earlier 'lahana' mapping"),
    "kuru börülce": ("USDA_SR:173758", False, "Cowpeas, common, mature seeds, raw"),
    "bayat ekmek": ("USDA_SR:174924", True, "Bread, white, commercially prepared"),
    "bayat ekmek içi": ("USDA_SR:174924", True, "Bread, white, commercially prepared"),
    "ekmek": ("USDA_SR:174924", True, "Bread, white, commercially prepared"),
    "ekmek içi": ("USDA_SR:174924", True, "Bread, white, commercially prepared"),
    "ayva": ("USDA_SR:168163", False, "Quinces, raw"),
    "enginar": ("USDA_SR:169205", False, "Artichokes, globe, raw"),
    "yenibahar": ("USDA_SR:171315", False, "Spices, allspice, ground"),
    "dolmalık fıstık": ("USDA_SR:170591", False, "Nuts, pine nuts, dried"),
    "çamfıstığı": ("USDA_SR:170591", False, "Nuts, pine nuts, dried"),
    "taze sarımsak": ("BLS_4_0:G490100", True, "earlier 'sarımsak' core food (green garlic)"),
    "reyhan": ("USDA_SR:172232", True, "Basil, fresh"),
    "üzüm yaprağı": ("USDA_SR:168575", False, "Grape leaves, raw"),
    "hindistan cevizi": ("USDA_SR:170170", False, "Coconut meat, dried, not sweetened"),
    "safran": ("USDA_SR:170934", False, "Spices, saffron"),
    "marul": ("USDA_SR:169247", False, "Lettuce, cos or romaine, raw"),
    "krema": ("USDA_SR:170859", True, "Cream, fluid, heavy whipping"),
    "tavuk eti": ("USDA_SR:171052", False, "Chicken, broilers or fryers, meat only, raw"),
    "tavukgöğsü": ("BLS_4_0:V4A6100", False, "earlier 'tavuk göğsü' core food"),
    "tavuk göğsü": ("BLS_4_0:V4A6100", False, "earlier 'tavuk göğsü' core food"),
    "hindi eti": ("USDA_SR:171480", False, "Turkey, whole, meat only, raw"),
    "maş": ("USDA_SR:174256", False, "Mung beans, mature seeds, raw"),
    "çemen tozu": ("USDA_SR:171324", True, "Spices, fenugreek seed"),
    "ayran": ("BLS_4_0:M2S8300", False, "Ayran, yogurt drink, salted"),
    "iç yağı": ("BLS_4_0:Q880000", True, "Mutton tallow/fat"),
    "kuyruk yağı": ("BLS_4_0:Q880000", True, "Mutton tallow/fat"),
    "kara kabak": ("BLS_4_0:G582100", True, "earlier 'kabak' core food"),
    "yemeklik kabak": ("BLS_4_0:G582100", True, "earlier 'kabak' core food"),
    "yeşil soğan": ("USDA_SR:170005", False, "Onions, spring or scallions, raw"),
    "taze soğan": ("USDA_SR:170005", False, "Onions, spring or scallions, raw"),
    "fındık yağı": ("BLS_4_0:Q140000", False, "earlier 'fındık yağı' core food"),
    "sirke": ("BLS_4_0:R122000", False, "earlier 'sirke' core food"),
    "yağ": ("BLS_4_0:Q320000", True, "generic 'yağ' assumed sunflower oil, same core food as earlier 'sıvı yağ'"),
}
# count rules borrowed from a similar catalogue food (label -> (catalog food, unit) ), labelled analog
COUNT_ANALOG = {
    ("çarliston biber", "adet"): ("sivri biber", "proxy: sivri biber adet weight"),
    ("dolmalık biber", "adet"): ("sivri biber", "proxy: sivri biber adet weight"),
    ("taze biber", "adet"): ("sivri biber", "proxy: sivri biber adet weight"),
    ("acı biber", "adet"): ("sivri biber", "proxy: sivri biber adet weight"),
    ("yeşil biber", "adet"): ("sivri biber", "proxy: sivri biber adet weight"),
    ("yeşil soğan", "demet"): ("maydanoz", "proxy: herb bunch 75 g"),
    ("taze soğan", "demet"): ("maydanoz", "proxy: herb bunch 75 g"),
    ("taze nane", "demet"): ("maydanoz", "proxy: herb bunch 75 g"),
    ("nane", "demet"): ("maydanoz", "proxy: herb bunch 75 g"),
    ("reyhan", "demet"): ("maydanoz", "proxy: herb bunch 75 g"),
    ("tere", "demet"): ("maydanoz", "proxy: herb bunch 75 g"),
    ("taze sarımsak", "adet"): ("kuru soğan", "proxy: small onion 50 g"),
    ("kuru soğan", "adet"): ("soğan", "catalog: soğan"),
    ("domates", "adet"): ("domates", "catalog"),
}
# broad category densities (g/mL)
CATEGORY = {
    "liquid": (1.0, "physical", "water-like liquid 1 g/mL"),
    "oil": (0.92, "fao_density", "vegetable oil about 0.92 g/mL"),
    "syrup": (1.4, "fao_density", "molasses or honey about 1.4 g/mL"),
    "grain": (0.8, "fao_density", "dry cereal or pulse grains about 0.8 g/mL"),
    "powder": (0.5, "fao", "ground spice or powder about 0.5 g/mL (2.5 g per 5 mL)"),
    "chopped_veg": (0.5, None, "assumption without source: chopped vegetable about 0.5 g/mL"),
    "chopped_herb": (0.2, None, "assumption without source: chopped fresh herb about 0.2 g/mL"),
}
PINCH_G = 0.3   # assumption: one pinch (tutam) about 1/16 çay kaşığı of a ground spice

def core_foods():
    rows = {}
    with (HERE.parents[1] / "veri/besin_veri/cikti/temel_besinler.csv").open(encoding="utf-8-sig") as fp:
        for r in csv.DictReader(fp): rows[f'{r["kaynak"]}:{r["kaynak_id"]}'] = r
    for f in ("supplementary_profiles_v10.json", "supplementary_profiles_v11.json"):
        for k, p in ia.read(f)["profiles"].items(): rows[k] = p["row"]
    return rows

def category(fid, foods):
    n = low(foods[fid].get("ad_en", "")); gr = foods[fid].get("grup_ad", "")
    if fid == "BLS_4_0:N110000" or any(w in n for w in ("milk", "buttermilk", "ayran", "vinegar", "juice", "water", "broth", "drink", "stock", "bouillon")) and "powder" not in n: return "liquid"
    if gr == "Yağlar" and "butter" not in n and "margarine" not in n and "tallow" not in n: return "oil"
    if any(w in n for w in ("molasses", "syrup", "honey", "grape must")) or fid == "BLS_4_0:S157000": return "syrup"
    if any(w in n for w in ("flour", "starch", "spices,", "ground", "powder", "cocoa", "paprika")): return "powder"
    if gr in ("Kurubaklagiller",) or any(w in n for w in ("rice", "bulgur", "lentil", "wheat", "barley", "semolina", "noodle", "pasta", "macaroni", "vermicelli", "cornmeal", "oat", "seeds, raw")): return "grain"
    if any(w in n for w in ("parsley", "dill", "mint", "basil", "coriander", "rocket", "cress", "spearmint", "thyme, fresh")): return "chopped_herb"
    if gr in ("Sebzeler",): return "chopped_veg"
    return None

def vetted_map():
    vet = collections.defaultdict(collections.Counter)
    def add(ing, fid):
        if ing and fid: vet[low(ing)][fid] += 1
    for _, layer in v12.layers() + [("v6", ia.read("quantity_recovery_v6.json")["rows"])]:
        for rows in layer.values():
            for s in rows.values(): add(s.get("ingredient"), s.get("food_id"))
    for f in ia.read("manifest.json")["recipe_files"]:
        for r in ia.read(f):
            for l in r["rows"]:
                if l.get("food_id"): add(l.get("ingredient"), l["food_id"])
    for k, v in CAT["food_mapping_candidates"].items(): vet[low(k)][v["id"]] += 100
    return vet

def rule(label, unit):
    for key in (label, ALIASES.get(label, label)):
        r = CAT["rules"].get(key, {}).get(unit)
        if r: return r, key
    return None, None

def density(label):
    for key in (label, ALIASES.get(label, label)):
        d = CAT["density"].get(key)
        if d: return d, key
    return None, None

def grams(label, fid, unit, q, foods):
    """returns (g, tier, basis, source_key, flags) or (None, reason)"""
    mid = (q[0] + q[1]) / 2
    if unit == "g": return mid, "metric", "recipe gives grams", "source_recipe", []
    if unit == "kg": return mid * 1000, "metric", "recipe gives kilograms", "source_recipe", []
    if unit in ("ml", "lt"):
        ml = mid * VOL[unit]; d, key = density(label)
        if d: return ml * d["g_ml"], "metric", f"recipe gives volume; density {d['g_ml']:.2f} g/mL ({key})", d["source"], []
        c = category(fid, foods)
        if c in ("liquid", "oil", "syrup"):
            dv, s, b = CATEGORY[c]; return ml * dv, "metric", f"recipe gives volume; {b}", s, []
        return None, "metric_volume_no_density"
    r, key = rule(label, unit)
    if r: return mid * r["g"], "catalog", f"{unit} = {r['g']} g for {key}: {r.get('basis', '')}", r["source"], []
    if unit in VOLUME:
        d, key = density(label)
        if d: return mid * VOL[unit] * d["g_ml"], "density", f"{unit} = {VOL[unit]} mL x {d['g_ml']:.2f} g/mL ({key})", d["source"], []
        for other in ("sb", "cb", "yk", "tk", "ck"):
            r2, key2 = rule(label, other)
            if r2:
                dv = r2["g"] / VOL[other]
                return mid * VOL[unit] * dv, "density", f"{unit} = {VOL[unit]} mL x {dv:.2f} g/mL, density from catalogue {other} = {r2['g']} g for {key2}", r2["source"], ["density_from_catalogue_cup_weight"]
        c = category(fid, foods)
        if c:
            dv, s, b = CATEGORY[c]
            tier = "category" if s else "category_assumption"
            return mid * VOL[unit] * dv, tier, f"{unit} = {VOL[unit]} mL x {dv} g/mL ({b})", s or "assumption", []
        return None, f"no_density_for_volume:{unit}"
    a = COUNT_ANALOG.get((label, unit))
    if a:
        r, key = rule(a[0], unit)
        if r: return mid * r["g"], "analog", f"{unit} = {r['g']} g, {a[1]}", r["source"], ["count_unit_analog"]
    if unit == "tutam" and (label in SPICE or category(fid, foods) in ("powder", "chopped_herb")):
        return mid * PINCH_G, "category_assumption", "tutam about 0.3 g (assumption: 1/16 çay kaşığı of ground spice)", "assumption", ["pinch_assumption"]
    if unit == "demet" and category(fid, foods) == "chopped_herb":
        r, key = rule("maydanoz", "demet")
        return mid * r["g"], "analog", f"demet = {r['g']} g, herb bunch from catalogue (maydanoz, dereotu, roka)", r["source"], ["count_unit_analog"]
    return None, f"no_weight_for_unit:{unit}"

def pick_food(label, vet):
    if label in vet:
        fid, n = vet[label].most_common(1)[0]
        return fid, "earlier_vetted_mapping", False, f"earlier mapping used {n} times"
    if label in V14_FOODS:
        fid, proxy, note = V14_FOODS[label]
        return fid, "v14_curated_mapping", proxy, note
    return None, None, None, None

def main():
    foods = core_foods(); vet = vetted_map()
    for fid, *_ in V14_FOODS.values(): assert fid in foods, fid
    recipes = {r["id"]: r for f in ia.read("manifest.json")["recipe_files"] for r in ia.read(f)}
    H = {}
    for f in ("handoff_MEB1.json", "handoff_MEB2.json", "handoff_MEB3.json", "handoff_TEZ6.json"):
        for x in ia.read(f)["records"]: H[(x["recipe_id"], x["row"])] = x
    gaps = ia.read("gap_resolution_v12.json")["recipes"]
    blocked = set(ia.read("corrections_v2.json").get("blocked_food_ids", []))
    layer = {}; open_rows = {}; tiers = collections.Counter(); reasons = collections.Counter()
    for rid, gv in sorted(gaps.items()):
        lines = {l["row"]: l for l in recipes[rid]["rows"]}
        for gr in gv["rows"]:
            row = gr["row"]; h = H[(rid, row)]; line = lines[row]
            def leave(reason, kind=None):
                open_rows.setdefault(rid, {})[str(row)] = dict(kind=kind or gr["kind"], labels=h["food_label_candidates"], reason=reason)
                reasons[reason.split(":")[0]] += 1
            if gr["kind"] == "water": leave("water_amount_not_given_flagged"); continue
            if gr["kind"].startswith("seasoning"): leave("seasoning_amount_not_given_flagged"); continue
            labs = []
            for l in h["food_label_candidates"]:
                n, eu, opt = normalize(l)
                if n in SALT or n in WATER: continue
                labs.append((n, eu, opt, l))
            if not labs: leave("salt_or_water_only_flagged", "seasoning"); continue
            if len(labs) > 1 and "alternative" not in h["flags"]:
                if all(n in SPICE for n, *_ in labs): leave("several_spices_without_split_flagged", "seasoning")
                else: leave("several_foods_in_one_row")
                continue
            label, eu, opt, orig = labs[0]
            units_here = {UNIT.get(low(m["unit_token"])) for m in h["measure_tokens"] if m.get("unit_token")}
            if label == "biber" and units_here & {"adet", "kg", "g"}: label = "yeşil biber"
            fid, ftier, proxy, fnote = pick_food(label, vet)
            if fid is None and label in SPICE: leave(f"spice_without_core_food_flagged:{label}", "seasoning"); continue
            if fid is None: leave(f"no_core_food_match:{label}"); continue
            if fid in blocked: leave(f"core_food_blocked:{fid}"); continue
            flags = list(h["flags"]) + (["optional_ingredient"] if opt else []) + (["first_of_alternatives"] if len(labs) > 1 else [])
            if gr["kind"] == "missing_food_match":
                g = line["g"]; gt = ("from_recipe", "grams already in the recipe row", "source_recipe", [])
                unit = "g"; q = None
            else:
                toks = [(parse_q(m.get("quantity_token")), UNIT.get(low(m["unit_token"])) if m.get("unit_token") else None, m) for m in h["measure_tokens"]]
                toks = [t for t in toks if t[0]]
                metric = [t for t in toks if t[1] in METRIC]
                if metric: chosen = metric[0]
                elif eu and toks: chosen = (toks[0][0], eu, toks[0][2])   # unit written inside the label, e.g. "yemek kaşık un"
                else: chosen = next((t for t in toks if t[1]), toks[0] if toks else None)
                if chosen is None:
                    if label in SPICE or category(fid, foods) == "powder": leave("spice_amount_not_given_flagged", "seasoning")
                    else: leave("no_amount_in_source")
                    continue
                q, unit, _ = chosen
                if unit is None: unit = eu
                if unit is None and (rule(label, "adet")[0] or COUNT_ANALOG.get((label, "adet"))): unit = "adet"
                if unit is None: leave(f"amount_without_unit:{label}"); continue
                if gr["units"] and "kaşık" == low(gr["units"]): flags.append("spoon_size_unspecified_assumed_tablespoon")
                res = grams(label, fid, unit, q, foods)
                if res[0] is None: leave(f"{res[1]}:{label}"); continue
                g, *gt = res; gt = tuple(gt)
            if not (math.isfinite(g) and 0 < g <= 3000): leave(f"implausible_grams:{g}"); continue
            qtier, basis, skey = gt[0], gt[1], gt[2]; flags += gt[3] if len(gt) > 3 else []
            tiers[qtier] += 1
            layer.setdefault(rid, {})[str(row)] = dict(
                expected_status=gr["kind"], ingredient=orig, normalized_label=label, food_id=fid, g=round(g, 2), proxy=bool(proxy),
                quantity_method="v14_standard_measure", quantity_tier=qtier, unit=unit,
                quantity_range=list(q) if q else None, mass_range_g=[round(g * q[0] / ((q[0] + q[1]) / 2), 2), round(g * q[1] / ((q[0] + q[1]) / 2), 2)] if q else [g, g],
                basis=basis, food_tier=ftier, food_note=fnote,
                source_url=SRC.get(skey, skey) if skey not in ("source_recipe",) else recipes[rid]["source"]["url"],
                recipe_source_url=recipes[rid]["source"]["url"], source_row_sha256=h["source_sha256"], flags=flags,
                reason="V14 standard household measure (estimate tier); not a measured amount")
    out = dict(version=14, release_approved=False,
               policy=__doc__.strip(), category_densities={k: dict(g_ml=v[0], source=SRC.get(v[1]) if v[1] else "assumption, no source", basis=v[2]) for k, v in CATEGORY.items()},
               pinch_g=PINCH_G, curated_food_map={k: dict(food_id=v[0], proxy=v[1], note=v[2], core_name=foods[v[0]].get("ad_en")) for k, v in V14_FOODS.items()},
               metrics=dict(rows_filled=sum(len(x) for x in layer.values()), recipes_touched=len(layer), quantity_tiers=dict(tiers),
                            rows_left_open=sum(len(x) for x in open_rows.values()), open_reasons=dict(reasons)),
               rows=layer, open_rows=open_rows)
    (HERE / "standard_measure_v14.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(out["metrics"], ensure_ascii=False, indent=1))

if __name__ == "__main__":
    main()
