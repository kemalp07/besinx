import { useEffect, useMemo, useState } from 'react';
import { OGE_KODLARI, type Besin, type KaynakKodu, type OgeKodu } from '../hesap/tipler';
import {
  KAYNAK_KISA,
  OGE_META,
  besinAra,
  kokenEtiketi,
  yerineOnerileri,
} from '../veri/arama';
import {
  besinDegerBicimle,
  degerOlcekle,
  miktarAyristir,
  miktarGosterimMetni,
  miktarUrlMetni,
} from '../veri/miktar';
import { type EvOlcusu, olcuGramMetni, olcuSozluguOlustur } from '../veri/olculer';
import { besinRotaHash } from '../veri/yonlendirme';
import { GRUP_ADLARI, GrupIsareti } from './GrupIsareti';
import stiller from './BesinSayfasi.module.css';

interface BesinSayfasiProps {
  readonly besin: Besin;
  readonly tumBesinler: readonly Besin[];
  readonly miktarParam?: string;
  readonly olculer?: readonly EvOlcusu[];
  readonly onDiyeteEkle: (besin: Besin, gram: number) => void;
}

const KAYNAK_UZUN: Record<KaynakKodu, string> = {
  BLS_4_0: 'BLS 4.0',
  USDA_FOUNDATION: 'USDA Foundation',
  USDA_SR: 'USDA SR',
  TR_LITERATUR: 'Türk literatürü',
};

const OGE_BLOKLARI: readonly { baslik: string; kodlar: readonly OgeKodu[] }[] = [
  {
    baslik: 'Enerji ve makrolar',
    kodlar: [
      'enerji_kcal',
      'su_g',
      'protein_g',
      'karbonhidrat_g',
      'seker_g',
      'lif_g',
      'yag_g',
    ],
  },
  {
    baslik: 'Yağ asitleri ve kolesterol',
    kodlar: ['doymus_yag_g', 'tekli_doymamis_g', 'coklu_doymamis_g', 'kolesterol_mg'],
  },
  {
    baslik: 'Mineraller',
    kodlar: [
      'sodyum_mg',
      'potasyum_mg',
      'kalsiyum_mg',
      'magnezyum_mg',
      'fosfor_mg',
      'demir_mg',
      'cinko_mg',
    ],
  },
  {
    baslik: 'Vitaminler',
    kodlar: [
      'vit_a_ug_rae',
      'vit_d_ug',
      'vit_e_mg',
      'vit_k_ug',
      'vit_c_mg',
      'tiamin_mg',
      'riboflavin_mg',
      'niasin_mg',
      'vit_b6_mg',
      'vit_b12_ug',
      'folat_ug_dfe',
    ],
  },
];

const OGE_INDEKS = new Map<OgeKodu, number>(OGE_KODLARI.map((k, i) => [k, i]));
const OGE_META_HARITA = new Map(OGE_META.map((m) => [m.kod, m]));

function kaynakKoduAyir(id: string): string {
  const idx = id.indexOf(':');
  return idx === -1 ? id : id.slice(idx + 1);
}

function kaynakDipnotu(besin: Besin): string {
  const kod = kaynakKoduAyir(besin.id);
  if (besin.kaynak === 'TR_LITERATUR' && besin.kaynakca) {
    const k = besin.kaynakca;
    const baglanti = k.doi ? `DOI: ${k.doi}` : k.url;
    return `Kaynak: ${k.metin}${baglanti ? ` ${baglanti}` : ''} · Lisans: ${k.lisans}`;
  }
  if (besin.kaynak === 'BLS_4_0') {
    return `Kaynak: Max Rubner-Institut (2025), Bundeslebensmittelschlüssel (BLS) 4.0 (${kod}), DOI: 10.25826/Data20251217-134202-0`;
  }
  return `Kaynak: USDA FoodData Central (${KAYNAK_UZUN[besin.kaynak]}, FDC ID: ${kod})`;
}

export function BesinSayfasi({
  besin,
  tumBesinler,
  miktarParam,
  olculer = [],
  onDiyeteEkle,
}: BesinSayfasiProps) {
  const olcuSozlugu = useMemo(() => olcuSozluguOlustur(olculer), [olculer]);
  const baslangic = useMemo(() => {
    if (miktarParam) {
      const cozulmus = miktarAyristir(miktarParam);
      if (cozulmus) {
        return { metin: miktarGosterimMetni(cozulmus.gram), gram: cozulmus.gram };
      }
    }
    return { metin: '100 g', gram: 100 };
  }, [miktarParam]);

  const [miktarGirdi, setMiktarGirdi] = useState(baslangic.metin);
  const [gecerliGram, setGecerliGram] = useState(baslangic.gram);
  const [gecersizGirdi, setGecersizGirdi] = useState(false);

  const [karsilastirAcik, setKarsilastirAcik] = useState(false);
  const [karsilastirSorgu, setKarsilastirSorgu] = useState('');
  const [ikinciBesin, setIkinciBesin] = useState<Besin | null>(null);

  useEffect(() => {
    setMiktarGirdi(baslangic.metin);
    setGecerliGram(baslangic.gram);
    setGecersizGirdi(false);
  }, [besin.id, baslangic.metin, baslangic.gram]);

  const karsilastirSonuclari = useMemo(() => {
    if (!karsilastirSorgu.trim()) return [];
    return besinAra(karsilastirSorgu, tumBesinler, [], 6)
      .map((s) => s.besin)
      .filter((b) => b.id !== besin.id);
  }, [karsilastirSorgu, tumBesinler, besin.id]);

  const benzerler = useMemo(
    () => yerineOnerileri(besin, tumBesinler, [], 5),
    [besin, tumBesinler],
  );

  function miktarDegistir(yeniGirdi: string) {
    setMiktarGirdi(yeniGirdi);
    const cozulmus = miktarAyristir(yeniGirdi, olcuSozlugu);
    if (cozulmus) {
      setGecerliGram(cozulmus.gram);
      setGecersizGirdi(false);
    } else {
      setGecersizGirdi(true);
    }
  }

  const orijinalAdlar = [besin.ad_en, besin.ad_de].filter(Boolean).join(' · ');
  const kaynakKod = kaynakKoduAyir(besin.id);
  const kokenMetni = kokenEtiketi(besin.koken);

  return (
    <main>
      <a href="#/veritabani" className={stiller.geriBaglanti}>
        ← Veritabanı
      </a>

      <header className={stiller.ust}>
        <div className={stiller.ustSol}>
          <h1 className={stiller.baslik}>{besin.ad_tr}</h1>
          {orijinalAdlar && <p className={stiller.orijinalAd}>{orijinalAdlar}</p>}
          <div className={stiller.kaynakSatir}>
            <GrupIsareti grup={besin.grup} bicim="kare" dekoratif />
            <span>{GRUP_ADLARI[besin.grup]}</span>
            <span>·</span>
            <span>
              {kokenMetni
                ? `Veri kökeni: ${kokenMetni} · ${KAYNAK_UZUN[besin.kaynak]} (${kaynakKod})`
                : `${KAYNAK_UZUN[besin.kaynak]} · ${kaynakKod}`}
            </span>
            {besin.kh_yontem.startsWith('farktan,') && besin.kh_yontem.includes('lif dahil') && (
              <>
                <span>·</span>
                <span>karbonhidrat lif dahil</span>
              </>
            )}
          </div>
          {besin.tutarsizlik && (
            <p className={stiller.tutarsizlik}>
              Kaynak verisinde tutarsızlık: {besin.tutarsizlik}. Değerler kaynaktaki gibi gösteriliyor.
            </p>
          )}
          {besin.hesap_notu && besin.hesap_notu.length > 0 && (
            <details className={stiller.hesapNotu}>
              <summary>Değerler makaleden nasıl alındı</summary>
              <ul>
                {besin.hesap_notu.map((n) => (
                  <li key={n}>{n}</li>
                ))}
              </ul>
            </details>
          )}
        </div>

        <img
          src={`/ikonlar/cizim/${besin.grup}.svg`}
          alt={GRUP_ADLARI[besin.grup]}
          width={96}
          height={96}
          className={stiller.cizim}
        />
      </header>

      <div className={stiller.kontrolSeridi}>
        <div className={stiller.miktarGrup}>
          <div className={stiller.miktarSatir}>
            <label htmlFor="besin-sayfa-miktar" className={stiller.miktarEtiket}>
              Miktar
            </label>
            <input
              id="besin-sayfa-miktar"
              type="text"
              className={stiller.miktarGirdi}
              value={miktarGirdi}
              onChange={(e) => miktarDegistir(e.target.value)}
              aria-invalid={gecersizGirdi}
            />
          </div>
          {gecersizGirdi && (
            <span className={stiller.miktarIpucu}>
              {olculer.length > 0 ? 'örn. 150 g, 2 ' + olculer[0].ad.replace(/^1 /, '') : 'örn. 150 g, 1 kg, 500 mg'}
            </span>
          )}
          {olculer.length > 0 && (
            <div className={stiller.olcuSatiri} aria-label="Ev ölçüleri">
              {olculer.map((o) => (
                <button
                  key={o.ad}
                  type="button"
                  className={stiller.olcuDugme}
                  title={o.kaynak}
                  aria-pressed={miktarGirdi === o.ad}
                  onClick={() => miktarDegistir(o.ad)}
                >
                  {o.ad} <span className={stiller.olcuGram}>{olcuGramMetni(o.g)} g</span>
                </button>
              ))}
            </div>
          )}
          {olculer.length > 0 && (
            <details className={stiller.olcuKaynak}>
              <summary>Ölçüler nereden geliyor?</summary>
              <p>
                Bardak ve kaşık ölçüleri yoğunluktan hesaplanır: su bardağı 200 ml, çay bardağı 100 ml,
                yemek kaşığı 15 ml, tatlı kaşığı 10 ml, çay kaşığı 5 ml. Adet ve dilim ağırlıkları olduğu
                gibi alınır. Gram, yenilebilir kısımdır. Değerler yaklaşıktır.
              </p>
              <ul>
                {olculer.map((o) => (
                  <li key={o.ad}>
                    <strong>{o.ad}:</strong> {o.kaynak}
                  </li>
                ))}
              </ul>
            </details>
          )}
        </div>

        <div className={stiller.dugmeler}>
          <button
            type="button"
            className={stiller.birincilDugme}
            onClick={() => onDiyeteEkle(besin, gecerliGram)}
          >
            Diyete ekle
          </button>
          <button
            type="button"
            className={stiller.ikincilDugme}
            onClick={() => {
              if (ikinciBesin) {
                setIkinciBesin(null);
                setKarsilastirAcik(false);
                setKarsilastirSorgu('');
              } else {
                setKarsilastirAcik((a) => !a);
              }
            }}
          >
            {ikinciBesin ? 'Karşılaştırmayı kapat' : 'Karşılaştır'}
          </button>
        </div>

        {karsilastirAcik && !ikinciBesin && (
          <div className={stiller.karsilastirArama}>
            <input
              type="text"
              className={stiller.karsilastirGirdi}
              value={karsilastirSorgu}
              autoFocus
              onChange={(e) => setKarsilastirSorgu(e.target.value)}
              onKeyDown={(e) => {
                if (e.key === 'Escape') {
                  setKarsilastirAcik(false);
                  setKarsilastirSorgu('');
                } else if (e.key === 'Enter' && karsilastirSonuclari.length > 0) {
                  e.preventDefault();
                  setIkinciBesin(karsilastirSonuclari[0]);
                  setKarsilastirAcik(false);
                  setKarsilastirSorgu('');
                }
              }}
              placeholder="Karşılaştırılacak ikinci besini ara"
              aria-label="Karşılaştırılacak ikinci besini ara"
            />
            {karsilastirSonuclari.length > 0 && (
              <ul className={stiller.karsilastirListe} role="listbox">
                {karsilastirSonuclari.map((aday) => (
                  <li
                    key={aday.id}
                    role="option"
                    aria-selected="false"
                    className={stiller.karsilastirOge}
                    onMouseDown={(e) => {
                      e.preventDefault();
                      setIkinciBesin(aday);
                      setKarsilastirAcik(false);
                      setKarsilastirSorgu('');
                    }}
                  >
                    <GrupIsareti grup={aday.grup} bicim="kare" dekoratif />
                    <span>{aday.ad_tr}</span>
                  </li>
                ))}
              </ul>
            )}
          </div>
        )}
      </div>

      {ikinciBesin && (
        <div className={stiller.karsilastirBaslik}>
          <span>Besin ögesi ({miktarGosterimMetni(gecerliGram)})</span>
          <span className={stiller.karsilastirAdSutun}>{besin.ad_tr}</span>
          <span className={stiller.karsilastirAdSutun}>
            <span>{ikinciBesin.ad_tr}</span>
            <button
              type="button"
              className={stiller.kapatDugme}
              onClick={() => setIkinciBesin(null)}
              aria-label="İkinci besini kaldır"
            >
              ×
            </button>
          </span>
        </div>
      )}

      <div className={ikinciBesin ? stiller.bloklarTek : stiller.bloklar}>
        {OGE_BLOKLARI.map((blok) => (
          <section key={blok.baslik} aria-label={blok.baslik}>
            <h2 className={stiller.blokBaslik}>{blok.baslik}</h2>
            <div className={stiller.ogeTablo}>
              {blok.kodlar.map((kod) => {
                const idx = OGE_INDEKS.get(kod) ?? 0;
                const meta = OGE_META_HARITA.get(kod)!;
                const deger1 = degerOlcekle(besin.d[idx], gecerliGram);
                const metin1 = besinDegerBicimle(deger1, meta.birim);

                if (ikinciBesin) {
                  const deger2 = degerOlcekle(ikinciBesin.d[idx], gecerliGram);
                  const metin2 = besinDegerBicimle(deger2, meta.birim);
                  return (
                    <div key={kod} className={stiller.ogeSatirKarsilastir}>
                      <span className={stiller.ogeAd}>{meta.ad}</span>
                      <span className={`${stiller.ogeDeger} ${deger1 === null ? stiller.ogeBos : ''}`}>
                        {metin1}
                        {deger1 !== null ? ` ${meta.birim}` : ''}
                      </span>
                      <span className={`${stiller.ogeDeger} ${deger2 === null ? stiller.ogeBos : ''}`}>
                        {metin2}
                        {deger2 !== null ? ` ${meta.birim}` : ''}
                      </span>
                    </div>
                  );
                }

                return (
                  <div key={kod} className={stiller.ogeSatir}>
                    <span className={stiller.ogeAd}>{meta.ad}</span>
                    <span className={`${stiller.ogeDeger} ${deger1 === null ? stiller.ogeBos : ''}`}>
                      {deger1 === null ? '— · ölçülmemiş' : `${metin1} ${meta.birim}`}
                    </span>
                  </div>
                );
              })}
            </div>
          </section>
        ))}
      </div>

      {benzerler.length > 0 && (
        <section className={stiller.benzerBolum} aria-label="Benzer besinler">
          <h2 className={stiller.blokBaslik}>Benzerleri</h2>
          <ul className={stiller.benzerListe}>
            {benzerler.map((b) => {
              const kcal = degerOlcekle(b.d[0], gecerliGram);
              return (
                <li key={b.id} className={stiller.benzerSatir}>
                  <a
                    href={besinRotaHash(b.id, miktarUrlMetni(gecerliGram))}
                    className={stiller.benzerBaglanti}
                  >
                    {b.ad_tr}
                  </a>
                  <span className={stiller.benzerKcal}>
                    {besinDegerBicimle(kcal, 'kcal')} kcal · {KAYNAK_KISA[b.kaynak]}
                  </span>
                </li>
              );
            })}
          </ul>
        </section>
      )}

      <footer className={stiller.dipnot}>
        <div>{kaynakDipnotu(besin)}</div>
        {ikinciBesin && <div>{kaynakDipnotu(ikinciBesin)}</div>}
      </footer>
    </main>
  );
}
