"""
config/cekirdek_liste.txt içindeki 242 temel besini veri/web/besinler.json
kayıtlarıyla eşler ve cikti/cekirdek_aday.csv dosyasını üretir.

Yöntem:
  1. Her satır için aynı gruptan ad_tr / ad_en / ad_de üzerinde kural tabanlı
     aday filtreleme (en fazla 25 aday).
  2. Son seçimi Gemini'ye ipucuyla birlikte yaptırma (yalnızca aday listesinden
     seçebilir; uydurma ID kabul edilmez; uygun kayıt yoksa boş bırakılır).
  3. Öncelik: BLS_4_0 > USDA_SR > USDA_FOUNDATION.

Kullanım:
  python cekirdek_aday.py
"""
from __future__ import annotations

import argparse
import concurrent.futures
import json
import re
import sys
import time
from pathlib import Path

import pandas as pd
from google import genai
from google.genai import types

KOK = Path(__file__).resolve().parent
LISTE_TXT = KOK / "config" / "cekirdek_liste.txt"
BESINLER_JSON = KOK.parent / "web" / "besinler.json"
CIKTI_CSV = KOK / "cikti" / "cekirdek_aday.csv"

# İstenen kaynak önceliği: BLS > USDA SR > Foundation
KAYNAK_ONCELIK = {"BLS_4_0": 0, "USDA_SR": 1, "USDA_FOUNDATION": 2}

DURAK_KELIMELER = {
    "ve", "veya", "yoksa", "olmazsa", "bulunamazsa", "bos", "degilse", "icin",
    "ile", "olan", "gibi", "benzeri", "kadar", "bir", "az", "cok", "en",
}

SISTEM_TALIMATI = """Sen deneyimli bir beslenme ve diyetetik uzmanısın.
Görevin, verilen her temel Türk besini (yaygin_ad + ipucu) için YALNIZCA verilen `adaylar` listesinden en doğru TEK besin kaydının `id` değerini seçmektir.

KURALLAR:
1. YALNIZCA o satırın `adaylar` listesindeki bir `id` değerini döndür. Listede olmayan bir `id` ASLA üretme.
2. Adaylar arasında gerçekten karşılık gelen, uygun bir kayıt yoksa `besin_id` olarak boş string `""` döndür. Zorlama/alakasız eşleme yapma (ör. simit yoksa rastgele ekmek seçme, ipucunda "bulunamazsa boş" diyorsa boş bırak).
3. Kaynak önceliği (benzer kalitede eşleşme varsa): BLS_4_0 > USDA_SR > USDA_FOUNDATION.
4. İşlem/pişirme durumu: `yaygin_ad` veya `ipucu` özellikle "haşlanmış", "pişmiş", "konserve", "kavrulmuş", "kurutulmuş", "dondurulmuş" demiyorsa çiğ/ham/kuru temel halini seç.
5. Sade, katkısız, aromalı/şekerli olmayan temel besini seç. Yağ oranı veya çeşit ipucunda belirtilmişse ona uy (ör. %15-20 yağlı kıyma, %3,5 tam yağlı süt, tip 550 beyaz ekmek/un).
6. Çıktı: her girdi satırı için birebir aynı `i` indeksiyle JSON dizisi: [{"i": 0, "besin_id": "..."}, ...]."""

YANIT_SEMASI = {
    "type": "ARRAY",
    "items": {
        "type": "OBJECT",
        "properties": {
            "i": {"type": "INTEGER"},
            "besin_id": {"type": "STRING"},
        },
        "required": ["i", "besin_id"],
    },
}


def norm(s: str) -> str:
    return (
        s.lower()
        .replace("ı", "i")
        .replace("ğ", "g")
        .replace("ü", "u")
        .replace("ş", "s")
        .replace("ö", "o")
        .replace("ç", "c")
        .replace("ä", "a")
        .replace("ß", "ss")
        .strip()
    )


def kelime_varyantlari(k: str) -> list[str]:
    v = [k]
    if len(k) >= 3:
        son = k[-1]
        if son == "k":
            v.append(k[:-1] + "g")
        elif son == "p":
            v.append(k[:-1] + "b")
        elif son == "t":
            v.append(k[:-1] + "d")
    if len(k) >= 5 and k[-1] in ("i", "u", "a", "e"):
        v.append(k[:-1])
    return v


def parcala_kelimeler(metin: str) -> list[str]:
    n = norm(metin)
    ham = re.findall(r"[a-z0-9]+", n)
    return [k for k in ham if len(k) >= 2 and k not in DURAK_KELIMELER]


def liste_oku(yol: Path) -> list[dict]:
    satirlar = []
    for raw in yol.read_text(encoding="utf-8").splitlines():
        s = raw.strip()
        if not s or s.startswith("#"):
            continue
        parcalar = [p.strip() for p in s.split("|")]
        if len(parcalar) < 2:
            continue
        grup = parcalar[0].upper()
        yaygin_ad = parcalar[1]
        ipucu = parcalar[2] if len(parcalar) >= 3 else ""
        satirlar.append({
            "grup": grup,
            "grup_kucuk": norm(grup),
            "yaygin_ad": yaygin_ad,
            "ipucu": ipucu,
        })
    return satirlar


def adaylari_bul(satir: dict, grup_besinleri: list[dict], maks_aday: int = 25) -> list[dict]:
    """
    Aynı gruptaki besinler içinde ad_tr / ad_en / ad_de üzerinde kural tabanlı
    puanlama ile en iyi adayları seçer.
    """
    ad_kelimeler = parcala_kelimeler(satir["yaygin_ad"])
    ipucu_kelimeler = parcala_kelimeler(satir["ipucu"])
    tumu_norm = norm(satir["yaygin_ad"] + " " + satir["ipucu"])

    pismis_isteniyor = any(
        w in tumu_norm for w in ("haslanmis", "pismis", "konserve", "kavrulmus", "izgara", "firin")
    )
    ilk_parca_hedef = norm(satir["yaygin_ad"].split(",")[0].split("(")[0].split("/")[0])

    puanli = []
    for b in grup_besinleri:
        tr_n = norm(b.get("ad_tr", ""))
        en_n = norm(b.get("ad_en", ""))
        de_n = norm(b.get("ad_de", ""))
        birlesik = f"{tr_n} | {en_n} | {de_n}"
        tr_ilk = tr_n.split(",")[0].split("(")[0].strip()

        puan = 0.0
        if ilk_parca_hedef and tr_ilk == ilk_parca_hedef:
            puan += 40.0
        elif ilk_parca_hedef and tr_n.startswith(ilk_parca_hedef):
            puan += 22.0

        for k in ad_kelimeler:
            for vi, v in enumerate(kelime_varyantlari(k)):
                if re.search(rf"(^|[\s,()/-]){re.escape(v)}", birlesik):
                    puan += 14.0 if vi == 0 else 10.0
                    break
                if v in birlesik:
                    puan += 6.0 if vi == 0 else 4.0
                    break

        for k in ipucu_kelimeler:
            if k in ad_kelimeler:
                continue
            for vi, v in enumerate(kelime_varyantlari(k)):
                if re.search(rf"(^|[\s,()/-]){re.escape(v)}", birlesik):
                    puan += 8.0 if vi == 0 else 5.0
                    break
                if v in birlesik:
                    puan += 3.5 if vi == 0 else 2.0
                    break

        if puan <= 0:
            continue

        # Durum uyumu
        if pismis_isteniyor:
            if b.get("durum") == "pismis" or "konserve" in tr_n or "kavrulmus" in tr_n:
                puan += 5.0
        else:
            if b.get("durum") == "cig":
                puan += 4.0

        # Kaynak önceliği (BLS > USDA_SR > USDA_FOUNDATION)
        k_sira = KAYNAK_ONCELIK.get(b["kaynak"], 9)
        puan += (2 - k_sira) * 2.5

        # Kısa ve sade ad bonusu
        puan -= min(len(b.get("ad_tr", "")), 80) * 0.06

        puanli.append((puan, k_sira, len(b.get("ad_tr", "")), b))

    puanli.sort(key=lambda x: (-x[0], x[1], x[2]))
    return [x[3] for x in puanli[:maks_aday]]


def gemini_batch_sec(
    client: genai.Client,
    model: str,
    batch_payload: list[dict],
    max_deneme: int = 5,
) -> tuple[dict[int, str], dict[str, int]]:
    icerik = json.dumps(batch_payload, ensure_ascii=False)
    son_hata: Exception | None = None

    for deneme in range(1, max_deneme + 1):
        try:
            yanit = client.models.generate_content(
                model=model,
                contents=icerik,
                config=types.GenerateContentConfig(
                    system_instruction=SISTEM_TALIMATI,
                    response_mime_type="application/json",
                    response_schema=YANIT_SEMASI,
                    temperature=0.0,
                ),
            )
            veri = json.loads(yanit.text or "[]")
            sonuc = {int(o["i"]): str(o.get("besin_id", "")).strip() for o in veri}
            kullanim = {
                "girdi": getattr(yanit.usage_metadata, "prompt_token_count", 0) or 0,
                "cikti": getattr(yanit.usage_metadata, "candidates_token_count", 0) or 0,
            }
            return sonuc, kullanim
        except Exception as exc:
            son_hata = exc
            bekleme = 30.0 if ("429" in str(exc) or "RESOURCE_EXHAUSTED" in str(exc)) else min(30.0, 2 ** deneme)
            print(f"[uyarı] Deneme {deneme}/{max_deneme}: {exc}. {bekleme:.0f}s bekleniyor...", file=sys.stderr, flush=True)
            time.sleep(bekleme)

    raise RuntimeError(f"Batch seçilemedi: {son_hata}")


def main():
    parser = argparse.ArgumentParser(description="Çekirdek besin listesini besinler.json ile eşler.")
    parser.add_argument("--model", default="gemini-3.8-flash")
    parser.add_argument("--batch-size", type=int, default=15)
    parser.add_argument("--workers", type=int, default=6)
    args = parser.parse_args()

    hedefler = liste_oku(LISTE_TXT)
    besin_verisi = json.loads(BESINLER_JSON.read_text(encoding="utf-8"))
    besinler = besin_verisi["besinler"]
    besin_by_id = {b["id"]: b for b in besinler}

    grup_harita: dict[str, list[dict]] = {}
    for b in besinler:
        grup_harita.setdefault(b["grup"], []).append(b)

    # Her satır için kural tabanlı aday listesi hazırla
    satir_adaylari: list[list[dict]] = []
    for s in hedefler:
        adaylar = adaylari_bul(s, grup_harita.get(s["grup_kucuk"], []), maks_aday=25)
        satir_adaylari.append(adaylar)

    print(f"Liste: {len(hedefler)} satır | Adayı olan: {sum(1 for a in satir_adaylari if a)}", flush=True)

    # Batch'lere böl
    batchler: list[tuple[list[int], list[dict]]] = []
    for bas in range(0, len(hedefler), args.batch_size):
        indeksler = list(range(bas, min(bas + args.batch_size, len(hedefler))))
        payload = []
        for sira, idx in enumerate(indeksler):
            s = hedefler[idx]
            adaylar = satir_adaylari[idx]
            payload.append({
                "i": sira,
                "grup": s["grup"],
                "yaygin_ad": s["yaygin_ad"],
                "ipucu": s["ipucu"],
                "adaylar": [
                    {
                        "id": a["id"],
                        "kaynak": a["kaynak"],
                        "ad_tr": a["ad_tr"],
                        "ad_en": a["ad_en"],
                        "ad_de": a["ad_de"],
                        "durum": a["durum"],
                        "kcal": a["d"][0],
                    }
                    for a in adaylar
                ],
            })
        batchler.append((indeksler, payload))

    client = genai.Client()
    secimler: dict[int, str] = {}
    toplam_girdi = 0
    toplam_cikti = 0
    t0 = time.time()

    with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as pool:
        future_map = {
            pool.submit(gemini_batch_sec, client, args.model, payload): indeksler
            for indeksler, payload in batchler
        }
        tamamlanan = 0
        for fut in concurrent.futures.as_completed(future_map):
            indeksler = future_map[fut]
            sonuc, kullanim = fut.result()
            toplam_girdi += kullanim["girdi"]
            toplam_cikti += kullanim["cikti"]
            for sira, idx in enumerate(indeksler):
                aday_id_set = {a["id"] for a in satir_adaylari[idx]}
                secilen = sonuc.get(sira, "")
                # Güvenlik: yalnızca aday listesindeki ID kabul edilir
                secimler[idx] = secilen if secilen in aday_id_set else ""
            tamamlanan += 1
            print(f"İlerleme: {tamamlanan}/{len(batchler)} batch ({time.time() - t0:.1f}s)", flush=True)

    cikti_satirlari = []
    for idx, s in enumerate(hedefler):
        bid = secimler.get(idx, "")
        b = besin_by_id.get(bid) if bid else None
        cikti_satirlari.append({
            "grup": s["grup"],
            "yaygin_ad": s["yaygin_ad"],
            "ipucu": s["ipucu"],
            "besin_id": bid,
            "ad_tr": b["ad_tr"] if b else "",
            "kaynak": b["kaynak"] if b else "",
            "enerji_kcal": b["d"][0] if b else "",
            "onay": "",
        })

    df_out = pd.DataFrame(cikti_satirlari)
    df_out.to_csv(CIKTI_CSV, index=False, encoding="utf-8-sig")

    eslesen = (df_out["besin_id"] != "").sum()
    bos = (df_out["besin_id"] == "").sum()
    tekrar_id = df_out[df_out["besin_id"] != ""]["besin_id"].duplicated().sum()
    print(f"\nTamamlandı ({time.time() - t0:.1f}s) | Token: {toplam_girdi:,} girdi / {toplam_cikti:,} çıktı")
    print(f"Toplam: {len(df_out)} | Eşleşen: {eslesen} | Boş: {bos} | Tekrar eden ID: {tekrar_id}")
    print("Kaynak dağılımı:")
    print(df_out[df_out["kaynak"] != ""]["kaynak"].value_counts().to_string())


if __name__ == "__main__":
    main()
