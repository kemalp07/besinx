"""V15 (research only): correct the V14 standard-measure layer and re-search the rows V14 could not match.

Asked by the user on 2026-12-12 (V15). V14 files are kept unchanged; V15 recomputes every open row of the
v12 gap list with these corrections and writes a new layer that replaces V14 in the V15 portion step:

1. Only spice, herb, salt or water rows WITHOUT an amount may be left out (flagged). Flour, oil, fresh
   vegetables and every other food without an amount stay open (the recipe stays partial).
2. Salt with an amount is counted (table salt, catalogue spoon weights). Water with an amount is counted.
3. Mixed fractions are read as one number (1 + ½ kg = 1.5 kg); "\\ X" with tokens 1 and 2 is ½ of the unit;
   "7, 8 adet" on a one-food row is the range 7-8.
4. In a row with several foods the amount of one food is never given to another: tokens are aligned in
   order only when there is one token per food; one shared measure for several foods stays open.
   Second and later components are written to extra_components and added in the portion step.
5. Fresh peppers are not spices ("acı", "tatlı", "biber" with a count are fresh peppers).
6. The 385 rows V14 called no_core_food_match were looked up again across all core foods; every row gets a
   status: matched_v15, absent_in_core, identity_ambiguous, not_an_ingredient, discarded_liquid,
   frying_oil, garnish_or_negligible, or still open for another reason (amount, weight).
7. Frying oil (a row named for frying, or flagged frying in the handoff) is not part of the dish totals;
   its listed amount is kept as an upper-bound sensitivity in the portion step.
"""
import collections, json, math, re
from pathlib import Path
import integrated_handoff_audit as ia
import build_v14 as b
from build_v14 import low, UNIT, METRIC, VOLUME, parse_q, rule, grams, category, core_foods, vetted_map, V14_FOODS, COUNT_ANALOG, SRC, PINCH_G

HERE = Path(__file__).resolve().parent

# ---------- corrected label classes ----------
SALT = set(b.SALT)
WATER = set(b.WATER) | {"etlerin üzerini örtecek kadar kaynamış su", "mısır ununun hamurlaşmasına yetecek kadar su", "kaynamış su"}
SPICE = (set(b.SPICE) - {"biber", "acı", "tatlı"}) | {"çay karabiber"}
b.SPICE = SPICE          # grams() uses this set for "tutam"
SPICE |= {"yeni bahar", "yenibahar", "sıra baharatı", "çörekotu", "çörek otu", "toz tatlı kırmızıbiber", "toz kımızı biber", "toz kırmızı biber",
          "renk biberi", "tatlı toz biber", "toz biber", "defne yaprağı", "karanfil", "çemen", "suda inceltilmiş çemen", "kuru maydanoz", "kurutulmuş nane",
          "tane karabiber", "vanilya", "şekerli vanilin", "çay karabiber"}
LABEL_FIX = {"toz kımızı biber": "toz kırmızı biber", "toz tatlı kırmızıbiber": "tatlı toz biber", "yeni bahar": "yenibahar",
             "kaya tuzu": "kaya tuzu", "tavukgöğsü": "tavuk göğsü"}
# a count unit is not carried from a canonical label to these, because their piece size differs from the canonical food's
NO_COUNT_FALLBACK = {"çeri domates", "top kabak", "arpacık soğanı", "arpacık soğan", "tüylü acur", "dağ eriği", "taze sarımsak", "yemeklik kabak"}
OILS = {"sıvı yağ", "zeytinyağı", "yağ", "tereyağı", "ayçiçek yağı", "ayçiçeği yağı", "bitkisel yağ", "margarin"}
NOT_INGREDIENT = {"makara ipliği", "mutfak ipi", "kürdan", "hamurun kurumaması için nemli bez"}
DISCARD = {"küllü su", "sirkeli su", "ıslatmak için sıcak su", "yumurta kabuğunu dolduracak miktarda küllü su"}
GARNISH = {"kırılmış buz", "gıda boyası", "damla gül yağı", "zeytin"}

# ---------- V15 food identity for labels V14 could not match ----------
# value: core food id, "=label" (same core food as an earlier mapped label), or a status word.
# A note starting with "proxy" means the core profile is a stand-in, not the same food.
P = "proxy: "
V15_MAP = {
    # grains, legumes, doughs
    "irmik": ("=irmik", ""), "yarma": ("BLS_4_0:C111000", "same core food as earlier 'dövülmüş buğday'; catalogue yarma cup weights"),
    "mısır yarması": ("BLS_4_0:C347000", "Maize grits"), "kırık mısır": ("BLS_4_0:C347000", "Maize grits"),
    "haşlanmış mısır": ("BLS_4_0:G570100", P + "raw sweetcorn for boiled corn kernels"),
    "köy bulguru": ("=bulgur", ""), "çorba kasesi ince bulgur": ("=ince bulgur", ""), "çekilmiş özel pirinç": ("=pirinç", ""),
    "kuskus": ("BLS_4_0:C119200", "Couscous (durum wheat) raw"), "çorba kasesi kuskus": ("BLS_4_0:C119200", "Couscous (durum wheat) raw"),
    "çorba kasesi köy eriştesi": ("=köy eriştesi", ""), "kare kesilmiş köy eriştesi": ("=köy eriştesi", ""), "çorba kasesi un": ("=un", ""),
    "kuru maya": ("BLS_4_0:R458000", "Baker's yeast dried"), "toz maya": ("BLS_4_0:R458000", "Baker's yeast dried"),
    "akşamdan ıslatılmış nohut": ("=nohut", "dry chickpeas, weighed before soaking"), "ıslatılmış nohut": ("=nohut", "dry chickpeas, weighed before soaking"),
    "ikiye bölünmüş nohut": ("=nohut", ""), "önceden haşlanmış nohut": ("USDA_SR:173757", "Chickpeas, cooked, boiled"),
    "haşlanmış fasulye": ("USDA_SR:175203", P + "boiled white beans"), "haşlanmış kuru fasulye": ("USDA_SR:175203", "Beans, white, cooked, boiled"),
    "siyah fasulye": ("USDA_SR:173734", "Beans, black, mature seeds, raw"), "bakla": ("BLS_4_0:H750100", "Broad bean mature"),
    "kuru iç bakla": ("BLS_4_0:H750100", "Broad bean mature"), "taze datça baklası": ("BLS_4_0:G730100", "Broad bean immature, raw"),
    "taneli taze fasulye": ("USDA_SR:169961", P + "snap beans for fresh shelled beans"), "börülce içi": ("USDA_SR:169220", "Cowpeas, immature seeds, raw"),
    "çandır fasulyesi": ("=kuru fasulye", P + "local dry bean variety, white bean profile"), "mercimek": ("=yeşil mercimek", P + "lentil type not stated, green lentil profile"),
    "kendir tohumu": ("USDA_SR:170148", "Seeds, hemp seed, hulled"),
    "ev yufkası": ("=yufka", P + "phyllo for yufka"), "kuru yufka": ("=yufka", P + "phyllo for yufka"), "yarı pişmiş kuru yufka": ("=yufka", P + "phyllo for yufka"),
    "ıslamalık yufka": ("=yufka", P + "phyllo for yufka"), "kuru parçalanmış yufka": ("=yufka", P + "phyllo for yufka"),
    "pişmiş yumuşak yufka": ("=yufka", P + "phyllo for yufka"), "tirit yufkası": ("=yufka", P + "phyllo for yufka"),
    "lavaş ekmeği": ("BLS_4_0:B782100", P + "wheat flatbread"), "sac ekmeği": ("BLS_4_0:B782100", P + "wheat flatbread"),
    "tandır ekmeği": ("BLS_4_0:B782100", P + "wheat flatbread"), "bazlama": ("BLS_4_0:B782100", P + "wheat flatbread"),
    "köy ekmeği": ("=ekmek", ""), "ev ekmeği": ("=ekmek", ""), "dilimlenmiş ekmek": ("=ekmek", ""),
    # meat, fish, egg
    "kuzu": ("=kuzu eti", ""), "kuşbaşı kuzu eti": ("=kuzu eti", ""), "kuzu eti kuşbaşı": ("=kuzu eti", ""), "dana": ("=dana eti", ""),
    "dana kuzu eti": ("=dana eti", "first of the alternatives"), "kuzu but": ("=kuzu eti", ""), "kuzu kol": ("=kuzu eti", ""),
    "kuzunun ön kol eti": ("=kuzu eti", ""), "kuzu incik": ("=kuzu eti", "bone-in weight counted as meat"),
    "kemikli et": ("=et", "bone-in weight counted as meat"), "kemikli kuzu eti": ("=kuzu eti", "bone-in weight counted as meat"),
    "kaburga eti": ("BLS_4_0:U857100", "Lamb breast, raw; bone-in weight counted as meat"),
    "parçalara ayrılmış kaburga": ("BLS_4_0:U857100", "Lamb breast, raw; bone-in weight counted as meat"),
    "yağsız haşlanmış kuzu eti": ("=kuzu eti", P + "raw lamb profile for boiled lamb"),
    "haşlanmış, didilmiş incik dana eti": ("=dana eti", P + "raw veal profile for boiled shank meat"),
    "az yağlı koyun eti": ("=koyun eti", ""), "yağlı koyun eti": ("BLS_4_0:U856100", "Mutton breast, raw (fatty cut)"),
    "yağlı koyun kıyma": ("BLS_4_0:U856100", P + "fatty mutton for fatty mutton mince"), "yağlı koyun kıyması": ("BLS_4_0:U856100", P + "fatty mutton for fatty mutton mince"),
    "yağlı koyun dana döş kıyma": ("BLS_4_0:U856100", P + "fatty mutton breast for mixed brisket mince"),
    "köftelik et": ("=kıyma", ""), "çiğköftelik çekilmiş et": ("=kıyma", ""), "satırla kıyılmış et": ("=kıyma", ""), "ceviz büyüklüğünde kıyma": ("=kıyma", ""),
    "parça et": ("=et", ""), "yağlı parça et": ("=et", ""), "haşlanmış et": ("=et", P + "raw beef profile for boiled meat"),
    "pehlilik et": ("=et", ""), "yağsız kuşbaşı et": ("=dana eti", ""), "yağsız sinirsiz et": ("=dana eti", ""),
    "kuzu karaciğeri": ("BLS_4_0:V535100", "Lamb liver, raw"), "koyun kuyruğu": ("=kuyruk yağı", ""),
    "kuzu gömlek yağı": ("BLS_4_0:U807100", P + "lamb fatty tissue for caul fat"), "körpe kuzu gömleği": ("BLS_4_0:U807100", P + "lamb fatty tissue for caul fat"),
    "ilik": ("BLS_4_0:U205300", P + "beef marrow"), "pastırma": ("BLS_4_0:U255800", P + "raw cured beef brisket; spice coating not included"),
    "tavuk": ("BLS_4_0:V414100", "Chicken whole, boneless, with skin, raw"), "köy tavuğu": ("BLS_4_0:V414100", "Chicken whole, boneless, with skin, raw"),
    "tavuk budu": ("=tavuk but", ""), "tavuk baget": ("BLS_4_0:V4B5100", "Chicken drumstick, with skin, raw"),
    "tavuk göğüs eti": ("=tavuk göğsü", ""), "tam tavuk göğsü": ("=tavuk göğsü", ""), "yumurta akı": ("BLS_4_0:E113100", "Chicken egg white, raw"),
    "kişi sayısı kadar yumurta": ("=yumurta", "one egg per serving"),
    "kaz": ("BLS_4_0:V474100", "Goose meat, with skin, raw"), "kalamar": ("USDA_SR:174223", "Squid, raw"),
    "’lık sazan balığı": ("BLS_4_0:T501100", "Carp raw; whole fish weight counted as edible"),
    # vegetables, greens
    "acı": ("=acı biber", ""), "tatlı biber": ("=yeşil biber", ""), "acı kırmızıbiber": ("USDA_SR:170106", "Peppers, hot chili, red, raw"),
    "kırmızı acı biber": ("USDA_SR:170106", "Peppers, hot chili, red, raw"), "kırmızı köy biberi": ("=kırmızı biber", ""),
    "kırmızı çarliston biber": ("=kırmızı biber", ""), "taze kırmızı biber": ("=kırmızı biber", ""), "taze kırmızıbiber": ("=kırmızı biber", ""),
    "taze yeşilbiber": ("=yeşil biber", ""),
    "biber kurusu": ("USDA_SR:168570", P + "sun-dried hot chile for dried pepper"), "kuru biber": ("USDA_SR:168570", P + "sun-dried hot chile for dried pepper"),
    "kurutulmuş kırmızı biber": ("USDA_SR:168570", P + "sun-dried hot chile for dried pepper"),
    "kurutulmuş kırmızı çarliston biber": ("USDA_SR:168570", P + "sun-dried hot chile for dried sweet pepper"),
    "kurutulmuş etli biber": ("USDA_SR:168570", P + "sun-dried hot chile for dried sweet pepper"),
    "domates kurusu": ("USDA_SR:168567", "Tomatoes, sun-dried"), "kuru domates": ("USDA_SR:168567", "Tomatoes, sun-dried"),
    "domates rendesi": ("=domates", ""), "çeri domates": ("=domates", ""), "arpacık soğanı": ("BLS_4_0:G485100", "Shallot raw"),
    "piyaz": ("=soğan", "sliced onion"), "taze soğan yaprağı": ("=yeşil soğan", ""), "taze soğanın yaprakları": ("=yeşil soğan", ""),
    "taze soğanın yeşil yaprak kısımları": ("=yeşil soğan", ""), "yeşil soğan yaprakları": ("=yeşil soğan", ""),
    "yeşil pırasa yaprağı": ("=pırasa", ""), "kalın pırasa sapı": ("=pırasa", ""), "yeşil kabak": ("=kabak", ""), "top kabak": ("=kabak", P + "round courgette"),
    "kış kabağı": ("USDA_SR:170489", "Squash, winter, raw"), "beyaz kış kabağı": ("USDA_SR:170489", "Squash, winter, raw"),
    "taze patates": ("=patates", ""), "haşlanmış beyaz lahana": ("USDA_SR:169976", "Cabbage, cooked, boiled"), "kelem": ("=lahana", "kelem = cabbage"),
    "yaprak pancar": ("BLS_4_0:G230100", "Chard/leaf beet, raw"), "pancar": ("BLS_4_0:G230100", P + "leaf beet for pancar leaves"),
    "şeker pancarı": ("USDA_SR:169145", P + "beetroot for sugar beet"), "semizotu": ("=semiz otu", ""), "ısırgan": ("=ısırgan otu", ""),
    "arapsaçı otu": ("=arapsaçı", ""), "kuzukulak": ("BLS_4_0:G263100", "Sorrel raw"), "fesleğen": ("USDA_SR:172232", "Basil, fresh"),
    "taze fesleğen": ("USDA_SR:172232", "Basil, fresh"), "kuru reyhan": ("BLS_4_0:R231000", "Basil dried"), "yaş nane": ("=nane", ""),
    "taze dereotu": ("=dereotu", ""), "kadar ıspanak": ("=ıspanak", ""), "ıspanak kökü": ("=ıspanak", P + "spinach leaf profile for spinach root"),
    "çanak enginar": ("=enginar", ""), "cincineli mantarı": ("=mantar", P + "white mushroom for a wild mushroom"),
    "tüylü acur": ("BLS_4_0:G520100", P + "cucumber for acur (snake melon)"), "küçükbaş sarımsak": ("=sarımsak", "one small garlic bulb"),
    "yeşil biber": ("=yeşil biber", ""),
    # fruit, sweet
    "nar": ("BLS_4_0:F506100", "Pomegranate raw"), "portakal suyu": ("USDA_SR:169098", "Orange juice, raw"),
    "portakal kabuğu rendesi": ("USDA_SR:169103", "Orange peel, raw"), "erik kurusu": ("BLS_4_0:F220400", "Plum dried (prunes)"),
    "dağ eriği": ("BLS_4_0:F220100", P + "plum for wild plum"), "hoşaflık elma kurusu": ("BLS_4_0:F110400", "Apple dried"),
    "çekirdekli kuru kayısı": ("=kuru kayısı", "weight includes stones"), "üzüm": ("BLS_4_0:F840100", P + "unused"),
    "dut pekmezi": ("=pekmez", P + "grape syrup for mulberry molasses"), "kahve fincanı dut pekmezi": ("=pekmez", P + "grape syrup for mulberry molasses"),
    "çalma pekmez": ("=pekmez", P + "grape syrup for pekmez"), "keçi boynuzu pekmezi": ("=pekmez", P + "grape syrup for carob molasses"),
    "haşhaş": ("USDA_SR:171330", "Spices, poppy seed"), "haşhaş tohumu": ("USDA_SR:171330", "Spices, poppy seed"), "sürtülmüş haşhaş": ("USDA_SR:171330", "Spices, poppy seed"),
    "su bardağından parmak eksik şeker": ("=şeker", "slightly less than the cup"),
    # nuts, seeds
    "dövülmüş fındık": ("=fındık", ""), "iç fındık": ("=fındık", ""), "kavrulmuş fındık": ("=fındık", P + "raw hazelnut for roasted"),
    "çekilmiş fındık": ("=fındık", ""), "çekilmiş antepfıstığı": ("=antep fıstığı", ""), "dövülmüş susam": ("=susam", ""),
    "küncü": ("=susam", "küncü = sesame"), "ceviz süslemek için": ("=ceviz", "garnish amount"), "ceviz vb": ("=ceviz", ""),
    "badem": ("=badem", ""), "dolmalık fıstık": ("=dolmalık fıstık", ""),
    # dairy, fat
    "az yağlı beyaz peynir": ("=beyaz peynir", P + "feta profile for low-fat white cheese"), "kalıp beyaz peynir": ("=beyaz peynir", ""),
    "tuzsuz beyaz peynir": ("=tuzsuz taze peynir", P + "earlier mapping for unsalted fresh cheese"), "tuzlu yoğurt": ("=yoğurt", P + "plain yogurt; added salt not counted"),
    "kase yoğurt": ("=yoğurt", ""), "çorba kasesi yoğurt": ("=yoğurt", ""), "susuz yoğurt": ("BLS_4_0:M710100", P + "strained yogurt (skyr type)"),
    "yağlı çökelek": ("BLS_4_0:M713500", P + "quark 40 % fat in dry matter"), "süt çiği": ("=süt kreması (sütün çiği)", P + "heavy cream"),
    "tuzsuz tereyağı": ("=tereyağı", ""), "kızdırılmış tereyağı": ("=tereyağı", ""), "kase zeytinyağı": ("=zeytinyağı", ""),
    "kahve fincan zeytinyağı": ("=zeytinyağı", ""), "çay bardağından eksik sıvı yağ": ("=sıvı yağ", "slightly less than the cup"),
    "tahrin": ("=tahin", "tahrin = tahin (Van usage)"),
    # spice, flavour
    "çay karabiber": ("=karabiber", ""), "suda inceltilmiş çemen": ("USDA_SR:171324", P + "fenugreek seed powder; water not counted"),
    "çemen": ("USDA_SR:171324", "Spices, fenugreek seed"), "çemen tozu": ("USDA_SR:171324", "Spices, fenugreek seed"),
    "karanfil": ("USDA_SR:171321", "Spices, cloves, ground"), "defne yaprağı": ("USDA_SR:170917", "Spices, bay leaf"),
    "tatlı toz biber": ("USDA_SR:171329", "Spices, paprika"), "toz biber": ("USDA_SR:171329", "Spices, paprika"),
    "kırmızı toz biber": ("USDA_SR:171329", "Spices, paprika"), "kuru maydanoz": ("USDA_SR:170930", "Spices, parsley, dried"),
    "kurutulmuş nane": ("=kuru nane", ""), "tane karabiber": ("=karabiber", ""), "kuru kırmızıbiber": ("USDA_SR:168570", "Peppers, hot chile, sun-dried"),
    "kurutulmuş kırmızıbiber": ("USDA_SR:168570", "Peppers, hot chile, sun-dried"), "kurutulmuş kırmızı acı biber": ("USDA_SR:168570", "Peppers, hot chile, sun-dried"),
    "vanilya": ("=şeker", P + "sugar for sweetened vanillin sachet"), "şekerli vanilin": ("=şeker", P + "sugar for sweetened vanillin sachet"),
    "gül suyu": ("BLS_4_0:N110000", P + "water for rose water"), "domates-biber salçası karışımı": ("=domates salçası", P + "tomato paste for a tomato and pepper paste mix"),
    "ev salçası": ("=salça", ""), "birkaç damla limon suyu": ("=limon suyu", ""), "damla limon": ("=limon suyu", ""), "damla limon suyu": ("=limon suyu", ""),
    "tuz": ("USDA_SR:173468", "Salt, table"), "kalın tuz": ("USDA_SR:173468", "coarse salt, same composition as table salt"),
    "kaya tuzu": ("USDA_SR:173468", "rock salt, table salt profile"), "iri tuz": ("USDA_SR:173468", "coarse salt, same composition as table salt"),
    "deniz tuzu": ("USDA_SR:173468", "sea salt, table salt profile"), "limon tuzu": ("BLS_4_0:R552000", "Citric acid (E 330); limon tuzu is citric acid"),
    "kadar su": ("BLS_4_0:N110000", "Drinking water"), "taze sarımsak": ("=sarımsak", P + "dry bulb garlic for fresh garlic"),
    "dolmalık fıstık": ("=dolmalık fıstık", ""), "çam fıstığı": ("=dolmalık fıstık", ""), "çamfıstığı": ("=dolmalık fıstık", ""), "su": ("BLS_4_0:N110000", "Drinking water"), "kızartma yağı": ("FRYING", ""), "kızartma için zeytinyağı": ("FRYING", ""),
}
ABSENT = """nar ekşisi erik ekşisi sumak suyu koruk suyu sumak sumak tanesi çörek otu madımak ebegümeci ebe gümeci merevcen otu çıntar dikenucu otu
galdirik kaldirik kaldirik otu kaldirek otu kaldirik yaprağı kazayağı otu adık pezik pezik kökü sakarca yarpuz tarhun otu kızılcık mendek ülübü
kenger kenger bitkisi kenker bitkisi şevketi bostan keme çiriş körmen otu cibez otu deve pancarı ıştır ıştır otu ıspıt özek tomara turp otu tilkişen
tilkişen otu zılbıt zılbıt kökü çiğdem muhaşer sütlü göce gerebiç kokusu korkoti kabalak turşusu kaya koruğu tuzlu kiraz ’er adet kofik akkız otu
nivik otu toklu başı otu su dikeni otu kuzu dili otu kağnı göbeği otu kadar kağnı göbeği otu gelin alı otu haspir otu haspir çiçeği karareyhan
güvey otu ekşi ot labada yaprağı gelincik tamas kurusu pestil şırdan koyun işkembesi kuzu işkembe takım koyun bağırsağı çördük otu tarhana otu
kaymak süt kaymağı kaynamış süt kaymağı lüle kaymak tarhana ev tarhanası göce tarhanası kurutulmuş yaprak tarhana kızılcık tarhanası sucuk kangal sucuk
simit ekmek kadayıfı kuru dut vişne kurusu kuru kuşburnu kuru bamya kuru kara kabak kurutulmuş patlıcan şalgam turşusu yeşilbiber turşusu
trabzon ovma peynir ekşimik peskütan yumru göleviz kiraz yaprağı bakla yaprağı pancar çiçeği taflan kışlık dondurulmuş kavurma ıtır çiçeği yaprağı
makaşer kurutulmuş etli kemik"""
ABSENT = {x.strip() for x in re.split(r"\s{2,}|\n", ABSENT) if x.strip()}
# multi-word entries in ABSENT are separated by double spaces only where needed; re-split single words that form phrases:
ABSENT_PHRASES = ["nar ekşisi", "erik ekşisi", "sumak suyu", "koruk suyu", "sumak tanesi", "çörek otu", "merevcen otu", "dikenucu otu", "kaldirik otu",
    "kaldirek otu", "kaldirik yaprağı", "kazayağı otu", "pezik kökü", "tarhun otu", "kenger bitkisi", "kenker bitkisi", "şevketi bostan", "körmen otu",
    "cibez otu", "deve pancarı", "ıştır otu", "turp otu", "tilkişen otu", "zılbıt kökü", "sütlü göce", "gerebiç kokusu", "kabalak turşusu", "kaya koruğu",
    "tuzlu kiraz", "’er adet kofik", "akkız otu", "nivik otu", "toklu başı otu", "su dikeni otu", "kuzu dili otu", "kağnı göbeği otu", "kadar kağnı göbeği otu",
    "gelin alı otu", "haspir otu", "haspir çiçeği", "güvey otu", "ekşi ot", "labada yaprağı", "tamas kurusu", "koyun işkembesi", "kuzu işkembe",
    "takım koyun bağırsağı", "çördük otu", "tarhana otu", "süt kaymağı", "kaynamış süt kaymağı", "lüle kaymak", "ev tarhanası", "göce tarhanası",
    "kurutulmuş yaprak tarhana", "kızılcık tarhanası", "kangal sucuk", "ekmek kadayıfı", "kuru dut", "vişne kurusu", "kuru kuşburnu", "kuru bamya",
    "kuru kara kabak", "kurutulmuş patlıcan", "şalgam turşusu", "yeşilbiber turşusu", "trabzon ovma peynir", "yumru göleviz", "kiraz yaprağı",
    "bakla yaprağı", "pancar çiçeği", "kışlık dondurulmuş kavurma", "ıtır çiçeği yaprağı", "kurutulmuş etli kemik", "ebe gümeci"]
ABSENT_WORDS = ["madımak", "ebegümeci", "çıntar", "galdirik", "kaldirik", "adık", "pezik", "sakarca", "yarpuz", "kızılcık", "mendek", "ülübü", "kenger",
    "keme", "çiriş", "ıştır", "ıspıt", "özek", "tomara", "tilkişen", "zılbıt", "çiğdem", "muhaşer", "korkoti", "karareyhan", "gelincik", "pestil", "şırdan",
    "kaymak", "tarhana", "sucuk", "simit", "ekşimik", "peskütan", "taflan", "makaşer", "sumak"]
ABSENT = set(ABSENT_PHRASES) | set(ABSENT_WORDS)
AMBIG = {"balık": "fish species not stated", "fasulye": "fresh or dry bean not stated", "incik": "veal or lamb shank not stated",
         "dolma içi": "prepared stuffing of unstated composition", "yeşillikler": "mixed greens of unstated kind",
         "karışık yöresel otlar": "mixed regional greens", "türlü baharat": "spice mix of unstated composition",
         "baharat çeşitleri": "spice mix of unstated composition", "baharat": "spice of unstated kind", "baharatlar": "spices of unstated kind",
         "fıstık": "pistachio or peanut not stated", "dövülmüş fıstık": "pistachio or peanut not stated", "baş biber": "pepper type unclear",
         "kemikli": "fragment of an alternative", "kavrulmuş": "fragment of an alternative", "koyun": "fragment of an alternative",
         "takım kuzu ciğeri": "mixed offal of unstated composition", "sazanın içinden çıkarılan havyar": "roe amount unknown",
         "kuzu kaburgası kemiği": "bones for broth; nutrients passing into the dish not estimated",
         "yaprak taze yeşil sarımsak": "green garlic leaves; core has only bulb garlic, frozen, dried and pickled garlic", "but eti": "meat kind not stated"}
# row-level identity from the recipe's own name or wording (rid, row) -> label
ROW_LABEL = {("MEB3-091", 1): ("taze fasulye", "recipe is a green-bean pickle (FASULYE TURŞUSU)"),
             ("MEB3-261", 1): ("taze fasulye", "recipe is YOĞURTLU TAZE FASULYE"),
             ("MEB3-177", 1): ("kırmızı mercimek", "mercimekli köfte is made with red lentils"),
             ("MEB1-143", 1): ("kuzu karaciğeri", "row reads koyun or lamb liver"),
             ("MEB1-235", 10): ("yeşil biber", "row reads green or red pepper; first alternative"),
             ("MEB1-061", 2): ("tatlı biber", "row reads sweet or hot pepper; first alternative"),
             ("MEB2-249", 1): ("pekmez", "row reads grape or carob molasses; grape molasses first"),
             ("MEB1-135", 3): ("kuşbaşı kuzu eti", "row reads bone-in or diced lamb"),
             ("MEB1-137", 1): ("kuzu", "row reads lamb or goat")}

def is_water(n): return n in WATER or n == "su"

def normalize15(raw):
    s = re.sub(r"\s+", " ", low(raw).replace("â", "a").replace("î", "i").replace("û", "u")).strip(" ,;:.()")
    flags = []; half = False; unit = None
    if s.startswith("\\ "): s = s[2:]; half = True
    if s.startswith("+ "): s = s[2:]
    m = re.match(r"^(birer|bir) tutam ", s)
    if m: s = s[m.end():]; unit = "tutam"; flags.append("pinch_in_label")
    if s.startswith("kaşığı "): s = s[7:]; flags.append("spoon_word_in_label")
    for p, f in (("garnitür olarak ", "garnish"), ("kişi sayısı kadar ", "one_per_serving"), ("birkaç damla ", "drops"), ("damla ", "drops"), ("olarak ", None)):
        if s.startswith(p): s = s[len(p):]; flags += [f] if f else []
    for sfx, f in ((" süslemek için", "garnish"), (" vb", None), (" ilave edilebilir", "optional")):
        if s.endswith(sfx): s = s[: -len(sfx)]; flags += [f] if f else []
    for p, u, f in (("çay bardağından eksik ", "cb", "slightly_less_than_measure"), ("su bardağından parmak eksik ", "sb", "slightly_less_than_measure"),
                    ("çorba kasesi ", "kase", None), ("büyük kase ", "kase", None), ("küçük kase ", "kase", None), ("kase ", "kase", None),
                    ("kahve fincanı ", "kf", None), ("kahve fincan ", "kf", None), ("çay ", "ck", None)):
        if s.startswith(p): s = s[len(p):]; unit = u; flags += [f] if f else []; break
    n, u2, opt = b.normalize(s)
    n = LABEL_FIX.get(n, n)
    if opt or "optional" in flags: flags.append("optional")
    return n, unit or u2, flags, half

def resolve(label, foods, vet):
    """-> (food_id, note, proxy) or (None, status, reason); CANON[label] is the last label used"""
    r = _resolve(label, foods, vet, [label])
    return r

CANON = {}
def _resolve(label, foods, vet, path):
    first = path[0]; seen = set()
    while True:
        if label in seen: return None, "identity_ambiguous", "alias loop"
        seen.add(label)
        if label in V15_MAP:
            t, note = V15_MAP[label]
            if t == "FRYING": return None, "frying_oil", "frying medium"
            if t.startswith("="):
                tgt = t[1:]
                if tgt != label:
                    r = _resolve(tgt, foods, vet, path + [tgt])
                    if r[0]: return r[0], (note or r[1]), bool(note.startswith("proxy")) or r[2]
                    return r
                fid, ft, proxy, fnote = b.pick_food(tgt, vet)
                if fid: CANON[first] = tgt; return fid, note or fnote, bool(proxy) or note.startswith("proxy")
                return None, "no_core_food_match", tgt
            CANON[first] = label; return t, note, note.startswith("proxy")
        fid, ft, proxy, fnote = b.pick_food(label, vet)
        if fid: CANON[first] = label; return fid, fnote, bool(proxy)
        if label in SALT: CANON[first] = "tuz"; return "USDA_SR:173468", "salt variant, table salt profile", False
        if is_water(label): CANON[first] = "su"; return "BLS_4_0:N110000", "water", False
        if label in ABSENT: return None, "absent_in_core", label
        if label in AMBIG: return None, "identity_ambiguous", AMBIG[label]
        if label in NOT_INGREDIENT: return None, "not_an_ingredient", label
        if label in DISCARD: return None, "discarded_liquid", label
        if label in GARNISH: return None, "garnish_or_negligible", label
        return None, "no_core_food_match", label

def merge_tokens(h, nlabels, half):
    toks = []
    for m in h["measure_tokens"]:
        q = parse_q(m.get("quantity_token")); u = UNIT.get(low(m["unit_token"])) if m.get("unit_token") else None
        if q: toks.append([q, u, str(m.get("quantity_token")), []])
    out = []; i = 0
    while i < len(toks):
        q, u, raw, fl = toks[i]
        nxt = toks[i + 1] if i + 1 < len(toks) else None
        if nxt and u is None and q[0] == q[1] and float(q[0]).is_integer() and nxt[0][0] == nxt[0][1]:
            a, c = q[0], nxt[0][0]
            if half and a == 1 and c == 2:
                out.append([(0.5, 0.5), nxt[1], raw, ["backslash_half"]]); i += 2; continue
            if 0 < c < 1 and a >= 1:
                out.append([(a + c, a + c), nxt[1], raw, ["mixed_fraction"]]); i += 2; continue
            if nlabels == 1 and float(c).is_integer() and a < c <= a + 3 and nxt[1]:
                out.append([(a, c), nxt[1], raw, ["range_written_as_two_numbers"]]); i += 2; continue
        out.append(toks[i]); i += 1
    return out

def choose_token(toks, eu):
    if not toks: return None
    metric = [t for t in toks if t[1] in METRIC]
    if metric: return metric[0]
    if eu: return [toks[0][0], eu, toks[0][2], toks[0][3]]
    return next((t for t in toks if t[1]), toks[0])

def weigh(label, fid, tok, foods, servings, flags):
    """-> (g, tier, basis, source_key, flags, unit, q) or (None, reason)"""
    q, unit, raw, tfl = tok
    flags = flags + tfl
    if label in SALT and unit in ("sb", "cb", "kase"):
        return None, "salt_volume_large_possibly_brine_or_crust"
    if label in SALT and unit == "tutam":
        return q[0] * PINCH_G, "category_assumption", "tutam about 0.3 g (assumption)", "assumption", flags + ["pinch_assumption"], unit, q
    canon = CANON.get(label, label)
    cands = [label] + ([canon] if canon != label and not (label in NO_COUNT_FALLBACK and unit in (None, "adet", "bas", "demet")) else [])
    if unit is None:
        for c in cands:
            if rule(c, "adet")[0] or COUNT_ANALOG.get((c, "adet")): unit = "adet"; break
    if unit is None: return None, f"amount_without_unit:{label}"
    res = None
    for c in cands:
        res = grams(c, fid, unit, q, foods)
        if res[0] is not None:
            if c != label: res = (res[0], res[1], res[2], res[3], res[4] + ["weight_rule_from_canonical_label:" + c])
            break
    if res[0] is None: return None, f"{res[1]}:{label}"
    g, tier, basis, skey, fl = res
    return g, tier, basis, skey, flags + fl, unit, q

def main():
    foods = core_foods(); vet = vetted_map()
    for k, (t, _) in V15_MAP.items():
        if t not in ("FRYING",) and not t.startswith("="): assert t in foods, (k, t)
    recipes = {r["id"]: r for f in ia.read("manifest.json")["recipe_files"] for r in ia.read(f)}
    H = {}
    for f in ("handoff_MEB1.json", "handoff_MEB2.json", "handoff_MEB3.json", "handoff_TEZ6.json"):
        for x in ia.read(f)["records"]: H[(x["recipe_id"], x["row"])] = x
    gaps = ia.read("gap_resolution_v12.json")["recipes"]
    blocked = set(ia.read("corrections_v2.json").get("blocked_food_ids", []))
    layer = {}; extras = {}; open_rows = {}; tiers = collections.Counter(); reasons = collections.Counter()
    for rid, gv in sorted(gaps.items()):
        lines = {l["row"]: l for l in recipes[rid]["rows"]}
        s = recipes[rid].get("servings")
        for gr in gv["rows"]:
            row = gr["row"]; h = H[(rid, row)]; line = lines[row]; status = line["status"]
            assert status in ("missing_quantity", "missing_food_match")
            def leave(reason, kind, extra=None):
                open_rows.setdefault(rid, {})[str(row)] = dict(kind=kind, labels=h["food_label_candidates"] or ([line["ingredient"]] if line.get("ingredient") else []), reason=reason, **(extra or {}))
                reasons[kind + ":" + reason.split(":")[0]] += 1
            cand = list(h["food_label_candidates"]) or ([line["ingredient"]] if line.get("ingredient") else [])
            split = []
            for l in cand:
                parts = [p.strip() for p in re.split(r"\s*/\s*|-\s+|\s+ve\s+(?=\d+\s*(?:gram|gr|g)\b)", l) if p.strip()]
                parts = [re.sub(r"^\d+\s*(?:gram|gr|g)\s+", "", p) for p in parts]
                split += parts if len(parts) > 1 else [l]
            labs = []
            for l in split:
                n, eu, fl, half = normalize15(l)
                labs.append(dict(n=n, eu=eu, fl=fl + (["label_split_in_row"] if len(split) > len(cand) else []), half=half, orig=l))
            if (rid, row) in ROW_LABEL:
                n, why = ROW_LABEL[(rid, row)]; labs = [dict(n=n, eu=labs[0]["eu"], fl=labs[0]["fl"] + ["row_identity_from_recipe"], half=False, orig=h["food_label_candidates"][0], why=why)]
            # "domates, biber salçası" = tomato or pepper paste
            if len(labs) == 2 and labs[1]["n"].endswith(" salçası") and labs[0]["n"] in ("domates", "biber"):
                labs = [dict(labs[0], n=labs[0]["n"] + " salçası", fl=labs[0]["fl"] + ["paste_read_from_next_label"])]
            alt = "alternative" in h["flags"]
            toks = merge_tokens(h, len(labs), any(x["half"] for x in labs))
            frying_flag = "frying_or_coating" in h["flags"]
            # classify each label
            for x in labs:
                n = x["n"]
                if n == "acı" and not alt: n = x["n"] = "acı biber"
                o = low(x["orig"])
                if ("kırmızıbiber" in o or "kırmızı biber" in o) and not any(w in o for w in ("toz", "pul", "kuru", "salça")) and any(t[1] == "adet" for t in toks):
                    n = x["n"] = "kırmızı biber"; x["fl"].append("fresh_red_pepper_by_count")
                if n == "biber" and any(t[1] in ("adet", "kg", "g") for t in toks): n = x["n"] = "yeşil biber"
                if n in NOT_INGREDIENT: x["cls"] = "not_an_ingredient"
                elif n in DISCARD: x["cls"] = "discarded_liquid"
                elif "kızartma" in n or (frying_flag and n in OILS and "yağlamak" not in low(x["orig"])): x["cls"] = "frying_oil"
                elif n in SALT: x["cls"] = "salt"
                elif is_water(n): x["cls"] = "water"
                elif n in SPICE: x["cls"] = "spice"
                elif n in GARNISH or "garnish" in x["fl"]: x["cls"] = "garnish"
                else: x["cls"] = "food"
            special = [x for x in labs if x["cls"] in ("not_an_ingredient", "discarded_liquid")]
            labs = [x for x in labs if x not in special]
            if not labs:
                if special: leave(special[0]["cls"], special[0]["cls"])
                else: leave("no_label_in_source_row", "no_label")
                continue
            # alternatives: first label that resolves to a food takes the token at its position (or the first token)
            if alt and len(labs) > 1:
                pick = None
                for i, x in enumerate(labs):
                    if x["cls"] in ("food", "spice", "salt", "water") and resolve(x["n"], foods, vet)[0]:
                        pick = (i, x); break
                i, x = pick or (0, labs[0])
                if i > 0: x["fl"].append("later_alternative_used")
                if len(toks) == len(h["food_label_candidates"]) and i < len(toks): toks = [toks[i]]
                labs = [x]
            comps = []   # (label dict, token or None)
            if len(labs) == 1:
                comps = [(labs[0], choose_token(toks, labs[0]["eu"]))]
            elif len(toks) == len(labs):
                comps = list(zip(labs, toks)); [c[0]["fl"].append("token_aligned_by_order") for c in comps]
            elif not toks:
                comps = [(x, None) for x in labs]
            elif len(toks) == 1 and all(x["cls"] in ("salt", "spice") for x in labs) and toks[0][1] == "tutam":
                leave("pinch_shared_by_salt_and_spice_negligible", "seasoning_unquantified"); continue
            else:
                leave(f"shared_measure_not_assignable:{'+'.join(x['n'] for x in labs)}", "shared_measure"); continue
            done = []; hard = None; soft = []
            for x, tok in comps:
                n = x["n"]
                if tok and tok[1] is None and x["eu"]: tok = [tok[0], x["eu"], tok[2], tok[3] + ["unit_from_label"]]
                if tok and tok[1] in ("ck", "tk", "yk") and n in ("acı kırmızıbiber", "kırmızı acı biber", "acı biber", "kırmızıbiber"):
                    n = x["n"] = "pul biber" if n != "kırmızıbiber" else "kırmızı toz biber"; x["fl"].append("ground_pepper_by_spoon_measure")
                if x["cls"] == "frying_oil":
                    g = None
                    if tok:
                        fid = resolve("sıvı yağ" if "kızartma" in n else n, foods, vet)[0]
                        w = weigh("sıvı yağ" if "kızartma" in n else n, fid, tok, foods, s, [])
                        g = round(w[0], 2) if w[0] else None
                    soft.append(("frying_oil", "frying_oil_not_in_dish_totals", dict(listed_g=g))); continue
                if x["cls"] == "garnish" and tok is None:
                    soft.append(("garnish_or_negligible", f"garnish_without_amount:{n}", {})); continue
                if tok is None and "one_per_serving" in x["fl"] and s:
                    smin, smax = (s, s) if isinstance(s, int) else (s["min"], s["max"])
                    tok = [(float(smin), float(smax)), "adet", "servings", ["amount_from_servings"]]
                if tok is None:
                    if x["cls"] in ("salt", "spice"): soft.append(("seasoning_unquantified", f"{x['cls']}_without_amount:{n}", {})); continue
                    if x["cls"] == "water": soft.append(("water_unquantified", "water_without_amount", {})); continue
                    if "optional" in x["fl"] or "optional" in h["flags"]: soft.append(("optional_without_amount", f"optional_without_amount:{n}", {})); continue
                    if "drops" in x["fl"]: soft.append(("garnish_or_negligible", f"drops_without_count:{n}", {})); continue
                    hard = ("no_amount_in_source", f"no_amount_in_source:{n}", {"flag": "coating_or_dusting_amount_unknown"} if n in ("un", "mısır unu") else {}); break
                if "drops" in x["fl"] or tok[1] == "damla":
                    soft.append(("garnish_or_negligible", f"drops_negligible:{n}", {})); continue
                if status == "missing_food_match" and len(comps) == 1:
                    pass
                fid, note, proxy = resolve(n, foods, vet)
                if fid is None:
                    if x["cls"] == "spice" and tok and tok[1] in ("adet", None):
                        soft.append(("spice_count_unweighed", f"spice_count_without_sourced_weight:{n}", {})); continue
                    hard = (note, f"{note}:{n}", {"detail": proxy}); break
                if fid in blocked: hard = ("core_food_blocked", f"core_food_blocked:{fid}", {}); break
                if status == "missing_food_match" and not done:
                    g = line["g"]; w = (g, "from_recipe", "grams already in the recipe row", "source_recipe", list(tok[3]) if tok else [], "g", None)
                    if tok and tok[1] in METRIC:
                        w2 = weigh(n, fid, tok, foods, s, [])
                        if w2[0] is not None and abs(w2[0] - g) > 0.5: hard = ("recipe_grams_differ_from_token", f"recipe_grams_differ:{n}", {}); break
                else:
                    w = weigh(n, fid, tok, foods, s, [])
                    if w[0] is None:
                        if x["cls"] == "spice" and tok[1] == "adet":
                            soft.append(("spice_count_unweighed", f"spice_count_without_sourced_weight:{n}", {})); continue
                        hard = (w[1].split(":")[0], w[1], {}); break
                g, tier, basis, skey, fl, unit, q = w
                if not (math.isfinite(g) and 0 < g <= 6000): hard = ("implausible_grams", f"implausible_grams:{g}", {}); break
                fl = list(dict.fromkeys(list(h["flags"]) + x["fl"] + fl + (["proxy_food"] if proxy else [])))
                if n in SALT and g >= 50: fl.append("large_salt_possibly_brine_or_crust")
                if "bone-in" in (note or ""): fl.append("bone_in_weight_counted_as_meat")
                done.append(dict(ingredient=x["orig"], normalized_label=n, food_id=fid, g=round(g, 2), proxy=bool(proxy), unit=unit,
                                 quantity_tier=tier, basis=basis, food_note=note, why=x.get("why"),
                                 quantity_range=list(q) if q else None,
                                 mass_range_g=[round(g * q[0] / ((q[0] + q[1]) / 2), 2), round(g * q[1] / ((q[0] + q[1]) / 2), 2)] if q else [g, g],
                                 source_url=SRC.get(skey, skey) if skey != "source_recipe" else recipes[rid]["source"]["url"], flags=fl))
            if hard:
                leave(hard[1], hard[0], hard[2]); continue
            if not done:
                k, reason, extra = soft[0] if soft else ("seasoning_unquantified", "nothing_countable", {})
                leave(reason, k, dict(extra, also=[r for _, r, _ in soft[1:]])); continue
            first = done[0]
            if status == "missing_food_match" and abs(first["g"] - line["g"]) > 1e-6:
                leave("first_component_grams_differ_from_recipe_row", "several_foods"); continue
            tiers[first["quantity_tier"]] += 1
            layer.setdefault(rid, {})[str(row)] = dict(first, expected_status=status, quantity_method="v15_standard_measure",
                recipe_source_url=recipes[rid]["source"]["url"], source_row_sha256=h["source_sha256"],
                omitted_components=[dict(kind=k, reason=r, **e) for k, r, e in soft] + [dict(kind=x["cls"], reason=x["n"]) for x in special],
                reason="V15 corrected standard household measure (estimate tier); not a measured amount")
            for c in done[1:]:
                tiers[c["quantity_tier"]] += 1
                extras.setdefault(rid, []).append(dict(c, row=row, role="second_component_of_row"))
    # status of every row V14 could not match
    v14 = ia.read("standard_measure_v14.json")
    nomatch = []
    for rid, rows in v14["open_rows"].items():
        for row, o in rows.items():
            if not o["reason"].startswith("no_core_food_match"): continue
            if row in layer.get(rid, {}):
                st = "matched_v15"; d = layer[rid][row]["food_id"]
            else:
                oo = open_rows[rid][row]; st = oo["kind"]; d = oo["reason"]
            nomatch.append(dict(recipe=rid, row=int(row), label=o["reason"].split(":", 1)[1], status=st, detail=d))
    v14rows = v14["rows"]; changes = []
    for rid in sorted(set(v14rows) | set(layer)):
        for row in sorted(set(v14rows.get(rid, {})) | set(layer.get(rid, {})), key=int):
            a = v14rows.get(rid, {}).get(row); c = layer.get(rid, {}).get(row)
            if a and c and a["food_id"] == c["food_id"] and abs(a["g"] - c["g"]) < 0.01: continue
            changes.append(dict(recipe=rid, row=int(row), v14=None if not a else dict(food=a["food_id"], g=a["g"], label=a["normalized_label"]),
                                v15=None if not c else dict(food=c["food_id"], g=c["g"], label=c["normalized_label"], flags=c["flags"]),
                                v15_open=open_rows.get(rid, {}).get(row)))
    metrics = dict(rows_filled=sum(len(x) for x in layer.values()), extra_components=sum(len(x) for x in extras.values()),
                   recipes_touched=len(layer), quantity_tiers=dict(tiers), rows_left_open=sum(len(x) for x in open_rows.values()),
                   open_reasons=dict(sorted(reasons.items())), v14_no_match_rows=len(nomatch),
                   v14_no_match_status=dict(collections.Counter(x["status"] for x in nomatch)), rows_changed_vs_v14=len(changes))
    out = dict(version=15, release_approved=False, policy=__doc__.strip(),
               v15_food_map={k: dict(target=v[0], note=v[1], core_name=foods[v[0]].get("ad_en") if v[0] in foods else None) for k, v in V15_MAP.items()},
               absent_in_core=sorted(ABSENT), identity_ambiguous=AMBIG, row_identity=[dict(recipe=k[0], row=k[1], label=v[0], why=v[1]) for k, v in ROW_LABEL.items()],
               metrics=metrics, rows=layer, extra_components=extras, open_rows=open_rows, v14_no_match_resolution=nomatch, changes_vs_v14=changes)
    (HERE / "standard_measure_v15.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(metrics, ensure_ascii=False, indent=1))

if __name__ == "__main__":
    main()
