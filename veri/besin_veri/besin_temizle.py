"""
USDA FoodData Central (SR Legacy + Foundation Foods) ve Almanya BLS 4.0 verisini
temel besin gruplarına ayrılmış, 29 besin ögeli tek bir temiz tabloya çevirir.

Kullanım:
    python besin_temizle.py --sr ham/sr_legacy --foundation ham/foundation \
                            --bls ham/bls/BLS_4_0_2025_DE/BLS_4_0_Daten_2025_DE.xlsx --cikti cikti

USDA klasörlerinde: food.csv, food_nutrient.csv, nutrient.csv
Foundation ve BLS opsiyoneldir.

Çıktılar (cikti klasörü):
    temel_besinler.csv   -> her satır bir besin, 100 g yenilebilir kısım başına değerler
    grup_ozeti.csv       -> kaynak/grup/alt grup başına kayıt sayısı
    eksik_degerler.csv   -> kaynak başına her besin ögesinin boş olma oranı
    atilanlar.csv        -> neden atıldığıyla birlikte dışarıda kalan kayıtlar
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

import pandas as pd

KOK = Path(__file__).resolve().parent
CONFIG = KOK / "config"
TEMEL_DEGERLER = ["enerji_kcal", "protein_g", "yag_g", "karbonhidrat_g", "sodyum_mg"]


# ---------------------------------------------------------------- ayarlar
def ayarlari_yukle():
    gruplar = json.loads((CONFIG / "gruplar.json").read_text(encoding="utf-8"))
    ogeler = json.loads((CONFIG / "besin_ogeleri.json").read_text(encoding="utf-8"))
    return gruplar, ogeler


def istisna_dahil_yukle(yol: Path | None = None) -> dict[str, str]:
    """config/istisna_dahil.txt: 'kaynak:kaynak_id | grup_kodu' beyaz listesi."""
    p = yol or (CONFIG / "istisna_dahil.txt")
    sonuc: dict[str, str] = {}
    if not p.exists():
        return sonuc
    for satir in p.read_text(encoding="utf-8").splitlines():
        s = satir.split("#", 1)[0].strip()
        if not s:
            continue
        parcalar = [x.strip() for x in s.split("|")]
        kid = parcalar[0]
        grup = parcalar[1] if len(parcalar) > 1 and parcalar[1] else "TAHIL"
        sonuc[kid] = grup
    return sonuc


def _kelime_deseni(kelimeler):
    """Kelime başı eşleşmesi: 'lentil' -> 'lentils' yakalanır, 'licorice' içindeki 'rice' yakalanmaz."""
    if not kelimeler:
        return None
    return re.compile(r"\b(?:" + "|".join(re.escape(k.lower()) for k in kelimeler) + r")")


# ---------------------------------------------------------------- sınıflama
class Siniflayici:
    _BUYUK = re.compile(r"\b[A-Z][A-Z'&\-]{2,}\b")

    def __init__(self, gruplar_cfg: dict, istisna_dahil: dict[str, str] | None = None):
        self.istisna_dahil = istisna_dahil if istisna_dahil is not None else istisna_dahil_yukle()
        self.haric_kat = {int(k) for k in gruplar_cfg["dahil_degil_usda_kategoriler"]}
        kur = gruplar_cfg["durum_kurallari"]
        self.pismis = _kelime_deseni(kur["pismis_anahtar"])
        self.atilacak = _kelime_deseni(kur["atilacak_anahtar"])
        self.marka_haric = set(kur.get("marka_haric_kelimeler", []))

        self.gruplar: dict[str, dict] = {}
        self.kat_grup: dict[int, dict] = {}
        self.kosullu: dict[int, tuple[dict, re.Pattern]] = {}
        self.alt_index: dict[str, tuple[dict, dict]] = {}

        for g in gruplar_cfg["gruplar"]:
            self.gruplar[g["kod"]] = g
            for k in g.get("usda_kategoriler", []):
                if k in self.kat_grup:
                    raise ValueError(f"USDA kategori {k} iki gruba atanmış")
                self.kat_grup[k] = g
            for k, kel in g.get("kosullu_kategoriler", {}).items():
                self.kosullu[int(k)] = (g, _kelime_deseni(kel))
            for a in g["alt_gruplar"]:
                a["_desen"] = _kelime_deseni(a.get("anahtar_kelime"))
                a["_haric"] = _kelime_deseni(a.get("haric"))
                self.alt_index[a["kod"]] = (g, a)
        for g in gruplar_cfg["gruplar"]:
            for a in g["alt_gruplar"]:
                if a.get("yonlendir") and a["yonlendir"] not in self.alt_index:
                    raise ValueError(f"{a['kod']} bilinmeyen alt gruba yönlendiriyor: {a['yonlendir']}")

        # BLS harf kuralları
        self.bls_kurallar = {}
        for harf, kural in gruplar_cfg.get("bls_harf_kurallari", {}).items():
            if harf.startswith("_"):
                continue
            liste = [(_kelime_deseni(k["kelime"]), k["hedef"]) for k in kural.get("kurallar", [])]
            for _, hedef in liste + [(None, kural["varsayilan"])]:
                if hedef != "AT" and hedef not in self.alt_index and hedef not in self.gruplar:
                    raise ValueError(f"BLS {harf}: bilinmeyen hedef {hedef}")
            self.bls_kurallar[harf] = (liste, kural["varsayilan"])

    # ---- ortak
    def _markali(self, aciklama: str) -> bool:
        return any(k.strip("'-") not in self.marka_haric for k in self._BUYUK.findall(aciklama))

    def _sonuc(self, grup, alt, aciklama):
        if alt.get("yonlendir"):
            grup, alt = self.alt_index[alt["yonlendir"]]
        markali = self._markali(aciklama)
        return {
            "grup": grup["kod"],
            "grup_ad": grup["ad"],
            "alt_grup": alt["kod"],
            "alt_grup_ad": alt["ad"],
            "gizli": bool(alt.get("varsayilan_gizli", False)) or markali,
            "markali": markali,
            "durum": "pismis" if self.pismis.search(aciklama.lower()) else "cig",
        }

    @staticmethod
    def _alt_sec(grup, a, kategori):
        for alt in grup["alt_gruplar"]:
            d = alt["_desen"]
            if d and d.search(a) and not (alt["_haric"] and alt["_haric"].search(a)):
                return alt
        for alt in grup["alt_gruplar"]:
            if kategori is not None and kategori in alt.get("usda_kategoriler", []):
                return alt
        for alt in grup["alt_gruplar"]:
            if alt.get("varsayilan"):
                return alt
        return None

    def istisna_sonuc(self, tam_id: str, aciklama: str) -> dict | None:
        grup_kod = self.istisna_dahil.get(tam_id)
        if not grup_kod or grup_kod not in self.gruplar:
            return None
        grup = self.gruplar[grup_kod]
        alt = self._alt_sec(grup, aciklama.lower(), None)
        if alt is None:
            alt = grup["alt_gruplar"][0]
        return self._sonuc(grup, alt, aciklama)

    # ---- USDA
    def sinifla(self, aciklama: str, kategori, tam_id: str | None = None) -> dict:
        """USDA kaydı. Döner: {'atildi': neden} ya da grup bilgisi."""
        if tam_id:
            ist = self.istisna_sonuc(tam_id, aciklama)
            if ist is not None:
                return ist
        a = aciklama.lower()
        if pd.isna(kategori):
            return {"atildi": "kategori yok"}
        kategori = int(kategori)
        if kategori in self.haric_kat:
            return {"atildi": f"hariç kategori {kategori}"}
        if self.atilacak and self.atilacak.search(a):
            return {"atildi": "atılacak anahtar kelime"}

        if kategori in self.kat_grup:
            grup = self.kat_grup[kategori]
        elif kategori in self.kosullu:
            grup, desen = self.kosullu[kategori]
            if not desen.search(a):
                return {"atildi": f"koşullu kategori {kategori}, eşleşme yok"}
        else:
            return {"atildi": f"tanımsız kategori {kategori}"}

        alt = self._alt_sec(grup, a, kategori)
        if alt is None:
            return {"atildi": f"{grup['kod']}: alt grup bulunamadı"}
        return self._sonuc(grup, alt, aciklama)

    # ---- BLS
    def sinifla_bls(self, kod: str, ad_en: str) -> dict:
        ist = self.istisna_sonuc(f"BLS_4_0:{kod}", ad_en)
        if ist is not None:
            return ist
        a = ad_en.lower()
        harf = kod[:1]
        if harf not in self.bls_kurallar:
            return {"atildi": f"tanımsız BLS harfi {harf}"}
        if self.atilacak and self.atilacak.search(a):
            return {"atildi": "atılacak anahtar kelime"}
        liste, varsayilan = self.bls_kurallar[harf]
        hedef = next((h for d, h in liste if d.search(a)), varsayilan)
        if hedef == "AT":
            return {"atildi": f"BLS {harf} kuralı"}
        if hedef in self.alt_index:
            grup, alt = self.alt_index[hedef]
        else:
            grup = self.gruplar[hedef]
            alt = self._alt_sec(grup, a, None)
            if alt is None:
                return {"atildi": f"{grup['kod']}: alt grup bulunamadı"}
        return self._sonuc(grup, alt, ad_en)


# ---------------------------------------------------------------- birimler
def carpan(kaynak_birim: str, hedef_birim: str, donusumler: dict) -> float | None:
    anahtar = f"{kaynak_birim}->{hedef_birim}"
    if anahtar in donusumler:
        return donusumler[anahtar]
    if kaynak_birim.lower() == hedef_birim.lower():
        return 1.0
    return None  # bilinmeyen dönüşüm (ör. IU) -> değer kullanılmaz


# ---------------------------------------------------------------- USDA
def usda_oku(klasor: Path, veri_tipi: str):
    food = pd.read_csv(klasor / "food.csv", usecols=["fdc_id", "data_type", "description", "food_category_id"])
    food = food[food["data_type"] == veri_tipi]
    fn = pd.read_csv(klasor / "food_nutrient.csv", usecols=["fdc_id", "nutrient_id", "amount"])
    fn = fn[fn["fdc_id"].isin(food["fdc_id"])]
    nut = pd.read_csv(klasor / "nutrient.csv", usecols=["id", "name", "unit_name"])
    return food, fn, nut


def usda_degerler(fn: pd.DataFrame, nut: pd.DataFrame, ogeler_cfg: dict) -> tuple[pd.DataFrame, list[str]]:
    birim = dict(zip(nut["id"], nut["unit_name"]))
    donusum = ogeler_cfg["birim_donusumleri"]
    uyarilar = []
    pivot = fn.pivot_table(index="fdc_id", columns="nutrient_id", values="amount", aggfunc="first")
    sonuc = pd.DataFrame(index=pivot.index)
    for oge in ogeler_cfg["ogeler"]:
        deger = pd.Series(float("nan"), index=pivot.index)
        for usda_id in oge["usda"]:  # tercih sırasına göre ilk dolu değer
            if usda_id not in pivot.columns:
                continue
            c = carpan(str(birim.get(usda_id, "")), oge["birim"], donusum)
            if c is None:
                uyarilar.append(f"{oge['kod']}: USDA {usda_id} birimi '{birim.get(usda_id)}' dönüştürülemedi")
                continue
            deger = deger.fillna(pivot[usda_id] * c)
        sonuc[oge["kod"]] = deger

    # USDA karbonhidratı 'farktan' hesaplanır ve lifi içerir -> kullanılabilir karbonhidrata çevir
    lif_var = sonuc["lif_g"].notna() & sonuc["karbonhidrat_g"].notna()
    sonuc.loc[lif_var, "karbonhidrat_g"] = (sonuc.loc[lif_var, "karbonhidrat_g"] - sonuc.loc[lif_var, "lif_g"]).clip(lower=0)
    sonuc["karbonhidrat_yontemi"] = "farktan, lif dahil"
    sonuc.loc[lif_var, "karbonhidrat_yontemi"] = "kullanılabilir (farktan - lif)"
    sonuc.loc[sonuc["karbonhidrat_g"].isna(), "karbonhidrat_yontemi"] = ""
    sonuc["veri_kokeni"] = ""
    return sonuc, uyarilar


def usda_isle(klasor, veri_tipi, kaynak_ad, sin, ogeler_cfg):
    food, fn, nut = usda_oku(klasor, veri_tipi)
    degerler, uyari = usda_degerler(fn, nut, ogeler_cfg)
    tutulan, atilan = [], []
    for r in food.itertuples(index=False):
        s = sin.sinifla(str(r.description), r.food_category_id, tam_id=f"{kaynak_ad}:{r.fdc_id}")
        if "atildi" in s:
            atilan.append({"kaynak": kaynak_ad, "kaynak_id": r.fdc_id, "ad_en": r.description, "neden": s["atildi"]})
            continue
        satir = {"kaynak": kaynak_ad, "kaynak_id": r.fdc_id, "ad_en": r.description, "ad_de": "", "ad_tr": "", **s}
        if r.fdc_id in degerler.index:
            satir.update(degerler.loc[r.fdc_id].to_dict())
        tutulan.append(satir)
    return tutulan, atilan, [f"[{kaynak_ad}] {u}" for u in uyari]


# ---------------------------------------------------------------- BLS
_BLS_BASLIK = re.compile(r"^(\S+)\s.*\[(.+?)/100g\]$")


def bls_oku(yol: Path) -> pd.DataFrame:
    # keep_default_na=False şart: sodyum kodu 'NA' pandas'ta boş sanılıyor
    return pd.read_excel(yol, sheet_name=0, dtype=str, keep_default_na=False, na_values=[""])


def bls_sayi(seri: pd.Series, ozel: dict) -> pd.Series:
    s = seri.str.strip()
    s = s.mask(s.isin(ozel["bos"]))
    s = s.mask(s.isin(ozel["sifir"]), "0")
    return pd.to_numeric(s, errors="coerce")


def bls_isle(yol: Path, sin, ogeler_cfg, df: pd.DataFrame | None = None):
    df = bls_oku(yol) if df is None else df
    donusum = ogeler_cfg["birim_donusumleri"]
    ozel = ogeler_cfg["bls_ozel_degerler"]
    koken_tr = ogeler_cfg["bls_veri_kaynagi_tr"]
    uyarilar = []

    sutun = {}  # BLS kodu -> (değer sütunu, birim, köken sütunu)
    for c in df.columns:
        m = _BLS_BASLIK.match(c)
        if m:
            sutun[m.group(1)] = (c, m.group(2), f"{m.group(1)} Datenherkunft")

    degerler = pd.DataFrame(index=df.index)
    for oge in ogeler_cfg["ogeler"]:
        deger = pd.Series(float("nan"), index=df.index)
        for kod in oge.get("bls", []):
            if kod not in sutun:
                uyarilar.append(f"{oge['kod']}: BLS sütunu {kod} bulunamadı")
                continue
            c, birim, _ = sutun[kod]
            k = carpan(birim, oge["birim"], donusum)
            if k is None:
                uyarilar.append(f"{oge['kod']}: BLS {kod} birimi '{birim}' dönüştürülemedi")
                continue
            deger = deger.fillna(bls_sayi(df[c], ozel) * k)
        degerler[oge["kod"]] = deger
    degerler["karbonhidrat_yontemi"] = "kullanılabilir"
    degerler.loc[degerler["karbonhidrat_g"].isna(), "karbonhidrat_yontemi"] = ""
    koken_sutun = sutun.get("PROT625", (None, None, None))[2]
    degerler["veri_kokeni"] = (df[koken_sutun].map(koken_tr).fillna(df[koken_sutun])
                               if koken_sutun in df else "")

    tutulan, atilan = [], []
    for i, r in df.iterrows():
        kod, ad_en, ad_de = r["BLS Code"], str(r["Food name"]), str(r["Lebensmittelbezeichnung"])
        s = sin.sinifla_bls(kod, ad_en)
        if "atildi" in s:
            atilan.append({"kaynak": "BLS_4_0", "kaynak_id": kod, "ad_en": ad_en, "neden": s["atildi"]})
            continue
        tutulan.append({"kaynak": "BLS_4_0", "kaynak_id": kod, "ad_en": ad_en, "ad_de": ad_de, "ad_tr": "",
                        **s, **degerler.loc[i].to_dict()})
    return tutulan, atilan, [f"[BLS_4_0] {u}" for u in uyarilar]


# ---------------------------------------------------------------- birleştirme
def isle(usda_paketler: list[tuple[Path, str, str]], cikti: Path, bls_yol: Path | None = None,
         bls_df: pd.DataFrame | None = None):
    gruplar_cfg, ogeler_cfg = ayarlari_yukle()
    sin = Siniflayici(gruplar_cfg)
    tutulan, atilan, uyarilar = [], [], []

    for klasor, veri_tipi, kaynak_ad in usda_paketler:
        t, a, u = usda_isle(klasor, veri_tipi, kaynak_ad, sin, ogeler_cfg)
        tutulan += t; atilan += a; uyarilar += u
    if bls_yol is not None or bls_df is not None:
        t, a, u = bls_isle(bls_yol, sin, ogeler_cfg, bls_df)
        tutulan += t; atilan += a; uyarilar += u

    oge_kodlari = [o["kod"] for o in ogeler_cfg["ogeler"]]
    df = pd.DataFrame(tutulan)
    for k in oge_kodlari + ["karbonhidrat_yontemi", "veri_kokeni"]:
        if k not in df:
            df[k] = float("nan") if k in oge_kodlari else ""
    sutunlar = ["kaynak", "kaynak_id", "ad_en", "ad_de", "ad_tr", "grup", "grup_ad", "alt_grup", "alt_grup_ad",
                "durum", "gizli", "markali", "veri_kokeni", "karbonhidrat_yontemi"] + oge_kodlari
    df = df[sutunlar]
    df[oge_kodlari] = df[oge_kodlari].astype(float).round(3)
    # Hiçbir temel değeri olmayan kayıt işe yaramaz. Tuz gibi enerjisiz ama sodyumlu kayıtlar kalır.
    df = df[df[TEMEL_DEGERLER].notna().any(axis=1)]
    df = df.sort_values(["grup", "alt_grup", "durum", "ad_en", "kaynak"]).reset_index(drop=True)

    cikti.mkdir(parents=True, exist_ok=True)
    df.to_csv(cikti / "temel_besinler.csv", index=False, encoding="utf-8-sig")
    (df.groupby(["kaynak", "grup_ad", "alt_grup_ad", "durum"]).size().rename("kayit").reset_index()
       .to_csv(cikti / "grup_ozeti.csv", index=False, encoding="utf-8-sig"))
    eksik = (df.groupby("kaynak")[oge_kodlari].agg(lambda s: s.isna().mean() * 100).round(1).T)
    eksik.index.name = "besin_ogesi"
    eksik.to_csv(cikti / "eksik_degerler.csv", encoding="utf-8-sig")
    pd.DataFrame(atilan).to_csv(cikti / "atilanlar.csv", index=False, encoding="utf-8-sig")

    print(f"Tutulan: {len(df)}  |  Atılan: {len(atilan)}")
    print(df.groupby(["grup_ad", "kaynak"]).size().unstack(fill_value=0).to_string())
    for u in sorted(set(uyarilar)):
        print("UYARI:", u, file=sys.stderr)
    return df


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--sr", type=Path, required=True, help="USDA SR Legacy CSV klasörü")
    p.add_argument("--foundation", type=Path, help="USDA Foundation Foods CSV klasörü")
    p.add_argument("--bls", type=Path, help="BLS_4_0_Daten_2025_DE.xlsx yolu")
    p.add_argument("--cikti", type=Path, default=KOK / "cikti")
    a = p.parse_args()
    paketler = [(a.sr, "sr_legacy_food", "USDA_SR")]
    if a.foundation:
        paketler.append((a.foundation, "foundation_food", "USDA_FOUNDATION"))
    isle(paketler, a.cikti, a.bls)


if __name__ == "__main__":
    main()
