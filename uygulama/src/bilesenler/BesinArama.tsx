import { useMemo, useState, type KeyboardEvent, type RefObject } from 'react';
import type { Besin, GrupKodu, Ogun, Yemek } from '../hesap/tipler';
import {
  GRUP_KISA_ADLARI,
  GRUP_SIRASI,
  KAYNAK_KISA,
  besinAra,
  grupKisaltmaAra,
  yemekAra,
  yonelmeEki,
} from '../veri/arama';
import { GRUP_ADLARI, GrupIsareti } from './GrupIsareti';
import stiller from './BesinArama.module.css';

interface BesinAramaProps {
  readonly besinler: readonly Besin[];
  readonly yemekler: readonly Yemek[];
  readonly sevmez: readonly string[];
  readonly ogunler: readonly Ogun[];
  readonly aktifOgunId: string;
  readonly girdiRef: RefObject<HTMLInputElement | null>;
  readonly onAktifOgunSec: (ogunId: string) => void;
  readonly onSec: (besin: Besin) => void;
  readonly onYemekSec: (yemek: Yemek) => void;
}

type OneriOge =
  | { readonly tur: 'besin'; readonly besin: Besin; readonly sevmez: boolean }
  | { readonly tur: 'yemek'; readonly yemek: Yemek };

export function BesinArama({
  besinler,
  yemekler,
  sevmez,
  ogunler,
  aktifOgunId,
  girdiRef,
  onAktifOgunSec,
  onSec,
  onYemekSec,
}: BesinAramaProps) {
  const [sorgu, setSorgu] = useState('');
  const [seciliGrup, setSeciliGrup] = useState<GrupKodu | null>(null);
  const [odakli, setOdakli] = useState(false);
  const [acik, setAcik] = useState(false);
  const [hedefMenuAcik, setHedefMenuAcik] = useState(false);
  const [seciliIndeks, setSeciliIndeks] = useState(0);

  const kisaltmaModu = sorgu.trimStart().startsWith('/');

  const grupOnerileri = useMemo(
    () => (kisaltmaModu ? grupKisaltmaAra(sorgu) : []),
    [kisaltmaModu, sorgu],
  );

  const sonuclar = useMemo<OneriOge[]>(() => {
    if (kisaltmaModu) return [];
    const temiz = sorgu.trim();
    const limit = temiz.length === 0 && seciliGrup ? 8 : 6;
    const besinlerSonuc: OneriOge[] = besinAra(sorgu, besinler, sevmez, limit, seciliGrup).map(
      ({ besin, sevmez: s }) => ({ tur: 'besin', besin, sevmez: s }),
    );
    if (temiz.length === 0 || seciliGrup !== null) {
      return besinlerSonuc;
    }
    const yemekSonuc: OneriOge[] = yemekAra(sorgu, yemekler, 4).map(({ yemek }) => ({
      tur: 'yemek',
      yemek,
    }));
    return [...yemekSonuc, ...besinlerSonuc].slice(0, 8);
  }, [kisaltmaModu, sorgu, besinler, yemekler, sevmez, seciliGrup]);

  const aktifOgun = ogunler.find((o) => o.id === aktifOgunId) ?? ogunler[0] ?? null;

  const grupSeridiGoster = odakli && sorgu.trim().length === 0;
  const kisaltmaListeGoster = acik && kisaltmaModu;
  const besinListeGoster =
    acik && !kisaltmaModu && (sorgu.trim().length > 0 || seciliGrup !== null);
  const listeAcik = kisaltmaListeGoster || besinListeGoster;

  function grubuSec(grup: GrupKodu | null) {
    setSeciliGrup(grup);
    setSorgu('');
    setSeciliIndeks(0);
    setAcik(grup !== null);
    setOdakli(true);
    girdiRef.current?.focus();
  }

  function secimiUygula(oge: OneriOge) {
    if (oge.tur === 'yemek') {
      onYemekSec(oge.yemek);
    } else {
      onSec(oge.besin);
    }
    setSorgu('');
    setAcik(false);
    setOdakli(false);
    setSeciliIndeks(0);
  }

  function tusBasildi(e: KeyboardEvent<HTMLInputElement>) {
    if (e.key === 'Backspace' && sorgu === '' && seciliGrup !== null) {
      e.preventDefault();
      setSeciliGrup(null);
      setAcik(false);
      setSeciliIndeks(0);
      return;
    }

    if (e.key === 'Escape') {
      e.preventDefault();
      if (kisaltmaModu) {
        setSorgu('');
      } else if (acik) {
        setAcik(false);
      } else if (seciliGrup) {
        setSeciliGrup(null);
      } else {
        setOdakli(false);
      }
      return;
    }

    if (kisaltmaListeGoster) {
      if (e.key === 'ArrowDown') {
        e.preventDefault();
        if (grupOnerileri.length > 0) {
          setSeciliIndeks((i) => (i + 1) % grupOnerileri.length);
        }
      } else if (e.key === 'ArrowUp') {
        e.preventDefault();
        if (grupOnerileri.length > 0) {
          setSeciliIndeks((i) => (i - 1 + grupOnerileri.length) % grupOnerileri.length);
        }
      } else if (e.key === 'Enter' && grupOnerileri.length > 0) {
        e.preventDefault();
        const hedefGrup = grupOnerileri[Math.min(seciliIndeks, grupOnerileri.length - 1)];
        grubuSec(hedefGrup);
      }
      return;
    }

    if (!besinListeGoster) return;

    if (e.key === 'ArrowDown') {
      e.preventDefault();
      if (sonuclar.length > 0) {
        setSeciliIndeks((i) => (i + 1) % sonuclar.length);
      }
    } else if (e.key === 'ArrowUp') {
      e.preventDefault();
      if (sonuclar.length > 0) {
        setSeciliIndeks((i) => (i - 1 + sonuclar.length) % sonuclar.length);
      }
    } else if (e.key === 'Enter') {
      if (sonuclar.length > 0) {
        e.preventDefault();
        const hedef = sonuclar[Math.min(seciliIndeks, sonuclar.length - 1)];
        secimiUygula(hedef);
      }
    }
  }

  return (
    <div className={stiller.sarmalayici}>
      <div className={stiller.satir}>
        {seciliGrup && (
          <span className={stiller.aktifGrup}>
            <span className={stiller.aktifGrupAd}>{GRUP_KISA_ADLARI[seciliGrup]}</span>
            <button
              type="button"
              className={stiller.aktifGrupKaldir}
              aria-label={`${GRUP_KISA_ADLARI[seciliGrup]} filtresini kaldır`}
              onMouseDown={(e) => {
                e.preventDefault();
                grubuSec(null);
              }}
            >
              ×
            </button>
          </span>
        )}

        <input
          ref={girdiRef}
          type="text"
          className={stiller.girdi}
          value={sorgu}
          onChange={(e) => {
            setSorgu(e.target.value);
            setAcik(true);
            setOdakli(true);
            setSeciliIndeks(0);
          }}
          onFocus={() => {
            setOdakli(true);
            if (sorgu.trim().length > 0 || seciliGrup !== null) {
              setAcik(true);
            }
          }}
          onBlur={() => {
            window.setTimeout(() => {
              setAcik(false);
              setOdakli(false);
            }, 140);
          }}
          onKeyDown={tusBasildi}
          placeholder={
            seciliGrup
              ? `${GRUP_ADLARI[seciliGrup]} içinde ara…`
              : 'Besin veya yemek ara: ör. izmir köfte, mercimek çorbası, yumurta'
          }
          aria-label="Besin ara ve seçili öğüne ekle"
          aria-autocomplete="list"
          aria-expanded={listeAcik}
          aria-controls="besin-arama-listesi"
          role="combobox"
        />

        {aktifOgun && (
          <div className={stiller.hedefSarici}>
            <button
              type="button"
              className={stiller.hedefDugme}
              aria-haspopup="listbox"
              aria-expanded={hedefMenuAcik}
              onClick={() => setHedefMenuAcik((m) => !m)}
              onBlur={() => {
                window.setTimeout(() => setHedefMenuAcik(false), 120);
              }}
            >
              {yonelmeEki(aktifOgun.ad)} ekle
            </button>

            {hedefMenuAcik && (
              <ul className={stiller.hedefMenu} role="listbox" aria-label="Hedef öğün seç">
                {ogunler.map((ogun) => (
                  <li key={ogun.id} role="option" aria-selected={ogun.id === aktifOgun.id}>
                    <button
                      type="button"
                      className={`${stiller.hedefSecenek} ${ogun.id === aktifOgun.id ? stiller.hedefSecenekAktif : ''}`}
                      onMouseDown={(e) => {
                        e.preventDefault();
                        onAktifOgunSec(ogun.id);
                        setHedefMenuAcik(false);
                        girdiRef.current?.focus();
                      }}
                    >
                      {ogun.ad}
                    </button>
                  </li>
                ))}
              </ul>
            )}
          </div>
        )}
      </div>

      {grupSeridiGoster && (
        <div className={stiller.grupSeridi} role="toolbar" aria-label="Besin grubu filtresi">
          {GRUP_SIRASI.map((grup) => {
            const secili = seciliGrup === grup;
            return (
              <button
                key={grup}
                type="button"
                className={`${stiller.grupDugme} ${secili ? stiller.grupDugmeSecili : ''}`}
                aria-pressed={secili}
                onMouseDown={(e) => {
                  e.preventDefault();
                  grubuSec(secili ? null : grup);
                }}
              >
                <GrupIsareti grup={grup} bicim="ikon" dekoratif />
                <span>{GRUP_KISA_ADLARI[grup]}</span>
              </button>
            );
          })}
        </div>
      )}

      {listeAcik && (
        <div className={stiller.listeKonum}>
          <ul
            id="besin-arama-listesi"
            className={stiller.acilirListe}
            role="listbox"
          >
            {kisaltmaListeGoster ? (
              grupOnerileri.length === 0 ? (
                <li className={stiller.bosSonuc}>Eşleşen grup yok</li>
              ) : (
                grupOnerileri.map((grup, idx) => (
                  <li
                    key={grup}
                    role="option"
                    aria-selected={idx === seciliIndeks}
                    className={`${stiller.oneri} ${idx === seciliIndeks ? stiller.oneriSecili : ''}`}
                    onMouseEnter={() => setSeciliIndeks(idx)}
                    onMouseDown={(e) => {
                      e.preventDefault();
                      grubuSec(grup);
                    }}
                  >
                    <GrupIsareti grup={grup} bicim="ikon" dekoratif />
                    <span className={stiller.oneriAd}>{GRUP_ADLARI[grup]}</span>
                    <span className={stiller.oneriKaynak}>/{grup}</span>
                  </li>
                ))
              )
            ) : sonuclar.length === 0 ? (
              <li className={stiller.bosSonuc}>Eşleşen besin veya yemek yok</li>
            ) : (
              sonuclar.map((oge, idx) => {
                if (oge.tur === 'yemek') {
                  return (
                    <li
                      key={`yemek:${oge.yemek.id}`}
                      role="option"
                      aria-selected={idx === seciliIndeks}
                      className={`${stiller.oneri} ${idx === seciliIndeks ? stiller.oneriSecili : ''}`}
                      onMouseEnter={() => setSeciliIndeks(idx)}
                      onMouseDown={(e) => {
                        e.preventDefault();
                        secimiUygula(oge);
                      }}
                    >
                      <span
                        aria-hidden="true"
                        style={{
                          width: 8,
                          height: 8,
                          display: 'inline-block',
                          border: '1px solid var(--yazi-ikincil)',
                          flexShrink: 0,
                        }}
                      />
                      <span className={stiller.oneriAd}>
                        {oge.yemek.ad}
                        <span
                          style={{
                            fontSize: 11,
                            color: 'var(--yazi-ikincil)',
                            marginLeft: 6,
                          }}
                        >
                          yemek
                        </span>
                      </span>
                      <span className={stiller.oneriKaynak}>1 pors.</span>
                    </li>
                  );
                }
                const { besin, sevmez: sevmezMi } = oge;
                return (
                  <li
                    key={besin.id}
                    role="option"
                    aria-selected={idx === seciliIndeks}
                    className={`${stiller.oneri} ${idx === seciliIndeks ? stiller.oneriSecili : ''} ${sevmezMi ? stiller.oneriSevmez : ''}`}
                    onMouseEnter={() => setSeciliIndeks(idx)}
                    onMouseDown={(e) => {
                      e.preventDefault();
                      secimiUygula(oge);
                    }}
                  >
                    <GrupIsareti grup={besin.grup} dekoratif />
                    <span className={stiller.oneriAd}>{besin.ad_tr}</span>
                    <span className={stiller.oneriKaynak}>{KAYNAK_KISA[besin.kaynak]}</span>
                  </li>
                );
              })
            )}
          </ul>
        </div>
      )}
    </div>
  );
}
