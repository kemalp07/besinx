import { useCallback, useEffect, useMemo, useRef, useState } from 'react';
import {
  grupEnerjiPayi,
  gunToplami,
  makroYuzdeleri,
  uyarilar,
  type Besin,
  type GrupKodu,
  type Gun,
  type KaynakKodu,
  type Kurallar,
  type PisirmeYontemi,
  type Yemek,
} from './hesap';
import { besinVerisiniYukle, type YukluBesinVerisi } from './veri/besinVerisi';
import { besinOlculeri } from './veri/olculer';
import { ORNEK_DANISAN, ORNEK_KURALLAR, ornekGunOlustur } from './veri/ornekGun';
import { rotaCoz, type Rota } from './veri/yonlendirme';
import { BesinArama } from './bilesenler/BesinArama';
import { BesinSayfasi } from './bilesenler/BesinSayfasi';
import { OgunListesi } from './bilesenler/OgunListesi';
import { SagPanel } from './bilesenler/SagPanel';
import { UstBaslik, type KuralEtkinlik } from './bilesenler/UstBaslik';
import { UstCubuk } from './bilesenler/UstCubuk';
import { VeritabaniListe } from './bilesenler/VeritabaniListe';
import { YemekSayfasi } from './bilesenler/YemekSayfasi';
import { KaynaklarSayfasi } from './bilesenler/KaynaklarSayfasi';
import stiller from './App.module.css';

interface GeriAlBildirimi {
  readonly mesaj: string;
  readonly oncekiGun: Gun;
}

const DEPO_ANAHTAR = 'diyet_v1_gun';

function baslangicGunuYukle(): Gun {
  try {
    const kayitli = window.localStorage.getItem(DEPO_ANAHTAR);
    if (kayitli) {
      const cozulmus = JSON.parse(kayitli) as Gun;
      if (cozulmus && Array.isArray(cozulmus.ogunler)) {
        return cozulmus;
      }
    }
  } catch {
    // yerel depolama erişilemiyorsa örnek günle başla
  }
  return ornekGunOlustur();
}

export function App() {
  const [rota, setRota] = useState<Rota>(() => rotaCoz(window.location.hash));
  const [veri, setVeri] = useState<YukluBesinVerisi | null>(null);
  const [hata, setHata] = useState<string | null>(null);

  useEffect(() => {
    function hashDegisti() {
      setRota(rotaCoz(window.location.hash));
    }
    window.addEventListener('hashchange', hashDegisti);
    return () => window.removeEventListener('hashchange', hashDegisti);
  }, []);

  const [gun, setGun] = useState<Gun>(baslangicGunuYukle);
  const [, setGecmis] = useState<Gun[]>([]);
  const [aktifOgunId, setAktifOgunId] = useState<string>(() => {
    const ilk = baslangicGunuYukle().ogunler[0];
    return ilk ? ilk.id : '';
  });

  const [kuralEtkinlik, setKuralEtkinlik] = useState<KuralEtkinlik>({
    hedefKcal: true,
    sodyumUst: true,
    sevmez: true,
    notlar: Object.fromEntries((ORNEK_KURALLAR.notlar ?? []).map((n) => [n, true])),
  });

  const [acikSatirAnahtari, setAcikSatirAnahtari] = useState<string | null>(null);
  const [odaklanSatirAnahtari, setOdaklanSatirAnahtari] = useState<string | null>(null);
  const [vurguluGrup, setVurguluGrup] = useState<GrupKodu | null>(null);
  const [geriAl, setGeriAl] = useState<GeriAlBildirimi | null>(null);

  const aramaGirdiRef = useRef<HTMLInputElement | null>(null);
  const geriAlZamanlayiciRef = useRef<number | null>(null);
  const vurguZamanlayiciRef = useRef<number | null>(null);

  const grupVurgula = useCallback((grup: GrupKodu) => {
    if (vurguZamanlayiciRef.current !== null) {
      window.clearTimeout(vurguZamanlayiciRef.current);
    }
    setVurguluGrup(grup);
    vurguZamanlayiciRef.current = window.setTimeout(() => {
      setVurguluGrup(null);
      vurguZamanlayiciRef.current = null;
    }, 2000);
  }, []);

  useEffect(() => {
    return () => {
      if (vurguZamanlayiciRef.current !== null) {
        window.clearTimeout(vurguZamanlayiciRef.current);
      }
    };
  }, []);

  useEffect(() => {
    let iptal = false;
    besinVerisiniYukle()
      .then((sonuc) => {
        if (!iptal) setVeri(sonuc);
      })
      .catch((err: unknown) => {
        if (!iptal) {
          setHata(err instanceof Error ? err.message : 'Veri yüklenemedi');
        }
      });
    return () => {
      iptal = true;
    };
  }, []);

  useEffect(() => {
    try {
      window.localStorage.setItem(DEPO_ANAHTAR, JSON.stringify(gun));
    } catch {
      // yoksay
    }
  }, [gun]);

  const geriAlGoster = useCallback((mesaj: string, oncekiGun: Gun) => {
    if (geriAlZamanlayiciRef.current !== null) {
      window.clearTimeout(geriAlZamanlayiciRef.current);
    }
    setGeriAl({ mesaj, oncekiGun });
    geriAlZamanlayiciRef.current = window.setTimeout(() => {
      setGeriAl(null);
      geriAlZamanlayiciRef.current = null;
    }, 5000);
  }, []);

  const gunGuncelle = useCallback(
    (donustur: (mevcut: Gun) => Gun, geriAlMesaji?: string) => {
      setGun((mevcut) => {
        const yeni = donustur(mevcut);
        setGecmis((g) => [...g.slice(-29), mevcut]);
        if (geriAlMesaji) {
          geriAlGoster(geriAlMesaji, mevcut);
        }
        return yeni;
      });
    },
    [geriAlGoster],
  );

  const sonIslemiGeriAl = useCallback(() => {
    setGecmis((g) => {
      if (g.length === 0) return g;
      const onceki = g[g.length - 1];
      setGun(onceki);
      setGeriAl(null);
      return g.slice(0, -1);
    });
  }, []);

  useEffect(() => {
    function tusDinle(e: KeyboardEvent) {
      const hedef = e.target as HTMLElement | null;
      const girdiIcinde =
        hedef?.tagName === 'INPUT' || hedef?.tagName === 'TEXTAREA';
      if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 'z' && !e.shiftKey && !girdiIcinde) {
        e.preventDefault();
        sonIslemiGeriAl();
      }
    }
    window.addEventListener('keydown', tusDinle);
    return () => window.removeEventListener('keydown', tusDinle);
  }, [sonIslemiGeriAl]);

  const etkinKurallar: Kurallar = useMemo(
    () => ({
      hedefKcal: kuralEtkinlik.hedefKcal ? ORNEK_KURALLAR.hedefKcal : undefined,
      sodyumUst: kuralEtkinlik.sodyumUst ? ORNEK_KURALLAR.sodyumUst : undefined,
      sevmez: kuralEtkinlik.sevmez ? ORNEK_KURALLAR.sevmez : [],
      notlar: (ORNEK_KURALLAR.notlar ?? []).filter((n) => kuralEtkinlik.notlar[n] ?? true),
    }),
    [kuralEtkinlik],
  );

  const aktifOgun = useMemo(() => {
    return gun.ogunler.find((o) => o.id === aktifOgunId) ?? gun.ogunler[0] ?? null;
  }, [gun.ogunler, aktifOgunId]);

  const gunOzeti = useMemo(() => {
    if (!veri) return null;
    const t = gunToplami(gun, veri.harita, veri.yemekHaritasi);
    const m = makroYuzdeleri(t);
    const p = grupEnerjiPayi(gun, veri.harita, veri.yemekHaritasi);
    const u = uyarilar(gun, etkinKurallar, veri.harita, veri.yemekHaritasi);

    const kaynakSet = new Set<KaynakKodu>();
    for (const ogun of gun.ogunler) {
      for (const kalem of ogun.kalemler) {
        if (kalem.tur === 'yemek') {
          const y = veri.yemekHaritasi.get(kalem.besinId);
          if (y) {
            for (const malz of y.malzemeler) {
              const b = malz.besin_id ? veri.harita.get(malz.besin_id) : undefined;
              if (b) kaynakSet.add(b.kaynak);
            }
          }
        } else {
          const b = veri.harita.get(kalem.besinId);
          if (b) kaynakSet.add(b.kaynak);
        }
      }
    }
    const kaynakSirasi: KaynakKodu[] = ['BLS_4_0', 'USDA_FOUNDATION', 'USDA_SR', 'TR_LITERATUR'];
    const kaynaklar = kaynakSirasi.filter((k) => kaynakSet.has(k));

    return { toplam: t, makrolar: m, paylar: p, uyarilar: u, kaynaklar };
  }, [veri, gun, etkinKurallar]);

  function kuralDegistir(anahtar: 'hedefKcal' | 'sodyumUst' | 'sevmez' | `not:${string}`) {
    setKuralEtkinlik((onceki) => {
      if (anahtar === 'hedefKcal') return { ...onceki, hedefKcal: !onceki.hedefKcal };
      if (anahtar === 'sodyumUst') return { ...onceki, sodyumUst: !onceki.sodyumUst };
      if (anahtar === 'sevmez') return { ...onceki, sevmez: !onceki.sevmez };
      const notAdi = anahtar.slice(4);
      return {
        ...onceki,
        notlar: { ...onceki.notlar, [notAdi]: !(onceki.notlar[notAdi] ?? true) },
      };
    });
  }

  function besinEkle(besin: Besin, gram = 100) {
    const hedefId = aktifOgun?.id;
    if (!hedefId) {
      const yeniId = `ogun_${Date.now()}`;
      gunGuncelle((mevcut) => ({
        ogunler: [
          ...mevcut.ogunler,
          { id: yeniId, ad: 'Öğün', kalemler: [{ besinId: besin.id, gram }] },
        ],
      }));
      setAktifOgunId(yeniId);
      setOdaklanSatirAnahtari(`${yeniId}:0`);
      return;
    }

    const hedefOgun = gun.ogunler.find((o) => o.id === hedefId);
    const yeniIndeks = hedefOgun ? hedefOgun.kalemler.length : 0;

    gunGuncelle((mevcut) => ({
      ogunler: mevcut.ogunler.map((o) =>
        o.id === hedefId
          ? { ...o, kalemler: [...o.kalemler, { besinId: besin.id, gram }] }
          : o,
      ),
    }));
    setOdaklanSatirAnahtari(`${hedefId}:${yeniIndeks}`);
  }

  function veritabanindanDiyeteEkle(besin: Besin, gram: number) {
    besinEkle(besin, gram);
    window.location.hash = '#/diyet';
  }

  function yemekEkle(
    yemek: Yemek,
    porsiyon = 1,
    pisirmeYontemi?: PisirmeYontemi,
    elleYagGram?: number,
  ) {
    const yeniKalem = {
      tur: 'yemek' as const,
      besinId: yemek.id,
      gram: yemek.porsiyon.cig_g * porsiyon,
      porsiyon,
      pisirmeYontemi:
        pisirmeYontemi ?? (yemek.pisirme_tipi === 'kizartma' ? 'kizartma' : 'firin'),
      elleYagGram,
    };
    const hedefId = aktifOgun?.id;
    if (!hedefId) {
      const yeniId = `ogun_${Date.now()}`;
      gunGuncelle((mevcut) => ({
        ogunler: [...mevcut.ogunler, { id: yeniId, ad: 'Öğün', kalemler: [yeniKalem] }],
      }));
      setAktifOgunId(yeniId);
      setAcikSatirAnahtari(`${yeniId}:0`);
      return;
    }

    const hedefOgun = gun.ogunler.find((o) => o.id === hedefId);
    const yeniIndeks = hedefOgun ? hedefOgun.kalemler.length : 0;

    gunGuncelle((mevcut) => ({
      ogunler: mevcut.ogunler.map((o) =>
        o.id === hedefId ? { ...o, kalemler: [...o.kalemler, yeniKalem] } : o,
      ),
    }));
    setAcikSatirAnahtari(`${hedefId}:${yeniIndeks}`);
  }

  function veritabanindanDiyeteYemekEkle(
    yemek: Yemek,
    porsiyon: number,
    pisirmeYontemi?: PisirmeYontemi,
    elleYagGram?: number,
  ) {
    yemekEkle(yemek, porsiyon, pisirmeYontemi, elleYagGram);
    window.location.hash = '#/diyet';
  }

  function kalemPorsiyonDegistir(ogunId: string, kalemIndeks: number, porsiyon: number) {
    setGun((mevcut) => ({
      ogunler: mevcut.ogunler.map((o) =>
        o.id === ogunId
          ? {
              ...o,
              kalemler: o.kalemler.map((k, i) => {
                if (i !== kalemIndeks) return k;
                const y = veri?.yemekHaritasi.get(k.besinId);
                return {
                  ...k,
                  porsiyon,
                  gram: y ? y.porsiyon.cig_g * porsiyon : k.gram,
                };
              }),
            }
          : o,
      ),
    }));
  }

  function kalemYontemDegistir(
    ogunId: string,
    kalemIndeks: number,
    pisirmeYontemi: PisirmeYontemi,
    elleYagGram?: number,
  ) {
    setGun((mevcut) => ({
      ogunler: mevcut.ogunler.map((o) =>
        o.id === ogunId
          ? {
              ...o,
              kalemler: o.kalemler.map((k, i) =>
                i === kalemIndeks ? { ...k, pisirmeYontemi, elleYagGram } : k,
              ),
            }
          : o,
      ),
    }));
  }

  function ogunEkle(ad: string) {
    const yeniId = `ogun_${Date.now()}`;
    gunGuncelle((mevcut) => ({
      ogunler: [...mevcut.ogunler, { id: yeniId, ad, kalemler: [] }],
    }));
    setAktifOgunId(yeniId);
  }

  function ogunYenidenAdlandir(ogunId: string, yeniAd: string) {
    gunGuncelle((mevcut) => ({
      ogunler: mevcut.ogunler.map((o) => (o.id === ogunId ? { ...o, ad: yeniAd } : o)),
    }));
  }

  function ogunSil(ogunId: string) {
    const silinen = gun.ogunler.find((o) => o.id === ogunId);
    gunGuncelle(
      (mevcut) => ({
        ogunler: mevcut.ogunler.filter((o) => o.id !== ogunId),
      }),
      silinen ? `"${silinen.ad}" silindi` : 'Öğün silindi',
    );
    if (aktifOgunId === ogunId) {
      const kalan = gun.ogunler.find((o) => o.id !== ogunId);
      setAktifOgunId(kalan ? kalan.id : '');
    }
  }

  function ogunSirala(kaynakIndeks: number, hedefIndeks: number) {
    gunGuncelle((mevcut) => {
      const kopya = [...mevcut.ogunler];
      const [tasinan] = kopya.splice(kaynakIndeks, 1);
      kopya.splice(hedefIndeks, 0, tasinan);
      return { ogunler: kopya };
    });
  }

  function kalemGramDegistir(ogunId: string, kalemIndeks: number, gram: number) {
    setGun((mevcut) => ({
      ogunler: mevcut.ogunler.map((o) =>
        o.id === ogunId
          ? {
              ...o,
              kalemler: o.kalemler.map((k, i) =>
                i === kalemIndeks ? { ...k, gram } : k,
              ),
            }
          : o,
      ),
    }));
  }

  function kalemDegistir(ogunId: string, kalemIndeks: number, yeniBesinId: string) {
    gunGuncelle((mevcut) => ({
      ogunler: mevcut.ogunler.map((o) =>
        o.id === ogunId
          ? {
              ...o,
              kalemler: o.kalemler.map((k, i) =>
                i === kalemIndeks ? { ...k, besinId: yeniBesinId } : k,
              ),
            }
          : o,
      ),
    }));
  }

  function kalemSil(ogunId: string, kalemIndeks: number) {
    const ogun = gun.ogunler.find((o) => o.id === ogunId);
    const kalem = ogun?.kalemler[kalemIndeks];
    const besinAdi =
      kalem && veri
        ? kalem.tur === 'yemek'
          ? veri.yemekHaritasi.get(kalem.besinId)?.ad
          : veri.harita.get(kalem.besinId)?.ad_tr
        : undefined;

    gunGuncelle(
      (mevcut) => ({
        ogunler: mevcut.ogunler.map((o) =>
          o.id === ogunId
            ? { ...o, kalemler: o.kalemler.filter((_, i) => i !== kalemIndeks) }
            : o,
        ),
      }),
      besinAdi ? `"${besinAdi}" silindi` : 'Besin silindi',
    );
    setAcikSatirAnahtari(null);
  }

  if (hata) {
    return <main className={stiller.hata}>{hata}</main>;
  }

  if (!veri || !gunOzeti) {
    return null;
  }

  if (rota.bolum === 'kaynaklar') {
    return (
      <div className={stiller.sayfa}>
        <UstCubuk aktifBolum="kaynaklar" />
        <KaynaklarSayfasi veri={veri.kaynaklar} secili={rota.secili} />
      </div>
    );
  }

  if (rota.bolum === 'veritabani') {
    const seciliBesin =
      rota.sayfa === 'besin' ? veri.harita.get(rota.besinId) ?? null : null;
    const seciliYemek =
      rota.sayfa === 'yemek' ? veri.yemekHaritasi.get(rota.yemekId) ?? null : null;

    return (
      <div className={stiller.sayfa}>
        <UstCubuk aktifBolum="veritabani" />
        {rota.sayfa === 'besin' ? (
          seciliBesin ? (
            <BesinSayfasi
              besin={seciliBesin}
              tumBesinler={veri.veri.besinler}
              miktarParam={rota.miktarParam}
              olculer={besinOlculeri(seciliBesin.id, veri.olculer)}
              onDiyeteEkle={veritabanindanDiyeteEkle}
            />
          ) : (
            <main>
              <a href="#/veritabani">← Veritabanı</a>
              <p>Besin bulunamadı.</p>
            </main>
          )
        ) : rota.sayfa === 'yemek' ? (
          seciliYemek ? (
            <YemekSayfasi
              yemek={seciliYemek}
              kaynaklar={veri.kaynaklar}
              besinHaritasi={veri.harita}
              miktarParam={rota.miktarParam}
              onDiyeteYemekEkle={veritabanindanDiyeteYemekEkle}
            />
          ) : (
            <main>
              <a href="#/veritabani">← Veritabanı</a>
              <p>Yemek bulunamadı.</p>
            </main>
          )
        ) : (
          <VeritabaniListe
            besinler={veri.veri.besinler}
            yemekler={veri.yemekler}
            besinHaritasi={veri.harita}
            olcuVerisi={veri.olculer}
            onDiyeteEkle={veritabanindanDiyeteEkle}
            onDiyeteYemekEkle={veritabanindanDiyeteYemekEkle}
          />
        )}
      </div>
    );
  }

  return (
    <div className={stiller.sayfa}>
      <UstCubuk aktifBolum="diyet" />
      <UstBaslik
        baslik={ORNEK_DANISAN.baslik}
        kurallar={ORNEK_KURALLAR}
        etkinlik={kuralEtkinlik}
        onKuralDegistir={kuralDegistir}
      />

      <BesinArama
        besinler={veri.veri.besinler}
        yemekler={veri.yemekler}
        sevmez={etkinKurallar.sevmez ?? []}
        ogunler={gun.ogunler}
        aktifOgunId={aktifOgun?.id ?? ''}
        girdiRef={aramaGirdiRef}
        onAktifOgunSec={setAktifOgunId}
        onSec={besinEkle}
        onYemekSec={(y) => yemekEkle(y, 1)}
      />

      <main className={stiller.govde}>
        <OgunListesi
          ogunler={gun.ogunler}
          besinHaritasi={veri.harita}
          yemekHaritasi={veri.yemekHaritasi}
          tumBesinler={veri.veri.besinler}
          olcuVerisi={veri.olculer}
          sevmez={etkinKurallar.sevmez ?? []}
          acikSatirAnahtari={acikSatirAnahtari}
          odaklanSatirAnahtari={odaklanSatirAnahtari}
          vurguluGrup={vurguluGrup}
          onAktifOgunSec={setAktifOgunId}
          onOgunEkle={ogunEkle}
          onOgunYenidenAdlandir={ogunYenidenAdlandir}
          onOgunSil={ogunSil}
          onOgunSirala={ogunSirala}
          onBosOgunEkleTikla={(ogunId) => {
            setAktifOgunId(ogunId);
            aramaGirdiRef.current?.focus();
          }}
          onSatirAcKapa={(anahtar) =>
            setAcikSatirAnahtari((mevcut) => (mevcut === anahtar ? null : anahtar))
          }
          onKalemGramDegistir={kalemGramDegistir}
          onKalemPorsiyonDegistir={kalemPorsiyonDegistir}
          onKalemYontemDegistir={kalemYontemDegistir}
          onKalemDegistir={kalemDegistir}
          onKalemSil={kalemSil}
          onGramOdaklandi={() => setOdaklanSatirAnahtari(null)}
        />

        <div className={stiller.sagSutun}>
          <SagPanel
            toplam={gunOzeti.toplam}
            makrolar={gunOzeti.makrolar}
            grupPaylari={gunOzeti.paylar}
            gunUyarilari={gunOzeti.uyarilar}
            kurallar={etkinKurallar}
            kaynaklar={gunOzeti.kaynaklar}
            onGrupTikla={grupVurgula}
          />
        </div>
      </main>

      {geriAl && (
        <div className={stiller.geriAlCubugu} role="status">
          <span>{geriAl.mesaj}</span>
          <button
            type="button"
            className={stiller.geriAlDugme}
            onClick={() => {
              setGun(geriAl.oncekiGun);
              setGeriAl(null);
            }}
          >
            Geri al
          </button>
        </div>
      )}
    </div>
  );
}
