import { useEffect, useMemo, useRef, useState, type KeyboardEvent } from 'react';
import { toplam, yemekKalemleriCoz } from '../hesap';
import type { BesinHaritasi, OgeKodu, PisirmeYontemi, Yemek } from '../hesap/tipler';
import { besinDegerBicimle, yemekMiktarAyristir } from '../veri/miktar';
import { yemekRotaHash } from '../veri/yonlendirme';
import stiller from './HizliBakisPaneli.module.css';

interface YemekHizliBakisPaneliProps {
  readonly yemek: Yemek;
  readonly besinHaritasi: BesinHaritasi;
  readonly onDiyeteYemekEkle: (
    yemek: Yemek,
    porsiyon: number,
    pisirmeYontemi?: PisirmeYontemi,
    elleYagGram?: number,
  ) => void;
  readonly onKapat: () => void;
  readonly onSatirDegistir: (yon: -1 | 1) => void;
}

const TEMEL_OGELER: readonly { kod: OgeKodu; ad: string; birim: string }[] = [
  { kod: 'enerji_kcal', ad: 'Enerji', birim: 'kcal' },
  { kod: 'protein_g', ad: 'Protein', birim: 'g' },
  { kod: 'yag_g', ad: 'Yağ', birim: 'g' },
  { kod: 'karbonhidrat_g', ad: 'Karbonhidrat', birim: 'g' },
];

const ALT_OGELER: readonly { kod: OgeKodu; ad: string; birim: string }[] = [
  { kod: 'lif_g', ad: 'Lif', birim: 'g' },
  { kod: 'seker_g', ad: 'Şeker', birim: 'g' },
  { kod: 'doymus_yag_g', ad: 'Doymuş yağ', birim: 'g' },
  { kod: 'sodyum_mg', ad: 'Sodyum', birim: 'mg' },
  { kod: 'potasyum_mg', ad: 'Potasyum', birim: 'mg' },
  { kod: 'kalsiyum_mg', ad: 'Kalsiyum', birim: 'mg' },
  { kod: 'demir_mg', ad: 'Demir', birim: 'mg' },
  { kod: 'kolesterol_mg', ad: 'Kolesterol', birim: 'mg' },
];

export function YemekHizliBakisPaneli({
  yemek,
  besinHaritasi,
  onDiyeteYemekEkle,
  onKapat,
  onSatirDegistir,
}: YemekHizliBakisPaneliProps) {
  const [miktarGirdi, setMiktarGirdi] = useState('1 porsiyon');
  const [porsiyon, setPorsiyon] = useState(1);
  const [gecersizGirdi, setGecersizGirdi] = useState(false);
  const [yontem, setYontem] = useState<PisirmeYontemi>(
    yemek.pisirme_tipi === 'kizartma' ? 'kizartma' : 'firin',
  );
  const [elleYagGirdi, setElleYagGirdi] = useState('');

  const girdiRef = useRef<HTMLInputElement | null>(null);

  useEffect(() => {
    setMiktarGirdi('1 porsiyon');
    setPorsiyon(1);
    setGecersizGirdi(false);
    setYontem(yemek.pisirme_tipi === 'kizartma' ? 'kizartma' : 'firin');
    setElleYagGirdi('');
    girdiRef.current?.focus();
    girdiRef.current?.select();
  }, [yemek.id, yemek.pisirme_tipi]);

  const elleYagGram = useMemo(() => {
    if (elleYagGirdi.trim() === '') return undefined;
    const v = Number(elleYagGirdi.replace(',', '.'));
    return Number.isFinite(v) && v >= 0 ? v : undefined;
  }, [elleYagGirdi]);

  const cozulmus = useMemo(
    () => yemekKalemleriCoz(yemek, porsiyon, yontem, elleYagGram),
    [yemek, porsiyon, yontem, elleYagGram],
  );

  const ozet = useMemo(
    () => toplam(cozulmus.kalemler, besinHaritasi),
    [cozulmus.kalemler, besinHaritasi],
  );

  function miktarDegistir(yeni: string) {
    setMiktarGirdi(yeni);
    const sonuc = yemekMiktarAyristir(yeni, yemek.porsiyon.pismis_g);
    if (sonuc) {
      setPorsiyon(sonuc.porsiyon);
      setGecersizGirdi(false);
    } else {
      setGecersizGirdi(true);
    }
  }

  function tusBasildi(e: KeyboardEvent<HTMLInputElement>) {
    if (e.key === 'Escape') {
      e.preventDefault();
      onKapat();
    } else if (e.key === 'ArrowDown') {
      e.preventDefault();
      onSatirDegistir(1);
    } else if (e.key === 'ArrowUp') {
      e.preventDefault();
      onSatirDegistir(-1);
    }
  }

  const detayUrl = yemekRotaHash(yemek.id, `${Number(porsiyon.toFixed(2))}p`);
  const kizartmaGoster = yemek.kizartma_secilebilir || yemek.pisirme_tipi === 'kizartma';

  return (
    <div className={stiller.panel} role="region" aria-label={`${yemek.ad} hızlı bakış`}>
      <div className={stiller.miktarSutun}>
        <label className={stiller.miktarEtiket} htmlFor="hizli-bakis-yemek-miktar">
          Miktar
        </label>
        <input
          id="hizli-bakis-yemek-miktar"
          ref={girdiRef}
          type="text"
          className={stiller.miktarGirdi}
          value={miktarGirdi}
          onChange={(e) => miktarDegistir(e.target.value)}
          onKeyDown={tusBasildi}
          aria-invalid={gecersizGirdi}
        />
        {gecersizGirdi ? (
          <span className={stiller.miktarIpucu}>
            {yemek.porsiyon.pismis_g
              ? 'örn. 1 porsiyon, 1,5 porsiyon, 200 g'
              : 'örn. 1 porsiyon, 1,5 porsiyon'}
          </span>
        ) : (
          <span className={stiller.miktarIpucu}>
            {yemek.porsiyon.pismis_g
              ? `1 pors. ≈ ${yemek.porsiyon.pismis_g} g pişmiş${
                  yemek.porsiyon.pismis_kaynak
                    ? yemek.porsiyon.pismis_kaynak.startsWith('ogu_yemek_2019')
                      ? ' (OGÜ şartnamesi genel kuralı)'
                      : ` (${yemek.porsiyon.pismis_kaynak})`
                    : ''
                }`
              : `${yemek.porsiyon.cig_g} g çiğ`}
          </span>
        )}

        {kizartmaGoster && (
          <div style={{ marginTop: 10, fontSize: 12, color: 'var(--yazi-ikincil)' }}>
            {yemek.kizartma_secilebilir ? (
              <div style={{ display: 'flex', gap: 6, alignItems: 'center' }}>
                <button
                  type="button"
                  onClick={() => {
                    setYontem('firin');
                    setElleYagGirdi('');
                  }}
                  style={{
                    background: 'none',
                    border: 'none',
                    padding: 0,
                    cursor: 'pointer',
                    fontSize: 12,
                    color: yontem === 'firin' ? 'var(--yazi)' : 'var(--yazi-ikincil)',
                    fontWeight: yontem === 'firin' ? 600 : 400,
                    textDecoration: yontem === 'firin' ? 'underline' : 'none',
                  }}
                >
                  Fırında
                </button>
                <span>·</span>
                <button
                  type="button"
                  onClick={() => setYontem('kizartma')}
                  style={{
                    background: 'none',
                    border: 'none',
                    padding: 0,
                    cursor: 'pointer',
                    fontSize: 12,
                    color: yontem === 'kizartma' ? 'var(--yazi)' : 'var(--yazi-ikincil)',
                    fontWeight: yontem === 'kizartma' ? 600 : 400,
                    textDecoration: yontem === 'kizartma' ? 'underline' : 'none',
                  }}
                >
                  Kızartma
                </button>
              </div>
            ) : (
              <div>Kızartma</div>
            )}

            {yontem === 'kizartma' && cozulmus.kizartmaSonucu && (
              <div style={{ marginTop: 4, lineHeight: 1.4 }}>
                <span>
                  {cozulmus.kizartmaSonucu.elle ? 'elle' : 'tahmini'} ·{' '}
                  {cozulmus.kizartmaSonucu.yontemEtiketi}
                </span>
                {cozulmus.kizartmaSonucu.not && (
                  <div style={{ marginTop: 2 }}>{cozulmus.kizartmaSonucu.not}</div>
                )}
                <label style={{ display: 'flex', alignItems: 'center', gap: 4, marginTop: 6 }}>
                  <span>Yağ (g):</span>
                  <input
                    type="text"
                    value={elleYagGirdi}
                    onChange={(e) => setElleYagGirdi(e.target.value)}
                    placeholder={String(Number(cozulmus.kizartmaSonucu.yagGram.toFixed(1)))}
                    style={{
                      width: 56,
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

      <div className={stiller.degerSutun}>
        <div className={stiller.temelSatir}>
          {TEMEL_OGELER.map((oge) => {
            const deger = ozet[oge.kod].deger;
            return (
              <div key={oge.kod} className={stiller.temelOge}>
                <span className={stiller.temelAd}>{oge.ad}</span>
                <span className={stiller.temelDeger}>
                  {besinDegerBicimle(deger, oge.birim)}
                  <span className={stiller.temelBirim}>{oge.birim}</span>
                </span>
              </div>
            );
          })}
        </div>

        <div className={stiller.altIzgara}>
          {ALT_OGELER.map((oge) => {
            const deger = ozet[oge.kod].deger;
            return (
              <div key={oge.kod} className={stiller.altSatir}>
                <span className={stiller.altAd}>{oge.ad}</span>
                <span className={stiller.altDeger}>
                  {besinDegerBicimle(deger, oge.birim)} {oge.birim}
                </span>
              </div>
            );
          })}
        </div>

        <div style={{ marginTop: 8, fontSize: 12, color: 'var(--yazi-ikincil)' }}>
          {yemek.kaynak_sayisi} kurum şartnamesi · {yemek.malzemeler.length} malzeme
          {cozulmus.eksikMalzeme > 0 ? ` · ${cozulmus.eksikMalzeme} eşlenmemiş` : ''}
        </div>
      </div>

      <div className={stiller.eylemSutun}>
        <a href={detayUrl} className={stiller.baglanti}>
          tüm değerler
        </a>
        <button
          type="button"
          className={stiller.ekleDugme}
          onClick={() => onDiyeteYemekEkle(yemek, porsiyon, yontem, elleYagGram)}
        >
          diyete ekle
        </button>
      </div>
    </div>
  );
}
