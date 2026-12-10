# Görev 1: Liste görünümü (ilk çalışan sürüm)

Önce oku: `README.md`, `docs/URUN.md`, `docs/TASARIM_KURALLARI.md`, `docs/VERI.md`.
`docs/TASARIM_KURALLARI.md` bağlayıcıdır. Çelişen bir şey gerekirse yapmadan önce sor.

## Adım 0: Türkçe besin adları (arayüzden önce şart)
Arama Türkçe olacağı için önce adlar lazım.
1. `veri/besin_veri/ANTIGRAVITY_PROMPT.md` içindeki **Adım 4**'ü uygula (Gemini/Vertex ile çeviri, `cikti/temel_besinler_tr.csv` ve `cikti/kontrol_listesi.csv`).
2. Kemal kontrol listesini onaylamadan arayüz geliştirmeye devam edebilirsin, ama çeviri çıktısını bekle.
3. `cd veri/besin_veri && python web_aktar.py` → `veri/web/besinler.json` Türkçe adlarla yeniden üretilir.

## Adım 1: Proje iskeleti
- Klasör: `uygulama/`
- **Vite + React + TypeScript.** Ek UI kütüphanesi YOK (shadcn, MUI, Chakra, Ant, Mantine, Tailwind UI bileşenleri yasak; şablon hissi buradan geliyor). Düz CSS ya da CSS Modules.
- Yazı tipi: şimdilik sistem yazı tipi (`font-family: system-ui, sans-serif`). Nihai seçim Kemal'den gelecek; tek değişkenden değiştirilebilir olsun.
- Renkler, aralıklar, köşe yarıçapı ve yazı tipi `src/stil/tokenlar.css` içinde CSS değişkeni; değerler `docs/TASARIM_KURALLARI.md` → "Kimlik: henüz karar verilmedi" tablosundaki geçici değerler. Kimlik kararı gelince yalnızca bu dosya değişecek; bileşenlerde sabit renk/yazı tipi yazma.
- Grup işareti: ikon seti yeniden tasarlanıyor. Şimdilik `<GrupIsareti grup="baklagil" />` bileşeni 8×8 px düz renk kare çizsin; ileride SVG'ye geçiş tek bileşenden olsun. İkon paketi kurma. Mikrofon, kapat, sürükleme gibi işlev göstergeleri için şimdilik metin ya da basit karakter kullan (ör. "×", "⋮⋮").
- Veri: `veri/web/besinler.json` dosyasını `public/` altına kopyalayan bir betik; uygulama açılışta bir kez yükler.

## Adım 2: Hesap motoru (arayüzden bağımsız, önce bu)
`src/hesap/` altında saf TypeScript, **Vitest testleriyle**:
- `toplam(kalemler)`: her kalem `{besinId, gram}`; 29 öge için toplam. Bir kalemde değer `null` ise toplam `null` değil, **eksik sayısı** ile birlikte döner (`{deger, eksikKalem}`), arayüz "2 besinde veri yok" diyebilsin.
- `ogunToplami`, `gunToplami`, `makroYuzdeleri` (enerji payı: protein×4, karbonhidrat×4, yağ×9; gerçek kcal'a oranla).
- `grupEnerjiPayi`: tabak dilimleri için her grubun enerji payı.
- `uyarilar(gun, kurallar)`: ör. sodyum sınırı aşımı, hedef kcal'ın %10 üstü.
- Testler: elle hesaplanmış 3 örnek gün (kaynak değerleri `besinler.json`'dan alınarak), null davranışı, sıfır gram, aynı besinin iki kez eklenmesi.
- Uydurma değer yok, yuvarlama yalnızca gösterimde.

## Adım 3: Ekran
Düzen referansı: `tasarim/referans/liste_gorunumu_v1.png` (**renk ve yazı değil, yalnızca yerleşim**) + kurallar dosyasındaki "Referans görsellerdeki düzen hataları".

**Başlık:** "Ayşe Hanım için · 12–18 Aralık · 2. hafta" (büyük ve ağırlıklı, serif değil) ve altında kural şeridi. Şimdilik sabit örnek danışan; kurallar bir nesnede tutulsun: `{hedefKcal:1600, sodyumUst:2000, notlar:["Diyabet","Laktozsuz"], sevmez:["bamya"]}`. Sağ üstte "Liste | Değişim" anahtarı (Değişim şimdilik pasif, üstüne gelince "yakında"), "Danışana gönder" ve "PDF" (şimdilik pasif).

**Yazma satırı:** Sayfa genişliğinde tek ince satır. Yazdıkça altta en fazla 6 öneri: grup işareti · Türkçe ad · (çiğ/pişmiş) · kaynak kısaltması. ↑↓ ile seç, Enter ile seçili öğüne 100 g olarak ekle ve gram alanına odaklan. Arama Türkçe karakterden bağımsız ("corba" = "çorba"), kelime başı eşleşmesi öncelikli, çiğ ve TÜRKOMP/BLS kayıtları önce. "Sevmez" listesindeki besinler soluk ve sonda. Mikrofon simgesi şimdilik sadece görsel.

**Öğünler:** Başlangıçta Kahvaltı, Öğle, Akşam.
- "+ öğün ekle" en altta; ad sorar (satır içinde, modal değil).
- Öğün adına çift tıkla: yeniden adlandır. Tutamaçtan sürükle: sırala. Sil: anında, altta 5 sn "Geri al".
- Boş öğün: tek satır soluk "+ besin ekle".
- Aktif öğün: yazma satırından eklenenler buraya gider; öğün başlığına tıklayınca aktif olur (ince koyu çizgiyle belirtilir, kırmızı değil).

**Besin satırı:** grup işareti · ad · ölçü (şimdilik boş; ev ölçüleri sonraki görev) · gram (düzenlenebilir sayı) · kcal. Satıra tıkla → satırın altında küçük bir alan açılır: gram, kaynak bilgisi ("BLS 4.0 · analiz"), "yerine" önerileri (aynı alt gruptan, ±%25 enerji, besinin kendisi hariç, 3 öneri), sil. Klavye: Delete sil, Ctrl+Z geri al.

**Sağ panel:**
- Tabak: SVG, dilimler `grupEnerjiPayi`'na göre, düz renk, ikon yok, dilimler arası ince kâğıt rengi boşluk. Ortada büyük "1212" ve altında küçük "/ 1600 kcal". Hedef aşılırsa sadece rakam kırmızı.
- Makrolar: üç satır, orta boy (kcal'dan küçük).
- Mikrolar: Lif, Demir, Kalsiyum, Sodyum, her biri ince çizgi ile; sınırı aşan ya da kuralla çelişen satır kırmızı. Altında "tüm değerler" bağlantısı → 29 öge açılır (aynı panel içinde).
- Eksik veri: "2 besinde demir verisi yok" gibi küçük soluk not.
- En altta: "Kaynak: BLS 4.0 · USDA" (kullanılan kaynaklar dinamik).

## Adım 4: Kontrol
- `docs/TASARIM_KURALLARI.md` sonundaki kontrol listesinin her maddesini işaretle.
- 1280×800 ve 1600×900 ekran görüntüsü al, referansla yan yana koy, farkları yaz.
- Vitest testlerinin hepsi geçmeli.

## Yapma
- Kişisel/sağlık verisini sunucuya gönderme, uzak bir yere kaydetme. v1'de her şey tarayıcıda (bkz. `docs/ALTYAPI_VE_GUVENLIK.md`, Aşama 1). Danışan ve diyet verisi IndexedDB'de; dışa/içe aktarma dosya ile.
- Sunucu, veritabanı, giriş sistemi kurma (sonraki görev).
- Değişim görünümünü yapma (sonraki görev).
- Yapay zekâ ile besin değeri üretme ya da eksik değer doldurma.
- Uydurma örnek besin satırı koyma; açılışta örnek gün gerekiyorsa gerçek kayıtlardan kur (yumurta, beyaz peynir, ekmek, mercimek...) ve id'lerini kodda açıkça yaz.

## Bitince rapor
Ekran görüntüleri, test sonucu, kontrol listesi, referanstan farklar, sana sorulması gereken kararlar.

## Kural: insan kontrolü için dosyalar (10 Aralık 2026)
Kemal'in açıp bakacağı/onaylayacağı listeler CSV değil **.xlsx** olarak üretilir (Türkçe Excel virgüllü CSV'yi tek sütunda açıyor). Başlık satırı kalın ve dondurulmuş, sütun genişlikleri ayarlı, onay sütununda evet/hayır açılır listesi. Makinenin okuyacağı asıl veri CSV/JSON olarak kalır.
