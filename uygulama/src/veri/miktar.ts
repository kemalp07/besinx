export type MiktarBirimi = 'g' | 'kg' | 'mg';

export interface MiktarSonuc {
  /** Gram cinsinden kesin sayısal değer (yuvarlama yok) */
  readonly gram: number;
  readonly deger: number;
  readonly birim: MiktarBirimi;
  readonly ham: string;
}

/** Ev ölçüleri: "su bardağı" → gram (veri/olculer.ts üretir) */
export type OlcuSozlugu = Readonly<Record<string, number>>;

const BIRIM_CARPANI: Record<string, { birim: MiktarBirimi; carpan: number }> = {
  '': { birim: 'g', carpan: 1 },
  g: { birim: 'g', carpan: 1 },
  gr: { birim: 'g', carpan: 1 },
  gram: { birim: 'g', carpan: 1 },
  kg: { birim: 'kg', carpan: 1000 },
  kilogram: { birim: 'kg', carpan: 1000 },
  mg: { birim: 'mg', carpan: 0.001 },
  miligram: { birim: 'mg', carpan: 0.001 },
};

/**
 * Serbest miktar girişini grama çevirir.
 * Desteklenen örnekler: "100", "100 g", "100g", "1 kg", "1,5 kg", "1.5 kg", "250 mg", "0,5 g".
 * Birimsiz sayı gram sayılır. Geçersiz veya <= 0 girişlerde null döner.
 */
export function miktarAyristir(
  girdi: string,
  olcuSozlugu?: OlcuSozlugu,
): MiktarSonuc | null {
  const temiz = girdi.trim();
  if (!temiz) return null;

  const eslesme = temiz.match(/^([0-9]+(?:[.,][0-9]+)?)\s*([a-zA-ZçğıöşüÇĞİÖŞÜ\s.()]*)$/);
  if (!eslesme) return null;

  const sayiHam = eslesme[1];
  // Birden fazla nokta/virgül regex tarafından elenir; virgülü noktaya çevir
  const sayi = Number(sayiHam.replace(',', '.'));
  if (!Number.isFinite(sayi) || sayi <= 0) return null;

  const birimHam = eslesme[2].trim().toLocaleLowerCase('tr-TR').replace(/\.$/, '').replace(/\s+/g, ' ');
  const tanim = BIRIM_CARPANI[birimHam];
  if (tanim) {
    return {
      gram: sayi * tanim.carpan,
      deger: sayi,
      birim: tanim.birim,
      ham: temiz,
    };
  }

  // Ev ölçüsü (ör. "su bardağı": 156)
  if (olcuSozlugu && birimHam in olcuSozlugu) {
    const birimGram = olcuSozlugu[birimHam];
    if (Number.isFinite(birimGram) && birimGram > 0) {
      return {
        gram: sayi * birimGram,
        deger: sayi * birimGram,
        birim: 'g',
        ham: temiz,
      };
    }
  }

  return null;
}

/**
 * 100 g bazındaki bir besin ögesi değerini verilen grama ölçekler.
 * Kaynak değer null ise null döner (asla 0 yapmaz).
 */
export function degerOlcekle(deger100g: number | null | undefined, gram: number): number | null {
  if (deger100g === null || deger100g === undefined) return null;
  if (!Number.isFinite(gram) || gram < 0) return null;
  return (deger100g * gram) / 100;
}

/**
 * Besin ögesi değerini gösterim için biçimlendirir.
 * - null -> "—"
 * - 0 -> "0"
 * - Çok küçük pozitif değerler asla 0'a yuvarlanmaz (2-3 ondalık).
 * - Büyük değerler (>= 100 veya kcal) tam sayı.
 */
export function besinDegerBicimle(deger: number | null, birim = ''): string {
  if (deger === null || !Number.isFinite(deger)) return '—';
  if (deger === 0) return '0';

  const mutlak = Math.abs(deger);
  if (birim === 'kcal') {
    if (mutlak < 1) {
      return deger.toLocaleString('tr-TR', { minimumFractionDigits: 1, maximumFractionDigits: 2 });
    }
    return Math.round(deger).toLocaleString('tr-TR');
  }

  if (mutlak >= 100) {
    return Math.round(deger).toLocaleString('tr-TR');
  }
  if (mutlak >= 1) {
    return deger.toLocaleString('tr-TR', { minimumFractionDigits: 1, maximumFractionDigits: 1 });
  }
  if (mutlak >= 0.01) {
    return deger.toLocaleString('tr-TR', { minimumFractionDigits: 2, maximumFractionDigits: 2 });
  }
  return deger.toLocaleString('tr-TR', { minimumFractionDigits: 3, maximumFractionDigits: 3 });
}

export function miktarUrlMetni(gram: number): string {
  if (gram >= 1000 && gram % 1000 === 0) {
    return `${gram / 1000}kg`;
  }
  const yuvarlak = Number(gram.toFixed(3));
  return `${yuvarlak}g`;
}

export function miktarGosterimMetni(gram: number): string {
  if (gram >= 1000 && gram % 1000 === 0) {
    return `${(gram / 1000).toLocaleString('tr-TR')} kg`;
  }
  const yuvarlak = Number(gram.toFixed(3));
  return `${yuvarlak.toLocaleString('tr-TR')} g`;
}

export interface YemekMiktarSonuc {
  readonly porsiyon: number;
  readonly birim: 'porsiyon' | 'g';
  readonly ham: string;
}

/**
 * Yemek miktarı ayrıştırıcı:
 * - "1", "1 porsiyon", "1,5 porsiyon", "1.5 p" -> porsiyon
 * - pismisG varsa "200 g", "200 gr" -> porsiyon = 200 / pismisG
 */
export function yemekMiktarAyristir(
  girdi: string,
  pismisG: number | null,
): YemekMiktarSonuc | null {
  const temiz = girdi.trim();
  if (!temiz) return null;

  const eslesme = temiz.match(/^([0-9]+(?:[.,][0-9]+)?)\s*([a-zA-ZçğıöşüÇĞİÖŞÜ\s.()]*)$/);
  if (!eslesme) return null;

  const sayi = Number(eslesme[1].replace(',', '.'));
  if (!Number.isFinite(sayi) || sayi <= 0) return null;

  const birimHam = eslesme[2].trim().toLocaleLowerCase('tr-TR').replace(/\.$/, '').replace(/\s+/g, ' ');
  if (birimHam === '' || birimHam === 'p' || birimHam === 'pors' || birimHam === 'porsiyon') {
    return { porsiyon: sayi, birim: 'porsiyon', ham: temiz };
  }

  if (
    pismisG !== null &&
    pismisG > 0 &&
    (birimHam === 'g' || birimHam === 'gr' || birimHam === 'gram')
  ) {
    return { porsiyon: sayi / pismisG, birim: 'g', ham: temiz };
  }

  return null;
}

export function porsiyonGosterimMetni(porsiyon: number): string {
  const yuvarlak = Number(porsiyon.toFixed(2));
  return `${yuvarlak.toLocaleString('tr-TR')} porsiyon`;
}
