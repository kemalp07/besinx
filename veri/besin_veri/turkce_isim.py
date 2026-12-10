"""
Temel besin tablosundaki kayıtlar için Gemini / Vertex AI ile kısa, diyetisyenin
anlayacağı Türkçe besin adları üretir ve sorunlu çevirileri sözlüğe göre düzeltir.

Girdi:  cikti/temel_besinler.csv  (varsa mevcut cikti/temel_besinler_tr.csv üzerinden devam eder)
Sözlük: config/ceviri_sozlugu.json
Çıktı:  cikti/temel_besinler_tr.csv
        cikti/kontrol_listesi.csv

Kullanım:
  python turkce_isim.py
  python turkce_isim.py --yeniden cikti/ceviri_sorunlari.csv --vertex-project ... --model gemini-3.8-flash
"""
from __future__ import annotations

import argparse
import concurrent.futures
import json
import sys
import threading
import time
from collections import defaultdict
from pathlib import Path

import pandas as pd
from google import genai
from google.genai import types

KOK = Path(__file__).resolve().parent
CIKTI_DIR = KOK / "cikti"
GIRDI_CSV = CIKTI_DIR / "temel_besinler.csv"
CIKTI_TR_CSV = CIKTI_DIR / "temel_besinler_tr.csv"
KONTROL_CSV = CIKTI_DIR / "kontrol_listesi.csv"
SOZLUK_JSON = KOK / "config" / "ceviri_sozlugu.json"

GRUP_ONCELIK = {
    "BAKLAGIL": 0,
    "TAHIL": 1,
    "SEBZE": 2,
    "MEYVE": 3,
    "SUT": 4,
    "ET": 5,
    "YAG": 6,
    "KURUYEMIS": 7,
    "SEKER": 8,
    "ICECEK": 9,
    "BAHARAT": 10,
}

TEMEL_SISTEM_TALIMATI = """Sen Türkiye'de çalışan deneyimli bir beslenme ve diyetetik uzmanısın.
Görevin, besin veri tabanındaki (USDA ve Alman BLS 4.0) besin kayıtlarını kısa, net ve diyetisyenin hemen anlayacağı Türkçeye çevirmektir.

TEMEL KURALLAR:
1. Yalnızca verilen açıklamada yer alan bilgiyi çevir. Açıklamada olmayan çeşit, renk, marka veya bilgi UYDURMA.
   - Doğru: "Lentils, raw" -> "Mercimek, çiğ"
   - Yanlış: "Lentils, raw" -> "Mercimek, kırmızı/yeşil, çiğ"
2. Pişirme/işlem durumunu (çiğ, haşlanmış, pişmiş, fırınlanmış, ızgara, kızartılmış, kurutulmuş, konserve, dondurulmuş, salamura, tuzsuz vb.) ve yağ oranı gibi ayırt edici bilgileri, kaynak adda geçtiği ölçüde koru. Kaynak adda geçmiyorsa kendin ", çiğ" ekleme.
3. Almanca ad (ad_de) verilmişse İngilizce ad (ad_en) ile birlikte değerlendir; Almanca BLS adı çoğu zaman daha kesindir.
4. Marka adı, uydurma bilgi, gereksiz açıklama veya İngilizce/Almanca parantez içi tekrar ekleme.
5. Cümle düzeni kullan (yalnızca ilk harf büyük, geri kalanı küçük; özel adlar hariç). Kısa ve virgülle ayrılmış sade yapı tercih et.
6. Her girdi satırı için birebir aynı `i` indeksiyle JSON dizisi döndür: [{"i": 0, "ad_tr": "..."}, ...]. Hiçbir satırı atlama."""

YANIT_SEMASI = {
    "type": "ARRAY",
    "items": {
        "type": "OBJECT",
        "properties": {
            "i": {"type": "INTEGER"},
            "ad_tr": {"type": "STRING"},
        },
        "required": ["i", "ad_tr"],
    },
}


def temiz_str(val) -> str:
    if val is None or (isinstance(val, float) and pd.isna(val)):
        return ""
    s = str(val).strip()
    return "" if s.lower() == "nan" else s


def sistem_talimati_olustur(yeniden_modu: bool = False) -> str:
    """config/ceviri_sozlugu.json dosyasını okuyup sistem talimatını oluşturur."""
    soz = json.loads(SOZLUK_JSON.read_text(encoding="utf-8"))
    satirlar = [TEMEL_SISTEM_TALIMATI, "\nGENEL KURALLAR (ZORUNLU):"]
    for kural in soz.get("genel_kurallar", []):
        satirlar.append(f"- {kural}")

    silinecekler = soz.get("silinecek_ifadeler", [])
    if silinecekler:
        satirlar.append("\nSİLİNECEK / YASAK İFADELER (asla Türkçe adda geçmesin):")
        for ifade in silinecekler:
            satirlar.append(f"- {ifade}")

    satirlar.append("\nSABİT TERİM SÖZLÜĞÜ (en/de regex eşleştiğinde 'tr' ifadesi BİREBİR geçmeli, 'yasak' ifadeler GEÇMEMELİ):")
    for t in soz.get("terimler", []):
        eslesme = []
        if t.get("en"):
            eslesme.append(f"en=/{t['en']}/")
        if t.get("de"):
            eslesme.append(f"de=/{t['de']}/")
        parca = f"- {' veya '.join(eslesme)} -> ZORUNLU: \"{t['tr']}\""
        if t.get("yasak"):
            yasak_str = ", ".join(f'"{y}"' for y in t["yasak"])
            parca += f" | YASAK: {yasak_str}"
        if t.get("not"):
            parca += f" | Not: {t['not']}"
        satirlar.append(parca)

    if yeniden_modu:
        satirlar.append(
            "\nYENİDEN ÇEVİRİ / DÜZELTME TALİMATI:\n"
            "- Her kayıtta önceki çeviri (`mevcut_ad_tr`) ve tespit edilen `sorunlar` verilir. Tüm sorunları gider.\n"
            "- Türkçe ad KESİNLİKLE 70 karakteri aşmamalı (<= 70 karakter). Anlamı ve zorunlu terimleri koruyarak gereksiz kelimeleri kısalt.\n"
            "- Aynı `ayni_ad_grubu` etiketine sahip kayıtlar FARKLI besinlerdir; önceki çeviride aynı adı almışlardır. "
            "Bu kayıtlar farklıdır, farkı (pişirme yöntemi, yağ oranı, çeşit, taze/dondurulmuş, kabuklu/kabuksuz vb.) Türkçe adda açıkça göster; "
            "aynı gruptaki iki kayda asla aynı Türkçe adı verme."
        )

    return "\n".join(satirlar)


def batch_cevir(
    client: genai.Client,
    model: str,
    sistem_talimati: str,
    satirlar: list[dict],
    hiz_bekle,
    thinking_budget: int = -1,
    max_deneme: int = 8,
) -> tuple[dict[int, str], dict]:
    """Bir grubu Gemini / Vertex AI ile çevirir."""
    girdi_metni = json.dumps(satirlar, ensure_ascii=False)
    istek_metni = (
        "Aşağıdaki besin kayıtlarını tüm kurallara ve sözlüğe birebir uyarak Türkçeye çevir, "
        "her adın 70 karakteri geçmediğinden emin ol ve JSON dizisi döndür:\n"
        + girdi_metni
    )

    cfg_kwargs: dict = {
        "system_instruction": sistem_talimati,
        "temperature": 0.1,
        "response_mime_type": "application/json",
        "response_schema": YANIT_SEMASI,
    }
    if thinking_budget >= 0:
        cfg_kwargs["thinking_config"] = types.ThinkingConfig(thinking_budget=thinking_budget)

    son_hata = None
    for deneme in range(1, max_deneme + 1):
        hiz_bekle()
        try:
            yanit = client.models.generate_content(
                model=model,
                contents=istek_metni,
                config=types.GenerateContentConfig(**cfg_kwargs),
            )
            ham = yanit.text or ""
            veri = json.loads(ham)
            sonuc: dict[int, str] = {}
            for oge in veri:
                idx = int(oge["i"])
                ad_tr = temiz_str(oge.get("ad_tr", ""))
                if ad_tr:
                    sonuc[idx] = ad_tr

            kullanim = {
                "girdi_token": getattr(yanit.usage_metadata, "prompt_token_count", 0) or 0,
                "cikti_token": getattr(yanit.usage_metadata, "candidates_token_count", 0) or 0,
            }
            return sonuc, kullanim
        except Exception as exc:
            son_hata = exc
            hata_str = str(exc)
            if "429" in hata_str or "RESOURCE_EXHAUSTED" in hata_str:
                bekleme = 35.0
            else:
                bekleme = min(45.0, (2 ** deneme) + 1.0)
            print(
                f"[uyarı] Deneme {deneme}/{max_deneme} hata: {type(exc).__name__}: {hata_str[:180]}. "
                f"{bekleme:.1f}s bekleniyor...",
                file=sys.stderr,
                flush=True,
            )
            time.sleep(bekleme)

    raise RuntimeError(f"Batch çevrilemedi ({max_deneme} deneme): {son_hata}")


def kontrol_listesi_yaz(df: pd.DataFrame) -> None:
    """Kemal'in elle onaylayacağı kontrol_listesi.csv dosyasını yazar."""
    gorunur = df[df["gizli"].str.lower() != "true"].copy()
    gorunur["_grup_sira"] = gorunur["grup"].map(lambda g: GRUP_ONCELIK.get(g, 99))
    gorunur["_durum_sira"] = gorunur["durum"].map(lambda d: 0 if d == "cig" else 1)
    gorunur = gorunur.sort_values(
        by=["_grup_sira", "_durum_sira", "kaynak", "ad_en"],
        ascending=[True, True, True, True],
    )
    kontrol = pd.DataFrame(
        {
            "ad_en": gorunur["ad_en"],
            "ad_tr": gorunur["ad_tr"],
            "onay": "",
            "grup": gorunur["grup"],
            "durum": gorunur["durum"],
            "kaynak": gorunur["kaynak"],
            "kaynak_id": gorunur["kaynak_id"],
            "ad_de": gorunur["ad_de"],
        }
    )
    kontrol.to_csv(KONTROL_CSV, index=False, encoding="utf-8-sig")


def yeniden_gruplarini_olustur(
    df: pd.DataFrame,
    sorunlar_csv: Path,
    batch_size: int,
) -> tuple[int, list[tuple[list[int], list[dict]]]]:
    """
    ceviri_sorunlari.csv'deki satırları okur.
    - 'aynı kaynakta aynı ad' sorunu olanları aynı (kaynak, mevcut_ad_tr) grubu içinde
      tutarak AYNI istekte (batch) gönderir.
    - Diğer sorunlu satırları batch_size'lık gruplara böler.
    """
    sdf = pd.read_csv(sorunlar_csv, dtype=str, keep_default_na=False)
    if len(sdf) == 0:
        return 0, []

    anahtar_to_idx: dict[tuple[str, str], int] = {
        (r.kaynak, r.kaynak_id): idx for idx, r in df.iterrows()
    }

    nedenler_by_idx: dict[int, list[str]] = defaultdict(list)
    ayni_ad_indeksleri: set[int] = set()

    for r in sdf.itertuples(index=False):
        anahtar = (r.kaynak, r.kaynak_id)
        if anahtar not in anahtar_to_idx:
            continue
        idx = anahtar_to_idx[anahtar]
        if r.neden not in nedenler_by_idx[idx]:
            nedenler_by_idx[idx].append(r.neden)
        if "aynı kaynakta aynı ad" in r.neden:
            ayni_ad_indeksleri.add(idx)

    # Çakışma grupları: aynı (kaynak, mevcut ad_tr) -> birlikte gönderilmeli
    cakisma_gruplari: dict[tuple[str, str], list[int]] = defaultdict(list)
    for idx in sorted(ayni_ad_indeksleri):
        satir = df.loc[idx]
        cakisma_gruplari[(satir["kaynak"], satir["ad_tr"])].append(idx)

    # Normal (çakışmasız) sorunlu satırlar
    normal_indeksler = [idx for idx in sorted(nedenler_by_idx.keys()) if idx not in ayni_ad_indeksleri]

    gruplar: list[tuple[list[int], list[dict]]] = []

    def payload_satir(sira: int, df_idx: int, ayni_grup_id: int | None = None) -> dict:
        satir = df.loc[df_idx]
        oge: dict = {
            "i": sira,
            "ad_en": temiz_str(satir["ad_en"]),
            "mevcut_ad_tr": temiz_str(satir["ad_tr"]),
            "sorunlar": nedenler_by_idx[df_idx],
        }
        ad_de = temiz_str(satir["ad_de"])
        if ad_de:
            oge["ad_de"] = ad_de
        if ayni_grup_id is not None:
            oge["ayni_ad_grubu"] = ayni_grup_id
        return oge

    # 1) Çakışma gruplarını bölmeden paketle
    mevcut_idx: list[int] = []
    mevcut_payload: list[dict] = []
    grup_sayac = 0
    for _, idx_list in cakisma_gruplari.items():
        grup_sayac += 1
        if mevcut_idx and len(mevcut_idx) + len(idx_list) > batch_size:
            gruplar.append((mevcut_idx, mevcut_payload))
            mevcut_idx = []
            mevcut_payload = []
        for df_idx in idx_list:
            sira = len(mevcut_idx)
            mevcut_idx.append(df_idx)
            mevcut_payload.append(payload_satir(sira, df_idx, ayni_grup_id=grup_sayac))
    if mevcut_idx:
        gruplar.append((mevcut_idx, mevcut_payload))

    # 2) Diğer sorunlu satırları batch_size'lık gruplara böl
    for bas in range(0, len(normal_indeksler), batch_size):
        parca_idx = normal_indeksler[bas : bas + batch_size]
        payload = [payload_satir(sira, df_idx) for sira, df_idx in enumerate(parca_idx)]
        gruplar.append((parca_idx, payload))

    toplam_hedef = len(nedenler_by_idx)
    return toplam_hedef, gruplar


def main() -> None:
    parser = argparse.ArgumentParser(description="Besin adlarını Türkçeye çevirir / düzeltir.")
    parser.add_argument("--model", default="gemini-3.8-flash", help="Gemini model adı")
    parser.add_argument("--vertex-project", default="", help="Vertex AI proje ID (boşsa GEMINI_API_KEY kullanılır)")
    parser.add_argument("--vertex-location", default="global", help="Vertex AI bölgesi (varsayılan: global)")
    parser.add_argument("--batch-size", type=int, default=50, help="İstek başına besin sayısı")
    parser.add_argument("--workers", type=int, default=10, help="Eşzamanlı istek sayısı")
    parser.add_argument("--rpm", type=float, default=120.0, help="Dakikada en fazla istek sayısı")
    parser.add_argument("--thinking-budget", type=int, default=-1, help="Thinking budget (-1=model varsayılanı, 0=kapalı)")
    parser.add_argument("--limit", type=int, default=0, help="Sadece ilk N boş kaydı çevir (0=tümü)")
    parser.add_argument("--yeniden", default="", help="Yalnızca bu sorun CSV'sindeki satırları yeniden çevir")
    args = parser.parse_args()

    # Tüm sütunları string olarak oku ki besin değerleri / biçimlendirme birebir korunsun
    df = pd.read_csv(GIRDI_CSV, dtype=str, keep_default_na=False)

    # Daha önce çevrilmiş kayıtları koru
    if CIKTI_TR_CSV.exists():
        onceki = pd.read_csv(CIKTI_TR_CSV, dtype=str, keep_default_na=False)
        onceki_map: dict[tuple[str, str], str] = {}
        for r in onceki.itertuples(index=False):
            ad = temiz_str(r.ad_tr)
            if ad:
                onceki_map[(r.kaynak, r.kaynak_id)] = ad
        for idx in df.index:
            anahtar = (df.at[idx, "kaynak"], df.at[idx, "kaynak_id"])
            if anahtar in onceki_map:
                df.at[idx, "ad_tr"] = onceki_map[anahtar]

    yeniden_modu = bool(args.yeniden)
    sistem_talimati = sistem_talimati_olustur(yeniden_modu=yeniden_modu)

    if yeniden_modu:
        sorun_yolu = Path(args.yeniden)
        if not sorun_yolu.is_absolute():
            sorun_yolu = KOK / sorun_yolu
        toplam_hedef, gruplar = yeniden_gruplarini_olustur(df, sorun_yolu, args.batch_size)
        print(
            f"[yeniden] Sorun dosyası: {sorun_yolu.name} | "
            f"Düzeltilecek benzersiz kayıt: {toplam_hedef} | Grup sayısı: {len(gruplar)}",
            flush=True,
        )
    else:
        hedef_maske = (df["gizli"].str.lower() != "true") & (df["ad_tr"].str.strip() == "")
        hedef_indeksler = df.index[hedef_maske].tolist()
        if args.limit > 0:
            hedef_indeksler = hedef_indeksler[: args.limit]
        toplam_hedef = len(hedef_indeksler)
        gruplar = []
        for bas in range(0, toplam_hedef, args.batch_size):
            parca_idx = hedef_indeksler[bas : bas + args.batch_size]
            payload = []
            for sira, df_idx in enumerate(parca_idx):
                satir = df.loc[df_idx]
                oge = {"i": sira, "ad_en": temiz_str(satir["ad_en"])}
                ad_de = temiz_str(satir["ad_de"])
                if ad_de:
                    oge["ad_de"] = ad_de
                payload.append(oge)
            gruplar.append((parca_idx, payload))
        gorunur_sayisi = int((df["gizli"].str.lower() != "true").sum())
        print(
            f"Toplam kayıt: {len(df)} | Görünür: {gorunur_sayisi} | Çevrilecek: {toplam_hedef}",
            flush=True,
        )

    if toplam_hedef == 0:
        df.to_csv(CIKTI_TR_CSV, index=False, encoding="utf-8")
        kontrol_listesi_yaz(df)
        print("İşlenecek kayıt yok. Çıktılar güncel.", flush=True)
        return

    if args.vertex_project:
        client = genai.Client(
            vertexai=True,
            project=args.vertex_project,
            location=args.vertex_location,
        )
    else:
        client = genai.Client(http_options=types.HttpOptions(api_version="v1beta"))

    kilit = threading.Lock()
    hiz_kilidi = threading.Lock()
    min_aralik = 60.0 / max(1.0, args.rpm)
    son_istek_zamani = [0.0]

    def hiz_bekle() -> None:
        with hiz_kilidi:
            simdi = time.monotonic()
            kalan = min_aralik - (simdi - son_istek_zamani[0])
            if kalan > 0:
                time.sleep(kalan)
            son_istek_zamani[0] = time.monotonic()

    tamamlanan_grup = 0
    toplam_grup = len(gruplar)
    toplam_istek = 0
    toplam_girdi_tok = 0
    toplam_cikti_tok = 0
    eksik_satir = 0
    baslangic = time.time()

    def is_parcasi(grup_no: int, parca_idx: list[int], payload: list[dict]):
        sonuc, kullanim = batch_cevir(
            client,
            args.model,
            sistem_talimati,
            payload,
            hiz_bekle,
            thinking_budget=args.thinking_budget,
        )
        return grup_no, parca_idx, sonuc, kullanim

    with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as havuz:
        gorevler = [
            havuz.submit(is_parcasi, no, idx_list, payload)
            for no, (idx_list, payload) in enumerate(gruplar, start=1)
        ]
        for gelecek in concurrent.futures.as_completed(gorevler):
            grup_no, parca_idx, sonuc, kullanim = gelecek.result()
            with kilit:
                toplam_istek += 1
                toplam_girdi_tok += kullanim["girdi_token"]
                toplam_cikti_tok += kullanim["cikti_token"]
                for sira, df_idx in enumerate(parca_idx):
                    if sira in sonuc:
                        df.at[df_idx, "ad_tr"] = sonuc[sira]
                    else:
                        eksik_satir += 1
                tamamlanan_grup += 1
                if tamamlanan_grup % 5 == 0 or tamamlanan_grup == toplam_grup:
                    df.to_csv(CIKTI_TR_CSV, index=False, encoding="utf-8")
                    gecen = time.time() - baslangic
                    print(
                        f"İlerleme: {tamamlanan_grup}/{toplam_grup} grup "
                        f"({gecen:.1f}s) | eksik: {eksik_satir}",
                        flush=True,
                    )

    df.to_csv(CIKTI_TR_CSV, index=False, encoding="utf-8")
    kontrol_listesi_yaz(df)

    kalan_bos = int(((df["gizli"].str.lower() != "true") & (df["ad_tr"].str.strip() == "")).sum())
    sure = time.time() - baslangic
    print(
        f"\nTamamlandı ({sure:.1f}s)\n"
        f"  Model        : {args.model}\n"
        f"  İstek sayısı : {toplam_istek}\n"
        f"  Girdi token  : {toplam_girdi_tok:,}\n"
        f"  Çıktı token  : {toplam_cikti_tok:,}\n"
        f"  Eksik kalan  : {kalan_bos}\n"
        f"  Çıktı        : {CIKTI_TR_CSV}\n"
        f"  Kontrol      : {KONTROL_CSV}",
        flush=True,
    )


if __name__ == "__main__":
    main()
