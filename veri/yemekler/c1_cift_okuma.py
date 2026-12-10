"""
Görev 3 — C1: Satır kayması şüphesi taşıyan MEB (s.15-18) ve Reyhanlı (s.3-5)
sayfalarını sayfa görüntüsünden Gemini ile İKİ BAĞIMSIZ okuma yaparak doğrular.

Kurallar:
  - Kcal beyanı yalnızca dedektördür; miktarlar asla beyana uydurulmaz.
  - İki bağımsız okuma uyuşuyorsa o okuma kullanılır ve CSV'deki şüpheli yemek
    satırları güncellenir; uyuşmuyorsa o yemek birleştirmeden çıkarılır.
  - Çıktı: veri/yemekler/cikti/satir_kaymasi_raporu.xlsx
           veri/yemekler/cikti/c1_haric_yemekler.json (uyuşmayanlar)
"""
from __future__ import annotations

import json
import re
import sys
import time
from pathlib import Path

import openpyxl
from openpyxl.styles import Font
import pandas as pd
import pdfplumber
from google import genai
from google.genai import types

KOK = Path(__file__).resolve().parent
SARTNAME_DIR = KOK.parent / "tarifler" / "sartnameler"
SARTNAME_CIKTI = SARTNAME_DIR / "cikti"
BESINLER_JSON = KOK.parent / "web" / "besinler.json"
MALZEME_ESLESME_CSV = KOK / "malzeme_eslesme.csv"
KCAL_CSV = KOK / "kcal_karsilastirma.csv"
CIKTI_DIR = KOK / "cikti"
GORUNTU_DIR = CIKTI_DIR / "_sayfa_goruntuleri"

SISTEM_TALIMATI = """Bu görüntü bir yemek ihalesi teknik şartnamesinin gramaj tablosu sayfasıdır.
Görevin, sayfada görünen HER YEMEĞİN adını ve o yemeğe ait HER MALZEME satırını (malzeme adı, miktar sayısal değer, birim) satır hizalamasına çok dikkat ederek eksiksiz okumaktır.

KURALLAR:
1. Yalnızca görüntüde gerçekten yazan değerleri oku. Hiçbir değer uydurma, hesaplama veya düzeltme yapma.
2. Yemek adındaki kalori parantezi (ör. "(210 Cal)") varsa yemek adına aynen yaz.
3. Sayfanın en üstünde bir önceki sayfadan devam eden satırlar varsa yemek_adi="DEVAM" yaz.
4. Sütun hizasına dikkat et: her malzemenin kendi satırındaki miktarı al, bir üst/alt satırla karıştırma.
5. Çıktı JSON: {"yemekler": [{"yemek_adi": "...", "malzemeler": [{"malzeme": "...", "miktar": "80", "birim": "g"}]}]}."""

YANIT_SEMASI = {
    "type": "OBJECT",
    "properties": {
        "yemekler": {
            "type": "ARRAY",
            "items": {
                "type": "OBJECT",
                "properties": {
                    "yemek_adi": {"type": "STRING"},
                    "malzemeler": {
                        "type": "ARRAY",
                        "items": {
                            "type": "OBJECT",
                            "properties": {
                                "malzeme": {"type": "STRING"},
                                "miktar": {"type": "STRING"},
                                "birim": {"type": "STRING"},
                            },
                            "required": ["malzeme", "miktar", "birim"],
                        },
                    },
                },
                "required": ["yemek_adi", "malzemeler"],
            },
        }
    },
    "required": ["yemekler"],
}


def tr_lower(s: str) -> str:
    return s.replace("I", "ı").replace("İ", "i").lower()


def norm(s: str) -> str:
    return (
        tr_lower(s)
        .replace("ı", "i")
        .replace("ğ", "g")
        .replace("đ", "g")
        .replace("ü", "u")
        .replace("ş", "s")
        .replace("ö", "o")
        .replace("ç", "c")
        .replace("§", "c")
        .replace("â", "a")
        .strip()
    )


def yemek_anahtari(ad: str) -> str:
    s = re.sub(r"\([^)]*\)", "", ad)
    s = re.sub(r"[^a-z0-9]+", " ", norm(s)).strip()
    s = s.replace("kiymah", "kiymali").replace("8ezelye", "bezelye").replace("etii", "etli")
    return s


def birim_temiz(b: str) -> str:
    bl = b.strip().lower().rstrip(".")
    if bl in ("g", "gr", "gram"):
        return "g"
    if bl in ("ml", "cc"):
        return "ml"
    if bl in ("adet", "ad"):
        return "adet"
    return "diger"


def sayi_temiz(m: str) -> str:
    s = m.strip().replace(",", ".")
    s = re.sub(r"[^0-9.\-]", "", s)
    if re.match(r"^0[0-9]+$", s):
        s = str(int(s))
    return s


def goruntu_oku(client: genai.Client, model: str, png_bytes: bytes, okuma_no: int) -> list[dict]:
    for deneme in range(1, 10):
        try:
            yanit = client.models.generate_content(
                model=model,
                contents=[
                    types.Part.from_bytes(data=png_bytes, mime_type="image/png"),
                    f"Bağımsız okuma #{okuma_no}: Bu sayfadaki tüm yemek ve malzeme gramajlarını tam olarak çıkar.",
                ],
                config=types.GenerateContentConfig(
                    system_instruction=SISTEM_TALIMATI,
                    response_mime_type="application/json",
                    response_schema=YANIT_SEMASI,
                    temperature=0.0,
                ),
            )
            veri = json.loads(yanit.text or "{}")
            return veri.get("yemekler", [])
        except Exception as exc:
            hata = str(exc)
            bekle = 35.0 if ("429" in hata or "RESOURCE_EXHAUSTED" in hata) else min(20.0, 2 ** min(deneme, 4))
            print(f"[uyarı] Okuma #{okuma_no} deneme {deneme}: {hata[:110]} — {bekle:.0f}s", file=sys.stderr, flush=True)
            time.sleep(bekle)
    raise RuntimeError("Görüntü okunamadı")


def yemek_eslestir_listede(hedef_ad: str, liste: list[dict]) -> dict | None:
    hk = yemek_anahtari(hedef_ad)
    if not hk:
        return None
    for y in liste:
        yk = yemek_anahtari(y["yemek_adi"])
        if yk == hk or (hk in yk and len(hk) >= 5) or (yk in hk and len(yk) >= 5):
            return y
    # Token örtüşmesi
    ht = set(hk.split())
    en_iyi = None
    en_skor = 0.0
    for y in liste:
        yt = set(yemek_anahtari(y["yemek_adi"]).split())
        if not yt:
            continue
        skor = len(ht & yt) / max(len(ht), len(yt))
        if skor > en_skor and skor >= 0.5:
            en_skor = skor
            en_iyi = y
    return en_iyi


def iki_okuma_uyusuyor_mu(y1: dict | None, y2: dict | None) -> bool:
    if not y1 or not y2:
        return False
    m1 = [(norm(x["malzeme"]), sayi_temiz(x["miktar"])) for x in y1.get("malzemeler", []) if x["malzeme"].strip()]
    m2 = [(norm(x["malzeme"]), sayi_temiz(x["miktar"])) for x in y2.get("malzemeler", []) if x["malzeme"].strip()]
    if not m1 or len(m1) != len(m2):
        return False
    # Miktarların tamamı birebir eşleşmeli, malzeme adları da aynı/çok yakın olmalı
    for (a1, v1), (a2, v2) in zip(sorted(m1), sorted(m2)):
        if v1 != v2:
            return False
        if a1 != a2 and a1 not in a2 and a2 not in a1:
            return False
    return True


def kcal_hesapla_malzemeler(malzemeler: list[dict], malzeme_harita: dict[str, dict], besin_by_id: dict[str, dict]) -> float:
    toplam = 0.0
    for x in malzemeler:
        mn = norm(x["malzeme"])
        es = malzeme_harita.get(mn)
        if not es:
            # Yakın eşleme
            for k, v in malzeme_harita.items():
                if k == mn or (len(mn) >= 5 and (mn in k or k in mn)):
                    es = v
                    break
        if not es or not es.get("besin_id"):
            continue
        bid = es["besin_id"]
        if bid not in besin_by_id:
            continue
        try:
            g = float(sayi_temiz(x["miktar"]))
        except ValueError:
            continue
        k100 = besin_by_id[bid]["d"][0]
        if k100 is not None:
            toplam += (k100 * g) / 100.0
    return toplam


def main():
    CIKTI_DIR.mkdir(parents=True, exist_ok=True)
    GORUNTU_DIR.mkdir(parents=True, exist_ok=True)

    kc = pd.read_csv(KCAL_CSV, dtype=str, keep_default_na=False)
    kc["fark_num"] = pd.to_numeric(kc["fark_belge_yuzde"], errors="coerce")
    kc["beyan_num"] = pd.to_numeric(kc["beyan_kcal"], errors="coerce")

    supheliler = kc[kc["fark_num"].abs() > 35].to_dict(orient="records")
    print(f"Şüpheli yemek sayısı (|fark| > %35): {len(supheliler)}", flush=True)

    # Her şüpheli yemeğin PDF sayfasını bul
    sayfa_harita: dict[tuple[str, str], int] = {}
    for belge in ("meb_dhgm_2025", "reyhanli_meb_2019"):
        df = pd.read_csv(SARTNAME_CIKTI / f"{belge}.csv", dtype=str, keep_default_na=False)
        for y, grp in df.groupby("yemek_adi"):
            sayfa_harita[(belge, y)] = int(grp["sayfa"].iloc[0])

    # Okunacak benzersiz (belge, sayfa) çiftleri
    okunacak_sayfalar = sorted({
        (s["belge"], sayfa_harita[(s["belge"], s["kaynak_ad"])])
        for s in supheliler
        if (s["belge"], s["kaynak_ad"]) in sayfa_harita
    })
    print(f"Çift okunacak sayfalar: {okunacak_sayfalar}", flush=True)

    client = genai.Client()
    sayfa_okumalari: dict[tuple[str, int], tuple[list[dict], list[dict]]] = {}

    for belge, pno in okunacak_sayfalar:
        onbellek_yol = GORUNTU_DIR / f"{belge}_p{pno}_cift.json"
        if onbellek_yol.exists():
            kayit = json.loads(onbellek_yol.read_text(encoding="utf-8"))
            sayfa_okumalari[(belge, pno)] = (kayit["okuma1"], kayit["okuma2"])
            print(f"Önbellekten yüklendi: {belge} s.{pno}", flush=True)
            continue

        png_yol = GORUNTU_DIR / f"{belge}_p{pno}.png"
        with pdfplumber.open(SARTNAME_DIR / f"{belge}.pdf") as pdf:
            img = pdf.pages[pno - 1].to_image(resolution=200)
            img.save(png_yol, format="PNG")
        png_bytes = png_yol.read_bytes()

        o1 = goruntu_oku(client, "gemini-2.5-flash", png_bytes, 1)
        o2 = goruntu_oku(client, "gemini-2.5-flash", png_bytes, 2)
        onbellek_yol.write_text(
            json.dumps({"okuma1": o1, "okuma2": o2}, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        sayfa_okumalari[(belge, pno)] = (o1, o2)
        print(f"Çift okundu: {belge} s.{pno} (o1={len(o1)}, o2={len(o2)} yemek)", flush=True)

    # Değerlendirme ve CSV güncelleme
    besin_verisi = json.loads(BESINLER_JSON.read_text(encoding="utf-8"))
    besin_by_id = {b["id"]: b for b in besin_verisi["besinler"]}
    me_df = pd.read_csv(MALZEME_ESLESME_CSV, dtype=str, keep_default_na=False)
    malzeme_harita = {norm(r["malzeme"]): r for r in me_df.to_dict(orient="records")}

    rapor_satirlari = []
    haric_yemekler = []
    guncellenecek_csv: dict[str, dict[str, tuple[int, list[dict]]]] = {}

    for s in supheliler:
        belge = s["belge"]
        kaynak_ad = s["kaynak_ad"]
        ilk_fark = round(float(s["fark_num"]), 1)
        beyan = float(s["beyan_num"])
        pno = sayfa_harita.get((belge, kaynak_ad))

        if pno is None or (belge, pno) not in sayfa_okumalari:
            haric_yemekler.append({"belge": belge, "kaynak_ad": kaynak_ad, "neden": "sayfa_bulunamadi"})
            rapor_satirlari.append({
                "belge": belge,
                "yemek": kaynak_ad,
                "ilk_fark_yuzde": ilk_fark,
                "yeniden_okuma_sonrasi_fark_yuzde": "",
                "karar": "birlestirmeden_cikarildi (sayfa bulunamadı)",
            })
            continue

        o1, o2 = sayfa_okumalari[(belge, pno)]
        y1 = yemek_eslestir_listede(kaynak_ad, o1)
        y2 = yemek_eslestir_listede(kaynak_ad, o2)

        if iki_okuma_uyusuyor_mu(y1, y2) and y1 is not None:
            yeni_kcal = kcal_hesapla_malzemeler(y1["malzemeler"], malzeme_harita, besin_by_id)
            yeni_fark = round(((yeni_kcal - beyan) / beyan) * 100.0, 1) if beyan > 0 else 0.0
            guncellenecek_csv.setdefault(belge, {})[kaynak_ad] = (pno, y1["malzemeler"])
            karar = "belge_ici_tutarsiz" if abs(yeni_fark) > 35.0 else "cift_okuma_uyustu_guncellendi"
            rapor_satirlari.append({
                "belge": belge,
                "yemek": kaynak_ad,
                "ilk_fark_yuzde": ilk_fark,
                "yeniden_okuma_sonrasi_fark_yuzde": yeni_fark,
                "karar": karar,
            })
        else:
            haric_yemekler.append({"belge": belge, "kaynak_ad": kaynak_ad, "neden": "cift_okuma_uyusmazlik"})
            rapor_satirlari.append({
                "belge": belge,
                "yemek": kaynak_ad,
                "ilk_fark_yuzde": ilk_fark,
                "yeniden_okuma_sonrasi_fark_yuzde": "",
                "karar": "birlestirmeden_cikarildi (iki okuma uyuşmadı)",
            })

    # Uyuşan çift okumaları şartname CSV'lerine yansıt
    for belge, yemek_map in guncellenecek_csv.items():
        csv_yol = SARTNAME_CIKTI / f"{belge}.csv"
        df = pd.read_csv(csv_yol, dtype=str, keep_default_na=False)
        kalan = df[~df["yemek_adi"].isin(yemek_map.keys())].to_dict(orient="records")
        for kaynak_ad, (pno, malz_list) in yemek_map.items():
            for m in malz_list:
                kalan.append({
                    "belge": belge,
                    "sayfa": str(pno),
                    "bolum": "cocuk",
                    "yemek_no": "",
                    "yemek_adi": kaynak_ad,
                    "malzeme": m["malzeme"].strip(),
                    "miktar": sayi_temiz(m["miktar"]),
                    "birim": birim_temiz(m["birim"]),
                    "porsiyon_basina": "evet",
                    "not": "c1_cift_okuma",
                })
        pd.DataFrame(kalan).to_csv(csv_yol, index=False, encoding="utf-8-sig")
        print(f"Güncellendi: {csv_yol.name} ({len(yemek_map)} yemek)", flush=True)

    # Uyuşmayanları kaydet (Adım C bunları birleştirmeden çıkarır)
    (CIKTI_DIR / "c1_haric_yemekler.json").write_text(
        json.dumps(haric_yemekler, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    # satir_kaymasi_raporu.xlsx yaz
    rapor_df = pd.DataFrame(rapor_satirlari)
    rapor_df.to_csv(CIKTI_DIR / "satir_kaymasi_raporu.csv", index=False, encoding="utf-8-sig")
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "satir_kaymasi_raporu"
    ws.append(list(rapor_df.columns))
    for cell in ws[1]:
        cell.font = Font(bold=True)
    for row in rapor_df.itertuples(index=False):
        ws.append(list(row))
    ws.freeze_panes = "A2"
    ws.auto_filter.ref = ws.dimensions
    for col in ws.columns:
        maks = max((len(str(c.value or "")) for c in col), default=10)
        ws.column_dimensions[col[0].column_letter].width = min(max(maks + 2, 12), 48)
    wb.save(CIKTI_DIR / "satir_kaymasi_raporu.xlsx")

    print("\n=== C1 Satır Kayması Raporu ===")
    print(rapor_df.to_string())


if __name__ == "__main__":
    main()
