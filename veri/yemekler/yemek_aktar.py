"""
Görev 3 — Adım D: yemekler_kurum.json -> veri/web/yemekler.json aktarımı.
- Besin değeri JSON'a yazılmaz; uygulama malzemelerden hesap motoruyla hesaplar.
- Hazır ürün / dondurulmuş hazır börek kayıtları dışlanır.
"""
from __future__ import annotations

import json
from pathlib import Path

KOK = Path(__file__).resolve().parent
GIRDI = KOK / "yemekler_kurum.json"
CIKTI = KOK.parent / "web" / "yemekler.json"

HARIC_ADLAR = {
    "peynirli sigara böreği (dondurulmuş)",
}


def main() -> None:
    veri = json.loads(GIRDI.read_text(encoding="utf-8"))
    yemekler = []
    cikarilan = 0
    for y in veri.get("yemekler", []):
        ad_low = y.get("ad", "").strip().lower()
        if ad_low in HARIC_ADLAR or "(dondurulmuş)" in ad_low:
            cikarilan += 1
            continue
        yemekler.append(y)

    CIKTI.parent.mkdir(parents=True, exist_ok=True)
    CIKTI.write_text(
        json.dumps({"yemekler": yemekler}, ensure_ascii=False, separators=(",", ":")),
        encoding="utf-8",
    )
    print(f"{len(yemekler)} yemek -> {CIKTI} (çıkarılan hazır ürün: {cikarilan})")


if __name__ == "__main__":
    main()
