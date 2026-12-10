# Envanter v1 incelemesi (10 Aralık 2026)

Dosya: `envanter_v1.csv`, 137 yemek, 15 kategori. Tekrar eden ad yok.

## Güçlü yanlar
- Toplu beslenme (üniversite, hastane) menülerine dayanıyor: gerçekten pişirilen ve ölçülebilir yemekler.
- Kaynakların çoğu **yemek ihalesi teknik şartnameleri** (Uludağ, Çağ, İstanbul Üniv.). Bu belgelerde genellikle **porsiyon başına çiğ gramaj tabloları** var. Tarif aşamasında (Prompt 2) en değerli kaynak bunlar.

## Sorunlar
1. **Kaynak çeşitliliği düşük:** 274 bağlantının hepsi 19 farklı adrese gidiyor; 3 belge yemeklerin yarısından fazlasını tek başına destekliyor. Liste üniversite yemekhanesi menüsüne kaymış.
2. **Ev yemekleri ve dışarıda yemek eksik.** Örnekler: patates kızartması, tavuk sote, mücver, ıspanak (etli/kıymalı), pırasa, lahana, karnabahar, kabak yemeği, etli dolma ve sarma, sulu köfte, içli köfte, çiğ köfte, Adana/Urfa, iskender, hünkâr beğendi, kuzu tandır, hamsi tava, balık buğulama, gözleme, pişi, katmer, erişte, omlet, sahanda yumurta, humus, fava, patlıcan salatası, ezme, künefe, güllaç, kadayıf, irmik tatlısı, zerde, puding, hamburger, pizza, midye dolma, köfte ekmek, meyve suyu.
3. **Kurubaklagil yalnızca 4 yemek:** etsiz kuru fasulye, barbunya (etli), börülce, yeşil mercimek yemeği (etsiz), zeytinyağlı nohut eksik.
4. **Kategori hataları:** Aşure, kabak tatlısı, ayva tatlısı "hamur/şerbetli tatlı" değil → yeni kategori **"Meyve ve kaşık tatlıları"**. Mercimek köftesi meze olarak kalabilir.
5. **Tarif olmayanlar:** Haşlanmış yumurta (veri tabanında ham besin olarak var), Türk çayı (demleme oranı yeterli), karışık turşu (sanayi ürünü). Bunlar tarif araştırmasına girmez; ayrı "basit hazırlık" listesine.
6. **Diyet sürümleri ayrı yemek olmamalı:** "Diyet ızgara köfte", "Diyet et haşlama", "Diyet et sote" = ana yemeğin **tuzsuz/yağı azaltılmış varyantı.** Sistemde varyant olarak tutulacak (tarif + "tuzsuz", "yağsız" düzenleyicisi).
7. **Yöresel işaretlemesi zayıf:** yalnızca 2 yemek "yöresel" (Toyga, Özbek pilavı). İçli köfte, tantuni, kokoreç gibi yemeklerin yaygınlığı tartışmalı; kritik değil.

## Karar
- v1 **çekirdek liste** olarak kabul. Tarif aşaması **Çorbalar** ile başlayabilir (13 yemek, sorunsuz).
- Paralel olarak `docs/GOREV_TARIF_ARASTIRMA.md` → **Prompt 1b (tamamlama)** çalıştırılır; çıktı `envanter_v2_ek.csv`.
