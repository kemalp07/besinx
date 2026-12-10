import type {
  Besin,
  BesinHaritasi,
  BesinVerisi,
  Yemek,
  YemekHaritasi,
  YemekVerisi,
} from '../hesap/tipler';
import { BOS_KAYNAK_VERISI, type KaynakVerisi } from './kaynaklar';
import { BOS_OLCU_VERISI, type OlcuVerisi } from './olculer';

export interface YukluBesinVerisi {
  veri: BesinVerisi;
  harita: BesinHaritasi;
  yemekler: readonly Yemek[];
  yemekHaritasi: YemekHaritasi;
  kaynaklar: KaynakVerisi;
  olculer: OlcuVerisi;
}

let onbellek: Promise<YukluBesinVerisi> | null = null;

export function besinHaritasiOlustur(besinler: readonly Besin[]): BesinHaritasi {
  const harita = new Map<string, Besin>();
  for (const besin of besinler) {
    harita.set(besin.id, besin);
  }
  return harita;
}

export function yemekHaritasiOlustur(yemekler: readonly Yemek[]): YemekHaritasi {
  const harita = new Map<string, Yemek>();
  for (const yemek of yemekler) {
    harita.set(yemek.id, yemek);
  }
  return harita;
}

/**
 * public/besinler.json, public/yemekler.json, public/kaynaklar.json ve public/olculer.json dosyalarını açılışta bir kez yükler.
 * Yemek, kaynak ve ölçü dosyası yoksa boş listeyle devam edilir.
 */
export function besinVerisiniYukle(
  url = '/besinler.json',
  yemekUrl = '/yemekler.json',
  kaynakUrl = '/kaynaklar.json',
  olcuUrl = '/olculer.json',
): Promise<YukluBesinVerisi> {
  if (!onbellek) {
    onbellek = Promise.all([
      fetch(url).then((yanit) => {
        if (!yanit.ok) {
          throw new Error(`besinler.json yüklenemedi (${yanit.status})`);
        }
        return yanit.json() as Promise<BesinVerisi>;
      }),
      fetch(yemekUrl)
        .then((yanit) => (yanit.ok ? (yanit.json() as Promise<YemekVerisi>) : { yemekler: [] }))
        .catch(() => ({ yemekler: [] }) as YemekVerisi),
      fetch(kaynakUrl)
        .then((yanit) => (yanit.ok ? (yanit.json() as Promise<KaynakVerisi>) : BOS_KAYNAK_VERISI))
        .catch(() => BOS_KAYNAK_VERISI),
      fetch(olcuUrl)
        .then((yanit) => (yanit.ok ? (yanit.json() as Promise<OlcuVerisi>) : BOS_OLCU_VERISI))
        .catch(() => BOS_OLCU_VERISI),
    ]).then(([veri, yemekVerisi, kaynaklar, olculer]) => ({
      veri,
      harita: besinHaritasiOlustur(veri.besinler),
      yemekler: yemekVerisi.yemekler ?? [],
      yemekHaritasi: yemekHaritasiOlustur(yemekVerisi.yemekler ?? []),
      kaynaklar,
      olculer: olculer?.olculer ? olculer : BOS_OLCU_VERISI,
    }));
  }
  return onbellek;
}
