# Ürün

## Bir cümlede
Diyetisyenin diyeti, kâğıda yazar gibi hızlı ve sade yazdığı; hesabı arkada doğru ve kaynağı belli verilerle yapan bir sistem.

## Neden
- BeBiS pahalı, eski ve zor. Öğrenciler zorunlu oldukları için alıyor, sahada neredeyse kimse kullanmıyor.
- Verisi büyük ölçüde Alman veri tabanına dayanıyor; o veri tabanı (BLS 4.0) artık ücretsiz.
- Türk yemekleri, Türk ev ölçüleri ve diyetisyenin gerçek çalışma biçimi (değişim) hiçbir programda düzgün yok.

## Kimler için
1. **Diyetisyen:** Danışana diyet yazar, düzenler, PDF/link olarak verir.
2. **Tez yapan öğrenci:** Katılımcıların besin tüketim kaydını girer, Excel/SPSS'e aktarır.
3. **Danışan (sadece görür):** Telefonunda kendi listesini görür. Veri girmez.

## Temel ilkeler
1. **Tek ekran, klavyeden elini kaldırmadan.** Pencere, sekme, menü içinde menü yok.
2. **Toplam hep görünür.** "Hesapla" butonu yok; her değişiklik anında yansır.
3. **Renk sadece anlam taşır.** Kırmızı yalnızca uyarıdır. Grup renkleri yalnızca besin grubudur.
4. **Her değerin kaynağı bellidir.** Satıra tıklayınca değerin hangi veri tabanından ve nasıl elde edildiği görünür.
5. **Az ama doğru.** Ekranda varsayılan olarak az değer; 29 değerin tamamı istenirse açılır.

## Öğünler serbesttir
- Yeni diyet "Kahvaltı, Öğle, Akşam" ile başlar. Bu bir başlangıç, kural değil.
- Öğün **eklenir, silinir, adı değiştirilir, sürüklenip sıralanır.** Ara öğün, gece, antrenman sonrası; ne isterse.
- İsteğe bağlı saat yazılabilir (ör. "10:30 ara öğün"). Zorunlu değil.
- Boş öğün göze batmaz: tek satır "+ besin ekle" daveti.
- Değişim görünümündeki sütunlar bu öğünlerin aynısıdır; sabit sütun yoktur.

## Danışan bilgisi: profil kartı değil, kural şeridi
- Avatar, baş harf dairesi, profil kartı **yok**.
- Başlık basılı bir mektup gibi: "Ayşe Hanım için · 12–18 Aralık · 2. hafta".
- Altında tek satır kural: "1600 kcal · Diyabet · Sodyum < 2000 mg · Laktozsuz · Sevmez: bamya".
- Kurallar işe yarar: arama sonuçlarını etkiler, uyarıları belirler, sağdaki hedefleri koyar. Tıklayınca açılıp kapanabilir.
- Tez modunda başlık "Katılımcı #042", şerit "34 yaş · kadın · 1. gün" olur.

## İki görünüm (aynı veri, tek tuşla geçiş)

### Liste (varsayılan)
- Öğün başlıkları altında defter gibi besin satırları: grup işareti · besin adı · ev ölçüsü · gram · kcal.
- Üstte tek yazma satırı: "öğleye 1 kepçe mercimek çorbası" yazılır ya da söylenir, Enter ile eklenir.
- Satıra tıklayınca: gram/ölçü değişir, silinir, "yerine" önerileri çıkar (aynı gruptan, benzer enerjide).
- Sağda: gerçek veriyle bölünen tabak (dilimler grupların enerji payına göre), kcal / hedef, makrolar, seçili mikro öğeler, uyarılar.

### Değişim (profesyonel)
- Satırlar besin grupları, sütunlar diyetin öğünleri.
- Hücreye tıklayınca +1 değişim; geri almak için sağ tık ya da shift+tık.
- Hücreye basılı tutunca o değişimin karşılıkları: "1 ekmek değişimi = 1 ince dilim ekmek · 2 yemek kaşığı bulgur pilavı · 3 galeta".
- Altta öğün başı kcal; sağda tabak, makrolar ve öğünlere göre karbonhidrat dağılımı (diyabette öğüne yığılmayı göstermek için).
- Değişim değerleri **Kemal'in onaylayacağı** Türkiye değişim listesinden gelir; uydurma değer kullanılmaz.

## İlk sürümün kapsamı (v1)
- Liste görünümü, serbest öğünler, arama, gram/ev ölçüsü girişi, canlı toplam, tabak, uyarılar, kaynak gösterimi.
- Veriler tarayıcıda (JSON); sunucu ve hesap sistemi yok.
- Tek danışan, tek gün.

## Sonraki sürümler
- Değişim görünümü
- Standart Türk tarifleri (pişirme verimiyle)
- Danışan kaydı, haftalık plan, PDF ve danışan linki
- Tez modu: çok katılımcı, hızlı giriş, Excel/SPSS çıktısı
- Supabase ile kayıt ve senkron

## Kapsam dışı (şimdilik)
- Randevu, ödeme, muhasebe, mesajlaşma. Bunları yapan çok program var; biz hesaba ve yazmaya odaklanıyoruz.

## Grup filtresi (karar 10 Aralık 2026, Kemal'in önerisi)
- Arama kutusu boşken ve odaktayken altında 11 grup düğmesi: 20 px grup işareti + grup adı. Tıklanınca arama yalnız o grupta yapılır; kutunun solunda "Baklagil ×" gibi küçük metin görünür, × ile kalkar.
- Klavye: arama kutusunda "/" ile başlayan yazım grup seçer ("/bak" → Baklagil, Enter). Alt+1…Alt+0 kısayolu yok (çakışma riski).
- Görünüm: düz metin + işaret, sırada aralıklı. Hap (pill) şeklinde etiket bulutu YASAK (TASARIM_KURALLARI). Seçili grup koyu yazı + altı çizgili.
- Grup içinde boş aramada çekirdek besinler listelenir (göz atma).
- Tabak açıklamasındaki grup satırına tıklamak: o grubun satırlarını listede vurgular (arka plan #F2F2F2, 2 sn), filtre değildir.


## Ürün yapısı: tek uygulama, iki bölüm (karar 10 Aralık 2026, Kemal)
Üst çubukta iki bölüm: **Veritabanı** ve **Diyet**. Aynı veri (besinler.json, ileride yemekler.json), aynı hesap motoru.
- **Veritabanı:** besin ve yemek ansiklopedisi. Hesap gerekmez, hesap/üyelik gerekmez, sağlık verisi yok (KVKK riski yok, herkese açık olabilir). Diyetisyen, öğrenci, tez yazan herkes için.
- **Diyet:** mevcut liste/değişim ekranı. Danışan verisi yalnız cihazda (local-first).
- Bağlantı: Diyet'te bir besinin "detay"ı Veritabanı'ndaki sayfasını açar; Veritabanı'ndaki besinden "diyete ekle" ile Diyet'e geçilir.
- Grup filtresi ve grup çizimleri doğal yeri Veritabanı (göz atma); Diyet arama kutusunda da aynı bileşen.
- İleride üçüncü bölüm adayı: **Analiz** (tez için toplu tüketim kaydı → SPSS/Excel çıktısı). Şimdi yapılmaz.
Görev: docs/GOREV_2_VERITABANI.md
