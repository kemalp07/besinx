# Görev: Yemek ihalesi gramaj tablolarını toplu toplama

Neden: Kategori kategori aramada kurum tarafında hep aynı 3-4 belge dönüyor (Ağrı, AFSÜ, Uludağ, KSÜ, Kızılay). Oysa tek bir teknik şartnamenin gramaj eki 100-300 yemeğin porsiyon başına çiğ gramajını içeriyor. Belgeyi bir kez bulup tamamını çıkarmak, yemek yemek aramaktan çok daha verimli ve kurum varyantını gerçekten "ortalama" yapar.

## Akış
1. **GPT (derin arama):** gramaj tablosu içeren açık PDF'lerin listesi (`sartname_listesi.csv`). Prompt aşağıda.
2. **Kemal:** listedeki PDF'leri indirip `veri/tarifler/sartnameler/` klasörüne koyar (dosya adı: `<kurum>_<yil>.pdf`). Bizim çalışma ortamı bu sitelere erişemiyor.
3. **Antigravity + Gemini:** her PDF'ten gramaj tablosunu satır satır çıkarır → `sartnameler/cikti/<dosya>.csv` (yemek, malzeme, gram/porsiyon, sayfa no). Değer uydurulmaz; okunamayan hücre boş kalır.
4. **Claude:** rastgele satırları PDF ile karşılaştırır, şablon kuralları ve diyet reçetelerini işaretler, yemek adlarını envantere eşler.

## Seçim kuralları
- Farklı kurum türleri: üniversite yemekhanesi, devlet hastanesi (normal menü, diyet değil), belediye/aşevi, MEB yurt, Kızılay, askeri/kamu yemekhanesi.
- Farklı bölgeler (en az 5 farklı il) ve yıllar (2018 sonrası).
- Aynı şablonu kopyalayan belgeler (gramajları birebir aynı) tek kaynak sayılır.
- "Diyet yemekleri" eki ayrı tutulur, standarda girmez.

## GPT prompt'u
```
Derin araştırma yap. Türkiye'de yemek hizmeti alım ihalelerinin TEKNİK ŞARTNAMELERİNDE yer alan "yemek gramaj listesi / çiğ girdi miktarları / porsiyon gramajları" eklerini bul. Amaç: her belgede çok sayıda yemeğin porsiyon başına çiğ malzeme gramajını içeren tabloları toplamak.

Ara: üniversite (SKS) yemek ihaleleri, devlet/üniversite hastaneleri, belediyeler ve aşevleri, il milli eğitim/yurt, Kızılay, kamu kurumları; KİK (Kamu İhale Kurulu) kararları ekleri; "yemek gramaj listesi pdf", "teknik şartname yemek gramajları", "çiğ girdi gramaj cetveli" gibi aramalar.

Kurallar:
- Yalnızca açık erişimli, doğrudan indirilebilir PDF/DOC bağlantıları. Giriş isteyen (EKAP vb.) belgeleri alma.
- Her belge için tabloyu açıp gerçekten gramaj tablosu olduğunu doğrula; kaç yemek içerdiğini yaklaşık say.
- En az 25, mümkünse 40 belge. En az 5 farklı il, en az 4 farklı kurum türü, 2018 ve sonrası.
- Birebir aynı tabloyu kullanan belgeleri "kopya_grubu" sütununda aynı numarayla işaretle.
- Belgenin diyet yemekleri ekini ayrıca belirt.

Çıktı: yalnızca bir CSV kod bloğu:
kurum,kurum_turu(universite|hastane|belediye|egitim|kizilay|kamu|diger),il,yil,belge_adi,url,gramaj_sayfalari,yaklasik_yemek_sayisi,diyet_eki(var|yok),kopya_grubu,not
```

## Durum (10 Aralık 2026)
GPT 31 belge buldu, 21 kopya grubu. Her gruptan en güncel belge seçildi → `veri/tarifler/sartnameler/sartname_listesi.csv` (sıra = indirme önceliği). HMB (tam reçete değil) alınmaz, Kızılay zaten elimizde. Çocuk porsiyonlu belgeler (OGÜ anaokulu, MEB, Reyhanlı) yalnız **oran** için kullanılır, porsiyon büyüklüğü için değil. Uludağ glütensiz: glütensiz ürün içeren reçeteler hariç. Ağrı ilinden 5 grup var; bölge ağırlığı fazla, birleştirmede **il başına toplam ağırlık en fazla 2 kaynak** sayılır. Belediye belgesi bulunamadı (açık iş).

## Antigravity: çıkarma görevi (Kemal PDF'leri koyduktan sonra)
Her `sartnameler/*.pdf` için:
1. Gramaj tablolarını sayfa sayfa oku (metin çıkmıyorsa sayfa görüntüsünü Gemini'ye ver). Değer UYDURMA; okunamayan hücre boş.
2. Çıktı `sartnameler/cikti/<dosya>.csv`, sütunlar: `belge,sayfa,bolum(normal|diyet|cocuk|diger),yemek_no,yemek_adi,malzeme,miktar,birim(g|ml|adet|diger),porsiyon_basina(evet|hayir),not`.
3. "Bütün sebze yemeklerine…" gibi genel kuralları `sartnameler/cikti/<dosya>_kurallar.txt` dosyasına aynen yaz, tabloya karıştırma.
4. Pişmiş porsiyon gramajı tablosu varsa ayrı: `<dosya>_porsiyon.csv` (yemek_adi, pismis_g).
5. Kopya tespiti: tüm belgeler çıkınca aynı yemek adı için malzeme-miktar kümesi %90+ aynı olan belge çiftlerini `kopya_raporu.csv`'ye yaz.
6. Rapor: belge başına yemek sayısı, okunamayan sayfa sayısı. Claude her belgeden rastgele 10 satırı PDF ile karşılaştıracak.

## PDF türleri (Claude kontrolü, 10 Aralık)
17 PDF indi, hepsi geçerli. **10 tanesi taranmış görüntü** (metin yok): afsu_24ay, afsu_36ay, agri_eah, diyadin ×2, dogubayazit, istanbul_univ_hastane, ogu_anaokulu, patnos. **7 tanesi metinli**: mersin, alanya, ogu_yemek, omu_sks, omu_hastane, meb_dhgm, reyhanli, uludag.
- Metinli PDF: tablo metinden çıkarılır (pdfplumber vb.).
- Taranmış PDF: sayfa görüntüsü Gemini'ye verilir. Rakam okuma hatası riski yüksek, bu yüzden **çift okuma**: her sayfa iki ayrı istekle okunur, iki sonuç karşılaştırılır; farklı hücreler `uyusmazlik.csv`'ye yazılır ve boş bırakılır (Kemal ya da Claude PDF'ten bakar).
- Sıra: önce **mersin_univ_hastane_2026.pdf** (metinli, yöntemi doğrulamak için), sonra **istanbul_univ_hastane_2025.pdf** (taranmış yolun denemesi). Her ikisinden sonra dur.
