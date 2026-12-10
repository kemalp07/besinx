import { useEffect, useMemo, useState } from 'react';
import { toplam, yemekKalemleriCoz } from '../hesap';
import type { BesinHaritasi, OgeKodu, PisirmeYontemi, Yemek } from '../hesap/tipler';
import { OGE_META } from '../veri/arama';
import { besinDegerBicimle, yemekMiktarAyristir } from '../veri/miktar';
import { besinRotaHash } from '../veri/yonlendirme';
import { kaynakRotaHash, sartnameKisaAd, type KaynakVerisi } from '../veri/kaynaklar';
import stiller from './YemekSayfasi.module.css';

interface YemekSayfasiProps {
  readonly yemek: Yemek;
  readonly kaynaklar: KaynakVerisi;
  readonly besinHaritasi: BesinHaritasi;
  readonly miktarParam?: string;
  readonly onDiyeteYemekEkle: (
    yemek: Yemek,
    porsiyon: number,
    pisirmeYontemi?: PisirmeYontemi,
    elleYagGram?: number,
  ) => void;
}

const OGE_BLOKLARI: readonly { baslik: string; kodlar: readonly OgeKodu[] }[] = [
  {
    baslik: 'Enerji ve makrolar',
    kodlar: ['enerji_kcal', 'su_g', 'protein_g', 'karbonhidrat_g', 'seker_g', 'lif_g', 'yag_g'],
  },
  {
    baslik: 'Yağ asitleri ve kolesterol',
    kodlar: ['doymus_yag_g', 'tekli_doymamis_g', 'coklu_doymamis_g', 'kolesterol_mg'],
  },
  {
    baslik: 'Mineraller',
    kodlar: ['sodyum_mg', 'potasyum_mg', 'kalsiyum_mg', 'magnezyum_mg', 'fosfor_mg', 'demir_mg', 'cinko_mg'],
  },
  {
    baslik: 'Vitaminler',
    kodlar: [
      'vit_a_ug_rae', 'vit_d_ug', 'vit_e_mg', 'vit_k_ug', 'vit_c_mg',
      'tiamin_mg', 'riboflavin_mg', 'niasin_mg', 'vit_b6_mg', 'vit_b12_ug', 'folat_ug_dfe',
    ],
  },
];

const OGE_META_HARITA = new Map(OGE_META.map((m) => [m.kod, m]));

const DURUM_AD: Record<Yemek['durum'], string> = {
  hazir: 'hazır',
  zayif: 'zayıf',
  taslak: 'taslak',
};

const KIZARTMA_TIP_AD: Record<string, string> = {
  et_galetasiz: 'galetasız et',
  et_galetali: 'galetalı et',
  patates: 'patates',
  patlican: 'patlıcan',
  hamur: 'hamur',
  diger: 'diğer',
};

export function YemekSayfasi({
  yemek,
  kaynaklar,
  besinHaritasi,
  miktarParam,
  onDiyeteYemekEkle,
}: YemekSayfasiProps) {
  const [miktarGirdi, setMiktarGirdi] = useState('1 porsiyon');
  const [porsiyon, setPorsiyon] = useState(1);
  const [gecersizGirdi, setGecersizGirdi] = useState(false);
  const [yontem, setYontem] = useState<PisirmeYontemi>(
    yemek.pisirme_tipi === 'kizartma' ? 'kizartma' : 'firin',
  );
  const [elleYagGirdi, setElleYagGirdi] = useState('');

  useEffect(() => {
    if (miktarParam) {
      const cozulmus = yemekMiktarAyristir(miktarParam, yemek.porsiyon.pismis_g);
      if (cozulmus) {
        setPorsiyon(cozulmus.porsiyon);
        setMiktarGirdi(
          cozulmus.birim === 'porsiyon'
            ? `${Number(cozulmus.porsiyon.toFixed(2)).toLocaleString('tr-TR')} porsiyon`
            : miktarParam,
        );
        setGecersizGirdi(false);
      }
    } else {
      setMiktarGirdi('1 porsiyon');
      setPorsiyon(1);
      setGecersizGirdi(false);
    }
    setYontem(yemek.pisirme_tipi === 'kizartma' ? 'kizartma' : 'firin');
    setElleYagGirdi('');
  }, [yemek.id, yemek.pisirme_tipi, yemek.porsiyon.pismis_g, miktarParam]);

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

  const yuzGramOzet = useMemo(() => {
    if (!yemek.porsiyon.pismis_g || yemek.porsiyon.pismis_g <= 0) return null;
    const oran = 100 / yemek.porsiyon.pismis_g;
    const coz100 = yemekKalemleriCoz(yemek, oran, yontem, elleYagGram);
    return toplam(coz100.kalemler, besinHaritasi);
  }, [yemek, yontem, elleYagGram, besinHaritasi]);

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

  const kizartmaBolumuGoster = yemek.kizartma_secilebilir || yemek.pisirme_tipi === 'kizartma';

  return (
    <main>
      <a href="#/veritabani" className={stiller.geriBaglanti}>
        ← Veritabanı
      </a>

      <header className={stiller.ust}>
        <h1 className={stiller.baslik}>{yemek.ad}</h1>
        <div className={stiller.metaSatir}>
          <span>Standart yemek ({yemek.varyant})</span>
          <span>·</span>
          <span>Durum: {DURUM_AD[yemek.durum]}</span>
          <span>·</span>
          <span>{yemek.kaynak_sayisi} kurum şartnamesi</span>
          <span>·</span>
          <span>1 porsiyon: {yemek.porsiyon.cig_g} g çiğ</span>
          {yemek.porsiyon.pismis_g && (
            <>
              <span>·</span>
              <span>≈ {yemek.porsiyon.pismis_g} g pişmiş</span>
            </>
          )}
          {yemek.pisirme_tipi === 'kizartma' && (
            <>
              <span>·</span>
              <span>Kızartma</span>
            </>
          )}
        </div>
      </header>

      <div className={stiller.kontrolSeridi}>
        <div className={stiller.miktarSatir}>
          <label htmlFor="yemek-sayfa-miktar" className={stiller.miktarEtiket}>
            Miktar
          </label>
          <input
            id="yemek-sayfa-miktar"
            type="text"
            className={stiller.miktarGirdi}
            value={miktarGirdi}
            onChange={(e) => miktarDegistir(e.target.value)}
            aria-invalid={gecersizGirdi}
          />
          <span className={stiller.miktarIpucu}>
            {gecersizGirdi
              ? yemek.porsiyon.pismis_g
                ? 'örn. 1 porsiyon, 1,5 porsiyon, 200 g'
                : 'örn. 1 porsiyon, 1,5 porsiyon'
              : ''}
          </span>
        </div>

        <button
          type="button"
          className={stiller.birincilDugme}
          onClick={() => onDiyeteYemekEkle(yemek, porsiyon, yontem, elleYagGram)}
        >
          Diyete ekle
        </button>
      </div>

      {kizartmaBolumuGoster && (
        <section className={stiller.kizartmaBolum} aria-label="Pişirme yöntemi ve kızartma hesabı">
          <h2 className={stiller.bolumBaslik}>Kızartma</h2>
          <div className={stiller.secimSatir}>
            {yemek.kizartma_secilebilir ? (
              <>
                <button
                  type="button"
                  className={`${stiller.secimDugme} ${yontem === 'firin' ? stiller.secimAktif : ''}`}
                  aria-pressed={yontem === 'firin'}
                  onClick={() => {
                    setYontem('firin');
                    setElleYagGirdi('');
                  }}
                >
                  Fırında
                </button>
                <span className={stiller.ikincil}>·</span>
                <button
                  type="button"
                  className={`${stiller.secimDugme} ${yontem === 'kizartma' ? stiller.secimAktif : ''}`}
                  aria-pressed={yontem === 'kizartma'}
                  onClick={() => setYontem('kizartma')}
                >
                  Kızartma
                </button>
              </>
            ) : (
              <span>Kesin kızartma yemeği</span>
            )}
          </div>

          {cozulmus.kizartmaSonucu && (
            <div className={stiller.kizartmaDetay}>
              {yontem === 'firin' ? (
                <div>Fırında (tarifteki hal) — tarifteki yağın tamamı dahil.</div>
              ) : (
                <>
                  <div>
                    <strong>{cozulmus.kizartmaSonucu.elle ? 'elle' : 'tahmini'}</strong> ·{' '}
                    {cozulmus.kizartmaSonucu.yontemEtiketi}
                  </div>
                  {cozulmus.kizartmaSonucu.not && <div>{cozulmus.kizartmaSonucu.not}</div>}
                  <div className={stiller.elleSatir}>
                    <label htmlFor="yemek-elle-yag">Kızartma yağı (1 pors., g):</label>
                    <input
                      id="yemek-elle-yag"
                      type="text"
                      className={stiller.elleGirdi}
                      value={elleYagGirdi}
                      onChange={(e) => setElleYagGirdi(e.target.value)}
                      placeholder={String(Number(cozulmus.kizartmaSonucu.yagGram.toFixed(1)))}
                    />
                    {elleYagGirdi !== '' && (
                      <button
                        type="button"
                        className={stiller.sifirlaDugme}
                        onClick={() => setElleYagGirdi('')}
                      >
                        sıfırla
                      </button>
                    )}
                  </div>
                </>
              )}
            </div>
          )}
        </section>
      )}

      <section aria-label="Besin değerleri">
        <h2 className={stiller.bolumBaslik}>Besin değerleri</h2>
        {OGE_BLOKLARI.map((blok) => (
          <div key={blok.baslik}>
            <h3 className={stiller.ogeGrupBaslik}>{blok.baslik}</h3>
            <table className={stiller.tablo}>
              <thead>
                <tr>
                  <th>Besin ögesi</th>
                  <th className={stiller.sag}>
                    {Number(porsiyon.toFixed(2)).toLocaleString('tr-TR')} porsiyon
                  </th>
                  {yuzGramOzet && <th className={stiller.sag}>100 g pişmiş</th>}
                </tr>
              </thead>
              <tbody>
                {blok.kodlar.map((kod) => {
                  const meta = OGE_META_HARITA.get(kod);
                  const birim = meta?.birim ?? '';
                  const top = ozet[kod];
                  const top100 = yuzGramOzet ? yuzGramOzet[kod] : null;
                  return (
                    <tr key={kod}>
                      <td>{meta?.ad ?? kod}</td>
                      <td className={stiller.sag}>
                        {besinDegerBicimle(top.deger, birim)} {birim}
                        {top.eksikKalem > 0 && (
                          <span className={stiller.ikincil}> ({top.eksikKalem} eksik)</span>
                        )}
                      </td>
                      {top100 && (
                        <td className={stiller.sag}>
                          {besinDegerBicimle(top100.deger, birim)} {birim}
                        </td>
                      )}
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
        ))}
      </section>

      <section aria-label="Malzemeler">
        <h2 className={stiller.bolumBaslik}>Malzemeler (1 porsiyon)</h2>
        <table className={stiller.tablo}>
          <thead>
            <tr>
              <th>Malzeme</th>
              <th className={stiller.sag}>Gram</th>
              <th className={stiller.sag}>Kaynak aralığı</th>
              <th>Not</th>
            </tr>
          </thead>
          <tbody>
            {yemek.malzemeler.map((m, i) => {
              const notlar: string[] = [];
              if (!m.besin_id) notlar.push('eşlenmemiş');
              if (m.yaklasik) notlar.push('yaklaşık');
              if (m.kizartilan) {
                const tip = m.kizartma_tipi ? KIZARTMA_TIP_AD[m.kizartma_tipi] ?? m.kizartma_tipi : '';
                notlar.push(tip ? `kızartılan (${tip})` : 'kızartılan');
              }
              return (
                <tr key={`${m.besin_id || m.ad}:${i}`}>
                  <td>
                    {m.besin_id ? (
                      <a href={besinRotaHash(m.besin_id, `${m.g_porsiyon}g`)} className={stiller.malzemeBaglanti}>
                        {m.ad}
                      </a>
                    ) : (
                      m.ad
                    )}
                  </td>
                  <td className={stiller.sag}>
                    {(m.g_porsiyon * porsiyon).toLocaleString('tr-TR', {
                      minimumFractionDigits: 1,
                      maximumFractionDigits: 1,
                    })}{' '}
                    g
                  </td>
                  <td className={`${stiller.sag} ${stiller.ikincil}`}>
                    {m.aralik[0]}–{m.aralik[1]} g
                  </td>
                  <td className={stiller.ikincil}>{notlar.join(' · ') || '—'}</td>
                </tr>
              );
            })}
          </tbody>
        </table>

        {yemek.opsiyonel.length > 0 && (
          <p className={stiller.ikincil}>
            Opsiyonel malzemeler (kaynakların yarısından azında):{' '}
            {yemek.opsiyonel.map((o) => `${o.ad} (${o.kac_kaynakta})`).join(', ')}
          </p>
        )}
      </section>

      {yemek.uyarilar.length > 0 && (
        <section aria-label="Uyarılar">
          <h2 className={stiller.bolumBaslik}>Notlar ve uyarılar</h2>
          <ul className={stiller.uyariListe}>
            {yemek.uyarilar.map((u, i) => (
              <li key={i}>{u}</li>
            ))}
          </ul>
        </section>
      )}

      <section aria-label="Kaynaklar">
        <h2 className={stiller.bolumBaslik}>Kaynak şartnameler ({yemek.kaynak_sayisi})</h2>
        <ul className={stiller.kaynakListe}>
          {yemek.kaynaklar.map((k, i) => (
            <li key={`${k.belge}:${i}`}>
              <a href={kaynakRotaHash(k.belge)}>{sartnameKisaAd(k.belge, kaynaklar)}</a>
              {k.sayfa > 0 ? ` · s. ${k.sayfa}` : ''}
              {k.kopya_grubu ? ' · aynı şablon, tek kaynak sayılır' : ''}
            </li>
          ))}
        </ul>
      </section>
    </main>
  );
}
