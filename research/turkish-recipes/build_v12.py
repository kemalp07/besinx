"""V12 inputs (research only): USDA Release 6 retention rows, ingredient groups, cooking-method classes.
Writes retention_factors_v12.json and method_classes_v12.json. Core CSV is not touched.
Run from this folder: python3 build_v12.py
"""
import json
from pathlib import Path
HERE = Path(__file__).resolve().parent

R6_URL = "https://www.ars.usda.gov/ARSUserFiles/80400525/Data/retn/retn06.pdf"
R6_COPY = "https://corpora.tika.apache.org/base/docs/govdocs1/672/672061.pdf"
COLS = ["Ca","Fe","Mg","P","K","Na","Zn","Cu","VitC","Thiamin","Riboflavin","Niacin","B6","FolateFood","FolicAcid","FolateTotal",
        "Choline","B12","VitA_IU","VitA_RE","Alcohol","BetaCarotene","AlphaCarotene","BetaCryptoxanthin","Lycopene","LuteinZeaxanthin"]
# Our 29 nutrient keys -> Release 6 column. Macros and D, E, K have no factor (Release 6 gives none for D, E, K).
KEYMAP = {"sodyum_mg":"Na","potasyum_mg":"K","kalsiyum_mg":"Ca","magnezyum_mg":"Mg","fosfor_mg":"P","demir_mg":"Fe","cinko_mg":"Zn",
          "vit_a_ug_rae":"VitA_RE","vit_c_mg":"VitC","tiamin_mg":"Thiamin","riboflavin_mg":"Riboflavin","niasin_mg":"Niacin",
          "vit_b6_mg":"B6","vit_b12_ug":"B12","folat_ug_dfe":"FolateTotal"}

def x(s):
    out = []
    for tok in s.split():
        if "x" in tok:
            v, n = tok.split("x"); out += [int(v)] * int(n)
        else:
            out.append(int(tok))
    assert len(out) == 26, (s, len(out))
    return out

# Verbatim Release 6 rows (code: description, 26 values in COLS order). "100x8" = eight values of 100.
ROWS = {
 "0001":("CHEESE,BAKED","100 100 100 100 100 100 100 100 65 75 100 100 75 80 80 80 75 55 100 100 100 100 100 100 100 100"),
 "0005":("CHEESE,COOKED W/LIQUID","100 100 100 100 100 100 100 100 65 75 100 100 75 80 80 80 75 55 100 100 100 100 100 100 100 100"),
 "0101":("EGGS,BAKED","100x8 80 80 95 90 95 75 75 75 80 80 100x8"),
 "0103":("EGGS,FRIED,SCRAMBLED","100x8 80 85 95 95 95 75 75 75 85 85 100x8"),
 "0105":("EGGS,HARD COOKED","100x8 80 85 95 95 95 75 75 75 80 85 100x8"),
 "2152":("MILK,HEATED APPROX 10MIN","100x8 85 90 100 100 90 85 85 85 90 80 100x8"),
 "0805":("CHICKEN,ROASTED","95 90 75 80 80 80 100 95 80 70 90 80 80 60 60 60 70 65 75 75 100 75 75 75 75 75"),
 "0803":("CHICKEN,FRIED,WO/COATING","95 90 75 80 80 80 100 95 80 70 90 80 80 60 60 60 70 65 75 75 100 75 75 75 75 75"),
 "0856":("CHICKEN,SIMMERED,W/DRIPPINGS","100x8 85 75 100 95 65 70 70 70 70 65 80 80 100 80 80 80 80 80"),
 "0301":("FLOUR/MEAL,BAKED","100x8 80 80 90 90 90 70 70 70 95 100 90 90 100 90 90 90 90 90"),
 "0302":("FLOUR/MEAL,BOILED,STEAMED","100x8 80 80 90 90 90 70 70 70 95 100 90 90 100 90 90 90 90 90"),
 "0305":("FLOUR/MEAL,SAUTEED","100x8 80 75 90 90 90 65 65 65 95 100 85 85 100 85 85 85 85 85"),
 "0380":("PASTA,BAKED","100x8 80 80 90 90 90 70 70 70 95 100 95 95 100 95 95 95 95 95"),
 "0381":("PASTA,BOILED,DRAINED","95 75 85 85 30 50 100 90 70 65 75 65 80 70 70 70 95 100 95 95 100 95 95 95 95 95"),
 "0384":("PASTA,BOILED,NOT DRAINED","100x8 80 80 90 90 90 70 70 70 95 100 95 95 100 95 95 95 95 95"),
 "0431":("RICE,COOKED,DRAINED","95 90 95 90 85 95 95 90 75 75 90 95 90 60 60 60 100 100 95 95 100 95 95 95 95 95"),
 "0432":("RICE,COOKED,WATER USED","100 95 100 95 95 100 100 95 80 80 90 100 95 70 70 70 100 100 95 95 100 95 95 95 95 95"),
 "0433":("RICE,SAUTEED+SIMMERED","100 95 100 95 95 100 100 95 70 75 85 100 90 60 60 60 100 100 90 90 100 90 90 90 90 90"),
 "0151":("FRUITS,FRESH,BAKED","95 100 100 100 90 100 100 90 80 80 95 90 95 60 60 60 100 100 85 85 100 85 85 85 85 85"),
 "0153":("FRUITS,SAUTEED","95 100 100 100 90 100 100 90 70 80 90 90 90 50 50 50 100 100 75 75 100 75 75 75 75 75"),
 "0155":("FRUITS,STEWED","95 100 100 100 90 100 100 90 70 80 90 90 90 50 50 50 100 100 75 75 100 75 75 75 75 75"),
 "0251":("DRIED FRUITS,BAKED","95 100 100 100 90 100 100 90 80 80 95 90 95 60 60 60 100 100 85 85 100 85 85 85 85 85"),
 "0255":("DRIED FRUITS,STEWED","95 100 100 100 90 100 100 90 70 80 90 90 90 50 50 50 100 100 75 75 100 75 75 75 75 75"),
 "2201":("NUTS,BAKED,W/DRIPPINGS","100x8 80 85 95 95 95 80 80 80 100 100 95 95 100 95 95 95 95 95"),
 "2203":("NUTS,ROASTED","100 100 100 80 100 95 100 100 80 85 95 95 95 80 80 80 100 100 80 80 100 80 80 80 80 80"),
 "3001":("VEG,GREENS,BAKED","100x8 70 90 95 95 95 75 75 75 100 100 95 95 100 95 95 95 95 95"),
 "3004":("GREENS,BOILED,LITTLE WATER,DRAIN","95 95 95 90 90 95 95 95 60 85 95 90 90 65 65 65 100 100 95 95 100 95 95 95 95 95"),
 "3005":("GREENS,BOILED,WATER COVER,DRAIN","95 95 95 85 85 95 95 95 55 80 90 85 85 60 60 60 100 100 95 95 100 95 95 95 95 95"),
 "3006":("GREENS,BOILED,WATER USED","100x8 70 90 95 95 95 75 75 75 100 100 95 95 100 95 95 95 95 95"),
 "3015":("GREENS,STIR FRY","100x8 85 90 95 95 95 85 85 85 100 100 90 90 100 90 90 90 90 90"),
 "3451":("ROOTS,BAKED","100x8 75 90 95 95 95 80 80 80 100 100 95 95 100 95 95 95 95 95"),
 "3454":("ROOTS,BOILED,DRAINED,LITTLE WATER","95 95 95 90 90 95 95 95 70 85 95 95 95 70 70 70 100 100 90 90 100 90 90 90 90 90"),
 "3455":("ROOTS,BOILED,DRAINED,WATER COVER","95 95 95 90 90 95 95 95 65 80 90 90 90 65 65 65 100 100 90 90 100 90 90 90 90 90"),
 "3456":("ROOTS,BOILED,WATER USED","100x8 75 90 95 95 95 80 80 80 100 100 90 90 100 90 90 90 90 90"),
 "3460":("ROOTS,SAUTEED","100x8 75 85 95 95 95 70 70 70 100 100 85 85 100 85 85 85 85 85"),
 "3751":("TOMATOES,BOILED/BAKED","100x8 95 95 95 95 95 70 70 70 90 100 95 95 100 95 95 95 95 95"),
 "3752":("TOMATOES,FRIED/BROILED","100x8 95 95 95 95 95 70 70 70 90 100 90 90 100 90 90 90 90 90"),
 "3771":("VEG OTHER,BAKED","100x8 85 90 95 95 95 85 85 85 100 100 95 95 100 95 95 95 95 95"),
 "3774":("VEG OTHER,BOILED,LITTLE WATER,DRAINED","95 95 95 90 90 95 95 95 80 85 95 90 90 70 70 70 100 100 90 90 100 90 90 90 90 90"),
 "3775":("VEG OTHER,BOILED,WATER COVER,DRAINED","95 95 95 90 90 95 95 95 75 80 90 85 85 65 65 65 100 100 90 90 100 90 90 90 90 90"),
 "3776":("VEG OTHER,BOILED,WATER USED","100x8 85 90 95 95 90 85 85 85 100 100 95 95 100 95 95 95 95 95"),
 "3780":("VEG OTHER,FRIED","100x8 85 85 95 90 90 70 70 70 90 100 85 85 100 85 85 85 85 85"),
 "3785":("VEG OTHER,STIR FRY","100x8 85 90 95 95 95 80 80 80 90 100 90 90 100 90 90 90 90 90"),
 "3302":("POTATOES,BAKED IN CASSEROLE","100x8 80 80 95 95 95 75 75 75 100x10"),
 "3309":("POTATOES,BOILED (PARED),WATER USED","100x8 80 80 95 95 95 90 90 90 100x10"),
 "3315":("POTATOES,FRIED","100x8 80 80 95 95 95 75 75 75 95 100 100x8"),
 "0502":("LEGUMES 15/20 MIN,WATER USED","90 90 85 95 80 95 90 75 70 70 80 75 75 65 65 65 100 100 90 90 100 90 90 90 90 90"),
 "0522":("LEGUMES 45/75 MIN,WATER USED","90 85 80 90 75 95 90 70 70 65 75 70 70 50 50 50 100 100 90 90 100 90 90 90 90 90"),
 "0524":("LEGUMES 45/75 MIN,BOILED+BAKED","90 85 80 90 75 95 90 70 65 60 70 65 65 45 45 45 100 100 85 85 100 85 85 85 85 85"),
 "0550":("LEGUMES,REHEATED","100x8 95x8 100x10"),
 "0601":("BEEF,ROASTED","90 100 85 85 80 85 100 100 80 55 95 75 50 95 95 95 90 70 75 75 100 75 75 75 75 75"),
 "0603":("BEEF,BROILED,GROUND","100 95 85 90 85 85 100 100 80 80 95 90 60 85 85 85 90 80 75 75 100 75 75 75 75 75"),
 "0605":("BEEF,FRIED","100 95 85 90 85 85 100 100 80 70 90 80 60 85 85 85 90 80 75 75 100 75 75 75 75 75"),
 "0652":("BEEF,BRAISED,W/DRIPPINGS","100x8 85 60 100 90 50 70 70 70 90 75 80 80 100 80 80 80 80 80"),
 "0750":("(same values as 0652 in Release 6)","100x8 85 60 100 90 50 70 70 70 90 75 80 80 100 80 80 80 80 80"),
 "1001":("LAMB,BROILED","100 95 85 85 85 85 100 90 80 60 90 80 65 70 70 70 90 80 75 75 100 75 75 75 75 75"),
 "1004":("LAMB,ROASTED","100 100 80 85 75 75 100 80 80 60 90 80 75 85 85 85 90 75 75 75 100 75 75 75 75 75"),
 "1052":("LAMB,BROWNED,SIMMERED,W/DRIPPINGS","100x8 85 45 85 95 70 65 65 65 90 75 80 80 100 80 80 80 80 80"),
 "2002":("VEAL,BRAISED,W/DRIPPINGS","100x8 85 60 95 95 65 70 70 70 90 70 80 80 100 80 80 80 80 80"),
 "2302":("FINFISH <5% FAT,BAKED,W/DRIPPINGS","100x8 85 95 100 100 95 95 95 95 100 95 90 90 100 90 90 90 90 90"),
 "2310":("FINFISH <5% FAT,FRIED,W/COATING","100x8 80 85 95 100 90 90 90 90 100 90 85 85 100 85 85 85 85 85"),
 "2309":("FINFISH <5% FAT,FRIED,WO/COATING","100x8 80 85 95 100 90 90 90 90 100 90 85 85 100 85 85 85 85 85"),
}
FACTORS = {c: {"desc": d, "values": dict(zip(COLS, x(v)))} for c, (d, v) in ROWS.items()}

# Ingredient group per food id (only ids used by the 154 complete recipes). None = no Release 6 factor (carried raw).
G = {}
def grp(name, *ids):
    for i in ids: G[i] = name
grp("none", "BLS_4_0:N110000","BLS_4_0:Q120000","BLS_4_0:Q320000","USDA_SR:173430","USDA_SR:172346","USDA_SR:169655","USDA_SR:173468",
    "USDA_SR:170923","USDA_SR:170931","USDA_SR:170932","USDA_SR:171328","USDA_SR:171329","USDA_SR:172239","BLS_4_0:Q901000",
    "BLS_4_0:S157000","BLS_4_0:S711000","BLS_4_0:R122000","RES_V10:YEAST_FRESH","RES_V10:BAKING_POWDER_TR","RES_V10:SODIUM_BICARBONATE")
grp("precooked", "BLS_4_0:U981700","USDA_SR:169393")
grp("legume_precooked", "USDA_SR:173757","USDA_SR:172421")
grp("beef", "BLS_4_0:U070100","BLS_4_0:U291100")
grp("veal", "BLS_4_0:U030100","BLS_4_0:U371100","BLS_4_0:U402000")
grp("lamb", "BLS_4_0:U727100","BLS_4_0:U886100","USDA_SR:172508","USDA_SR:172637","USDA_SR:174370")
grp("poultry", "BLS_4_0:V4A5100")
grp("fish_lean", "BLS_4_0:T422100")
grp("egg", "USDA_SR:171287","USDA_SR:172184")
grp("dairy_liquid", "BLS_4_0:M113200","USDA_SR:172217","USDA_SR:171284","USDA_SR:171304","USDA_SR:170859")
grp("cheese", "BLS_4_0:M410700","USDA_SR:167735","USDA_SR:170850","USDA_SR:171248","USDA_SR:172215","USDA_SR:173420","USDA_SR:173435")
grp("cereal", "BLS_4_0:B821000","BLS_4_0:C119100","BLS_4_0:C211000","BLS_4_0:C216000","BLS_4_0:C219200","BLS_4_0:C443000","BLS_4_0:C446000",
    "USDA_SR:168933","USDA_SR:169761","USDA_SR:170288","USDA_SR:172791")
grp("pasta", "USDA_SR:168927","USDA_SR:169738","USDA_SR:169755")
grp("rice", "BLS_4_0:C351000","BLS_4_0:C352000")
grp("legume_red_lentil", "BLS_4_0:H730000")
grp("legume_dry", "BLS_4_0:H750100","USDA_SR:172420","USDA_SR:175202")
grp("veg_leafy", "BLS_4_0:G130100","BLS_4_0:G250100","BLS_4_0:G460100","USDA_SR:169226","USDA_SR:169256","USDA_SR:169975","USDA_SR:169991",
    "USDA_SR:169997","USDA_SR:172233","USDA_SR:173475")
grp("veg_root", "BLS_4_0:G470100","BLS_4_0:G480100","BLS_4_0:G482100","BLS_4_0:G620100","BLS_4_0:G660100","BLS_4_0:G680100",
    "USDA_SR:169230","USDA_SR:170499")
grp("potato", "BLS_4_0:K110100")
grp("tomato", "BLS_4_0:G561100","BLS_4_0:R160000","RES_V10:PEPPER_PASTE")
grp("veg_other", "BLS_4_0:G312100","BLS_4_0:G431100","BLS_4_0:G510100","BLS_4_0:G543100","BLS_4_0:G553100","BLS_4_0:G570100",
    "BLS_4_0:G582100","BLS_4_0:G730100","USDA_SR:168448","USDA_SR:169251","USDA_SR:169961","USDA_SR:169986","USDA_SR:170010",
    "USDA_SR:170419","USDA_SR:170427")
grp("fruit", "BLS_4_0:F110100","BLS_4_0:F413100","USDA_SR:167746","USDA_SR:167747")
grp("fruit_dried", "BLS_4_0:F840100","USDA_SR:168165","USDA_SR:173941","RES_V11:CHESTNUT_DRIED_IN_SHELL")
grp("nut", "BLS_4_0:H130100","BLS_4_0:H250100","BLS_4_0:H320100","USDA_SR:170150","USDA_SR:170187")

# (group, cooking condition) -> Release 6 code. 'analog' marks a choice outside the code's own food description.
M = {
 "beef":   {"simmer":"0652","braise":"0652","boil_drained":"0652","saute":"0605","fry":"0605","bake":"0601","grill":"0601","bake_mince":"0750","grill_mince":"0603"},
 "veal":   {"simmer":"2002","braise":"2002","boil_drained":"2002","saute":"0605a","fry":"0605a","bake":"0601a","grill":"0601a","bake_mince":"0750a","grill_mince":"0603a"},
 "lamb":   {"simmer":"1052","braise":"1052","boil_drained":"1052","saute":"0605a","fry":"0605a","bake":"1004","grill":"1001","bake_mince":"0750a","grill_mince":"1001"},
 "poultry":{"simmer":"0856","braise":"0856","bake":"0805","saute":"0803","fry":"0803","grill":"0805"},
 "fish_lean":{"fry":"2309","fry_coated":"2310","bake":"2302","saute":"2309"},
 "egg":    {"bake":"0101","fry":"0103","saute":"0103","simmer":"0105a","braise":"0105a","boil_drained":"0105","grill":"0101a"},
 "dairy_liquid":{"simmer":"2152","braise":"2152","bake":"2152a","saute":"2152a","fry":"2152a","heat":"2152"},
 "cheese": {"bake":"0001","simmer":"0005","braise":"0005","saute":"0005a","fry":"0001a","heat":"0005a"},
 "cereal": {"bake":"0301","simmer":"0302","braise":"0302","boil_drained":"0381a","saute":"0305","fry":"0305a","pilaf":"0302a","heat":"0302a"},
 "pasta":  {"boil_drained":"0381","simmer":"0384","bake":"0380","pilaf":"0384a","saute":"0384a"},
 "rice":   {"pilaf":"0433","simmer":"0432","braise":"0432","boil_drained":"0431","bake":"0432a"},
 "legume_red_lentil":{"simmer":"0502","braise":"0502"},
 "legume_dry":{"simmer":"0522","braise":"0522","boil_drained":"0524a","bake":"0524"},
 "legume_precooked":{"simmer":"0550","braise":"0550","heat":"0550","bake":"0550","saute":"0550"},
 "veg_leafy":{"simmer":"3006","braise":"3006","boil_drained":"3005","boil_drained_little":"3004","saute":"3015","fry":"3015a","bake":"3001","grill":"3001a","pilaf":"3006a","heat":"3015a"},
 "veg_root":{"simmer":"3456","braise":"3456","boil_drained":"3455","saute":"3460","fry":"3460a","bake":"3451","grill":"3451a","pilaf":"3456a","heat":"3460a"},
 "potato": {"bake":"3302","simmer":"3309","braise":"3309","boil_drained":"3309a","fry":"3315","saute":"3315a","grill":"3302a"},
 "tomato": {"simmer":"3751","braise":"3751","bake":"3751","saute":"3752","fry":"3752","grill":"3752","pilaf":"3751a","heat":"3752a"},
 "veg_other":{"simmer":"3776","braise":"3776","boil_drained":"3775","boil_drained_little":"3774","fry":"3780","saute":"3785","bake":"3771","grill":"3771a","pilaf":"3776a"},
 "fruit":  {"simmer":"0155","braise":"0155","bake":"0151","saute":"0153","heat":"0155a"},
 "fruit_dried":{"simmer":"0255","braise":"0255","bake":"0251","heat":"0255a"},
 "nut":    {"bake":"2201","saute":"2203","fry":"2203a","simmer":"2201a","heat":"2203a"},
}
GROUP_NOTES = {
 "none":"water, fats, sugar, salt, dried spices, tahini, grape syrup, cocoa, vinegar, leavening: Release 6 gives no factor; carried raw",
 "precooked":"already cooked or canned item (canned stock, canned grape leaves): carried as matched",
 "veal":"veal braised code 2002 is direct; fried/roasted/ground veal use beef codes as analog",
 "lamb":"lamb fried and ground lamb use beef codes as analog",
 "cereal":"bulgur, semolina, starch, phyllo, bread crumbs and maize flour use FLOUR/MEAL codes as analog; home dough boiled and drained uses PASTA,BOILED,DRAINED as analog",
 "veg_root":"onion, garlic, leek, carrot, celeriac, radish, shallot use the ROOTS,ETC codes; classification of bulbs under roots is an analog",
 "tomato":"tomato paste and pepper paste use tomato codes as analog",
 "fruit_dried":"dried chestnut in shell uses DRIED FRUITS,STEWED as analog",
}

def code_for(group, cond):
    if group in ("none", "precooked") or cond == "raw":
        return None, False
    m = M[group]; c = m.get(cond)
    if c is None:
        return "MISSING", False
    return c.rstrip("a"), c.endswith("a")

json.dump({"version":12, "release_approved":False,
  "source":"USDA Table of Nutrient Retention Factors, Release 6 (Dec 2007)", "source_url":R6_URL, "read_from_copy":R6_COPY,
  "read_note":"Rows transcribed from the stored copy through a fetch tool; percentages rounded to nearest 5 by USDA. Kemal can verify each code against retn06.pdf.",
  "columns":COLS, "nutrient_keys":KEYMAP, "no_factor_keys":["enerji_kcal","su_g","protein_g","yag_g","doymus_yag_g","tekli_doymamis_g",
  "coklu_doymamis_g","kolesterol_mg","karbonhidrat_g","seker_g","lif_g","vit_d_ug","vit_e_mg","vit_k_ug"],
  "no_factor_note":"Release 6 has no D, E, K factors; these and macronutrients are carried raw (D/E/K therefore an upper bound after cooking).",
  "rule":"EuroFIR (Vasquez-Caicedo et al. 2007, p.22): retention at ingredient level, yield at recipe level.",
  "factors":FACTORS, "groups":G, "group_notes":GROUP_NOTES, "method_map":M}, open(HERE/"retention_factors_v12.json","w"), ensure_ascii=False, indent=1)
print(len(FACTORS), "codes,", len(G), "food ids")

# ---------------------------------------------------------------------------
# Cooking-method classes for the 154 complete recipes.
# Fields: id | default condition | overrides (row:cond or group=cond, comma separated) | confidence | blockers | warnings | note (own words)
# Conditions: raw simmer braise saute fry fry_coated bake bake_mince grill grill_mince pilaf heat boil_drained boil_drained_little
# Confidence: meb_page_read = method read on the MEB page itself (fetched 2026-12-11);
#             thesis_name_inferred = TEZ656367 standard recipe, method inferred from the dish name only (thesis method text not read).
# Blockers stop release; warnings are shown with the result.
MEB = "meb_page_read"; TEZ = "thesis_name_inferred"
SPEC = r"""
MEB1-009|simmer|3:saute|M||kisnis_handling_not_stated|wheat and yogurt boiled in the soup; onion sauteed in butter on top
MEB1-017|simmer||M||dill_handling_not_stated|broad beans and onion briefly sauteed then boiled; yogurt-egg-flour liaison boiled in
MEB1-021|simmer|5:saute|M||strawberry_cooking_water_fate_not_stated|strawberries boiled, drained and squeezed before going into the soup; corn and beans boiled in the soup
MEB1-037|simmer|legume_precooked=simmer|M|||erişte boiled in the soup (water kept); cooked legumes added
MEB1-041|simmer||M|||beans sauteed then boiled with the yogurt mix
MEB1-071|simmer|4:saute|M|||flour dough boiled in water; mint sizzled in oil on top
MEB1-089|simmer|3:boil_drained,2:saute,5:raw,7:raw|M||bean_cooking_water_fate_not_stated|beans boiled and drained; roux; stock; yogurt and dill added at the end
MEB1-155|braise||M|||layered in an earthenware pot and cooked in the oven in its own juices
MEB1-157|braise||M|||meat and onion sauteed, then simmered with a little water; apple added for the last minutes
MEB1-179|braise||M|||wheat and lamb neck cooked with water in an earthenware pot in a wood oven for hours
MEB1-193|boil_drained|4:saute,5:saute,7:raw|M|oil_use_unclear||raw bulgur shell, sauteed filling, köfte boiled and lifted out; the 210 g sunflower oil exceeds a filling saute and optional frying is mentioned
MEB1-227|bake||M|||chops on tomato, pepper and garlic, covered with foil in a hot oven
MEB1-243|braise|4:simmer,6:simmer|M|||lamb sauteed in olive oil, greens on top, low heat with a little water, flour-lemon liaison
MEB1-251|braise|10:fry,11:fry,12:fry,13:fry,14:fry,15:fry|M|only_strained_meat_mix_served|optional_kasar_not_in_list|meat stew strained and wrapped in pan-cooked crepes, then baked
MEB1-255|grill_mince|3:bake,4:grill,5:grill|M|||lamb mince on skewers over embers; tomato and pepper roasted on embers; spices raw at serving
MEB1-277|grill_mince||M||side_salads_not_in_list|minced beef patties over charcoal
MEB1-285|braise||M|||vegetables and lamb layered in a clay pot with a little water, low heat
MEB1-289|braise||M|||meat and vegetables sealed in a clay jug over the fire
MEB1-303|boil_drained|5:raw,6:raw,7:raw,10:saute|M|||raw köfte balls boiled and drained; cooked chickpeas with raw garlic yogurt; mint sizzled on top
MEB2-007|bake||M|||flat bread cooked on a hot griddle (sac)
MEB2-039|bake|8:saute|M|||filling flour roasted in butter; brushed with yolk and baked
MEB2-045|bake||M||griddle_oil_split_not_stated|flat bread cooked on an oiled griddle
MEB2-053|boil_drained|8:raw,7:raw|M||dough_cooking_water_fate_not_stated|dough squares boiled and lifted out; butter-pepper sizzle; raw garlic yogurt
MEB2-067|bake|11:simmer|M|||raw pumpkin-walnut filling baked in dough; boiled syrup poured on
MEB2-081|boil_drained|4:saute|M||yogurt_served_alongside_not_in_list|dough pieces boiled and drained; garlic butter on top
MEB2-083|simmer|2:simmer|M|topping_mince_and_paste_not_in_list||dough boiled and served with its water; the method adds a mince-paste topping that is not in the ingredient list
MEB2-093|pilaf|2:heat|M|||rice pilaf with stock; raisins warmed in butter
MEB2-103|pilaf|1:boil_drained|M||lentil_cooking_water_fate_not_stated|lentils boiled; bulgur cooked until the water is absorbed; butter poured on
MEB2-109|pilaf|3:saute,4:saute,6:saute,7:raw|M||cooking_water_not_in_list|rice pilaf with sauteed onion, garlic, carrot and mince; the method adds water that has no amount in the list
MEB2-127|boil_drained|5:raw,6:raw|M|||filled dumplings boiled and drained; raw garlic yogurt; hot butter
MEB2-135|bake|4:raw,5:raw|M|||yufka cooked on a griddle; raw garlic yogurt; melted butter
MEB2-147|bake|9:raw|M|pan_oil_not_in_list||batter cooked on a griddle or non-stick pan (oil amount not given), dipped in syrup; raw walnut
MEB2-155|bake||M|||filled dough cooked in a dry pan; butter brushed on
MEB2-161|bake||M|||dough with raw yogurt-egg filling baked
MEB2-181|fry|4:raw|M|fry_oil_uptake_unknown||batter poured into hot oil and fried; sugar stirred in afterwards
MEB2-183|bake|11:simmer|M||syrup_preparation_not_stated|layered pastry with walnut and starch baked; syrup poured on
MEB2-191|simmer|4:raw|M|only_fruit_served_syrup_fate_unknown|walnut_handling_not_stated|apricots boiled in sweet water and lifted out; hot butter on top
MEB2-201|fry|1:simmer|M||frying_fat_not_separate_in_list|cream boiled with oil, flours stirred in, then fried on both sides
MEB2-203|fry|1:simmer|M||frying_vessel_not_stated|milk boiled with soda, flour worked in, fried on one side; sugar on top
MEB2-207|fry|7:simmer|M|fry_oil_uptake_unknown|lemon_use_not_stated|kadayıf around walnut, dipped in egg, fried in 920 g oil, then soaked in syrup
MEB2-211|saute||M||sugar_water_heating_not_stated|flour roasted in butter; sugar-water mixed in
MEB2-213|simmer|3:raw|M||walnut_roasting_not_stated|flour porridge; browned butter on top
MEB2-217|bake|12:simmer|M|||pastry baked; syrup boiled with lemon
MEB2-219|simmer||M|||chestnuts pressure-cooked; sugar boiled into the same water, which is kept
MEB2-221|saute|3:raw|M||hazelnut_handling_not_stated|flour dry-roasted with no fat; grape syrup mixed in unheated
MEB2-223|fry|3:raw|M|||egg batter cooked in butter like an omelette, then simmered in grape syrup and water
MEB2-227|simmer|2:raw|M|||dried apricots stewed until the water is absorbed; walnut and sugar added
MEB2-233|simmer|5:saute|M|||flour and corn porridge; walnuts sauteed in butter on top
MEB2-243|simmer||M|||corn flour cooked in salted water; butter and grape syrup on top
MEB2-251|simmer|4:raw|M||sesame_roasting_not_stated|flour cooked in water; grape syrup raw on top
MEB2-257|simmer||M|raisin_pulp_strained_off||raisins boiled and pressed through a sieve; only the juice goes on
MEB2-259|saute|2:saute|M|butter_use_partly_stated||cheese, flour and semolina cooked in butter, then baked briefly; only a third of the butter's use is stated
MEB2-261|saute||M|||cheese softened in a pan, flour and sugar stirred in; butter on top
MEB2-263|bake|1:bake|M|||cheese dough balls baked, then simmered in syrup
MEB2-279|saute||M|||flour roasted in butter for a long time; walnut roasted in; grape syrup cooked in
MEB3-019|raw|1:boil_drained|M||bean_cooking_water_fate_not_stated|dry broad beans boiled and mashed with raw tahini, garlic, lemon and oil
MEB3-033|braise||M|||peas, rice and onion cooked covered with a little water and butter
MEB3-093|boil_drained|8:saute,9:saute,11:saute|M|||bulgur dumplings boiled and lifted out; onion, garlic and pepper paste sauteed for the sauce
MEB3-103|braise|1:saute,5:raw|M|||onion sauteed, tomato and parsley stewed; mint added after cooking
MEB3-105|raw|1:boil_drained|M|||mustard greens boiled and drained; raw garlic-lemon-oil dressing
MEB3-147|fry|3:fry|M|fry_oil_uptake_unknown||cheese-egg coated aubergine fried in 420 g oil
MEB3-169|braise|6:raw,7:raw|M||cooked_in_oven_or_stovetop|blanched chard wrapped round bulgur and lor and cooked; raw garlic yogurt
MEB3-175|fry||M|||onion fried in butter; eggs cooked on top
MEB3-233|fry|2:saute,3:raw,4:raw|M|frying_oil_not_in_list||aubergine fried (frying oil not in the list), tomato cooked in olive oil; raw garlic yogurt
MEB3-243|saute|1:boil_drained,3:raw|M||parsley_use_not_stated|beans boiled and drained, then sauteed with onion, paste and walnut
MEB3-269|raw|1:boil_drained_little|M|||radika boiled briefly and lifted out; raw dressing and strained yogurt
TEZ656367-001|fry_coated|2:fry,4:raw,5:raw,6:raw,8:raw|T|fry_oil_uptake_unknown||trout coated in flour and fried; raw salad and lemon
TEZ656367-002|fry|3:raw,4:raw,5:raw,7:raw|T||pan_oil_assumed_absorbed|trout fried in a little oil; raw salad
TEZ656367-003|fry|3:raw,4:raw,5:raw,7:raw|T||pan_oil_assumed_absorbed|trout fried in a little oil; raw salad
TEZ656367-004|braise||T|||vegetable and veal stew
TEZ656367-005|braise||T|||vegetable and veal stew
TEZ656367-006|braise||T|||vegetable and veal stew
TEZ656367-007|bake|4:bake_mince,15:boil_drained,16:heat|T|||meat loaf baked; mashed boiled potato with warm milk
TEZ656367-008|bake|4:bake_mince,15:boil_drained,16:heat|T|||meat loaf baked; mashed boiled potato with warm milk
TEZ656367-009|bake|4:bake_mince,15:boil_drained,16:heat|T|||meat loaf baked; mashed boiled potato with warm milk
TEZ656367-010|bake||T||roast_or_pot_roast_unknown|veal roast (oven assumed)
TEZ656367-011|bake||T||roast_or_pot_roast_unknown|veal roast (oven assumed)
TEZ656367-012|bake||T||roast_or_pot_roast_unknown|veal roast (oven assumed)
TEZ656367-013|simmer||T|||apple compote
TEZ656367-014|simmer||T|||apple compote; cinnamon stick removed before serving
TEZ656367-015|simmer||T|||apple compote; cinnamon and cloves removed before serving
TEZ656367-016|simmer||T|||red lentil soup
TEZ656367-017|simmer||T|||red lentil soup
TEZ656367-018|simmer||T|||red lentil soup
TEZ656367-019|bake|6:bake_mince,21:boil_drained,22:heat|T|||köfte baked with cheese, tomato and pepper; mashed boiled potato with warm milk
TEZ656367-020|bake|6:bake_mince,22:boil_drained,23:heat|T|||köfte baked with cheese, tomato and pepper; mashed boiled potato with warm milk
TEZ656367-021|bake|6:bake_mince,22:boil_drained,23:heat|T|||köfte baked with cheese, tomato and pepper; mashed boiled potato with warm milk
TEZ656367-022|simmer||T|||boiled veal with vegetables; egg-lemon liaison
TEZ656367-023|simmer||T|||boiled veal with vegetables; egg-lemon liaison
TEZ656367-024|simmer||T|||boiled veal with vegetables; egg-lemon liaison
TEZ656367-025|saute|4:simmer|T|||semolina and nuts roasted in fat; milk and sugar cooked in
TEZ656367-026|saute|5:simmer|T|||semolina and nuts roasted in fat; milk and sugar cooked in
TEZ656367-027|saute|3:simmer|T|||semolina and nuts roasted in fat; milk and sugar cooked in
TEZ656367-028|fry|1:saute,2:saute,3:simmer,12:boil_drained,14:heat|T|fry_oil_uptake_unknown||rice and half the mince pre-cooked, köfte coated in flour and egg and fried; mashed potato
TEZ656367-029|fry|1:saute,2:saute,3:simmer,12:boil_drained,14:heat|T||pan_oil_assumed_absorbed|rice and half the mince pre-cooked, köfte coated in flour and egg and fried; mashed potato
TEZ656367-030|fry|1:saute,2:saute,3:simmer,12:boil_drained,13:heat|T||pan_oil_assumed_absorbed|rice and half the mince pre-cooked, köfte coated in flour and egg and fried; mashed potato
TEZ656367-031|fry|8:raw|T|fry_oil_uptake_unknown||battered winter vegetables fried; raw yogurt sauce
TEZ656367-032|fry|10:raw|T||pan_oil_assumed_absorbed|battered winter vegetables fried; raw yogurt sauce
TEZ656367-033|fry|10:raw|T||pan_oil_assumed_absorbed|battered winter vegetables fried; raw yogurt sauce
TEZ656367-034|fry|7:raw|T|fry_oil_uptake_unknown||summer vegetables fried; raw yogurt sauce
TEZ656367-035|fry|7:raw|T||pan_oil_assumed_absorbed|summer vegetables fried; raw yogurt sauce
TEZ656367-036|fry|8:raw|T||pan_oil_assumed_absorbed|summer vegetables fried; raw yogurt sauce
TEZ656367-037|saute|1:fry,9:bake|T||pan_oil_assumed_absorbed|aubergine fried, filled with sauteed mince and baked
TEZ656367-038|saute|1:fry,9:bake|T||pan_oil_assumed_absorbed|aubergine fried, filled with sauteed mince and baked
TEZ656367-039|saute|1:fry,9:bake|T||pan_oil_assumed_absorbed|aubergine fried, filled with sauteed mince and baked
TEZ656367-040|braise|14:raw|T|||stuffed courgette braised; raw yogurt sauce
TEZ656367-041|braise|14:raw|T|||stuffed courgette braised; raw yogurt sauce
TEZ656367-042|braise|14:raw|T|||stuffed courgette braised; raw yogurt sauce
TEZ656367-043|braise|12:raw|T|||cabbage rolls braised; raw yogurt sauce
TEZ656367-044|braise|12:raw|T|||cabbage rolls braised; raw yogurt sauce
TEZ656367-045|braise|12:raw|T|||cabbage rolls braised; raw yogurt sauce
TEZ656367-046|saute|2:boil_drained|T||pasta_water_assumed_drained|pasta boiled and drained; mince sauce
TEZ656367-047|saute|2:boil_drained|T||pasta_water_assumed_drained|pasta boiled and drained; mince sauce
TEZ656367-048|saute|2:boil_drained|T||pasta_water_assumed_drained|pasta boiled and drained; mince sauce
TEZ656367-049|braise|10:raw|T|||leek with mince braised; lemon at serving
TEZ656367-050|braise|10:raw|T|||leek with mince braised; lemon at serving
TEZ656367-051|braise|10:raw|T|||leek with mince braised; lemon at serving
TEZ656367-052|braise|9:raw|T|||purslane with mince braised; raw yogurt sauce
TEZ656367-053|braise|9:raw|T|||purslane with mince braised; raw yogurt sauce
TEZ656367-054|braise|9:raw|T|||purslane with mince braised; raw yogurt sauce
TEZ656367-055|braise|13:raw|T|||vine-leaf rolls braised; raw yogurt sauce
TEZ656367-056|braise|13:raw|T|||vine-leaf rolls braised; raw yogurt sauce
TEZ656367-057|braise|13:raw|T|||vine-leaf rolls braised; raw yogurt sauce
TEZ656367-058|simmer||T|||mushroom soup with roux and milk
TEZ656367-059|simmer||T|||mushroom soup with roux and milk
TEZ656367-060|simmer||T|||mushroom soup with roux and milk
TEZ656367-061|heat|2:boil_drained,11:raw|T||pasta_water_assumed_drained|pasta boiled and drained, tossed with cheese
TEZ656367-063|heat|2:boil_drained,10:raw|T||pasta_water_assumed_drained|pasta boiled and drained, tossed with cheese
TEZ656367-064|saute|9:pilaf,12:raw|T|||vegetables sauteed; bulgur pilaf
TEZ656367-065|saute|8:pilaf,11:raw|T|||vegetables sauteed; bulgur pilaf
TEZ656367-066|saute|7:pilaf,10:raw|T|||vegetables sauteed; bulgur pilaf
TEZ656367-067|pilaf|2:saute|T|||rice pilaf with vegetables
TEZ656367-068|pilaf|2:saute|T|||rice pilaf with vegetables
TEZ656367-069|pilaf|2:saute|T|||rice pilaf with vegetables
TEZ656367-070|fry|1:raw|T|fry_oil_uptake_unknown||cheese rolls in yufka fried
TEZ656367-072|fry|1:raw|T||pan_oil_assumed_absorbed_or_baked|cheese rolls in yufka with 5 g olive oil (fried or baked unknown)
TEZ656367-073|saute|2:boil_drained|T||pasta_water_assumed_drained|pasta boiled and drained; tomato sauce
TEZ656367-074|saute|2:boil_drained|T||pasta_water_assumed_drained|pasta boiled and drained; tomato sauce
TEZ656367-075|saute|2:boil_drained|T||pasta_water_assumed_drained|pasta boiled and drained; tomato sauce
TEZ656367-076|simmer|nut=raw|T|||milk pudding with starch and cocoa; pistachio on top
TEZ656367-077|simmer|nut=raw|T|||milk pudding with starch and cocoa; pistachio on top
TEZ656367-078|simmer|nut=raw|T|||milk pudding with starch and cocoa; pistachio on top
TEZ656367-079|pilaf||T|||rice pilaf with vermicelli
TEZ656367-080|pilaf||T|||rice pilaf with vermicelli
TEZ656367-081|pilaf||T|||rice pilaf with vermicelli
TEZ656367-082|simmer||T|||chicken leg boiled with vegetables, water served
TEZ656367-083|simmer||T|||chicken leg boiled with vegetables, water served
TEZ656367-084|simmer||T|||chicken leg boiled with vegetables, water served
TEZ656367-085|saute|4:simmer|T|||flour and nuts roasted in fat; milk, water and sugar cooked in
TEZ656367-086|saute|5:simmer|T|||flour and nuts roasted in fat; milk, water and sugar cooked in
TEZ656367-087|saute|4:simmer|T|||flour and nuts roasted in fat; milk, water and sugar cooked in
TEZ656367-088|simmer||T|||raisin compote
TEZ656367-089|simmer||T|||raisin compote; cinnamon stick removed before serving
TEZ656367-090|simmer||T|||raisin compote; cinnamon and cloves removed before serving
"""
# Bognár (2002) recipe yield factors, used only where the dish matches (or is a close analog, flagged).
# d = cooked mass / raw ingredient mass (raw mass excludes boiling water and frying fat; dough water is included).
BOGNAR_URL = "https://publikationen.bibliothek.kit.edu/9642002/1928"
YIELDS = {
 "MEB2-007": {"d":0.90, "source":"Bognár 2002, Table 31: bread", "analog":True, "why":"griddle flat bread compared with oven bread"},
 "MEB2-045": {"d":0.90, "source":"Bognár 2002, Table 31: bread", "analog":True, "why":"oiled griddle flat bread compared with oven bread"},
}

def parse():
    out = {}
    for line in SPEC.strip().splitlines():
        rid, d, ov, conf, blk, warn, note = line.split("|")
        rows, groups = {}, {}
        for item in filter(None, ov.split(",")):
            if ":" in item:
                k, v = item.split(":"); rows[k] = v
            else:
                k, v = item.split("="); groups[k] = v
        out[rid] = {"default": d, "rows": rows, "groups": groups,
                    "confidence": MEB if conf == "M" else TEZ,
                    "blockers": [b for b in blk.split(";") if b], "warnings": [w for w in warn.split(";") if w], "note": note}
    return out

CLASSES = parse()
assert len(CLASSES) == 154, len(CLASSES)
json.dump({"version":12, "release_approved":False,
  "scope":"Cooking-method classes for the 154 recipes with complete raw inputs. MEB methods were read on the original MEB pages; notes are in our own words. TEZ656367 methods are inferred from the dish name.",
  "conditions":sorted({c for v in CLASSES.values() for c in [v["default"], *v["rows"].values(), *v["groups"].values()]}),
  "yields":YIELDS, "yield_source_url":BOGNAR_URL, "recipes":CLASSES},
  open(HERE/"method_classes_v12.json","w"), ensure_ascii=False, indent=1)
print(len(CLASSES), "recipe method classes")
