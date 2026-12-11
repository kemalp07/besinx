import { useEffect } from 'react';
import type { KaynakVerisi } from '../veri/kaynaklar';
import stiller from './KaynaklarSayfasi.module.css';

interface KaynaklarSayfasiProps {
  readonly veri: KaynakVerisi;
  /** Yemek sayfasından gelinen şartname kodu: o satıra kaydırılır ve vurgulanır. */
  readonly secili?: string;
}

function sayiBicimle(n: number): string {
  return n.toLocaleString('tr-TR');
}

export function KaynaklarSayfasi({ veri, secili }: KaynaklarSayfasiProps) {
  useEffect(() => {
    if (!secili) return;
    const satir = document.getElementById(`kaynak-${secili}`);
    satir?.scrollIntoView({ block: 'center' });
  }, [secili]);

  const toplamBesin = veri.bilesim_tablolari.reduce((t, k) => t + k.besin_sayisi, 0);

  return (
    <main className={stiller.sayfa}>
      <h1 className={stiller.baslik}>Kaynaklar</h1>
      <p className={stiller.giris}>
        Ekrandaki her değer aşağıdaki kaynaklardan birine dayanır. Değer uydurulmaz; kaynakta
        olmayan değer «veri yok» olarak görünür.
      </p>

      <section aria-labelledby="baslik-tablolar" className={stiller.bolum}>
        <h2 id="baslik-tablolar" className={stiller.bolumBaslik}>
          Besin bileşim tabloları
        </h2>
        <p className={stiller.not}>
          {sayiBicimle(toplamBesin)} besin. Aynı besin birden fazla tabloda varsa öncelik BLS,
          sonra USDA Foundation, sonra USDA SR.
        </p>
        <table className={stiller.tablo}>
          <thead>
            <tr>
              <th>Tablo</th>
              <th>Kurum</th>
              <th className={stiller.sag}>Yıl</th>
              <th className={stiller.sag}>Besin</th>
              <th>Lisans</th>
            </tr>
          </thead>
          <tbody>
            {veri.bilesim_tablolari.map((t) => (
              <tr key={t.kod} id={`kaynak-${t.kod}`} className={t.kod === secili ? stiller.secili : undefined}>
                <td>
                  <a href={t.baglanti} target="_blank" rel="noreferrer" className={stiller.ad}>
                    {t.ad}
                  </a>
                  <div className={stiller.atif}>{t.atif}</div>
                </td>
                <td>{t.kurum}</td>
                <td className={stiller.sag}>{t.yil}</td>
                <td className={stiller.sag}>{sayiBicimle(t.besin_sayisi)}</td>
                <td>{t.lisans}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </section>

      {veri.literatur && veri.literatur.length > 0 && (
        <section aria-labelledby="baslik-literatur" className={stiller.bolum}>
          <h2 id="baslik-literatur" className={stiller.bolumBaslik}>
            Türk literatürü
          </h2>
          <p className={stiller.not}>
            Tablolarda olmayan geleneksel Türk besinleri, hakemli dergilerdeki laboratuvar
            analizlerinden alınır. Her besin tek makaleye dayanır; makalenin ölçmediği değer boş
            kalır.
          </p>
          <table className={stiller.tablo}>
            <thead>
              <tr>
                <th>Makale</th>
                <th>Besin</th>
                <th>Lisans</th>
              </tr>
            </thead>
            <tbody>
              {veri.literatur.map((m) => (
                <tr key={m.atif}>
                  <td>
                    {m.baglanti ? (
                      <a href={m.baglanti} target="_blank" rel="noreferrer" className={stiller.atif}>
                        {m.atif}
                      </a>
                    ) : (
                      <span className={stiller.atif}>{m.atif}</span>
                    )}
                  </td>
                  <td>{m.besinler.join('; ')}</td>
                  <td>{m.lisans}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </section>
      )}

      <section aria-labelledby="baslik-sartnameler" className={stiller.bolum}>
        <h2 id="baslik-sartnameler" className={stiller.bolumBaslik}>
          Kurum şartnameleri
        </h2>
        <p className={stiller.not}>
          Standart yemeklerin malzeme ve gramajları bu kamu ihale şartnamelerinden derlenir. Çocuk
          porsiyonlu belgeler yalnız, yetişkin kaynağı olmayan malzemenin oranı için kullanılır.
        </p>
        <table className={stiller.tablo}>
          <thead>
            <tr>
              <th>Kurum</th>
              <th>İl</th>
              <th className={stiller.sag}>Yıl</th>
              <th>Porsiyon</th>
              <th className={stiller.sag}>Yemek</th>
              <th>Belge</th>
            </tr>
          </thead>
          <tbody>
            {veri.sartnameler.map((s) => (
              <tr key={s.kod} id={`kaynak-${s.kod}`} className={s.kod === secili ? stiller.secili : undefined}>
                <td>
                  {s.kurum}
                  {s.kopya_grubu && (
                    <div className={stiller.atif}>aynı şablon ({s.kopya_grubu}): tek kaynak sayılır</div>
                  )}
                </td>
                <td>{s.il}</td>
                <td className={stiller.sag}>{s.yil}</td>
                <td>{s.porsiyon}</td>
                <td className={stiller.sag}>{s.yemek_sayisi}</td>
                <td>
                  <a href={s.baglanti} target="_blank" rel="noreferrer">
                    PDF
                  </a>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
        {Object.entries(veri.kopya_gruplari).map(([ad, gerekce]) => (
          <p key={ad} className={stiller.not}>
            Kopya grubu «{ad}»: {gerekce}
          </p>
        ))}
      </section>

      <section aria-labelledby="baslik-yontem" className={stiller.bolum}>
        <h2 id="baslik-yontem" className={stiller.bolumBaslik}>
          Hesap yöntemi
        </h2>
        <dl className={stiller.yontemListe}>
          {veri.yontem.map((y) => (
            <div key={y.kod} id={`kaynak-${y.kod}`} className={y.kod === secili ? stiller.secili : undefined}>
              <dt>{y.konu}</dt>
              <dd>
                {y.atif}
                <div className={stiller.atif}>{y.kullanim}</div>
              </dd>
            </div>
          ))}
        </dl>
      </section>
    </main>
  );
}
