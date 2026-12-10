import type { GrupEnerjiPayi, GrupKodu } from '../hesap/tipler';
import { sayiBicimle } from '../veri/arama';
import { GRUP_ADLARI, GrupIsareti } from './GrupIsareti';
import stiller from './TabakGrafigi.module.css';

interface TabakGrafigiProps {
  readonly paylar: readonly GrupEnerjiPayi[];
  readonly toplamKcal: number;
  readonly hedefKcal?: number;
  /** Listede satırları vurgulanan grup; tabak listesinde de seçili görünür. */
  readonly vurguluGrup?: GrupKodu | null;
  readonly onGrupTikla?: (grup: GrupKodu) => void;
}

const GRUP_CSS_VAR: Record<GrupKodu, string> = {
  tahil: 'var(--grup-tahil)',
  baklagil: 'var(--grup-baklagil)',
  et: 'var(--grup-et)',
  sut: 'var(--grup-sut)',
  sebze: 'var(--grup-sebze)',
  meyve: 'var(--grup-meyve)',
  yag: 'var(--grup-yag)',
  kuruyemis: 'var(--grup-kuruyemis)',
  seker: 'var(--grup-seker)',
  icecek: 'var(--grup-icecek)',
  baharat: 'var(--grup-baharat)',
};

function kutupsal(cx: number, cy: number, r: number, aciDerece: number) {
  const rad = ((aciDerece - 90) * Math.PI) / 180;
  return {
    x: cx + r * Math.cos(rad),
    y: cy + r * Math.sin(rad),
  };
}

function halkaDilimiYolu(
  cx: number,
  cy: number,
  disR: number,
  icR: number,
  baslangic: number,
  bitis: number,
): string {
  const disBas = kutupsal(cx, cy, disR, baslangic);
  const disBit = kutupsal(cx, cy, disR, bitis);
  const icBit = kutupsal(cx, cy, icR, bitis);
  const icBas = kutupsal(cx, cy, icR, baslangic);
  const buyukYay = bitis - baslangic > 180 ? 1 : 0;

  return [
    `M ${disBas.x} ${disBas.y}`,
    `A ${disR} ${disR} 0 ${buyukYay} 1 ${disBit.x} ${disBit.y}`,
    `L ${icBit.x} ${icBit.y}`,
    `A ${icR} ${icR} 0 ${buyukYay} 0 ${icBas.x} ${icBas.y}`,
    'Z',
  ].join(' ');
}

export function TabakGrafigi({
  paylar,
  toplamKcal,
  hedefKcal,
  vurguluGrup = null,
  onGrupTikla,
}: TabakGrafigiProps) {
  const cx = 110;
  const cy = 110;
  const disR = 104;
  const icR = 62;

  const hedefAsildi = hedefKcal !== undefined && hedefKcal > 0 && toplamKcal > hedefKcal;

  let mevcutAci = 0;

  return (
    <div className={stiller.kapsayici}>
      <svg
        className={stiller.svg}
        viewBox="0 0 220 220"
        role="img"
        aria-label={
          hedefKcal
            ? `Günlük enerji ${sayiBicimle(toplamKcal, 0)} / ${sayiBicimle(hedefKcal, 0)} kcal`
            : `Günlük enerji ${sayiBicimle(toplamKcal, 0)} kcal`
        }
      >
        {paylar.length === 0 ? (
          <circle
            cx={cx}
            cy={cy}
            r={(disR + icR) / 2}
            fill="none"
            stroke="var(--cizgi)"
            strokeWidth={disR - icR}
          />
        ) : paylar.length === 1 ? (
          <circle
            cx={cx}
            cy={cy}
            r={(disR + icR) / 2}
            fill="none"
            stroke={GRUP_CSS_VAR[paylar[0].grup]}
            strokeWidth={disR - icR}
          >
            <title>
              {GRUP_ADLARI[paylar[0].grup]}: {sayiBicimle(paylar[0].kcal, 0)} kcal (%100)
            </title>
          </circle>
        ) : (
          paylar.map((pay) => {
            const aci = (pay.yuzde / 100) * 360;
            const baslangic = mevcutAci;
            const bitis = mevcutAci + aci;
            mevcutAci = bitis;

            return (
              <path
                key={pay.grup}
                d={halkaDilimiYolu(cx, cy, disR, icR, baslangic, bitis)}
                fill={GRUP_CSS_VAR[pay.grup]}
                stroke="var(--zemin)"
                strokeWidth="2.5"
                strokeLinejoin="round"
              >
                <title>
                  {GRUP_ADLARI[pay.grup]}: {sayiBicimle(pay.kcal, 0)} kcal (%{sayiBicimle(pay.yuzde, 0)})
                </title>
              </path>
            );
          })
        )}

        <text
          x={cx}
          y={hedefKcal ? cy + 4 : cy + 12}
          textAnchor="middle"
          className={`${stiller.kcalRakam} ${hedefAsildi ? stiller.kcalAsim : ''}`}
        >
          {sayiBicimle(toplamKcal, 0)}
        </text>
        {hedefKcal !== undefined && hedefKcal > 0 && (
          <text x={cx} y={cy + 24} textAnchor="middle" className={stiller.hedefMetin}>
            / {sayiBicimle(hedefKcal, 0)} kcal
          </text>
        )}
      </svg>

      {paylar.length > 0 && (
        <ul className={stiller.grupListe} aria-label="Besin gruplarına göre enerji dağılımı">
          {paylar.map((pay) => {
            const secili = vurguluGrup === pay.grup;
            return (
              <li key={pay.grup} className={stiller.grupOge}>
                <button
                  type="button"
                  className={`${stiller.grupSatir} ${secili ? stiller.grupSatirSecili : ''}`}
                  aria-pressed={secili}
                  onClick={() => onGrupTikla?.(pay.grup)}
                  title={
                    secili
                      ? 'Vurguyu kaldır (Esc)'
                      : `${GRUP_ADLARI[pay.grup]} satırlarını listede vurgula`
                  }
                >
                  <span className={stiller.grupSol}>
                    <GrupIsareti grup={pay.grup} bicim="ikon" dekoratif />
                    <span className={stiller.grupAd}>{GRUP_ADLARI[pay.grup]}</span>
                  </span>
                  <span className={stiller.grupSag}>
                    <span>{sayiBicimle(pay.kcal, 0)} kcal</span>
                    <span className={stiller.grupYuzde}>%{sayiBicimle(pay.yuzde, 0)}</span>
                  </span>
                </button>
              </li>
            );
          })}
        </ul>
      )}

      <p className={stiller.ekranOkuyucu} role="status" aria-live="polite">
        {vurguluGrup
          ? `${GRUP_ADLARI[vurguluGrup]} satırları listede vurgulandı. Kaldırmak için tekrar seç ya da Esc'e bas.`
          : ''}
      </p>
    </div>
  );
}
