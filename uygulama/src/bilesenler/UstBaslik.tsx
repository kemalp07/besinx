import type { Kurallar } from '../hesap/tipler';
import stiller from './UstBaslik.module.css';

export interface KuralEtkinlik {
  readonly hedefKcal: boolean;
  readonly sodyumUst: boolean;
  readonly sevmez: boolean;
  readonly notlar: Record<string, boolean>;
}

interface UstBaslikProps {
  readonly baslik: string;
  readonly kurallar: Kurallar;
  readonly etkinlik: KuralEtkinlik;
  readonly onKuralDegistir: (anahtar: 'hedefKcal' | 'sodyumUst' | 'sevmez' | `not:${string}`) => void;
}

export function UstBaslik({
  baslik,
  kurallar,
  etkinlik,
  onKuralDegistir,
}: UstBaslikProps) {
  const ogeler: {
    anahtar: 'hedefKcal' | 'sodyumUst' | 'sevmez' | `not:${string}`;
    etiket: string;
    aktif: boolean;
    notMu: boolean;
  }[] = [];

  if (kurallar.hedefKcal !== undefined) {
    ogeler.push({
      anahtar: 'hedefKcal',
      etiket: `${kurallar.hedefKcal} kcal`,
      aktif: etkinlik.hedefKcal,
      notMu: false,
    });
  }

  for (const not of kurallar.notlar ?? []) {
    ogeler.push({
      anahtar: `not:${not}`,
      etiket: not,
      aktif: etkinlik.notlar[not] ?? true,
      notMu: true,
    });
  }

  if (kurallar.sodyumUst !== undefined) {
    ogeler.push({
      anahtar: 'sodyumUst',
      etiket: `Sodyum < ${kurallar.sodyumUst} mg`,
      aktif: etkinlik.sodyumUst,
      notMu: false,
    });
  }

  if (kurallar.sevmez && kurallar.sevmez.length > 0) {
    ogeler.push({
      anahtar: 'sevmez',
      etiket: `Sevmez: ${kurallar.sevmez.join(', ')}`,
      aktif: etkinlik.sevmez,
      notMu: false,
    });
  }

  return (
    <header className={stiller.ust}>
      <div className={stiller.sol}>
        <h1 className={stiller.baslik}>{baslik}</h1>
        <div className={stiller.kuralSeridi} role="group" aria-label="Danışan kuralları">
          {ogeler.map((oge, indeks) => (
            <span key={oge.anahtar}>
              {indeks > 0 && <span className={stiller.ayirici} aria-hidden="true"> · </span>}
              <button
                type="button"
                className={`${stiller.kuralDugme} ${oge.notMu ? stiller.kuralNot : ''} ${oge.aktif ? '' : stiller.kuralKapali}`}
                aria-pressed={oge.aktif}
                onClick={() => onKuralDegistir(oge.anahtar)}
                title={
                  oge.notMu
                    ? 'Bilgi notu (otomatik kontrol edilmez)'
                    : oge.aktif
                      ? 'Kuralı pasifleştir'
                      : 'Kuralı etkinleştir'
                }
              >
                {oge.etiket}
              </button>
            </span>
          ))}
        </div>
      </div>

      <div className={stiller.sag}>
        <div className={stiller.gorunumAnahtari} role="group" aria-label="Görünüm seçimi">
          <button
            type="button"
            className={`${stiller.gorunumDugme} ${stiller.gorunumAktif}`}
            aria-pressed="true"
          >
            Liste
          </button>
          <button
            type="button"
            className={`${stiller.gorunumDugme} ${stiller.gorunumPasif}`}
            disabled
            title="yakında"
          >
            Değişim
          </button>
        </div>

        <div className={stiller.eylemler}>
          <button
            type="button"
            className={stiller.eylemDugme}
            disabled
            title="yakında"
          >
            Danışana gönder
          </button>
          <span className={stiller.dikeyCizgi} aria-hidden="true" />
          <button
            type="button"
            className={stiller.eylemDugme}
            disabled
            title="yakında"
          >
            PDF
          </button>
        </div>
      </div>
    </header>
  );
}
