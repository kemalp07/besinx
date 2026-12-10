# Görev: Çizim setini ikonlara çevirme (Antigravity)

Kaynaklar (ikisi de 4-4-3 ızgara, aynı sıra):
- `tasarim/ikonlar/ham/grup_v1.png` → **grup çizimi** (3 besinli küme; büyük boy: tabak açıklaması, PDF). Çıktı `tasarim/ikonlar/grup/{grup}.svg`.
- `tasarim/ikonlar/ham/set_v2.png` → **tek nesne çizimi** ve **işaret** kaynağı. Çıktı `cizim/` ve `isaret/`.
- `set_v1.png` eski, kullanma. Madalyonlu (daireli) deneme reddedildi.
- Not: grup_v1'de nohutlar sarımsağa benziyor; baklagil grubu fasulye ve mercimekle okunuyor, kabul. İşarette nohut yerine fasulye tanesi + 2 mercimek kullan.

Sıra ve grup kodları (soldan sağa, yukarıdan aşağı):
1 tahil (başak) · 2 baklagil (nohut+mercimek) · 3 et (yumurta) · 4 sut (süt şişesi)
5 sebze (domates) · 6 meyve (elma) · 7 yag (zeytin dalı) · 8 kuruyemis (ceviz)
9 seker (kesme şeker) · 10 icecek (çay bardağı) · 11 baharat (pul biber kaşığı)

## Adımlar
1. **Kırp:** iki görsel için de; her nesneyi ayrı kare olarak kes, etrafında %8 boşluk, 1024×1024 PNG → `tasarim/ikonlar/kirpik/{grup}.png`.
2. **Vektör (çizim sürümü):** potrace ile tek renk SVG (eşik ayarlı; tarama çizgileri kopmasın, lekeleşmesin). Renk `#2B2B2B`, `fill` dışında stil yok, viewBox 0 0 64 64'e ölçekli. → `tasarim/ikonlar/cizim/{grup}.svg`. Dosya başına < 60 KB hedef (gerekirse düğüm sadeleştir).
3. **İşaret sürümü (küçük boy):** çizimden yalnızca dış kontur ve en fazla 2-3 ana iç çizgi; tarama YOK. 20×20 viewBox, 1.5 px çizgi (`stroke`, `fill="none"`), uçlar yuvarlak. Otomatik sadeleştirme yetmezse elle path yaz. → `tasarim/ikonlar/isaret/{grup}.svg`.
   - Domates: daire + ortada 2 oda yayı. Elma: kalp-elma konturu + sap. Yumurta: oval + iç sarı dairesi. Süt şişesi: şişe konturu + süt seviye çizgisi. Çay bardağı: ince belli kontur + tabak çizgisi. Kesme şeker: izometrik küp. Başak: sap + 3-4 tane. Baklagil: 1 kuru fasulye tanesi (böbrek biçimi) + 2 mercimek daire. Zeytin: dal + 2 yaprak + 1 oval. Ceviz: oval + orta dikiş. Pul biber: kaşık + 3 köşeli pul.
4. **Önizleme sayfası:** `tasarim/ikonlar/onizleme.html` — her grup için işaret 12/16/20 px ve çizim 64/128 px; beyaz ve #F2F2F2 zeminde. Ekran görüntüsü al.
5. **Bağlama (henüz değil):** GrupIsareti.tsx'e bağlamayı Claude önizlemeyi onaylayınca yap.

## Kurallar
- Çizimi "güzelleştirme", yeniden yorumlama, renk ekleme yok.
- İşaretler aynı aileden: aynı çizgi kalınlığı, aynı optik boyut (hepsi 20×20 içinde ~16 px'e otursun).
- Hazır ikon paketinden (Lucide vb.) şekil alma.
