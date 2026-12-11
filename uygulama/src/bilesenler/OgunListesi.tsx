import { useState, type FormEvent, type KeyboardEvent } from 'react';
import { ogunToplami } from '../hesap';
import type { Besin, BesinHaritasi, GrupKodu, Ogun, PisirmeYontemi, YemekHaritasi } from '../hesap/tipler';
import { sayiBicimle } from '../veri/arama';
import { besinOlculeri, type OlcuVerisi } from '../veri/olculer';
import { BesinSatiri } from './BesinSatiri';
import { YemekSatiri } from './YemekSatiri';
import stiller from './OgunListesi.module.css';

interface OgunListesiProps {
  readonly ogunler: readonly Ogun[];
  readonly besinHaritasi: BesinHaritasi;
  readonly yemekHaritasi: YemekHaritasi;
  readonly tumBesinler: readonly Besin[];
  readonly olcuVerisi?: OlcuVerisi;
  readonly sevmez: readonly string[];
  readonly acikSatirAnahtari: string | null;
  readonly odaklanSatirAnahtari: string | null;
  readonly vurguluGrup?: GrupKodu | null;
  readonly onAktifOgunSec: (ogunId: string) => void;
  readonly onOgunEkle: (ad: string) => void;
  readonly onOgunYenidenAdlandir: (ogunId: string, yeniAd: string) => void;
  readonly onOgunSil: (ogunId: string) => void;
  readonly onOgunSirala: (kaynakIndeks: number, hedefIndeks: number) => void;
  readonly onBosOgunEkleTikla: (ogunId: string) => void;
  readonly onSatirAcKapa: (anahtar: string) => void;
  readonly onKalemGramDegistir: (ogunId: string, kalemIndeks: number, gram: number) => void;
  readonly onKalemPorsiyonDegistir: (ogunId: string, kalemIndeks: number, porsiyon: number) => void;
  readonly onKalemYontemDegistir: (
    ogunId: string,
    kalemIndeks: number,
    yontem: PisirmeYontemi,
    elleYagGram?: number,
  ) => void;
  readonly onKalemDegistir: (ogunId: string, kalemIndeks: number, yeniBesinId: string) => void;
  readonly onKalemSil: (ogunId: string, kalemIndeks: number) => void;
  readonly onGramOdaklandi: () => void;
}

export function OgunListesi({
  ogunler,
  besinHaritasi,
  yemekHaritasi,
  tumBesinler,
  olcuVerisi,
  sevmez,
  acikSatirAnahtari,
  odaklanSatirAnahtari,
  vurguluGrup = null,
  onAktifOgunSec,
  onOgunEkle,
  onOgunYenidenAdlandir,
  onOgunSil,
  onOgunSirala,
  onBosOgunEkleTikla,
  onSatirAcKapa,
  onKalemGramDegistir,
  onKalemPorsiyonDegistir,
  onKalemYontemDegistir,
  onKalemDegistir,
  onKalemSil,
  onGramOdaklandi,
}: OgunListesiProps) {
  const [duzenlenenOgunId, setDuzenlenenOgunId] = useState<string | null>(null);
  const [duzenlenenAd, setDuzenlenenAd] = useState('');

  const [yeniOgunAcik, setYeniOgunAcik] = useState(false);
  const [yeniOgunAdi, setYeniOgunAdi] = useState('');

  const [suruklenenIndeks, setSuruklenenIndeks] = useState<number | null>(null);
  const [hedefIndeks, setHedefIndeks] = useState<number | null>(null);

  function adKaydet(ogunId: string) {
    const temiz = duzenlenenAd.trim();
    if (temiz) {
      onOgunYenidenAdlandir(ogunId, temiz);
    }
    setDuzenlenenOgunId(null);
  }

  function yeniOgunGonder(e: FormEvent) {
    e.preventDefault();
    const temiz = yeniOgunAdi.trim();
    if (temiz) {
      onOgunEkle(temiz);
    }
    setYeniOgunAdi('');
    setYeniOgunAcik(false);
  }

  function tutamacTus(e: KeyboardEvent<HTMLButtonElement>, indeks: number) {
    if (e.key === 'ArrowUp' && indeks > 0) {
      e.preventDefault();
      onOgunSirala(indeks, indeks - 1);
    } else if (e.key === 'ArrowDown' && indeks < ogunler.length - 1) {
      e.preventDefault();
      onOgunSirala(indeks, indeks + 1);
    }
  }

  return (
    <section aria-label="Öğün listesi">
      <div className={stiller.sutunBaslik} aria-hidden="true">
        <span />
        <span />
        <span className={stiller.sutunSag}>gram</span>
        <span className={stiller.sutunSag}>kcal</span>
      </div>

      {ogunler.map((ogun, ogunIndeks) => {
        const toplam = ogunToplami(ogun, besinHaritasi, yemekHaritasi);

        return (
          <div
            key={ogun.id}
            className={`${stiller.ogun} ${suruklenenIndeks === ogunIndeks ? stiller.ogunSuruklenen : ''} ${hedefIndeks === ogunIndeks && suruklenenIndeks !== ogunIndeks ? stiller.ogunHedef : ''}`}
            onDragOver={(e) => {
              e.preventDefault();
              if (suruklenenIndeks !== null) {
                setHedefIndeks(ogunIndeks);
              }
            }}
            onDrop={(e) => {
              e.preventDefault();
              if (suruklenenIndeks !== null && suruklenenIndeks !== ogunIndeks) {
                onOgunSirala(suruklenenIndeks, ogunIndeks);
              }
              setSuruklenenIndeks(null);
              setHedefIndeks(null);
            }}
          >
            <div className={stiller.ogunBaslikSatiri}>
              <div className={stiller.ogunSol}>
                <button
                  type="button"
                  className={stiller.tutamac}
                  draggable
                  onDragStart={() => setSuruklenenIndeks(ogunIndeks)}
                  onDragEnd={() => {
                    setSuruklenenIndeks(null);
                    setHedefIndeks(null);
                  }}
                  onKeyDown={(e) => tutamacTus(e, ogunIndeks)}
                  aria-label={`${ogun.ad} öğününü sırala (yukarı veya aşağı ok tuşları)`}
                  title="Sürükle veya ok tuşlarıyla sırala"
                >
                  ⋮⋮
                </button>

                {duzenlenenOgunId === ogun.id ? (
                  <input
                    type="text"
                    className={stiller.ogunAdGirdi}
                    value={duzenlenenAd}
                    autoFocus
                    onChange={(e) => setDuzenlenenAd(e.target.value)}
                    onBlur={() => adKaydet(ogun.id)}
                    onKeyDown={(e) => {
                      if (e.key === 'Enter') {
                        adKaydet(ogun.id);
                      } else if (e.key === 'Escape') {
                        setDuzenlenenOgunId(null);
                      }
                    }}
                    aria-label="Öğün adını düzenle"
                  />
                ) : (
                  <h2
                    className={stiller.ogunAdi}
                    onClick={() => onAktifOgunSec(ogun.id)}
                    onDoubleClick={() => {
                      setDuzenlenenOgunId(ogun.id);
                      setDuzenlenenAd(ogun.ad);
                    }}
                    title="Seçmek için tıkla, yeniden adlandırmak için çift tıkla"
                  >
                    {ogun.ad}
                  </h2>
                )}
              </div>

              <div className={stiller.ogunSag}>
                {ogun.kalemler.length > 0 && (
                  <span className={stiller.ogunKcal}>
                    {sayiBicimle(toplam.enerji_kcal.deger, 0)} kcal
                  </span>
                )}
                <button
                  type="button"
                  className={stiller.ogunSil}
                  onClick={() => onOgunSil(ogun.id)}
                  aria-label={`${ogun.ad} öğününü sil`}
                  title="Öğünü sil"
                >
                  ×
                </button>
              </div>
            </div>

            {ogun.kalemler.length === 0 ? (
              <div className={stiller.bosOgun}>
                <button
                  type="button"
                  className={stiller.bosEkleDugme}
                  onClick={() => onBosOgunEkleTikla(ogun.id)}
                >
                  + besin ekle
                </button>
              </div>
            ) : (
              ogun.kalemler.map((kalem, kalemIndeks) => {
                const anahtar = `${ogun.id}:${kalemIndeks}`;

                if (kalem.tur === 'yemek') {
                  const yemek = yemekHaritasi.get(kalem.besinId);
                  if (!yemek) return null;
                  return (
                    <YemekSatiri
                      key={`${anahtar}:yemek:${kalem.besinId}`}
                      kalem={kalem}
                      yemek={yemek}
                      besinHaritasi={besinHaritasi}
                      acik={acikSatirAnahtari === anahtar}
                      onAcKapa={() => {
                        onAktifOgunSec(ogun.id);
                        onSatirAcKapa(anahtar);
                      }}
                      onPorsiyonDegistir={(p) => onKalemPorsiyonDegistir(ogun.id, kalemIndeks, p)}
                      onYontemDegistir={(yontem, elleYag) =>
                        onKalemYontemDegistir(ogun.id, kalemIndeks, yontem, elleYag)
                      }
                      onSil={() => onKalemSil(ogun.id, kalemIndeks)}
                    />
                  );
                }

                const besin = besinHaritasi.get(kalem.besinId);
                if (!besin) return null;

                return (
                  <BesinSatiri
                    key={`${anahtar}:${kalem.besinId}`}
                    kalem={kalem}
                    besin={besin}
                    tumBesinler={tumBesinler}
                    olculer={olcuVerisi ? besinOlculeri(besin.id, olcuVerisi) : undefined}
                    sevmez={sevmez}
                    acik={acikSatirAnahtari === anahtar}
                    odaklanGram={odaklanSatirAnahtari === anahtar}
                    vurgulu={vurguluGrup === besin.grup}
                    onAcKapa={() => {
                      onAktifOgunSec(ogun.id);
                      onSatirAcKapa(anahtar);
                    }}
                    onGramDegistir={(g) => onKalemGramDegistir(ogun.id, kalemIndeks, g)}
                    onDegistir={(yeniId) => onKalemDegistir(ogun.id, kalemIndeks, yeniId)}
                    onSil={() => onKalemSil(ogun.id, kalemIndeks)}
                    onGramOdaklandi={onGramOdaklandi}
                  />
                );
              })
            )}
          </div>
        );
      })}

      <div className={stiller.yeniOgunAlani}>
        {yeniOgunAcik ? (
          <form className={stiller.yeniOgunForm} onSubmit={yeniOgunGonder}>
            <input
              type="text"
              className={stiller.yeniOgunGirdi}
              value={yeniOgunAdi}
              autoFocus
              onChange={(e) => setYeniOgunAdi(e.target.value)}
              onKeyDown={(e) => {
                if (e.key === 'Escape') {
                  setYeniOgunAcik(false);
                  setYeniOgunAdi('');
                }
              }}
              placeholder="Öğün adı (ör. Ara öğün)"
              aria-label="Yeni öğün adı"
            />
            <button type="submit" className={stiller.kucukDugme}>
              Ekle
            </button>
            <button
              type="button"
              className={stiller.kucukDugme}
              onClick={() => {
                setYeniOgunAcik(false);
                setYeniOgunAdi('');
              }}
            >
              Vazgeç
            </button>
          </form>
        ) : (
          <button
            type="button"
            className={stiller.yeniOgunDugme}
            onClick={() => setYeniOgunAcik(true)}
          >
            + öğün ekle
          </button>
        )}
      </div>
    </section>
  );
}
