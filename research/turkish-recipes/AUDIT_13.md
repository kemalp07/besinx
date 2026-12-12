# AUDIT 13 — V13: kaynak kontrolüne göre yöntem, yağ, alabalık ve pişme verimi

Tarih: 2026-12-12. Dal: `research/full-recipe-gap-audit`. Main'e ve çekirdek CSV'ye
(`veri/besin_veri/cikti/temel_besinler.csv`) dokunulmadı. Hiçbir tarif yayım onayı almadı
(`release_approved = false`).

Girdi olarak `AUDIT_12_V13_SOURCE_CHECK.md` ve `tez_v12_verified_method_facts.json` kullanıldı.
Bu iki dosya dışarıdan yapılan bir kaynak kontrolünü özetliyor; burada veri olarak okundu.
Tez sayfalarını bu oturumda kendim yeniden okumadım. Bu yüzden tez tariflerinin yöntem güveni
`thesis_appendix_checked_external` olarak etiketlendi.

## Sonuç sayıları (154 tam girdili tarif)

| Ölçü | V12 | V13 |
|---|---|---|
| Tam girdili | 154 | 154 |
| 29 besini tam | 144 | 144 |
| Pişmiş değeri hesaplanan | 129 | 138 |
| Tutarlılık kontrolünden geçen | 127 | 138 |
| Tuz notuyla hazır | 21 | 99 |
| Hazır | 15 | 91 |
| 100 g değeri kaynaklı verimle hesaplanan | 0 | 35 |
| Hazır ve 100 g değeri kaynaklı verimli | 0 | 26 |
| Yayım onayı | 0 | 0 |

"Hazır" bir araştırma düzeyidir, yayım onayı değildir. Hiçbir tarifin ölçülmüş pişmiş ağırlığı yok.

Hazır olmayanların ilk nedeni: porsiyon sayısı yok 25, düşük güvenli dolgu (kuru nane E vitamini) 11,
29 besin eksik 10, ölçülmemiş tuz 8, pişirme bilgisi eksik 6, senaryo satırı 3.

Artışın nedenleri:
- Tez tariflerinin yöntemleri artık ek sayfadaki yöntem özetine dayanıyor (88 tarif). V12'de bunlar yemek adından tahmin edildiği için hazır sayılmıyordu.
- Beş tez kızartmasındaki "emilen yağ bilinmiyor" engeli kalktı; tez emilen yağı veriyor ve satırlarımız zaten o miktarda.
- MEB'de 3 engel kalktı, 2 tarif senaryo satırına geçti.
- Porsiyon başına 1000 kcal üstü artık yalnızca tanı notu; porsiyon sayılarının sayfada gerçekten 4 olduğu doğrulandı. Böylece MEB2-067 ve MEB2-203 hazıra geçti.
- Alabalık profili değişince TEZ-002 ve TEZ-003 tutarlılık kontrolünden geçti.

## 1. Tez yöntem düzeltmeleri (gerekçeleriyle)

Ayrıntılı kayıt `method_classes_v13.json` içindeki `changes` listesinde (225 kayıt).

| Tarif | V12 | V13 | Gerekçe |
|---|---|---|---|
| 002, 003 | kızartma | fırın; roka, turp, havuç da fırında; limon çiğ | değiştirilmiş sürüm fırında; roka fırınlanan malzemeler arasında (belirsizlik notu eklendi) |
| 004 | haşlama-yahni | varsayılan fırın; et haşlama; kabak, patlıcan, patates, havuç kızartma; soğan ve salça sote | ek sayfa: haşla, sebzeyi kızart, fırınla |
| 010–012 | fırın (rosto mu bilinmiyordu) | yahni (nemli ısı) | et haşlanıp/mühürlenip sosta pişiyor, sonra fırın |
| 029, 030, 032, 033, 035, 036, 072 | kızartma | fırın | değiştirilmiş sürümler fırında; yağ bütünüyle sayılır |
| 038, 039 | patlıcan kızartma | patlıcan fırın | değiştirilmiş sürüm |
| 064 | patlıcan sote | patlıcan kızartma | standart sürüm |
| 082 | patates haşlama | patates kızartma | standart sürüm |
| 083 | patates haşlama | patates fırın | değiştirilmiş sürüm |
| 084 | patates ve kereviz haşlama | fırın | değiştirilmiş sürüm |

Diğer tez sınıfları özetlerle uyumluydu, değiştirilmedi.

## 2. Tezdeki emilen yağ (9 tarif)

001, 004, 028, 031, 034, 037, 064, 070 ve 082 için tez, kızartmada kullanılan yağı ve emilen net miktarı veriyor.
Tarif satırlarımız zaten emilen miktarda: 40, 13, 28, 30, 30, 10, 6, 20 ve 5 g. Bu yüzden yağ ikinci kez eklenmedi.
Bu, `build_v13.py` içinde test ediliyor.

Satırlar `thesis_specified_absorbed_oil` olarak işaretlendi. Bunlar tezin verdiği değerler; bağımsız laboratuvar ölçümü değil.
062 ve 071 eksik girdili olduğu için 154'ün dışında.

## 3. MEB'deki 11 sorunlu tarif

| Tarif | V13 |
|---|---|
| MEB1-193 İçli köfte | Engel kalktı. 210 g yağ iç harcın kavrulması için. Temel tarif haşlayıp süzüyor; kızartma seçmeli, hesaba katılmadı. Haşlama suyu ve verim bilinmiyor. |
| MEB2-147 Taş ekmeği | Engel kalktı. Yapışmaz tava, yağ yok; tereyağı şerbete giriyor. Şerbet emilimi bilinmiyor. Kabartma tozunun 8 besini eksik olduğu için 29 besin hâlâ tam değil. |
| MEB2-181 Dolaz | Engel kalktı. Yağın hepsi tencere karışımında kalıyor. Yöntem kızartmadan soteye çevrildi. |
| MEB2-259 Peynir helvası | Senaryo: tereyağının kullanımı belirtilen 83,33 g kısmı. 250 g'ın tamamı alternatif olarak saklandı (100 g'da 366 ve 396 kcal). Hazır sayılmaz. |
| MEB3-147 Kelle peynirli patlıcan | Senaryo, düşük güven: Bognár panelenmiş sebze, tavada 100 g hazır tabana 5 g yağ. 908 g tabana 45,4 g (420 g yerine). Hazır sayılmaz. |
| MEB1-251, MEB2-083, MEB2-191, MEB2-207, MEB2-257, MEB3-233 | Engel kaldı; uyarılar kaynak kontrolündeki nedenlerle güncellendi. |

Ayrıca:
- MEB1-021 ve MEB2-109'a su uyarısı eklendi.
- MEB2-221 için sayfanın verdiği iki bilgi saklandı: 4 porsiyon ve "yaklaşık 100 g'lık 3 parça" (300 g). Çelişki çözülmediği için hazır sayılmaz.
- Porsiyonu olmayan 23 tarife porsiyon uydurulmadı.

## 4. Alabalık profili

BLS T422100'de doymuş, tekli ve çoklu yağ asitlerinin toplamı (8,19 g) toplam yağdan (7,63 g) fazla.
TEZ656367-001, -002 ve -003 için satır, USDA SR 175153 ("trout, mixed species, raw"; yağ 6,61 g, yağ asidi toplamı 5,90 g, 29 değerin hepsi var) ile değiştirildi.
Alternatif: USDA SR 173717 çiftlik gökkuşağı alabalığı.

BLS değerleri ölçeklenmedi. Değişiklik bir katman olarak yapıldı; temel veri değişmedi.

## 5. Pişme verimi ve 100 g değeri

Kaynak: Bognár 2002 (FAO PDF). Verim d, pişmiş yemek ağırlığının U'ya oranıdır. U, haşlama/buharda pişirme/yahni suyu ve kızartma yağı hariç çiğ ağırlıktır.

Kurallar:
- **Tarif düzeyi:** pişmiş kütle = d × U + çiğ servis edilen satırlar (yoğurt, limon, garnitür).
- **Su U'da kalır:** hamur, bulamaç ve muhallebi suyu malzemedir, U'da kalır.
- **Kızartma verimi:** emilen yağ satırı U'ya girmez; Bognár'ın pişmiş ağırlığı emilen yağı zaten içeriyor (TEZ-001).
- **Malzeme düzeyi:** yalnızca adı verilen satırın kütlesi değişir. Makarnada kalan sos çiğ kütlede tutuldu; bu bir varsayım ve ayrı etiketli.
- **Pişmiş su:** çiğ su − (çiğ toplam kütle − pişmiş kütle). Kaybolan kütlenin hepsi su sayıldı.
- **Verimin reddi:** su eksiye düşerse ya da dışarıdan su gelmediği halde pişmiş kütle listedeki her şeyden fazla çıkarsa verim reddedilir. Bu sürümde reddedilen yok.
- **Verim yoksa:** 100 g değeri çiğ kütleyle hesaplanır ve `raw_mass_proxy` olarak etiketlenir.

| Etiket | Tarif (pişmiş değeri hesaplanan) | Örnek |
|---|---|---|
| yield_recipe_analog | 32 | yahniler 0,87; kabak dolma 0,79; sarma 0,96; dana rosto 0,70; muhallebi 0,95; bazlama 0,90 |
| yield_ingredient_analog | 3 | bakla ezmesi (kuru bakla 2,50), hardal ve radika (ıspanak 0,95) |
| yield_recipe_analog_weak | 3 | irmik helvası (irmik muhallebisi 0,88) |
| yield_ingredient_with_assumption | 8 | makarnalar (kuru makarna 2,46; sos çiğ kütlede) |
| raw_mass_proxy | 92 | çorbalar, pilavlar, şerbetli tatlılar |

Pilavlarda Bognár'ın pirinç verimi (2,94) listedeki sudan daha fazla su gerektiriyor; bu yüzden pilavlara verim uygulanmadı.
Doğrudan eşleşen (direct) yemek yok; hepsi benzer yemek (analog). Bu nedenle "kaynaklı verim" kesin ölçüm anlamına gelmiyor.

USDA ve EuroFIR: tutma oranları önceki gibi USDA Release 6 ile satır düzeyinde uygulanıyor.
Verimler tarif düzeyinde ve EuroFIR yaklaşımına uygun. Bu iki kaynaktan ayrı bir verim tablosu kullanılmadı.

D, E ve K vitaminlerinin tutma oranı yok; çiğ değerleriyle taşındı. Bu belirsiz bir varsayım, üst sınır değil.

## 6. Tutarlılık ve mikrobesin kontrolleri

Pişmiş değeri hesaplanan 138 tarifin hepsi bu kontrollerden geçti:
- 29 değer var, hiçbiri eksi değil.
- Atwater oranı 0,9–1,1 arasında.
- Şeker, karbonhidratı geçmiyor.
- Yağ asitleri toplamı yağı geçmiyor.
- 100 g'da enerji 900 kcal'i, su 100 g'ı geçmiyor.
- **Yeni (V13):**
  - Her besinde tutulan değer çiğ değeri geçmiyor.
  - Karışımın çiğ 100 g değeri, en yüksek malzemenin değerini geçmiyor.
  - 100 g'da protein + yağ + karbonhidrat + lif + su ≤ 103 g.
  - Pişmiş su eksi değil.

Tanı notları (eleme değil):
- Porsiyon başına 1000 kcal üstü 6 tarif: sayfada 4 porsiyon doğrulanmış.
- Porsiyonda A ve D vitamini, demir, çinko, kalsiyum ve sodyum yetişkin üst sınırları ayrı ayrı kontrol edildi.

Testler:
- Tutma oranları 1 alınınca V11 ham toplamlarıyla birebir eşleşiyor (4405 değer).
- `integrated_handoff_audit.py` hatasız çalıştı.
- Çekirdek CSV değişmedi.

## 7. Açık kalanlar

- Tez sayfalarının bu oturumda bağımsız okunması.
- Yöntemler şu an dış kontrole dayanıyor.
- 23 tarifin porsiyon sayısı yok.
  - Bunlardan verimi olanların 100 g değeri kullanılabilir. Porsiyon değeri yok.
- Ölçülmüş pişmiş ağırlık hiçbir tarifte yok.
- Analog verimler en iyi tahmindir.
- Kabartma tozunun 8 besini, et suyunun D, E ve K vitamini, rezene E vitamini ve taze bakla K vitamini hâlâ eksik.
- Bunlar V12'deki nedenlerle doldurulmadı.
- TürKomp karşılaştırması için yalnızca şablon var: `turkomp_compare_template_v13.csv`. TürKomp verisi izin olmadan kullanılmadı.

## Dosyalar

| Dosya | İçerik |
|---|---|
| `build_v13.py` | `method_classes_v13.json` dosyasını üretir: yöntemler, yağ katmanı, senaryo satırları, verimler, değişiklik kaydı |
| `cooked_v13.py` | Pişmiş hesap, kontroller ve sayılar. Çıktılar: `cooked_v13_results.json`, `cooked_v13_results.csv` ve `cooked_v13_summary.json` |
| `turkomp_compare_template_v13.csv` | TürKomp karşılaştırma şablonu (boş sütunlar) |

V12 dosyaları olduğu gibi duruyor.
