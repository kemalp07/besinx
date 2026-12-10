import { useMemo, useState, type KeyboardEvent } from 'react';
import { toplam, yemekKalemleriCoz } from '../hesap';
import type { BesinHaritasi, Kalem, PisirmeYontemi, Yemek } from '../hesap/tipler';
import { sayiBicimle } from '../veri/arama';
import { yemekRotaHash } from '../veri/yonlendirme';
import stiller from './BesinSatiri.module.css';

interface YemekSatiriProps {
  readonly kalem: Kalem;
  readonly yemek: Yemek;
  readonly besinHaritasi: BesinHaritasi;
  readonly acik: boolean;
  readonly onAcKapa: () => void;
  readonly onPorsiyonDegistir: (yeniPorsiyon: number) => void;
  readonly onYontemDegistir: (yontem: PisirmeYontemi, elleYagGram?: number) => void;
  readonly onSil: () => void;
}

export function YemekSatiri({
  kalem,
  yemek,
  besinHaritasi,
  acik,
  onAcKapa,
  onPorsiyonDegistir,
  onYontemDegistir,
  onSil,
}: YemekSatiriProps) {
  const porsiyon = kalem.porsiyon ?? 1;
  const etkinYontem: PisirmeYontemi =
    yemek.pisirme_tipi === 'kizartma'
      ? 'kizartma'
      : kalem.pisirmeYontemi === 'kizartma'
        ? 'kizartma'
        : 'firin';

  const [elleGirdi, setElleGirdi] = useState(
    kalem.elleYagGram !== undefined ? String(kalem.elleYagGram) : '',
  );

  const cozulmus = useMemo(
    () => yemekKalemleriCoz(yemek, porsiyon, etkinYontem, kalem.elleYagGram),
    [yemek, porsiyon, etkinYontem, kalem.elleYagGram],
  );

  const ozet = useMemo(
    () => toplam(cozulmus.kalemler, besinHaritasi),
    [cozulmus.kalemler, besinHaritasi],
  );

  const kcal = ozet.enerji_kcal.deger;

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

  function porsiyonGirdisiDegisti(deger: string) {
    if (deger === '') {
      onPorsiyonDegistir(0);
      return;
    }
    const sayi = Number(deger.replace(',', '.'));
    if (Number.isFinite(sayi) && sayi >= 0) {
      onPorsiyonDegistir(sayi);
    }
  }

  function elleYagDegisti(deger: string) {
    setElleGirdi(deger);
    if (deger.trim() === '') {
      onYontemDegistir('kizartma', undefined);
      return;
    }
    const sayi = Number(deger.replace(',', '.'));
    if (Number.isFinite(sayi) && sayi >= 0) {
      onYontemDegistir('kizartma', sayi);
    }
  }

  const kizartmaGoster = yemek.kizartma_secilebilir || yemek.pisirme_tipi === 'kizartma';

  return (
    <div className={stiller.kapsayici}>
      <div
        className={`${stiller.satir} ${acik ? stiller.satirAcik : ''}`}
        tabIndex={0}
        role="button"
        aria-expanded={acik}
        onClick={onAcKapa}
        onKeyDown={satirTus}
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

        <div className={stiller.adBolumu}>
          <span className={stiller.ad} title={yemek.ad}>
            {yemek.ad}
          </span>
          <span style={{ fontSize: 11, color: 'var(--yazi-ikincil)', marginLeft: 6 }}>
            yemek
            {etkinYontem === 'kizartma' && cozulmus.kizartmaSonucu
              ? ` · kızartma (${cozulmus.kizartmaSonucu.elle ? 'elle' : 'tahmini'})`
              : ''}
          </span>
        </div>

        <div className={stiller.gramKutu} onClick={(e) => e.stopPropagation()}>
          <input
            type="number"
            min={0}
            step={0.5}
            className={stiller.gramGirdi}
            value={porsiyon === 0 ? '' : porsiyon}
            onChange={(e) => porsiyonGirdisiDegisti(e.target.value)}
            aria-label={`${yemek.ad} porsiyon`}
          />
          <span className={stiller.gramBirim}>porsiyon</span>
        </div>

        <span className={stiller.kcal}>{sayiBicimle(kcal, 0)}</span>
      </div>

      {acik && (
        <div className={stiller.detay}>
          <div className={stiller.detayUst}>
            <span className={stiller.kaynakBilgi}>
              {yemek.kaynak_sayisi} şartname · {yemek.malzemeler.length} malzeme
              {cozulmus.eksikMalzeme > 0 ? ` · ${cozulmus.eksikMalzeme} eksik` : ''}
            </span>
            <div className={stiller.detayKontroller}>
              <a
                href={yemekRotaHash(yemek.id, `${Number(porsiyon.toFixed(2))}p`)}
                className={stiller.yerineDugme}
              >
                Detay
              </a>
              <button type="button" className={stiller.silDugme} onClick={onSil}>
                Sil
              </button>
            </div>
          </div>

          {kizartmaGoster && (
            <div style={{ marginTop: 8, fontSize: 12, color: 'var(--yazi-ikincil)' }}>
              {yemek.kizartma_secilebilir ? (
                <div style={{ display: 'flex', gap: 8, alignItems: 'center' }}>
                  <span>Pişirme:</span>
                  <button
                    type="button"
                    onClick={() => {
                      setElleGirdi('');
                      onYontemDegistir('firin', undefined);
                    }}
                    style={{
                      background: 'none',
                      border: 'none',
                      padding: 0,
                      cursor: 'pointer',
                      fontSize: 12,
                      color: etkinYontem === 'firin' ? 'var(--yazi)' : 'var(--yazi-ikincil)',
                      fontWeight: etkinYontem === 'firin' ? 600 : 400,
                      textDecoration: etkinYontem === 'firin' ? 'underline' : 'none',
                    }}
                  >
                    Fırında
                  </button>
                  <span>·</span>
                  <button
                    type="button"
                    onClick={() => onYontemDegistir('kizartma', kalem.elleYagGram)}
                    style={{
                      background: 'none',
                      border: 'none',
                      padding: 0,
                      cursor: 'pointer',
                      fontSize: 12,
                      color: etkinYontem === 'kizartma' ? 'var(--yazi)' : 'var(--yazi-ikincil)',
                      fontWeight: etkinYontem === 'kizartma' ? 600 : 400,
                      textDecoration: etkinYontem === 'kizartma' ? 'underline' : 'none',
                    }}
                  >
                    Kızartma
                  </button>
                </div>
              ) : (
                <div>Kesin kızartma</div>
              )}

              {etkinYontem === 'kizartma' && cozulmus.kizartmaSonucu && (
                <div style={{ marginTop: 4, lineHeight: 1.45 }}>
                  <div>
                    <strong>{cozulmus.kizartmaSonucu.elle ? 'elle' : 'tahmini'}</strong> ·{' '}
                    {cozulmus.kizartmaSonucu.yontemEtiketi}
                  </div>
                  {cozulmus.kizartmaSonucu.not && <div>{cozulmus.kizartmaSonucu.not}</div>}
                  <label style={{ display: 'inline-flex', alignItems: 'center', gap: 6, marginTop: 4 }}>
                    <span>Kızartma yağı (g/pors.):</span>
                    <input
                      type="text"
                      value={elleGirdi}
                      onChange={(e) => elleYagDegisti(e.target.value)}
                      placeholder={String(Number(cozulmus.kizartmaSonucu.yagGram.toFixed(1)))}
                      style={{
                        width: 58,
                        padding: '2px 4px',
                        fontSize: 12,
                        border: '1px solid var(--cizgi)',
                        borderRadius: 4,
                      }}
                    />
                  </label>
                </div>
              )}
            </div>
          )}
        </div>
      )}
    </div>
  );
}
