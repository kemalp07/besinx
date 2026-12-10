# Tasarım kuralları

Bu dosya bağlayıcıdır. Bir kuralla çelişen bir şey gerekiyorsa yapmadan önce sor.

## Önemli: referans görseller hakkında
`tasarim/referans/liste_gorunumu_v1.png` ve `degisim_gorunumu_v1.png` **yalnızca düzen ve işleyiş referansıdır**: neyin nerede durduğu, öğünler, tabak, kural şeridi, değişim tablosu.
**Renkleri, yazı tipleri ve ikonları referans değildir.** Krem zemin, serif başlıklar, ince gazete çizgileri ve domates kırmızısı vurgu, 2026'nın en bilinen "yapay zekâ ile yapılmış" işaretleridir (aşağıdaki listeye bak). Bu görselleri renk ve yazı açısından kopyalama.
`ESKI_yapay_zeka_hissi_KULLANMA.png` ilk denemedir; hiçbir açıdan referans değildir.

## Kimlik: henüz karar verilmedi
Renk paleti, yazı tipi ve ikon seti **Kemal'in kararını bekliyor.** Karar verilene kadar arayüz şu geçici, nötr ayarlarla yapılır, böylece sonradan tek dosyadan (`tokenlar.css`) değiştirilebilir:

| Rol | Geçici değer | Not |
|---|---|---|
| Zemin | `#FFFFFF` | |
| Zemin ikincil (seçili satır, hover) | `#F2F2F2` | |
| Yazı | `#151515` | |
| Yazı ikincil | `#5E5E5E` | Kontrast en az 4.5:1 |
| Ayırıcı çizgi | `#E3E3E3` | |
| Uyarı | `#C62828` | **Yalnızca uyarı** |
| Yazı tipi | sistem yazı tipi | Nihai seçim bekleniyor; aşağıdaki yasaklı yazı tiplerinden biri olmayacak |

Kimlik kararı için ilke: **görsel karakter verinin kendisinden gelsin, süsten değil.** Grup renkleri bilgi taşıdığı için ekrandaki tek renkler onlardır. Geri kalan her şey sessiz.

### Grup renkleri (bilgi taşır, kalıcı adaylar)
Yalnızca grup işareti, tabak dilimi ve değişim tablosu için kullanılır. Kimlik kararıyla birlikte son hâli verilecek.

| Grup | Renk |
|---|---|
| Tahıl, ekmek | `#C9A46A` |
| Kurubaklagil | `#B0782E` |
| Et, balık, yumurta | `#B5553A` |
| Süt ürünleri | `#7FA3C2` |
| Sebze | `#6E8B3D` |
| Meyve | `#C46B7E` |
| Yağlar | `#D8B23A` |
| Kuruyemiş, tohum | `#8A6A4F` |
| Şeker, tatlı | `#B9A3C9` |
| İçecek | `#8FAFA8` |
| Baharat | `#9C8F7A` |

### İkonlar
- **Dil kararı: ozalit / kara kalem teknik çizim.** Ayrıntı ve Gemini prompt'u: `docs/IKON_VE_CIZIM_DILI.md`.
- İlk set silindi; `tasarim/ikonlar/` yeni set gelene kadar boş. O zamana kadar grup işareti yerine **8×8 px düz renk kare** kullan.
- Yeni set için kurallar: tek çizgi kalınlığı, tek ızgara (ör. 20×20, 1.5 px), 12 / 16 / 20 px'de okunabilir, tek renkte de anlaşılır, her grup için tek işaret (listede ve tabakta aynı), hazır paketlerden (Lucide, Heroicons, Material, Tabler, Phosphor...) türetilmiş olmayacak, klişe metafor olmayacak (güneş = kahvaltı, ay = akşam, kas = protein, alev = enerji, parıltı = yapay zekâ).

## Düzen ilkeleri (kalıcı)
- Asimetrik: solda geniş çalışma alanı (yaklaşık %62), sağda özet (%38).
- İçerik kutulara bölünmez; ayrım boşluk ve tipografik hiyerarşiyle yapılır.
- Hiyerarşi şart: günün kcal'ı en büyük, makrolar orta, mikrolar küçük.
- Liste satırı tabular hizalı: işaret · ad · ölçü · gram · kcal. Rakamlar `tabular-nums`.
- Sütun başlığı satırı ince ve soluk: "ölçü · gram · kcal".

## Yasaklar listesi
Kaynak: 2026'da yayımlanmış "yapay zekâ ile yapılmış tasarım" işaret katalogları (ör. github.com/febbhav/signs-of-ai-design) ve 100+ siteyi tarayan incelemeler. Bir veya iki madde tek başına sorun değildir; ama yapay zekâ ajanları bunları kendiliğinden bir arada üretir. Bu yüzden hepsi yasak.

### Renk ve yüzey
- ❌ Mor, indigo, mor-mavi gradyan; gradyanlı başlık ya da rakam.
- ❌ **Krem, bej, kum, yulaf tonlu zemin** ve buna eşlik eden kehribar, terrakota, pas, mercan, domates vurgu. ("İkinci dalga" varsayılanı; mor yasaklanınca modellerin kaçtığı yer.)
- ❌ Zümrüt ya da adaçayı yeşili "sağlık" vurgusu (mor yasaklanınca ikinci kaçış yeri).
- ❌ Koyu zemin üstünde tek neon renk, parlama, renkli gölge, bulanık küre ve lekeler.
- ❌ Cam efekti (glassmorphism), kâğıt/gren/grafik kâğıdı dokusu.
- ❌ Ağırlığı eşit, baskın rengi olmayan soluk palet.
- ❌ Gri zemin üstünde zor okunan gri yazı.

### Yazı
- ❌ **Her şeyde Inter** (ya da sistem fontu) ile hiyerarşisiz tek ağırlık. (Geçici sistem fontu kullanıyoruz ama boyut ve ağırlık hiyerarşisi şart.)
- ❌ Moda "kaçış" yazı tipleri: Geist, Space Grotesk, Instrument Serif, Fraunces, Playfair, DM Serif.
- ❌ **Büyük serif ya da italik serif başlık**; sans başlığın içine tek italik/renkli vurgu kelime.
- ❌ Süs olarak monospace (terminal havası); küçük harf aralıklı BÜYÜK HARF etiketler ("eyebrow").
- ❌ Her şeyi Title Case yazmak. Cümle düzeni kullan.

### Düzen, kart, yüzey
- ❌ Her şeyi yuvarlak kartlara koymak; kart içinde kart.
- ❌ Her öğede aynı büyük köşe yarıçapı (rounded-2xl). Köşe yarıçapı en fazla 6 px, kontrollerde 4 px.
- ❌ İnce kenarlık + geniş gölge birlikte ("hayalet kart"). Gölge yalnızca açılır menü ve odak halkasında.
- ❌ Karta süs olsun diye renkli sol kenar şeridi.
- ❌ Seçili/aktif durumu sol kenarda dikey çizgiyle göstermek (renkli ya da siyah fark etmez; şablon arayüz işareti). Aktif öğün, arama kutusundaki hedef metniyle gösterilir.
- ❌ Sürekli görünen ⋮⋮ sürükleme tutamacı. Tutamaç yalnızca satırın üstüne gelince ya da klavye odağında görünür.
- ❌ Üç eşit kart sırası; kartın üstünde yuvarlak kare içinde ikon.
- ❌ Bento ızgarası; 01-02-03 numaralı bölümler; her bölümün üstünde aynı küçük etiket.
- ❌ Gazete taklidi ince çizgiler ve sütunlar, "basılı defter" metaforu.
- ❌ Hap şeklinde (pill) etiket bulutları ve rozetler.
- ❌ Değiştirilmemiş hazır bileşen görünümü (shadcn, MUI, Chakra, Ant, Mantine). Bu kütüphaneler kurulmaz.

### İkon ve görsel
- ❌ Hazır ikon paketleri; özellikle "Lucide beşlisi" (Sparkles, Zap, Shield, Check, BarChart, ArrowRight).
- ❌ Emoji.
- ❌ Parıltı (✨, dört köşeli yıldız) ile yapay zekâ özelliği işaretlemek.
- ❌ Avatar, baş harf dairesi, profil kartı.
- ❌ Stok fotoğraf, 3D illüstrasyon, maskot, yapay zekâ ile üretilmiş görsel.
- ❌ Laptop/telefon mockup'ı içinde ekran görüntüsü.
- ❌ Tabakta eşit dilimler veya dilim içinde ikon. Dilimler veriden gelir, içi düz renk.

### Hareket
- ❌ Her öğede aynı yukarı kayarak beliren giriş animasyonu.
- ❌ Yaylı, zıplayan geçişler; sayan sayaçlar; konfeti; parlayan butonlar.
- ❌ İskelet yükleme ekranları. Veri tek seferde yüklenir.

### Metin
- ❌ "Akıllı", "yapay zekâ destekli", "sihirli", "devrim", "kusursuz", "zahmetsiz", "güçlendir", "keşfet", "bir üst seviyeye taşı".
- ❌ "Lütfen", "başarıyla", ünlem işareti.
- ❌ "Sadece X değil, Y" kalıbı; bölüm sonlarında özdeyiş cümleleri.
- ❌ Boş durumlarda özür. Bunun yerine davet: "+ besin ekle".
- ❌ Uydurma sayı, kullanıcı sayısı, referans yorumu, güven rozeti.
- ❌ Uzun açıklama. Etiketler 1-3 kelime.

### Davranış
- ❌ Modal pencere içinde form. Düzenleme satırın içinde olur.
- ❌ "Hesapla" / "Kaydet" butonu. Her şey anında güncellenir.
- ❌ "Emin misiniz?" penceresi. Silme anında olur, 5 sn "Geri al" çıkar.
- ❌ Yalnızca fareyle yapılabilen işlem. Enter ekle, ↑↓ gez, Delete sil, Ctrl+Z geri al.
- ❌ Hesapta tahmin, eksik değeri doldurma. Değer yoksa "veri yok".
- ❌ Yapay zekâ ile besin değeri üretmek. Yapay zekâ yalnızca yazılan cümleyi veri tabanındaki besine ve ölçüye eşler.

### Erişilebilirlik (yapay zekâ işlerinde sık atlanan)
- ✅ Her etkileşimli öğe klavyeyle erişilebilir, görünür odak halkası var.
- ✅ Başlık seviyeleri sırayla (h1 → h2 → h3).
- ✅ Renk tek başına anlam taşımaz: uyarıda kırmızının yanında metin de olur ("sodyum yüksek").
- ✅ Grup rengi + grup adı (ya da işaret) birlikte; renk körü kullanıcı ayırt edebilsin.

## Referans görsellerdeki düzen hataları (gerçek ekranda düzelt)
1. Tabak dilimleri eşit ve içinde ikon var → dilimler gerçek enerji payıyla, düz renk, ikon yok.
2. Seçili görünüm butonu (Liste/Değişim) kırmızı → kırmızı yalnızca uyarı.
3. Değişim tablosunda seçili hücre kırmızı çerçeveli → seçili durum nötr (koyu yazı rengiyle ince çerçeve).
4. Et grubu listede üçgen, tabakta balık → her grubun tek işareti.
5. Makro yüzdeleri kcal toplamından büyük → kcal en büyük.
6. "Yerine" önerisinde aynı besin (bulgur → bulgur) → öneri besinin kendisini içermez.
7. Liste görünümünde sütun başlığı yok → ince "ölçü · gram · kcal" satırı.
8. Turşu satırında gram ve kcal eksik → her satır eksiksiz.
9. Değişim tablosunda sabit 6 sütun → sütunlar diyetin kendi öğünleri (`docs/URUN.md` → öğünler serbest).
10. Değişim tablosu altında ayrı ikon açıklama kutusu → satır başlıkları zaten grup adını söylüyor; tekrar etme.

## Kontrol listesi (her ekran görüntüsünden önce)
- [ ] Yasaklar listesinden herhangi bir madde ekranda var mı? (Tek tek bak.)
- [ ] Uyarı rengi yalnızca uyarıda mı?
- [ ] Görünen her rakam veri tabanından mı geliyor?
- [ ] En önemli rakam (günün kcal'ı) en büyük mü?
- [ ] Bir besini yalnızca klavyeyle ekleyip silebiliyor muyum?
- [ ] Öğün ekleyip silebiliyor, adını değiştirebiliyor, sıralayabiliyor muyum?
- [ ] Ekranı gri tonlamada görünce hiyerarşi hâlâ okunuyor mu?
