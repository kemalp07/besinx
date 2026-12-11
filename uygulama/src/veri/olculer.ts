/**
 * Ev ölçüleri (public/olculer.json, veri/olculer/olcu_aktar.py üretir).
 * Her besin için "1 su bardağı = 156 g" gibi ölçüler ve her birinin kaynağı.
 */
import type { OlcuSozlugu } from './miktar';

export interface EvOlcusu {
  /** "1 su bardağı", "1 orta boy", "1 su bardağı (doğranmış)" */
  readonly ad: string;
  readonly g: number;
  readonly kaynak: string;
}

export interface OlcuVerisi {
  readonly olculer: Readonly<Record<string, readonly EvOlcusu[]>>;
}

export const BOS_OLCU_VERISI: OlcuVerisi = { olculer: {} };

const BOS: readonly EvOlcusu[] = [];

export function besinOlculeri(besinId: string, veri: OlcuVerisi): readonly EvOlcusu[] {
  return veri.olculer[besinId] ?? BOS;
}

/** "1 su bardağı" → "su bardağı" (baştaki "1 " atılır, küçük harf). */
export function olcuBirimAdi(ad: string): string {
  return ad.replace(/^1\s+/, '').trim().toLocaleLowerCase('tr-TR');
}

/** miktarAyristir için sözlük: "su bardağı" → 156. "2 su bardağı" böylece 312 g olur. */
export function olcuSozluguOlustur(olculer: readonly EvOlcusu[]): OlcuSozlugu {
  const sozluk: Record<string, number> = {};
  for (const o of olculer) {
    const anahtar = olcuBirimAdi(o.ad);
    if (!(anahtar in sozluk)) sozluk[anahtar] = o.g;
  }
  return sozluk;
}

/** 156 → "156", 8.5 → "8,5" */
export function olcuGramMetni(g: number): string {
  return g.toLocaleString('tr-TR', { maximumFractionDigits: 1 });
}
