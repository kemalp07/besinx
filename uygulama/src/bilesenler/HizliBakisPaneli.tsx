import { useEffect, useRef, type KeyboardEvent } from 'react';
import { OGE_KODLARI, type Besin, type OgeKodu } from '../hesap/tipler';
import {
  besinDegerBicimle,
  degerOlcekle,
  miktarUrlMetni,
} from '../veri/miktar';
import { type EvOlcusu, olcuGramMetni } from '../veri/olculer';
import { besinRotaHash } from '../veri/yonlendirme';
import stiller from './HizliBakisPaneli.module.css';

interface HizliBakisPaneliProps {
  readonly besin: Besin;
  readonly miktarGirdi: string;
  readonly olculer?: readonly EvOlcusu[];
  readonly gecerliGram: number;
  readonly gecersizGirdi: boolean;
  readonly onMiktarGirdiDegistir: (yeniGirdi: string) => void;
  readonly onDiyeteEkle: (besin: Besin, gram: number) => void;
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

const OGE_INDEKS = new Map<OgeKodu, number>(OGE_KODLARI.map((k, i) => [k, i]));

export function HizliBakisPaneli({
  besin,
  miktarGirdi,
  olculer = [],
  gecerliGram,
  gecersizGirdi,
  onMiktarGirdiDegistir,
  onDiyeteEkle,
  onKapat,
  onSatirDegistir,
}: HizliBakisPaneliProps) {
  const girdiRef = useRef<HTMLInputElement | null>(null);

  useEffect(() => {
    girdiRef.current?.focus();
    girdiRef.current?.select();
  }, [besin.id]);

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

  function degerGoster(kod: OgeKodu, birim: string): { metin: string; bos: boolean } {
    const idx = OGE_INDEKS.get(kod) ?? 0;
    const olcekli = degerOlcekle(besin.d[idx], gecerliGram);
    if (olcekli === null) return { metin: '—', bos: true };
    return { metin: besinDegerBicimle(olcekli, birim), bos: false };
  }

  const detayUrl = besinRotaHash(besin.id, miktarUrlMetni(gecerliGram));

  return (
    <div className={stiller.panel} role="region" aria-label={`${besin.ad_tr} hızlı bakış`}>
      <div className={stiller.miktarSutun}>
        <label className={stiller.miktarEtiket} htmlFor="hizli-bakis-miktar">
          Miktar
        </label>
        <input
          id="hizli-bakis-miktar"
          ref={girdiRef}
          type="text"
          className={stiller.miktarGirdi}
          value={miktarGirdi}
          onChange={(e) => onMiktarGirdiDegistir(e.target.value)}
          onKeyDown={tusBasildi}
          aria-invalid={gecersizGirdi}
        />
        {gecersizGirdi && (
          <span className={stiller.miktarIpucu}>örn. 150 g, 1 kg, 500 mg</span>
        )}
        {olculer.length > 0 && (
          <div className={stiller.olcuListe} aria-label="Ev ölçüleri">
            {olculer.slice(0, 5).map((o) => (
              <button
                key={o.ad}
                type="button"
                className={stiller.olcuDugme}
                title={o.kaynak}
                aria-pressed={miktarGirdi === o.ad}
                onClick={() => onMiktarGirdiDegistir(o.ad)}
              >
                {o.ad} <span className={stiller.olcuGram}>{olcuGramMetni(o.g)} g</span>
              </button>
            ))}
          </div>
        )}
      </div>

      <div className={stiller.degerSutun}>
        <div className={stiller.temelSatir}>
          {TEMEL_OGELER.map((oge) => {
            const { metin, bos } = degerGoster(oge.kod, oge.birim);
            return (
              <div key={oge.kod} className={stiller.temelOge}>
                <span className={stiller.temelAd}>{oge.ad}</span>
                <span className={stiller.temelDeger}>
                  {metin}
                  {!bos && <span className={stiller.temelBirim}>{oge.birim}</span>}
                </span>
              </div>
            );
          })}
        </div>

        <div className={stiller.altIzgara}>
          {ALT_OGELER.map((oge) => {
            const { metin, bos } = degerGoster(oge.kod, oge.birim);
            return (
              <div key={oge.kod} className={stiller.altSatir}>
                <span className={stiller.altAd}>{oge.ad}</span>
                <span className={stiller.altDeger}>
                  {metin}
                  {!bos ? ` ${oge.birim}` : ''}
                </span>
              </div>
            );
          })}
        </div>
      </div>

      <div className={stiller.eylemSutun}>
        <a href={detayUrl} className={stiller.baglanti}>
          tüm değerler
        </a>
        <button
          type="button"
          className={stiller.ekleDugme}
          onClick={() => onDiyeteEkle(besin, gecerliGram)}
        >
          diyete ekle
        </button>
      </div>
    </div>
  );
}
