# Görev: Türk yemekleri için standart tarif araştırması (GPT derin arama)

Amaç: Türkiye'de yaygın tüketilen yemeklerin **standart (ortalama) tariflerini** çıkarmak. Her tarif birden fazla bağımsız kaynaktan derlenir, malzeme gramajlarının **ortancası** alınır, tarifler arası fark da saklanır. Besin değeri hesabını GPT yapmaz; GPT yalnızca malzeme ve gramaj toplar. Hesabı bizim veri tabanımız yapar.

## Neden parça parça
Tek seferde "bütün yemekler" istenirse sonuç yüzeysel ve uydurmalı olur. Süreç:
1. **Envanter:** önce yemek listesi (Prompt 1, bir kez).
2. **Kategori kategori tarif:** her kategori ayrı bir derin arama (Prompt 2, kategori başına bir kez, büyük kategoriler ikiye bölünür, en fazla 25 yemek).
3. **Kontrol:** çıktılar `veri/tarifler/ham/` klasörüne konur, Claude kontrol eder, Kemal onaylar.

## Kategoriler
1. Çorbalar
2. Kurubaklagil yemekleri
3. Etli sebze yemekleri
4. Zeytinyağlılar
5. Et, tavuk, balık yemekleri (fırın, sote, haşlama, ızgara)
6. Köfte ve kebaplar
7. Pilavlar, makarna, bulgur
8. Hamur işleri: börek, pide, gözleme, mantı, poğaça
9. Kahvaltılıklar: menemen, yumurta yemekleri, kahvaltı sosları
10. Salata, meze, cacık, ezme
11. Sütlü tatlılar
12. Hamur tatlıları ve şerbetli tatlılar
12b. Meyve ve kaşık tatlıları (aşure, kabak tatlısı, ayva tatlısı, zerde, güllaç vb.)
13. Hazır tüketilen sokak ve dışarıda yeme: simit, lahmacun, döner, tost, kumpir
14. İçecekler: ayran, şalgam, sahlep, boza, salep, Türk kahvesi
15. Hastane ve toplu beslenme menülerinde sık geçen yemekler (diyet yemekleri dahil: tuzsuz, haşlama vb.)

---

## Prompt 1: Envanter (bir kez)

```
Derin araştırma yap. Türkiye'de evde, lokantada, okul/hastane/aşevi gibi toplu beslenme yerlerinde ve dışarıda yemede YAYGIN olarak tüketilen yemeklerin envanterini çıkar.

Kaynak türleri: Türkiye Beslenme Rehberi (TÜBER) ve Sağlık Bakanlığı yayınları, TÜİK ve ulusal besin tüketim araştırmaları (TBSA), üniversitelerin beslenme ve diyetetik bölümlerinin standart tarif çalışmaları ve tezleri, MEB mesleki eğitim (yiyecek içecek hizmetleri) standart reçete modülleri, hastane ve belediye toplu beslenme menüleri, çok bilinen yemek kitapları ve büyük yemek siteleri (yalnızca yemeğin varlığını doğrulamak için).

Kurallar:
- Yöresel olup ülke genelinde yaygın olmayan yemekleri ayrı işaretle ("yaygin" / "yoresel").
- Aynı yemeğin bölgesel adlarını birleştir (ör. "ezogelin çorbası").
- Her yemeği şu kategorilerden birine koy: [buraya yukarıdaki 15 kategori listesini yapıştır].
- Uydurma yemek ekleme; her yemek için en az 2 bağımsız kaynak bağlantısı ver.

Çıktı: yalnızca bir CSV kod bloğu, şu sütunlarla:
yemek_adi,diger_adlari,kategori,yayginlik(yaygin|yoresel),toplu_beslenmede_var(evet|hayir),kaynak_1_url,kaynak_2_url
```

---

## Prompt 1b: Envanteri tamamlama (v1'den sonra, bir kez)

v1 listesi toplu beslenme menülerine kaymış (bkz. `veri/tarifler/ENVANTER_V1_INCELEME.md`). Bu prompt eksikleri tamamlar. Kullanırken v1 CSV'yi ekle.

```
Ekteki CSV, Türkiye'de yaygın yemeklerin ilk envanteri. Ağırlıkla üniversite ve hastane yemekhane menülerinden derlendiği için EV YEMEKLERİ ve DIŞARIDA YEMEK tarafı eksik. Derin araştırma yap ve listeyi TAMAMLA.

Odak:
1. Evde sık pişen yemekler (TBSA - Türkiye Beslenme ve Sağlık Araştırması ve benzeri besin tüketim araştırmaları, Türkiye Beslenme Rehberi, üniversitelerin ev yemekleri/standart tarif tezleri).
2. Dışarıda yeme ve hazır tüketim: kebapçı, lokanta, fast food (hamburger, pizza dahil, çünkü Türkiye'de yaygın tüketiliyor), sokak yemekleri.
3. Kurubaklagil yemekleri (şu an yalnızca 4 tane var; etli/etsiz/zeytinyağlı sürümleri ayrı yaz).
4. Mevsimlik sebze yemekleri (etli ve zeytinyağlı), dolma ve sarmalar.
5. Yeni kategori: "Meyve ve kaşık tatlıları". Aşure, kabak tatlısı, ayva tatlısını buraya TAŞI.

Kurallar:
- v1'de olan yemeği tekrar yazma. Kategorisi yanlış olanı "duzeltme" satırı olarak yaz.
- "Diyet / tuzsuz" sürümlerini ayrı yemek olarak YAZMA.
- Tarif olmayan tek malzemeli şeyleri (haşlanmış yumurta, peynir, zeytin, bal) YAZMA.
- Her yemek için en az 2 bağımsız kaynak; aynı kurumun iki belgesi tek kaynak sayılır. Mümkün olduğunca ev/lokanta kaynağı kullan, yemekhane menüsüne yaslanma.
- Yöresel olup ülke genelinde yaygın olmayanı "yoresel" işaretle.

Çıktı: yalnızca bir CSV kod bloğu:
islem(yeni|duzeltme),yemek_adi,diger_adlari,kategori,yayginlik(yaygin|yoresel),toplu_beslenmede_var(evet|hayir),kaynak_1_url,kaynak_2_url
```

Çıktıyı `veri/tarifler/envanter_v2_ek.csv` olarak kaydet.

---

## Prompt 2: Kategori için standart tarif (kategori başına bir kez)

Kullanırken `{KATEGORİ}` ve `{YEMEK LİSTESİ}` alanlarını doldur (envanterden, en fazla 25 yemek).

```
Derin araştırma yap. Aşağıdaki Türk yemekleri için STANDART (ortalama) tarif çıkar. Amaç, bir diyetisyen yazılımında besin değeri hesaplamak. Sen besin değeri HESAPLAMA; yalnızca malzemeleri ve gramajları derle.

Kategori: {KATEGORİ}
Yemekler: {YEMEK LİSTESİ}

YÖNTEM
1. Her yemek için EN AZ 4, mümkünse 6-8 bağımsız tarif bul. Öncelik sırası:
   a) Standart reçeteler: yemek ihalesi TEKNİK ŞARTNAMELERİNDEKİ porsiyon başına çiğ gramaj tabloları (üniversite, hastane, belediye ihaleleri; çoğu PDF olarak açık), MEB mesleki eğitim modülleri, hastane/belediye/okul toplu beslenme standart reçeteleri, üniversitelerin standart tarif çalışmaları ve tezleri, Türkiye Beslenme Rehberi örnek tarifleri. Teknik şartnamedeki gramajlar 1 porsiyon içindir; 4 kişiye ölçekle.
   b) Bilinen yemek kitapları ve büyük yemek siteleri
   Aynı kaynağın kopyası olan siteleri tek kaynak say.
   DENGE: her yemek için mümkünse en az 3 kurum kaynağı (şartname/standart reçete/tez) VE en az 3 ev kaynağı (kitap/site) bul; ikisi ayrı tarif varyantı olacak.
2. Kaynak gram veya mL veriyorsa onu yaz. Kaşık, bardak, adet gibi EV ÖLÇÜLERİNİ GRAMA ÇEVİRME: 'ham' alanına aynen yaz (ör. "1 tatlı kaşığı"), g_4_porsiyon'u null bırak; dönüşümü biz kendi tartım tablomuzla yapacağız.
3. Tarifleri aynı porsiyon sayısına ölçekle (4 kişilik).
4. Toplu beslenme (şartname) ve ev tarifleri farklı olabilir: her kaynağın türünü işaretle. Her malzeme için kaynaklar arasındaki ORTANCA gramı al; en düşük ve en yüksek değeri de yaz. Kaynakların yarısından azında geçen malzemeyi "opsiyonel" işaretle, ortancaya katma.
5. Malzemeyi ÇİĞ ve ham haliyle yaz (ör. "kırmızı mercimek, kuru", "pirinç, çiğ", "dana kıyma, orta yağlı, çiğ"). Hazır ürün varsa (salça, bulyon, hazır yufka) ayrıca belirt.
6. Tuzu ve yağı ASLA atlama; kaynak "bir miktar" diyorsa onu yaz ve "belirsiz" işaretle.
6b. Her malzemeye SINIF ver (yag, kirmizi_et, tavuk, balik, sivi, un...). Farklı yağ türleri ayrı satır kalsın ama hepsi "yag" sınıfında olsun; et ve tavuk parçaları da öyle. Her malzemede kaynak bazlı değerleri "kaynak_degerleri" listesine AYRI AYRI yaz (notlara gömme).
6c. Servis sırasında eklenenleri (limon dilimi, kıtır ekmek, kaşar rendesi, üstüne gezdirilen sos ayrı değilse) "servis_mi": true işaretle.
6d. Şartname kaynağında porsiyon ölçüsü (g veya mL) varsa "kaynaklar" içinde "porsiyon_pismis_g" alanına yaz.
6e. Kızartmada kullanılan yağı "yag_kizartma" sınıfıyla ayrı satır yaz. Etin kemikli mi kemiksiz mi olduğunu yaz.
6f. Şartnamedeki "bütün sebze yemeklerine X g et eklenir" gibi yemeğe özgü olmayan genel kuralları ayrı kaynak sayma; kaynağın "not" alanına "şablon kural" yaz.
6g. Yemeğin adındaki malzemeler dışında başka bir yemeği çağrıştıran ana malzeme (ör. pırasa yemeğinde kuru fasulye) içeren tarifi kaynak olarak alma.
7. Pişmiş toplam ağırlık (verim) kaynakta varsa yaz; YOKSA BOŞ BIRAK, tahmin etme.
8. Bir porsiyonun tipik ölçüsünü yaz (ör. "1 kepçe ≈ 200 g", "1 tabak ≈ 250 g") ve kaynağını ver.

YASAKLAR
- Tarif metnini, yapılış adımlarını, fotoğrafları kopyalama. Yalnızca malzeme adı ve miktarı topla.
- Kaynakta olmayan malzeme ya da gramaj uydurma. Emin değilsen boş bırak ve notlara yaz.
- Kalori, protein vb. besin değeri yazma.

ÇIKTI: yalnızca tek bir JSON kod bloğu, şu yapıda:
{
  "kategori": "...",
    "tarifler": [
    {
      "yemek_adi": "...",
      "porsiyon_sayisi": 4,
      "kaynak_sayisi": 0,
      "kaynaklar": [ {"no": "K1", "ad": "...", "url": "...", "tur": "sartname|standart_recete|tez|kitap|site", "porsiyon_pismis_g": null} ],
      "malzemeler": [
        {"ad": "...", "sinif": "yag|yag_kizartma|kirmizi_et|tavuk|balik|sivi|un|tahil|baklagil|sebze|meyve|sut_urunu|yumurta|salca|baharat|tuz|seker|diger", "durum": "cig|kuru|hazir_urun", "servis_mi": false,
         "kaynak_degerleri": [ {"kaynak": "K1", "g_4_porsiyon": 0, "ham": "20 g / 1 porsiyon", "donusum": ""} ],
         "ortanca_g": 0, "min_g": 0, "max_g": 0, "kac_kaynakta_var": 0, "opsiyonel": false, "belirsiz": false, "not": ""}
      ],
      "pismis_toplam_g": null,
      "pismis_toplam_kaynak": "",
      "porsiyon_olcusu": {"ad": "1 kepçe", "gram": 0, "kaynak": "..."},
      "notlar": ""
    }
  ]
}
```

Çıktıyı `veri/tarifler/ham/{kategori_no}_{kategori_adi}.json` olarak kaydet.

---

## Kontrol (Claude yapar, sonra Kemal onaylar)
Her JSON için:
- [ ] Şema geçerli; her yemekte en az 4 kaynak; kopya siteler elenmiş.
- [ ] Gram dönüşümleri tutarlı (aynı ölçü her yerde aynı gram).
- [ ] Ortanca gerçekten min ile max arasında; uç değerler mantıklı (ör. 4 kişilik çorbada 2 kg tuz yok).
- [ ] Tuz ve yağ her tarifte var.
- [ ] Malzeme adları veri tabanımızdaki besinlere eşlenebiliyor; eşlenemeyenler listelenir (eşleme ayrı görev, Antigravity yapar, Kemal onaylar).
- [ ] Pişmiş ağırlık uydurulmamış: boşsa boş. Boş olanlar için pişirme verimi bizim tarafta yöntemle (USDA verim faktörleri / tartım) belirlenir.
- [ ] Rastgele 3 tarifin kaynak bağlantıları açılıp kontrol edilir.

## Birleştirme kuralları (bizim betik; GPT'nin ortancaları kullanılmaz)
1. Kaynak bazlı değerler `kaynak_degerleri`nden (eski dosyalarda `not` alanından) okunur, ortanca yeniden hesaplanır.
1b. **Oran bazlı birleştirme:** her kaynak ana malzeme (yemeğin adını veren malzeme, ör. kuru baklagil) = 100 g olacak şekilde normalize edilir. Ortancalar bu oranlar üzerinden alınır; porsiyon büyüklüğü ayrı tutulur. Ana malzemesi olmayan kaynak (yalnız haşlanmış/ıslatılmış ölçü veren) birleştirmeye girmez.
2. **Eşik sınıf üzerinden:** bir sınıf (ör. yağ) kaynakların en az yarısında varsa tarife girer. Miktar = kaynak bazlı sınıf toplamlarının ortancası. Tür = en sık tür; eşitlikte şartname > standart reçete > tez > kitap > site.
3. **İki varyant:** `kurum` (sartname + standart_recete + tez) ve `ev` (kitap + site). 3'ten az kaynaklı varyant "zayıf".
4. **Servis ekleri** (`servis_mi`) tarife girmez; ayrı "servis önerisi" olarak tutulur.
5. **Ev ölçüsü dönüşümleri** (kaşık değerleri dadagastro'dan alınmaz; ABD ölçüsü, ~2 kat yüksek) GPT'nin değil, `veri/olculer/` tablosunun değerleriyle yeniden yapılır. Tablo yoksa malzeme "belirsiz" kalır.
6. **Brüt → net:** adetle verilen sebze/meyvede ölçü tablosundaki `yenilebilir_oran` uygulanır.
7. **Verim:** `kurum` varyantında porsiyon ölçüsünden; `ev` varyantında su ve buharlaşma faktöründen, "tahmini" işaretiyle.
7b. **Uç değer:** bir sınıfın oranları arasında en büyük/en küçük > 3 ise sınıf "kontrol" işaretlenir.
7c. GPT'nin `porsiyon_olcusu` alanı (klinik rehber ölçüleri) verim için kullanılmaz.
7d. **Şablon kural** ("tüm sebze yemeklerine X g et" gibi yemeğe özgü olmayan şartname kuralı) yarım ağırlıkla sayılır, tek başına varyant kuramaz.
7e. **Kızartma yağı** (`yag_kizartma`) tüketilen yağ sayılmaz; yemeğe geçen oran ayrıca belirlenir, o zamana kadar "belirsiz".
7f. **Kemikli et** yenilebilir orana çevrilir.
7g. Başka bir yemeğin ana malzemesini içeren kaynak (ör. pırasaya kuru fasulye) dışlanır; tutarlı farklılık gösteren kaynaklar alt-varyant olur (ör. terbiyeli).
7h. **Diyet reçeteleri** ("diyet reçetesi", tuzsuz, az yağlı, hastaya özel) standart tarife girmez; ileride ayrı "hastane diyet" varyantı olabilir.
7i. Aynı yayıncının (site/kitap) bir yemek için yalnız bir tarifi sayılır.
8. Her birleştirilmiş tarif şunları saklar: kaynak listesi, varyant, kullanılan kurallar, veri sürümü.

## Sonraki adım (ayrı görev)
Malzeme → besin eşlemesi, pişirme verimi, 100 g pişmiş yemek değeri, tarif değerlerinin BLS'deki benzer yemeklerle karşılaştırılması (BLS'de 2.000'den fazla hazır yemek kaydı var; büyük sapmalar incelenir).
