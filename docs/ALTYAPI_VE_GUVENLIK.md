# Altyapı, güvenlik, depolama ve veri tabanı kuralları

Bu dosya bağlayıcıdır. Değiştirmeden önce Kemal'e sor.
Hukuki kısımlar genel bilgidir, avukat görüşü değildir. Danışan verisini sunucuda saklamaya başlamadan önce bir KVKK avukatına baktırılacak.

## 0. En önemli gerçek
Diyetisyenin danışan hakkında tuttuğu bilgi (hastalık, ilaç, tahlil, kilo, diyet, hatta randevu) **sağlık verisidir**; sağlık verisi KVKK'da **özel nitelikli kişisel veridir.** 2024 değişikliğiyle işleme şartları genişledi ama koruma yükü en ağır kategori hâlâ bu. Bir veri ihlali hem danışana zarar verir hem ürünü bitirir.

Bu yüzden temel kural: **ihtiyaç olmayan kişisel veriyi hiç toplama, toplananı en kısa sürede ve en dar yerde tut.**

## 1. Aşamalı mimari

### Aşama 1: Yerel öncelikli (v1, şimdi)
- Uygulama statik bir web sitesi. Besin verisi (`besinler.json`) herkese açık, kişisel değil.
- **Danışan ve diyet verisi sunucuya hiç gitmez.** Tarayıcıda (IndexedDB) tutulur; diyetisyen isterse dosyaya dışa aktarır / içe alır.
- Hesap sistemi, veri tabanı, sunucu yok. KVKK açısından platform hiçbir sağlık verisi işlemez.
- Barındırma: herhangi bir statik barındırıcı (Vercel, Netlify, Cloudflare Pages). Kişisel veri olmadığı için yurt dışı aktarım sorunu doğmaz.
- Tarayıcı verisi için: "Bu cihazda saklanır, cihazı paylaşıyorsan ekranı kilitle" uyarısı; istenirse uygulama içi PIN ile şifreleme (Web Crypto, AES-GCM, anahtar PIN'den PBKDF2 ile).

### Aşama 2: Hesap ve senkron (danışan paylaşımı, çok cihaz istenince)
Ancak şu üç şey hazır olunca başlanır: KVKK avukat görüşü, aydınlatma metni + rıza/işleme şartı akışı, barındırma kararı.
- Veri tabanı: PostgreSQL (Supabase ya da kendi sunucun).
- **Barındırma yeri kararı:**
  - **Türkiye'de** (yerli bulut/VPS üzerinde kendi Postgres'in): yurt dışı aktarım yok, en sade hukuki yol, ama yedek, güncelleme ve güvenlik senin sorumluluğunda.
  - **AB'de** (ör. Supabase Frankfurt): yurt dışı aktarımdır. 2024 sonrası düzende açık rıza ile yurt dışı aktarım yolu kalktı; uygun güvence olarak Kurul'un **standart sözleşmesi** imzalanır ve imzadan sonra **5 iş günü içinde Kurum'a bildirilir** (KEP ya da Standart Sözleşme Bildirim Modülü). Sağlık verisi için ek önlemler sözleşmede yazılır.
  - Karar verilene kadar sağlık verisi yurt dışına çıkmaz.
- Roller: danışanın verisinde **diyetisyen veri sorumlusu**, platform **veri işleyen.** Platform ile diyetisyen arasında veri işleme sözleşmesi olur. Diyetisyenin VERBİS kayıt yükümlülüğü avukatla kontrol edilir.

### Aşama 3: Tez modu (çok katılımcı)
- Katılımcı **adı hiç girilmez**; yalnızca kod (K-042), yaş, cinsiyet, gerekli antropometri.
- Etik kurul onay numarası alanı olur; dışa aktarım anonim kodlarla.
- Mümkünse tez modu tamamen yerel kalır (Aşama 1 gibi).

## 2. Veri sınıfları

| Sınıf | Örnek | Nerede | Kural |
|---|---|---|---|
| A. Açık | Besin değerleri, tarifler, ev ölçüleri, değişim tanımları | Statik dosya / herkese açık tablo | Kaynak ve sürüm bilgisi zorunlu |
| B. Hesap | Diyetisyen e-postası, adı, abonelik | Aşama 2 sunucu | Asgari alan |
| C. Sağlık | Danışan adı + kilo, hastalık, ilaç, tahlil, diyet, notlar | Aşama 1: yalnız cihaz. Aşama 2: şifreli, izole | Bu dosyadaki her kural geçerli |
| D. Araştırma | Tez katılımcı kayıtları | Cihaz (tercih) | Kimliksiz kod, isim yok |

C sınıfı veri: loglara, hata izleme aracına (Sentry vb.), analitiğe, yapay zekâ modeline, e-postaya **asla** girmez.

## 3. Veri tabanı (Aşama 2) kuralları

### Şema taslağı
```
-- Açık veri (A)
besin(id, kaynak, kaynak_id, ad_tr, ad_en, ad_de, grup, alt_grup, durum, koken, kh_yontem, degerler jsonb, surum)
olcu(id, besin_id, ad, gram)                        -- "1 kepçe" = 200 g
tarif(id, ad, pisirme_verimi, kaynak_notu, surum)
tarif_kalem(tarif_id, besin_id, gram_cig)
degisim(id, grup, ad, kcal, kh, protein, yag, kaynak)    -- Kemal'in onayladığı liste
degisim_karsilik(degisim_id, besin_id, olcu_id, miktar)

-- Hesap (B)
calisma_alani(id, ad, olusturma)                    -- muayenehane / kişi
uye(calisma_alani_id, kullanici_id, rol)            -- rol: sahip | diyetisyen | asistan

-- Sağlık (C) — hepsinde calisma_alani_id zorunlu
danisan(id, calisma_alani_id, ad_sifreli, dogum_yili, cinsiyet, kurallar jsonb_sifreli, olusturma, silinme_tarihi)
diyet(id, danisan_id, calisma_alani_id, baslangic, bitis, gorunum, olusturan)
ogun(id, diyet_id, calisma_alani_id, sira, ad, saat)
ogun_kalem(id, ogun_id, calisma_alani_id, besin_id, gram, olcu_id)
erisim_kaydi(id, calisma_alani_id, kullanici_id, islem, tablo, kayit_id, zaman)   -- yalnızca ekleme
```

### Zorunlu kurallar
1. **Her tabloda Row Level Security açık; varsayılan her şeyi reddet.** Politika: kullanıcı yalnızca üyesi olduğu `calisma_alani_id` satırlarını görür. A sınıfı tablolar herkese yalnızca okuma.
2. RLS için otomatik test: başka çalışma alanından kullanıcıyla her tabloyu okumayı/yazmayı dene, hepsi reddedilmeli. Bu test CI'da her değişiklikte koşar. Yeni tablo eklenip testte yoksa test başarısız olur.
3. `service_role` / yönetici anahtarı **asla** istemci koduna, tarayıcıya, mobil uygulamaya girmez. Yalnızca sunucu ortam değişkeninde.
4. Danışan adı ve serbest metin notları **uygulama düzeyinde şifrelenir** (sunucu anahtarı ile değil, çalışma alanı anahtarı ile; anahtar yönetimi avukat + teknik kararla netleşecek). Veri tabanı sızsa bile isim ve notlar okunamaz.
5. Silme: danışan silinince 30 gün "çöp kutusu", sonra kalıcı silme işi (yedekler dahil, yedek saklama süresi en fazla 30 gün). KVKK silme taleplerine en geç 30 günde dönülür.
6. `erisim_kaydi` yalnızca eklenebilir (UPDATE/DELETE yetkisi yok). Kim, hangi danışanı, ne zaman açtı.
7. Şema değişiklikleri yalnızca migration dosyasıyla; elle panelden değişiklik yok.
8. Yedek: günlük, şifreli, farklı bölgede değil aynı hukuki bölgede; ayda bir geri yükleme denemesi.

## 4. Kimlik doğrulama
- E-posta + şifre ve e-posta kodu (OTP). Şifre en az 10 karakter, sızmış şifre listesi kontrolü.
- **İki adımlı doğrulama (TOTP) C sınıfı veriye erişen herkes için zorunlu.**
- Google ile giriş Aşama 2'de opsiyonel. Not: Statovai'de görüldüğü gibi Google onay ekranında `xxxx.supabase.co` görünmesi güven kaybettirir; özel alan adı ayarlanmadan açılmaz.
- Oturum: 12 saat hareketsizlikte çıkış; hassas işlemlerde (dışa aktarma, silme, paylaşım) yeniden doğrulama.

## 5. Uygulama güvenliği
- Tüm trafik HTTPS; HSTS açık.
- Sıkı Content-Security-Policy: yalnızca kendi alan adın ve gerekli API'ler. Satır içi script yok.
- Üçüncü taraf script yok (reklam, sohbet balonu, Google Analytics). Analitik gerekiyorsa çerezsiz ve kendi sunucunda (ör. Umami), C sınıfı veri içermeden.
- Bağımlılıklar kilitli (`package-lock`), haftalık güvenlik taraması, gereksiz paket yok.
- Tüm sunucu uç noktalarında kimlik kontrolü + oran sınırı. Statovai'de bulunan "yapay zekâ uç noktası kimliksiz kalmış" hatası burada otomatik testle engellenir: kimlik kontrolü olmayan uç nokta varsa test başarısız.
- Hata izleme (Sentry vb.) açılırsa: `send_default_pii=False`, istek gövdesi gönderilmez, yerel değişkenler gönderilmez, `before_send` ile temizleme ve bunun testi.
- Danışan paylaşım linki (Aşama 2): tahmin edilemez uzun anahtar, süreli (ör. 30 gün), tek tıkla iptal, yalnızca o diyet, arama motoruna kapalı (`noindex`).

## 6. Yapay zekâ (Gemini) kullanımı
- Yapay zekâya giden tek şey **yazılan besin cümlesi** ("öğleye 1 kepçe mercimek çorbası") ve besin listesi aday adları. Danışan adı, hastalık, kural şeridi, not **asla** gönderilmez.
- Sesli giriş: ses kaydı saklanmaz; mümkünse tarayıcıda yazıya çevrilir, sunucuya yalnızca metin gider.
- Yapay zekâ besin değeri üretmez; yalnızca eşleme yapar. Eşleme sonucu kullanıcıya gösterilir, kullanıcı onaylar.
- Maliyet ve kötüye kullanım için kullanıcı başı günlük sınır.

## 7. Veri sürümleri
- Her besin kaydı ve her hesaplanmış diyet, kullanılan veri sürümünü (`besinler.json` tarihi / tablo sürümü) saklar. Veri güncellense bile eski bir diyetin o günkü hesabı yeniden üretilebilir. Tez kullanıcıları için şart.
- BLS ham dosyası depoda ve dağıtımda yer almaz; yalnızca işlenmiş değerler (yayın öncesi enstitüden teyit, bkz. `docs/VERI.md`).

## 8. Yayına çıkmadan önce kontrol listesi (Aşama 2)
- [ ] KVKK avukat görüşü alındı; aydınlatma metni ve işleme şartı akışı hazır
- [ ] Barındırma yeri seçildi; yurt dışıysa standart sözleşme imzalandı ve 5 iş günü içinde bildirildi
- [ ] Diyetisyenle veri işleme sözleşmesi şablonu hazır
- [ ] RLS testleri geçiyor, tüm tablolar kapsanıyor
- [ ] İki adımlı doğrulama zorunlu
- [ ] Şifreli alanlar, anahtar yönetimi belgelendi
- [ ] Yedek + geri yükleme denendi
- [ ] Silme işi çalışıyor (çöp kutusu + kalıcı silme)
- [ ] Loglarda, hata izlemede, analitikte C sınıfı veri yok (test ile)
- [ ] Veri ihlali müdahale planı yazıldı (kim, ne zaman, Kurul'a ve kişilere bildirim)
