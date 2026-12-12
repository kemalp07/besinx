# V21 – Toplu kapatma, kaynaklı model ve ölçü senaryoları

Araştırma dalı, yayın onayı yok. Main ve çekirdek CSV değişmedi.

- V20: 386/525 → V21: 482/525 (+96). 311 girdisi tam, 171 kısmi istisna etiketli. Bu sayılar ölçülmüş pişmiş değer anlamına gelmez.
- 327 tarif 29 besin tam ve tam QC geçer. 155 makro adayı; 154 kısmi QC geçer, 1 (Bakla, sitrik asit su alanı eksik) geçmez. 242 tam ve 90 kısmi tarifte kaynak porsiyon sayısına göre hesap bulunur.
- 149 yeni satır, 5 açık baharat istisnası. Miktar tahminleri (örn. adet/demet), besin proxy'leri ve kaynak URL'leri ayrı kayıtlı.
- Ek profiller: sucuk üretici etiketi ve su kütle dengesi, kuru yufka un-tuz modeli, kızılcık tarhanası coğrafi işaret formülü (kızılcık yerine kırmızı kuş üzümü proxy), göce tarhanası coğrafi işaret formülü, sakarca literatürü, kuru bamya/patlıcan/kabak kuru madde modeli; şevketi bostan yaprak profili, dikenucu/merevcen ölçülmüş protein ve kuru madde + modellenmiş yağ/lif/karbonhidrat; kaya koruğu geçici kaynak profili (başlık/birim tutarsızlığı nedeniyle inceleme).
- 12 yeni yüksek yağ metodu kontrolü; Homaça ve Kenger Dolması yağ emilim tahmini. Hiçbir ölçüm iddiası yok. 38 porsiyon enerji uyarısı, iki A vitamini (ciğer), bir demir uyarısı; kabul/yayın için ayrıca inceleme.
- 7682 tutarlılık/birim karşılaştırması; önceki V20 tamamlanmış tarifler korunur, etkilenmeyen girdilerin toplamları değişmez.
- 43 tarif hâlâ eksik (36 tek eksikli), 57 açık satır: 40 çekirdek profil eksik, 6 miktarsız, geri kalanı belirsiz kimlik/ölçü/salamura vb. Tüm satırlar index CSV'de. Özellikle sumak suyu, şırdan/mumbar, yerel bitki türü, salamura sodyum tutunumu ve miktarsız hamur gibi sorunlar çözülmeden yayınlanmamalı.
- Yaklaşık değerler ve farklı tür/ürün proxy'leri analizde kalmalıdır, ölçülmüş değer olarak sunulmasın. Bazı model miktarları yazarın tahminidir; kaynak sayfaları tarif bileşimini doğrular, tahmini gramı mutlaka doğrulamaz. 100g pişmiş sonuç ve dağıtım/yayın izinleri ayrı; 35 kaynak verimli tarif değişmedi.

Yeniden üretim: önce V15–V20 hesaplama çıktıları (özellikle python portion_v20.py), ardından python portion_v21.py. batch_overlay_v21.json eksik satırların çözümünü ve profil kökenlerini içerir. CSV indeksi kaynak girdi toplamlarını gösterir, bitmiş yemek 100g değerleri değildir.
