# AUDIT 08 — V10: ortak sorunların toplu çözümü

Durum: araştırma katmanı. Çekirdek CSV (`veri/besin_veri/cikti/temel_besinler.csv`) değişmedi, main dalına dokunulmadı, hiçbir tarif yayına onaylı değil (`release_approved: false`). Tüm değerler ham girdi toplamıdır; pişirme verimi ve 100 g pişmiş değer yoktur.

## Dosyalar

- `build_v10.py`: V10 girdilerini yeniden üretir. Her sayı ya çekirdek CSV'den, katalogdan ya da yanında URL'si olan kaynaktan gelir.
- `supplementary_profiles_v10.json`: çekirdeğe eklenmeyen, yalnız simülasyonda geçici CSV kopyasına yazılan profiller ve nane K vitamini kaydı.
- `gap_resolution_v10.json`: satır katmanı (paste, cheese, fincan_assumption).
- `integrated_handoff_audit.py`: `simulate(..., extra=...)` ve `v10_scenarios`. Eski beklenen sayımlar (126…146 ve V9'un 136…148) aynen geçiyor.
- `gap_pending_v10.csv`: V9 bekleyen listesinden kapananlar çıkarıldı, kalanlara `v10_note` eklendi (297 → 269).

## Ne yapıldı

| Sorun | Çözüm | Katman | Kaynak |
|---|---|---|---|
| Harşo K vitamini | Taze nane (USDA 173475) için 364 µg/100 g | tür vekili | Faria ve ark. 2017, Braz J Pharm Sci 53(2):e15197, Tablo I, *Mentha longifolia*, HPLC |
| Yaş maya | Bloke BLS R459000 yerine Matvaretabellen 12.007 (pres maya) | kaynak profili | matvaretabellen.no; K vitamini yayımlanmamış, boş bırakıldı |
| Kabartma tozu | Bloke BLS R421100 yerine TR etiketi + BLS mineralleri | vekil | Dr. Oetker TR etiketi (10 g paket); tuz 48,7 g/100 g paket üzerinde doğrulanmalı |
| Karbonat | Saf NaHCO3 stokiyometrik profili (Na 27,37 g/100 g) | hazır, kullanılmadı | IUPAC atom ağırlıkları; kaşık gramajı için kaynak yok |
| Biber salçası | Türetilmiş profil, 26 satır | vekil | Tat tatlı/acı etiketi (makro, tuz), Tamek etiketi (lif), BLS kırmızı biber × k = 3,61, vitaminler domates salçası kayıp oranıyla |
| Türk peynirleri | 5 satır vekil eşleştirme | vekil | aşağıdaki tablo |
| Fincan | Yalın "fincan" = kahve fincanı 60 mL, 9 satır | yalnız varsayım senaryosu | katalog kf; MEB ölçü tablosu gerekli |
| Demet / bağ | Değer girilmedi | bekliyor | Katalogda yalnız maydanoz, dereotu, roka için 75 g (İBÜ şartnamesi). Yeşil soğan, karalahana ve yabani otlar için kaynaklı demet ağırlığı bulunamadı; bakılan bir kurum şartnamesi demeti gramsız kesir olarak veriyor. |

Peynir eşleştirmeleri:

| Satır | Malzeme | Vekil | Dikkat |
|---|---|---|---|
| MEB2-259/2 | tuzsuz dil peyniri 500 g | USDA 167735 düşük sodyumlu mozzarella | iyi uyum |
| MEB2-263/1 | tuzsuz taze peynir 500 g | USDA 167735 | taze peynirin suyu daha yüksek olabilir |
| MEB3-147/3 | kelle peyniri 200 g | BLS M410700 yarı sert koyun peyniri | Na (517 mg) muhtemelen düşük |
| MEB3-197/2 | tulum peyniri 500 g | BLS M410700 | Na muhtemelen düşük |
| MEB3-063/1 | çökelek 1 kg | BLS M713100 az yağlı lor/quark | çökeleğin tuzu değişken |

Açık kalanlar: kaymak (çekirdekte %60 yağlı karşılık yok), Trabzon ovma peyniri, yağlı çökelek (miktar yok), az yağlı beyaz peynir (miktar yok).

## Sonuçlar (525 tarif, ham girdi)

| Senaryo | Tam ham girdi | Çözülmemiş satır | 29 besinin tamamı |
|---|---|---|---|
| V9 kaşık/alternatif (önceki taban) | 139 | 1038 | 109 |
| V10 profiller (maya, kabartma tozu, nane K) | 144 | 1021 | 115 |
| + biber salçası | 147 | 995 | 117 |
| + peynirler | 149 | 990 | 119 |
| + fincan varsayımı | 150 | 981 | 120 |
| Peynirli V10, katı baharat hariç | 156 | 917 | 119 |
| Peynirli V10, geniş baharat hariç | 160 | 869 | 119 |

Yeni tamamlanan tarifler (peynirli V10): Bazlama, Gözleme, Taş ekmeği, Ev baklavası, Katmer tatlısı, Elma aşı, Fellah köftesi, Taze fasulye kavurması, Peynir helvası, Kelle peynirli patlıcan. Fincan varsayımıyla Cimcik de tamamlanıyor.

29 besinin tamamı yeni tamamlananlar: Harşo, Ovamaç çorbası, Yoğurtlu köfte, üç Sebzeli bulgur pilavı (nane K vitamini sayesinde), Fellah köftesi, Taze fasulye kavurması, Peynir helvası, Kelle peynirli patlıcan.

Kontroller: yeni tamamlanan her tarifte Atwater oranı 0,98–1,04 aralığında, şeker ≤ karbonhidrat. Önceden tam olan tariflerin hiçbir toplamı değişmedi; yalnız boş olan alanlar doldu (testte zorunlu).

## Sınırlar

- Biber salçası vitaminleri model tahminidir; C vitamini (440 mg/100 g) özellikle belirsiz.
- Kabartma tozu sodyumu BLS'den %65 yüksek; etiket okuması paket üzerinde doğrulanmalı.
- Peynir vekillerinin sodyumu Türk peynirlerinden farklı olabilir.
- Yaş maya ve kabartma tozu tariflerinde K vitamini ve bazı B vitaminleri bilinmiyor; bu yüzden 29 besinin tamamına ulaşmıyorlar.
- Pişirme verimi ve baharatların hariç tutulduğu senaryo yayın onayı için hâlâ gerekli.

## MEB belgelerinden kontrol önerilen satırlar

- Yalın "fincan" geçen 9 satır: kitabın ölçü tablosu fincanı tanımlıyor mu?
- Demet/bağ geçen satırlar (yeşil soğan, karalahana, ebegümeci, yabani otlar): kitapta demet ağırlığı var mı?
- Karbonat satırları (MEB2-021/6, MEB2-079/1, MEB2-203/3, MEB2-263/5): kaşık dolu mu, silme mi?
- Önceki listeden: asma yaprağı taze mi salamura mı, kestanenin yenen kısmı, MEB2-279 "+ yemek kaşığı un", "sütün çiği".
