# V18 — bilingual recipe and ingredient lookup

Research-only; no core/main changes or release approval. English titles are descriptive translations, not official source titles; regional names retained/transliterated. Source ingredient names remain Turkish. For matched rows, English and German labels are core profile names (which can be proxies, not necessarily literal translations). For unmatched rows, English search terms and taxon candidates are stored separately; ambiguous plants are never automatically substituted.

## Output
- 525/525 recipe titles in English and Turkish.
- 4,542 indexed ingredient rows including separate additional components; 4,531 English labels, 11 source rows lack an identifiable name. No identifiable label left untranslated.
- All 121 remaining absent-in-core rows have English search terms; 37 have one or more existing core candidates. Candidate is not equivalent: fresh vs dried, species, processing and edible part can differ.
- 102 regional/complex ingredient aliases plus general terminology. Core candidate IDs are validated against all 10,028 core/research profiles.
- Nine source-backed candidate input rows applied, 253 → 256 calculable; full 29 nutrients 219 → 221; full QC pass 218 → 220; portion 161 → 162; partial macro QC 34 → 35. No old completed inputs lost; 5,388 unity comparisons; unaffected V17 totals equal exactly.
- Newly complete: Kesme Çorbası (partial D/E/etc.), Çömlek Kapaması, Muhaşerli Pilavı. Other six rows reduce gaps but do not finish the dish. Research scenarios remain review candidates, not release-ready.

## Identity sources
- Haspir: [Ministry of Agriculture](https://arastirma.tarimorman.gov.tr/ttae/Sayfalar/Detay.aspx?SayfaId=58) identifies safflower petals; do not use true saffron, safflower seed or oil profile.
- Keme: [TR Dizin](https://search.trdizin.gov.tr/tr/yayin/detay/1154874) identifies Terfezia desert truffles; black truffle is only a proxy candidate.
- Pezik: [Culture Portal](https://www.kulturportali.gov.tr/turkiye/sivas/neyenir/pezik---dal-tursusu) confirms beet/chard stems; [TurKomp identity](https://turkomp.tarimorman.gov.tr/food-pazi-271) supports taxonomic candidate; no nutrient values copied.
- Kaldirik/ispit: [TurKomp identity](https://turkomp.tarimorman.gov.tr/food-kaldirik-705) identifies Trachystemon orientalis; USDA borage is a different genus.
- Tarragon, basil and marjoram: USDA dry spice reference measures; freshness is not specified in recipe, hence use explicitly marked scenarios.
- Makaşer: original MEB explicitly permits boiled chickpeas, CNF reference 173.3 g/250 mL; muhaşer MEB defines black chickpeas, dry generic chickpea cultivar scenario. Korkoti MEB defines cracked maize, corn grits size proxy.
- Pomegranate molasses: core contains juice but not molasses. [Incedayi et al. (2010)](https://dergipark.org.tr/tr/pub/ziraatuludag/article/174203) and [100% pomegranate concentrate retail nutrition label](https://www.migros.com.tr/migros-100-nar-eksisi-250-ml-p-89b73f) found; not applied here because 100g/ml label basis and density need verification. This is a separate profile problem, not an alias problem.

## Reproduce
Run portion_v16.py, portion_v17.py, portion_v18.py and build_bilingual_index_v18.py from repository root (files under research/turkish-recipes). Use recipe_titles_bilingual_v18.csv and four bilingual_ingredients_*_v18.csv files for quick search. The generated full JSON is local/reproducible; original MEB recipe prose not redistributed. Primary core unchanged. Unknown values remain null.
