import { useEffect, useMemo, useRef, type KeyboardEvent } from 'react';
import type { Besin, Kalem } from '../hesap/tipler';
import { KAYNAK_KISA, kokenEtiketi, sayiBicimle, sevmezEslesirMi, yerineOnerileri } from '../veri/arama';
import { miktarUrlMetni } from '../veri/miktar';
import { type EvOlcusu, olcuGramMetni } from '../veri/olculer';
import { besinRotaHash } from '../veri/yonlendirme';
import { GrupIsareti } from './GrupIsareti';
import stiller from './BesinSatiri.module.css';

interface BesinSatiriProps {
  readonly kalem: Kalem;
  readonly besin: Besin;
  readonly tumBesinler: readonly Besin[];
  readonly olculer?: readonly EvOlcusu[];
  readonly sevmez: readonly string[];
  readonly acik: boolean;
  readonly odaklanGram: boolean;
  readonly vurgulu?: boolean;
  readonly onAcKapa: () => void;
  readonly onGramDegistir: (yeniGram: number) => void;
  readonly onDegistir: (yeniBesinId: string) => void;
  readonly onSil: () => void;
  readonly onGramOdaklandi: () => void;
}

export function BesinSatiri({
  kalem,
  besin,
  tumBesinler,
  olculer = [],
  sevmez,
  acik,
  odaklanGram,
  vurgulu = false,
  onAcKapa,
  onGramDegistir,
  onDegistir,
  onSil,
  onGramOdaklandi,
}: BesinSatiriProps) {
  const gramRef = useRef<HTMLInputElement | null>(null);

  useEffect(() => {
    if (odaklanGram && gramRef.current) {
      gramRef.current.focus();
      gramRef.current.select();
      onGramOdaklandi();
    }
  }, [odaklanGram, onGramOdaklandi]);

  const enerji100g = besin.d[0] ?? 0;
  const kcal = (enerji100g * kalem.gram) / 100;
  const sevmezMi = useMemo(() => sevmezEslesirMi(besin, sevmez), [besin, sevmez]);

  const oneriler = useMemo(
    () => (acik ? yerineOnerileri(besin, tumBesinler, sevmez, 3) : []),
    [acik, besin, tumBesinler, sevmez],
  );

  const kokenMetin = kokenEtiketi(besin.koken);
  const kaynakMetni = kokenMetin
    ? `${KAYNAK_KISA[besin.kaynak]} · ${kokenMetin}`
    : KAYNAK_KISA[besin.kaynak];

  function satirTus(e: KeyboardEvent<HTMLDivElement>) {
    if ((e.target as HTMLElement).tagName === 'INPUT') return;
    if (e.key === 'Delete') {
      e.preventDefault();
      onSil();
    } else if (e.key === 'Enter' || e.key === ' ') {
      e.preventDefault();
      onAcKapa();
    }
  }

  function gramGirdisiDegisti(deger: string) {
    if (deger === '') {
      onGramDegistir(0);
      return;
    }
    const sayi = Number(deger);
    if (Number.isFinite(sayi) && sayi >= 0) {
      onGramDegistir(sayi);
    }
  }

  return (
    <div className={stiller.kapsayici}>
      <div
        className={`${stiller.satir} ${acik ? stiller.satirAcik : ''} ${vurgulu ? stiller.satirVurgulu : ''}`}
        tabIndex={0}
        role="button"
        aria-expanded={acik}
        onClick={onAcKapa}
        onKeyDown={satirTus}
      >
        <GrupIsareti grup={besin.grup} />

        <div className={stiller.adBolumu}>
          <span className={stiller.ad} title={besin.ad_tr}>
            {besin.ad_tr}
          </span>
          {sevmezMi && <span className={stiller.uyariMetni}>sevmez</span>}
        </div>

        <div
          className={stiller.gramKutu}
          onClick={(e) => e.stopPropagation()}
        >
          <input
            ref={gramRef}
            type="number"
            min={0}
            step={1}
            className={stiller.gramGirdi}
            value={kalem.gram === 0 ? '' : kalem.gram}
            onChange={(e) => gramGirdisiDegisti(e.target.value)}
            aria-label={`${besin.ad_tr} gram`}
          />
          <span className={stiller.gramBirim}>g</span>
        </div>

        <span className={stiller.kcal}>{sayiBicimle(kcal, 0)}</span>
      </div>

      {acik && (
        <div className={stiller.detay}>
          <div className={stiller.detayUst}>
            <span className={stiller.kaynakBilgi}>
              {kaynakMetni}
              {besin.kh_yontem === 'farktan, lif dahil'
                ? ' · karbonhidrat lif dahil'
                : ''}
            </span>
            <div className={stiller.detayKontroller}>
              <label className={stiller.detayGramEtiket}>
                Gram
                <input
                  type="number"
                  min={0}
                  step={1}
                  className={stiller.detayGramGirdi}
                  value={kalem.gram === 0 ? '' : kalem.gram}
                  onChange={(e) => gramGirdisiDegisti(e.target.value)}
                />
              </label>
              <a
                href={besinRotaHash(besin.id, miktarUrlMetni(kalem.gram || 100))}
                className={stiller.yerineDugme}
              >
                Detay
              </a>
              <button
                type="button"
                className={stiller.silDugme}
                onClick={onSil}
              >
                Sil
              </button>
            </div>
          </div>

          {olculer.length > 0 && (
            <div className={stiller.olcuSatir}>
              <span className={stiller.yerineBaslik}>Ölçü:</span>
              {olculer.slice(0, 6).map((o) => (
                <button
                  key={o.ad}
                  type="button"
                  className={stiller.olcuDugme}
                  title={o.kaynak}
                  aria-pressed={kalem.gram === o.g}
                  onClick={() => onGramDegistir(o.g)}
                >
                  {o.ad} · {olcuGramMetni(o.g)} g
                </button>
              ))}
            </div>
          )}

          {oneriler.length > 0 && (
            <div className={stiller.yerineSatir}>
              <span className={stiller.yerineBaslik}>Yerine:</span>
              {oneriler.map((oneri, i) => {
                const oneriKcal = ((oneri.d[0] ?? 0) * kalem.gram) / 100;
                return (
                  <span key={oneri.id}>
                    {i > 0 && <span className={stiller.ayirici}>·</span>}
                    <button
                      type="button"
                      className={stiller.yerineDugme}
                      onClick={() => onDegistir(oneri.id)}
                    >
                      {oneri.ad_tr}{' '}
                      <span className={stiller.yerineKcal}>
                        ({sayiBicimle(oneriKcal, 0)} kcal)
                      </span>
                    </button>
                  </span>
                );
              })}
            </div>
          )}
        </div>
      )}
    </div>
  );
}
