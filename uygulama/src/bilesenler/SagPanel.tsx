import { useState } from 'react';
import type {
  BesinToplami,
  GrupEnerjiPayi,
  GrupKodu,
  KaynakKodu,
  Kurallar,
  MakroYuzdeleri,
  OgeKodu,
  Uyari,
} from '../hesap/tipler';
import { KAYNAK_KISA, OGE_META, sayiBicimle } from '../veri/arama';
import { TabakGrafigi } from './TabakGrafigi';
import stiller from './SagPanel.module.css';

interface SagPanelProps {
  readonly toplam: BesinToplami;
  readonly makrolar: MakroYuzdeleri;
  readonly grupPaylari: readonly GrupEnerjiPayi[];
  readonly gunUyarilari: readonly Uyari[];
  readonly kurallar: Kurallar;
  readonly kaynaklar: readonly KaynakKodu[];
  readonly vurguluGrup?: GrupKodu | null;
  readonly onGrupTikla?: (grup: GrupKodu) => void;
}

const OZET_MIKROLAR: readonly {
  kod: OgeKodu;
  ad: string;
  birim: string;
  ondalik: number;
}[] = [
  { kod: 'lif_g', ad: 'Lif', birim: 'g', ondalik: 1 },
  { kod: 'demir_mg', ad: 'Demir', birim: 'mg', ondalik: 1 },
  { kod: 'kalsiyum_mg', ad: 'Kalsiyum', birim: 'mg', ondalik: 0 },
  { kod: 'sodyum_mg', ad: 'Sodyum', birim: 'mg', ondalik: 0 },
];

export function SagPanel({
  toplam,
  makrolar,
  grupPaylari,
  gunUyarilari,
  kurallar,
  kaynaklar,
  vurguluGrup = null,
  onGrupTikla,
}: SagPanelProps) {
  const [tumDegerlerAcik, setTumDegerlerAcik] = useState(false);

  const sodyumAsildi =
    kurallar.sodyumUst !== undefined &&
    kurallar.sodyumUst > 0 &&
    toplam.sodyum_mg.deger > kurallar.sodyumUst;

  const eksikNotlar: string[] = [];
  if (makrolar.eksikVeri) {
    eksikNotlar.push('Bazı besinlerde makro verisi yok');
  }
  for (const mikro of OZET_MIKROLAR) {
    const eksik = toplam[mikro.kod].eksikKalem;
    if (eksik > 0) {
      eksikNotlar.push(`${eksik} besinde ${mikro.ad.toLocaleLowerCase('tr-TR')} verisi yok`);
    }
  }

  const digerUyarilar = gunUyarilari.filter((u) => u.kod !== 'sodyum_yuksek');

  return (
    <aside className={stiller.panel} aria-label="Günlük besin özeti">
      <TabakGrafigi
        paylar={grupPaylari}
        toplamKcal={toplam.enerji_kcal.deger}
        hedefKcal={kurallar.hedefKcal}
        vurguluGrup={vurguluGrup}
        onGrupTikla={onGrupTikla}
      />

      <div className={stiller.makrolar} aria-label="Makro dağılımı">
        <div className={stiller.makroSatir}>
          <span className={stiller.makroAd}>Protein</span>
          <span className={stiller.makroDegerler}>
            <span className={stiller.makroYuzde}>%{sayiBicimle(makrolar.protein, 0)}</span>
            <span className={stiller.makroGram}>{sayiBicimle(toplam.protein_g.deger, 1)} g</span>
          </span>
        </div>
        <div className={stiller.makroSatir}>
          <span className={stiller.makroAd}>Karbonhidrat</span>
          <span className={stiller.makroDegerler}>
            <span className={stiller.makroYuzde}>%{sayiBicimle(makrolar.karbonhidrat, 0)}</span>
            <span className={stiller.makroGram}>
              {sayiBicimle(toplam.karbonhidrat_g.deger, 1)} g
            </span>
          </span>
        </div>
        <div className={stiller.makroSatir}>
          <span className={stiller.makroAd}>Yağ</span>
          <span className={stiller.makroDegerler}>
            <span className={stiller.makroYuzde}>%{sayiBicimle(makrolar.yag, 0)}</span>
            <span className={stiller.makroGram}>{sayiBicimle(toplam.yag_g.deger, 1)} g</span>
          </span>
        </div>
      </div>

      <div className={stiller.mikrolar} aria-label="Seçili mikro besin ögeleri">
        {OZET_MIKROLAR.map((mikro) => {
          const deger = toplam[mikro.kod].deger;
          const sodyumSatiri = mikro.kod === 'sodyum_mg';
          const uyariVar = sodyumSatiri && sodyumAsildi;

          return (
            <div
              key={mikro.kod}
              className={`${stiller.mikroSatir} ${uyariVar ? stiller.mikroUyari : ''}`}
            >
              <span className={stiller.mikroAdGrup}>
                <span>{mikro.ad}</span>
                {uyariVar && (
                  <span className={stiller.mikroUyariEtiket}>sodyum yüksek</span>
                )}
              </span>
              <span className={stiller.mikroDeger}>
                {sayiBicimle(deger, mikro.ondalik)}
                {sodyumSatiri && kurallar.sodyumUst !== undefined
                  ? ` / ${sayiBicimle(kurallar.sodyumUst, 0)} ${mikro.birim}`
                  : ` ${mikro.birim}`}
              </span>
            </div>
          );
        })}
      </div>

      <button
        type="button"
        className={stiller.tumDegerlerDugme}
        aria-expanded={tumDegerlerAcik}
        onClick={() => setTumDegerlerAcik((acik) => !acik)}
      >
        {tumDegerlerAcik ? 'tüm değerleri gizle' : 'tüm değerler'}
      </button>

      {tumDegerlerAcik && (
        <div className={stiller.tumDegerlerListe} aria-label="Tüm 29 besin ögesi">
          {OGE_META.map((oge) => {
            const ogeSonuc = toplam[oge.kod];
            return (
              <div key={oge.kod} className={stiller.tumDegerSatir}>
                <span>
                  {oge.ad}
                  {ogeSonuc.eksikKalem > 0
                    ? ` (${ogeSonuc.eksikKalem} besinde veri yok)`
                    : ''}
                </span>
                <span className={stiller.mikroDeger}>
                  {sayiBicimle(ogeSonuc.deger, oge.ondalik)} {oge.birim}
                </span>
              </div>
            );
          })}
        </div>
      )}

      {eksikNotlar.length > 0 && (
        <div className={stiller.eksikNotlar}>
          {eksikNotlar.map((not) => (
            <span key={not} className={stiller.eksikNot}>
              {not}
            </span>
          ))}
        </div>
      )}

      {digerUyarilar.length > 0 && (
        <div className={stiller.uyariListe} role="status">
          {digerUyarilar.map((u, idx) => (
            <span key={`${u.kod}:${idx}`} className={stiller.uyariSatir}>
              {u.mesaj}
            </span>
          ))}
        </div>
      )}

      {kaynaklar.length > 0 && (
        <footer className={stiller.kaynakSatir}>
          Kaynak: {kaynaklar.map((k) => KAYNAK_KISA[k]).join(' · ')}
        </footer>
      )}
    </aside>
  );
}
