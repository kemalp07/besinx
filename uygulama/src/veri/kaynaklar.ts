/**
 * Kaynaklar listesi (public/kaynaklar.json, veri/kaynaklar_aktar.py üretir).
 * Ekrandaki her değerin dayandığı tablolar, şartnameler ve yöntem kaynakları.
 */

export interface BilesimTablosu {
  readonly kod: string;
  readonly ad: string;
  readonly kurum: string;
  readonly yil: string;
  readonly ne: string;
  readonly lisans: string;
  readonly atif: string;
  readonly baglanti: string;
  readonly besin_sayisi: number;
}

export interface Sartname {
  readonly kod: string;
  readonly kurum: string;
  readonly il: string;
  readonly yil: string;
  readonly porsiyon: string;
  readonly kopya_grubu: string;
  readonly yemek_sayisi: number;
  readonly baglanti: string;
}

export interface YontemKaynagi {
  readonly kod: string;
  readonly konu: string;
  readonly atif: string;
  readonly kullanim: string;
}

/** Hakemli Türk literatüründen alınan bir makale ve ondan gelen besinler (TR_LITERATUR) */
export interface LiteraturKaynagi {
  readonly atif: string;
  readonly baglanti: string;
  readonly lisans: string;
  readonly besinler: readonly string[];
}

export interface KaynakVerisi {
  readonly bilesim_tablolari: readonly BilesimTablosu[];
  readonly sartnameler: readonly Sartname[];
  readonly kopya_gruplari: Readonly<Record<string, string>>;
  readonly yontem: readonly YontemKaynagi[];
  readonly literatur?: readonly LiteraturKaynagi[];
}

export const BOS_KAYNAK_VERISI: KaynakVerisi = {
  bilesim_tablolari: [],
  sartnameler: [],
  kopya_gruplari: {},
  yontem: [],
  literatur: [],
};

/** "alanya_univ_2024" → "Alanya Üniversitesi, 2024". Listede yoksa kodu döndürür. */
export function sartnameKisaAd(kod: string, veri: KaynakVerisi): string {
  const s = veri.sartnameler.find((x) => x.kod === kod);
  return s ? `${s.kurum}, ${s.yil}` : kod;
}

export function kaynakRotaHash(kod: string): string {
  return `#/kaynaklar/${encodeURIComponent(kod)}`;
}
