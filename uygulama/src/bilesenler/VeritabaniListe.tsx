import { useEffect, useMemo, useRef, useState, type KeyboardEvent } from 'react';
import { toplam, yemekKalemleriCoz } from '../hesap';
import type { Besin, BesinHaritasi, GrupKodu, PisirmeYontemi, Yemek } from '../hesap/tipler';
import {
  GRUP_KISA_ADLARI,
  GRUP_SIRASI,
  KAYNAK_KISA,
  besinAra,
  grupCekirdekBesinleri,
  grupKisaltmaAra,
  turkceNormalize,
  yemekAra,
} from '../veri/arama';
import { besinDegerBicimle, miktarAyristir, miktarGosterimMetni } from '../veri/miktar';
import { besinOlculeri, olcuSozluguOlustur, type OlcuVerisi } from '../veri/olculer';
import { GRUP_ADLARI, GrupIsareti } from './GrupIsareti';
import { HizliBakisPaneli } from './HizliBakisPaneli';
import { YemekHizliBakisPaneli } from './YemekHizliBakisPaneli';
import stiller from './VeritabaniListe.module.css';

interface VeritabaniListeProps {
  readonly besinler: readonly Besin[];
  readonly yemekler: readonly Yemek[];
  readonly besinHaritasi: BesinHaritasi;
  readonly olcuVerisi?: OlcuVerisi;
  readonly onDiyeteEkle: (besin: Besin, gram: number) => void;
  readonly onDiyeteYemekEkle: (
    yemek: Yemek,
    porsiyon: number,
    pisirmeYontemi?: PisirmeYontemi,
    elleYagGram?: number,
  ) => void;
}

type ListeOgesi =
  | { readonly tur: 'besin'; readonly id: string; readonly besin: Besin }
  | {
      readonly tur: 'yemek';
      readonly id: string;
      readonly yemek: Yemek;
      readonly kcal: number;
      readonly protein: number;
      readonly yag: number;
      readonly kh: number;
    };

type SiralamaSutunu = 'varsayilan' | 'ad' | 'kcal' | 'protein' | 'yag' | 'kh' | 'kaynak';

const SAYFA_BOYUTU = 50;

export function VeritabaniListe({
  besinler,
  yemekler,
  besinHaritasi,
  olcuVerisi,
  onDiyeteEkle,
  onDiyeteYemekEkle,
}: VeritabaniListeProps) {
  const [sorgu, setSorgu] = useState('');
  const [seciliGrup, setSeciliGrup] = useState<GrupKodu | null>(null);
  const [kisaltmaIndeks, setKisaltmaIndeks] = useState(0);
  const [siralama, setSiralama] = useState<{ sutun: SiralamaSutunu; yon: 1 | -1 }>({
    sutun: 'varsayilan',
    yon: 1,
  });
  const [sayfa, setSayfa] = useState(1);

  const [acikBesinId, setAcikBesinId] = useState<string | null>(null);
  const acikOlculer = useMemo(
    () => (acikBesinId && olcuVerisi ? besinOlculeri(acikBesinId, olcuVerisi) : []),
    [acikBesinId, olcuVerisi],
  );
  const acikOlcuSozlugu = useMemo(() => olcuSozluguOlustur(acikOlculer), [acikOlculer]);
  const [miktarGirdi, setMiktarGirdi] = useState('100 g');
  const [gecerliGram, setGecerliGram] = useState(100);
  const [gecersizGirdi, setGecersizGirdi] = useState(false);
  const gecerliGramRef = useRef(gecerliGram);
  gecerliGramRef.current = gecerliGram;
  // Başka besine geçince ölçü adı ("1 su bardağı") o besine ait değildir: grama çevir.
  useEffect(() => {
    setMiktarGirdi((m) => (miktarAyristir(m) ? m : miktarGosterimMetni(gecerliGramRef.current)));
    setGecersizGirdi(false);
  }, [acikBesinId]);

  const aramaRef = useRef<HTMLInputElement | null>(null);

  const kisaltmaModu = sorgu.trimStart().startsWith('/');
  const grupOnerileri = useMemo(
    () => (kisaltmaModu ? grupKisaltmaAra(sorgu) : []),
    [kisaltmaModu, sorgu],
  );

  // Temel sonuç listesi (arama varsa hem besin hem yemek; boşsa çekirdek besinler önce)
  const filtrelenmis = useMemo<ListeOgesi[]>(() => {
    const temiz = sorgu.trim();
    if (kisaltmaModu) return [];

    if (temiz.length > 0) {
      const besinSonuc: ListeOgesi[] = besinAra(
        temiz,
        besinler,
        [],
        besinler.length,
        seciliGrup,
      ).map((s) => ({ tur: 'besin', id: s.besin.id, besin: s.besin }));

      if (seciliGrup) {
        return besinSonuc;
      }

      const yemekSonuc: ListeOgesi[] = yemekAra(temiz, yemekler, yemekler.length).map(
        ({ yemek }) => {
          const coz = yemekKalemleriCoz(yemek, 1);
          const ozet = toplam(coz.kalemler, besinHaritasi);
          return {
            tur: 'yemek',
            id: `yemek:${yemek.id}`,
            yemek,
            kcal: ozet.enerji_kcal.deger,
            protein: ozet.protein_g.deger,
            yag: ozet.yag_g.deger,
            kh: ozet.karbonhidrat_g.deger,
          };
        },
      );

      return [...yemekSonuc, ...besinSonuc];
    }

    if (seciliGrup) {
      return grupCekirdekBesinleri(seciliGrup, besinler, [], besinler.length).map((s) => ({
        tur: 'besin',
        id: s.besin.id,
        besin: s.besin,
      }));
    }

    // Tüm veritabanı: çekirdek besinler önce (grup sırasıyla), sonra diğerleri
    const tekil = new Map<string, Besin>();
    for (const b of besinler) {
      const adNorm = turkceNormalize(b.ad_tr);
      const mevcut = tekil.get(adNorm);
      if (!mevcut) {
        tekil.set(adNorm, b);
      } else {
        const bCek = b.cekirdek === true;
        const mCek = mevcut.cekirdek === true;
        if (
          Number(bCek) > Number(mCek) ||
          (bCek === mCek && b.kaynak === 'BLS_4_0' && mevcut.kaynak !== 'BLS_4_0')
        ) {
          tekil.set(adNorm, b);
        }
      }
    }
    const grupSirasiHarita = new Map<GrupKodu, number>(GRUP_SIRASI.map((g, i) => [g, i]));
    const liste = [...tekil.values()];
    liste.sort(
      (a, b) =>
        Number(b.cekirdek === true) - Number(a.cekirdek === true) ||
        (grupSirasiHarita.get(a.grup) ?? 99) - (grupSirasiHarita.get(b.grup) ?? 99) ||
        a.ad_tr.localeCompare(b.ad_tr, 'tr-TR'),
    );
    return liste.map((b) => ({ tur: 'besin', id: b.id, besin: b }));
  }, [sorgu, kisaltmaModu, besinler, yemekler, besinHaritasi, seciliGrup]);

  const siraliListe = useMemo<ListeOgesi[]>(() => {
    if (siralama.sutun === 'varsayilan') return filtrelenmis;
    const kopya = [...filtrelenmis];
    const yon = siralama.yon;
    kopya.sort((a, b) => {
      if (siralama.sutun === 'ad') {
        const adA = a.tur === 'besin' ? a.besin.ad_tr : a.yemek.ad;
        const adB = b.tur === 'besin' ? b.besin.ad_tr : b.yemek.ad;
        return adA.localeCompare(adB, 'tr-TR') * yon;
      }
      if (siralama.sutun === 'kaynak') {
        const kA = a.tur === 'besin' ? KAYNAK_KISA[a.besin.kaynak] : '1 pors.';
        const kB = b.tur === 'besin' ? KAYNAK_KISA[b.besin.kaynak] : '1 pors.';
        return kA.localeCompare(kB, 'tr-TR') * yon;
      }
      const degerAl = (oge: ListeOgesi): number | null => {
        if (oge.tur === 'yemek') {
          return siralama.sutun === 'kcal'
            ? oge.kcal
            : siralama.sutun === 'protein'
              ? oge.protein
              : siralama.sutun === 'yag'
                ? oge.yag
                : oge.kh;
        }
        const indeks =
          siralama.sutun === 'kcal'
            ? 0
            : siralama.sutun === 'protein'
              ? 2
              : siralama.sutun === 'yag'
                ? 3
                : 8;
        return oge.besin.d[indeks];
      };
      const va = degerAl(a);
      const vb = degerAl(b);
      if (va === null && vb === null) return 0;
      if (va === null) return 1;
      if (vb === null) return -1;
      return (va - vb) * yon;
    });
    return kopya;
  }, [filtrelenmis, siralama]);

  const toplamSayfa = Math.max(1, Math.ceil(siraliListe.length / SAYFA_BOYUTU));
  const guvenliSayfa = Math.min(sayfa, toplamSayfa);
  const gorunenler = useMemo(
    () => siraliListe.slice((guvenliSayfa - 1) * SAYFA_BOYUTU, guvenliSayfa * SAYFA_BOYUTU),
    [siraliListe, guvenliSayfa],
  );

  function grubuSec(grup: GrupKodu | null) {
    setSeciliGrup((mevcut) => (mevcut === grup ? null : grup));
    setSorgu('');
    setSayfa(1);
    setAcikBesinId(null);
  }

  function sutunSirala(sutun: SiralamaSutunu) {
    setSiralama((mevcut) => {
      if (mevcut.sutun === sutun) {
        return { sutun, yon: mevcut.yon === 1 ? -1 : 1 };
      }
      const varsayilanYon: 1 | -1 = sutun === 'ad' || sutun === 'kaynak' ? 1 : -1;
      return { sutun, yon: varsayilanYon };
    });
    setSayfa(1);
  }

  function miktarDegistir(yeniGirdi: string) {
    setMiktarGirdi(yeniGirdi);
    const cozulmus = miktarAyristir(yeniGirdi, acikOlcuSozlugu);
    if (cozulmus) {
      setGecerliGram(cozulmus.gram);
      setGecersizGirdi(false);
    } else {
      setGecersizGirdi(true);
    }
  }

  function panelSatirDegistir(yon: -1 | 1) {
    if (!acikBesinId || gorunenler.length === 0) return;
    const idx = gorunenler.findIndex((b) => b.id === acikBesinId);
    if (idx === -1) return;
    const yeniIdx = Math.max(0, Math.min(gorunenler.length - 1, idx + yon));
    setAcikBesinId(gorunenler[yeniIdx].id);
  }

  function aramaTus(e: KeyboardEvent<HTMLInputElement>) {
    if (e.key === 'Backspace' && sorgu === '' && seciliGrup !== null) {
      e.preventDefault();
      setSeciliGrup(null);
      setSayfa(1);
      return;
    }

    if (kisaltmaModu && grupOnerileri.length > 0) {
      if (e.key === 'ArrowDown') {
        e.preventDefault();
        setKisaltmaIndeks((i) => (i + 1) % grupOnerileri.length);
      } else if (e.key === 'ArrowUp') {
        e.preventDefault();
        setKisaltmaIndeks((i) => (i - 1 + grupOnerileri.length) % grupOnerileri.length);
      } else if (e.key === 'Enter') {
        e.preventDefault();
        const hedef = grupOnerileri[Math.min(kisaltmaIndeks, grupOnerileri.length - 1)];
        setSeciliGrup(hedef);
        setSorgu('');
        setSayfa(1);
      } else if (e.key === 'Escape') {
        e.preventDefault();
        setSorgu('');
      }
      return;
    }

    if (e.key === 'ArrowDown' && gorunenler.length > 0) {
      e.preventDefault();
      if (!acikBesinId) {
        setAcikBesinId(gorunenler[0].id);
      } else {
        panelSatirDegistir(1);
      }
    } else if (e.key === 'Escape') {
      if (acikBesinId) {
        setAcikBesinId(null);
      } else if (sorgu) {
        setSorgu('');
      }
    }
  }

  function satirTus(e: KeyboardEvent<HTMLDivElement>, ogeId: string, idx: number) {
    if (e.key === 'Enter' || e.key === ' ') {
      e.preventDefault();
      setAcikBesinId((mevcut) => (mevcut === ogeId ? null : ogeId));
    } else if (e.key === 'Escape') {
      e.preventDefault();
      setAcikBesinId(null);
    } else if (e.key === 'ArrowDown' && idx < gorunenler.length - 1) {
      e.preventDefault();
      const sonraki = gorunenler[idx + 1];
      if (acikBesinId) setAcikBesinId(sonraki.id);
    } else if (e.key === 'ArrowUp' && idx > 0) {
      e.preventDefault();
      const onceki = gorunenler[idx - 1];
      if (acikBesinId) setAcikBesinId(onceki.id);
    }
  }

  function siralamaOku(sutun: SiralamaSutunu): string {
    if (siralama.sutun !== sutun) return '';
    return siralama.yon === 1 ? ' ↑' : ' ↓';
  }

  return (
    <main>
      <h1 className={stiller.baslik}>Besin veritabanı</h1>

      <div className={stiller.aramaSarici}>
        <div className={stiller.aramaSatir}>
          {seciliGrup && (
            <span className={stiller.seciliGrupEtiket}>
              <GrupIsareti grup={seciliGrup} bicim="ikon" dekoratif />
              <span>{GRUP_KISA_ADLARI[seciliGrup]}</span>
              <button
                type="button"
                className={stiller.grupKaldir}
                onClick={() => {
                  setSeciliGrup(null);
                  setSayfa(1);
                  aramaRef.current?.focus();
                }}
                aria-label={`${GRUP_ADLARI[seciliGrup]} filtresini kaldır`}
              >
                ×
              </button>
            </span>
          )}

          <input
            ref={aramaRef}
            type="text"
            className={stiller.girdi}
            value={sorgu}
            onChange={(e) => {
              setSorgu(e.target.value);
              setKisaltmaIndeks(0);
              setSayfa(1);
            }}
            onKeyDown={aramaTus}
            placeholder={
              seciliGrup
                ? `${GRUP_KISA_ADLARI[seciliGrup]} içinde ara`
                : 'Besin veya yemek ara, "/" ile grup seç (ör. mercimek çorbası, /bak)'
            }
            aria-label="Veritabanında besin ara"
          />
        </div>

        {kisaltmaModu && grupOnerileri.length > 0 && (
          <ul className={stiller.kisaltmaMenu} role="listbox" aria-label="Grup seç">
            {grupOnerileri.map((g, idx) => (
              <li
                key={g}
                role="option"
                aria-selected={idx === kisaltmaIndeks}
                className={`${stiller.kisaltmaOge} ${idx === kisaltmaIndeks ? stiller.kisaltmaSecili : ''}`}
                onMouseEnter={() => setKisaltmaIndeks(idx)}
                onMouseDown={(e) => {
                  e.preventDefault();
                  setSeciliGrup(g);
                  setSorgu('');
                  setSayfa(1);
                }}
              >
                <GrupIsareti grup={g} bicim="ikon" dekoratif />
                <span>{GRUP_ADLARI[g]}</span>
              </li>
            ))}
          </ul>
        )}
      </div>

      <div className={stiller.grupSeridi} role="group" aria-label="Besin grubu filtresi">
        {GRUP_SIRASI.map((g) => {
          const secili = seciliGrup === g;
          return (
            <button
              key={g}
              type="button"
              className={`${stiller.grupDugme} ${secili ? stiller.grupSecili : ''}`}
              aria-pressed={secili}
              onClick={() => grubuSec(g)}
            >
              <GrupIsareti grup={g} bicim="ikon" dekoratif />
              <span>{GRUP_KISA_ADLARI[g]}</span>
            </button>
          );
        })}
      </div>

      <div className={stiller.ozetSatir}>
        <span className="rakam">
          {(() => {
            const besinSay = siraliListe.filter((o) => o.tur === 'besin').length;
            const yemekSay = siraliListe.length - besinSay;
            const parcalar: string[] = [];
            if (besinSay > 0) parcalar.push(`${besinSay.toLocaleString('tr-TR')} besin`);
            if (yemekSay > 0) parcalar.push(`${yemekSay.toLocaleString('tr-TR')} yemek`);
            const metin = parcalar.length > 0 ? parcalar.join(' · ') : '0 kayıt';
            return `${metin}${seciliGrup ? ` · ${GRUP_ADLARI[seciliGrup]}` : ''}`;
          })()}
        </span>
        <span>Satıra tıkla: hızlı bakış ve miktar hesabı</span>
      </div>

      <div className={stiller.tabloBaslik} role="row">
        <span aria-label="Grup" />
        <button
          type="button"
          className={`${stiller.siralaDugme} ${siralama.sutun === 'ad' ? stiller.siralaAktif : ''}`}
          onClick={() => sutunSirala('ad')}
        >
          Besin adı{siralamaOku('ad')}
        </button>
        <button
          type="button"
          className={`${stiller.siralaDugme} ${stiller.sag} ${siralama.sutun === 'kcal' ? stiller.siralaAktif : ''}`}
          onClick={() => sutunSirala('kcal')}
        >
          kcal / 100 g{siralamaOku('kcal')}
        </button>
        <button
          type="button"
          className={`${stiller.siralaDugme} ${stiller.sag} ${siralama.sutun === 'protein' ? stiller.siralaAktif : ''}`}
          onClick={() => sutunSirala('protein')}
        >
          Protein{siralamaOku('protein')}
        </button>
        <button
          type="button"
          className={`${stiller.siralaDugme} ${stiller.sag} ${siralama.sutun === 'yag' ? stiller.siralaAktif : ''}`}
          onClick={() => sutunSirala('yag')}
        >
          Yağ{siralamaOku('yag')}
        </button>
        <button
          type="button"
          className={`${stiller.siralaDugme} ${stiller.sag} ${siralama.sutun === 'kh' ? stiller.siralaAktif : ''}`}
          onClick={() => sutunSirala('kh')}
        >
          Karbonhidrat{siralamaOku('kh')}
        </button>
        <button
          type="button"
          className={`${stiller.siralaDugme} ${stiller.sag} ${siralama.sutun === 'kaynak' ? stiller.siralaAktif : ''}`}
          onClick={() => sutunSirala('kaynak')}
        >
          Kaynak{siralamaOku('kaynak')}
        </button>
      </div>
      <div className={stiller.birimNotu}>besin: 100 g · yemek: 1 porsiyon</div>

      {gorunenler.length === 0 ? (
        <div className={stiller.bosListe}>Eşleşen besin veya yemek yok.</div>
      ) : (
        gorunenler.map((oge, idx) => {
          const acik = acikBesinId === oge.id;
          if (oge.tur === 'yemek') {
            const { yemek } = oge;
            return (
              <div key={oge.id}>
                <div
                  className={`${stiller.satir} ${acik ? stiller.satirAcik : ''}`}
                  role="button"
                  tabIndex={0}
                  aria-expanded={acik}
                  onClick={() => setAcikBesinId((mevcut) => (mevcut === oge.id ? null : oge.id))}
                  onKeyDown={(e) => satirTus(e, oge.id, idx)}
                >
                  <span className={stiller.grupHucresi} aria-label="Standart yemek">
                    <span
                      style={{
                        width: 8,
                        height: 8,
                        display: 'inline-block',
                        border: '1px solid var(--yazi-ikincil)',
                      }}
                    />
                  </span>
                  <span className={stiller.adHucresi} title={yemek.ad}>
                    {yemek.ad}
                    <span
                      style={{
                        fontSize: 11,
                        color: 'var(--yazi-ikincil)',
                        marginLeft: 6,
                        fontWeight: 400,
                      }}
                    >
                      yemek
                    </span>
                  </span>
                  <span className={stiller.rakamHucresi}>
                    {besinDegerBicimle(oge.kcal, 'kcal')}
                    <span style={{ fontSize: 11, color: 'var(--yazi-ikincil)', marginLeft: 3 }}>
                      / pors.
                    </span>
                  </span>
                  <span className={stiller.rakamHucresi}>
                    {besinDegerBicimle(oge.protein, 'g')}
                  </span>
                  <span className={stiller.rakamHucresi}>
                    {besinDegerBicimle(oge.yag, 'g')}
                  </span>
                  <span className={stiller.rakamHucresi}>
                    {besinDegerBicimle(oge.kh, 'g')}
                  </span>
                  <span className={stiller.kaynakHucresi}>1 pors.</span>
                </div>

                {acik && (
                  <YemekHizliBakisPaneli
                    yemek={yemek}
                    besinHaritasi={besinHaritasi}
                    onDiyeteYemekEkle={onDiyeteYemekEkle}
                    onKapat={() => setAcikBesinId(null)}
                    onSatirDegistir={panelSatirDegistir}
                  />
                )}
              </div>
            );
          }

          const { besin } = oge;
          return (
            <div key={besin.id}>
              <div
                className={`${stiller.satir} ${acik ? stiller.satirAcik : ''}`}
                role="button"
                tabIndex={0}
                aria-expanded={acik}
                onClick={() => setAcikBesinId((mevcut) => (mevcut === besin.id ? null : besin.id))}
                onKeyDown={(e) => satirTus(e, besin.id, idx)}
              >
                <span className={stiller.grupHucresi}>
                  <GrupIsareti grup={besin.grup} bicim="kare" />
                </span>
                <span className={stiller.adHucresi} title={besin.ad_tr}>
                  {besin.ad_tr}
                </span>
                <span className={stiller.rakamHucresi}>
                  {besinDegerBicimle(besin.d[0], 'kcal')}
                </span>
                <span className={stiller.rakamHucresi}>
                  {besinDegerBicimle(besin.d[2], 'g')}
                </span>
                <span className={stiller.rakamHucresi}>
                  {besinDegerBicimle(besin.d[3], 'g')}
                </span>
                <span className={stiller.rakamHucresi}>
                  {besinDegerBicimle(besin.d[8], 'g')}
                </span>
                <span className={stiller.kaynakHucresi}>{KAYNAK_KISA[besin.kaynak]}</span>
              </div>

              {acik && (
                <HizliBakisPaneli
                  besin={besin}
                  miktarGirdi={miktarGirdi}
                  olculer={acikOlculer}
                  gecerliGram={gecerliGram}
                  gecersizGirdi={gecersizGirdi}
                  onMiktarGirdiDegistir={miktarDegistir}
                  onDiyeteEkle={onDiyeteEkle}
                  onKapat={() => setAcikBesinId(null)}
                  onSatirDegistir={panelSatirDegistir}
                />
              )}
            </div>
          );
        })
      )}

      {toplamSayfa > 1 && (
        <div className={stiller.sayfalama}>
          <span className="rakam">
            Sayfa {guvenliSayfa} / {toplamSayfa}
          </span>
          <div className={stiller.sayfaDugmeler}>
            <button
              type="button"
              className={stiller.sayfaDugme}
              disabled={guvenliSayfa <= 1}
              onClick={() => {
                setSayfa((s) => Math.max(1, s - 1));
                setAcikBesinId(null);
              }}
            >
              Önceki
            </button>
            <button
              type="button"
              className={stiller.sayfaDugme}
              disabled={guvenliSayfa >= toplamSayfa}
              onClick={() => {
                setSayfa((s) => Math.min(toplamSayfa, s + 1));
                setAcikBesinId(null);
              }}
            >
              Sonraki
            </button>
          </div>
        </div>
      )}
    </main>
  );
}
