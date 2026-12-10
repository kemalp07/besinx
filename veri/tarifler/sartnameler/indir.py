"""sartname_listesi.csv'deki PDF'leri bu klasöre indirir.
Kullanım (bu klasörde):  python indir.py
- Var olan dosyayı tekrar indirmez.
- İnen dosyanın gerçekten PDF olduğunu kontrol eder.
- Sonunda hangi dosyaların inmediğini listeler (onları tarayıcıdan elle indir)."""
import csv, sys, time, urllib.request
from pathlib import Path

KLASOR = Path(__file__).resolve().parent
LISTE = KLASOR / "sartname_listesi.csv"
BASLIK = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131 Safari/537.36",
          "Accept": "application/pdf,*/*"}

def indir(url, hedef):
    istek = urllib.request.Request(url, headers=BASLIK)
    with urllib.request.urlopen(istek, timeout=90) as yanit:
        veri = yanit.read()
    if not veri.startswith(b"%PDF"):
        raise ValueError("gelen dosya PDF değil (sayfa ya da hata mesajı olabilir)")
    hedef.write_bytes(veri)
    return len(veri)

def main():
    satirlar = list(csv.DictReader(open(LISTE, encoding="utf-8-sig")))
    basarisiz = []
    for s in satirlar:
        if s["kullanim"].startswith("ALMA") or s["dosya_adi"].startswith("kizilay"):
            continue
        hedef = KLASOR / s["dosya_adi"]
        if hedef.exists() and hedef.stat().st_size > 0:
            print(f"[var]   {s['dosya_adi']}")
            continue
        try:
            boyut = indir(s["url"], hedef)
            print(f"[indi]  {s['dosya_adi']}  ({boyut/1e6:.1f} MB)")
        except Exception as e:
            print(f"[HATA]  {s['dosya_adi']}: {e}")
            basarisiz.append(s)
        time.sleep(1)
    if basarisiz:
        print("\nİnmeyenler (tarayıcıdan elle indir, bu adla kaydet):")
        for s in basarisiz:
            print(f"  {s['dosya_adi']}  <-  {s['url']}")
    else:
        print("\nHepsi indi.")

if __name__ == "__main__":
    main()
