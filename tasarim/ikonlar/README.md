# Gıda Grupları İkon Seti — Kullanım Kuralları

Tek mürekkep rengi `#2B2B2B`, şeffaf zeminli SVG seti. Üç ayrı ölçek katmanı bulunur:

| Katman | Klasör | `viewBox` | Kullanım Boyutu | Kullanım Yeri |
| :--- | :--- | :--- | :--- | :--- |
| **İşaret** | `isaret/{grup}.svg` | `0 0 20 20` | **En küçük 16 px** (`16–24 px`; `12 px` kullanılmayacak) | Liste satırları, küçük rozetler, `GrupIsareti.tsx` |
| **Tek Nesne Çizimi** | `cizim/{grup}.svg` | `0 0 64 64` | `64–128 px` | Kart başlıkları, grup özetleri |
| **Grup Çizimi (3 besinli küme)** | `grup/{grup}.svg` | `0 0 64 64` | **Minimum 96 px** (`≥ 96 px`; `64 px` altında okunmaz) | Tabak açıklaması, detay ekranları, PDF çıktıları |

## Katı Kurallar
- **İşaretler (`isaret/`):** Uygulamada **16 px** altında kullanılmaz (`12 px` yasak). Yalnızca dış siluet ve en fazla 1–2 iç çizgi, `1.5 px` yuvarlak uçlu çizgi (`stroke="#2B2B2B"`, `fill="none"`).
- **Grup çizimleri (`grup/`):** **Minimum kullanım boyu 96 px**'tir. 64 px ve altında detaylar okunmadığı için küçük alanlarda `cizim/` veya `isaret/` kullanılmalıdır.
- Renk ekleme, gölge/degrade veya hazır ikon paketlerinden (Lucide vb.) şekil alma yapılmaz.
