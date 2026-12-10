export const OGE_KODLARI = [
  'enerji_kcal',
  'su_g',
  'protein_g',
  'yag_g',
  'doymus_yag_g',
  'tekli_doymamis_g',
  'coklu_doymamis_g',
  'kolesterol_mg',
  'karbonhidrat_g',
  'seker_g',
  'lif_g',
  'sodyum_mg',
  'potasyum_mg',
  'kalsiyum_mg',
  'magnezyum_mg',
  'fosfor_mg',
  'demir_mg',
  'cinko_mg',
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
] as const;

export type OgeKodu = (typeof OGE_KODLARI)[number];

export const GRUP_KODLARI = [
  'tahil',
  'baklagil',
  'et',
  'sut',
  'sebze',
  'meyve',
  'yag',
  'kuruyemis',
  'seker',
  'icecek',
  'baharat',
] as const;

export type GrupKodu = (typeof GRUP_KODLARI)[number];

/** TR_LITERATUR: hakemli Türk literatüründen derlenen besinler (veri/literatur, docs/LITERATUR.md) */
export type KaynakKodu = 'BLS_4_0' | 'USDA_FOUNDATION' | 'USDA_SR' | 'TR_LITERATUR';

/** Literatür kaydının künyesi: makale, DOI ya da bağlantı ve makalenin yeniden kullanım lisansı */
export interface Kaynakca {
  readonly metin: string;
  readonly doi: string;
  readonly url: string;
  readonly lisans: string;
}

export type DurumKodu = 'cig' | 'pismis';

export interface Besin {
  readonly id: string;
  readonly kaynak: KaynakKodu;
  readonly ad_tr: string;
  readonly ad_en: string;
  readonly ad_de: string;
  readonly grup: GrupKodu;
  readonly alt_grup: string;
  readonly durum: DurumKodu;
  readonly koken: string;
  readonly kh_yontem: string;
  /** kontrol_listesi.csv'de onay="evet" olan kayıtlar */
  readonly cekirdek?: boolean;
  /** Kaynak verisinin kendi iç tutarsızlığı (veri/besin_veri/besin_denetim.py); değer kaynaktaki gibi kalır */
  readonly tutarsizlik?: string;
  /** Yalnız TR_LITERATUR kayıtlarında: değerlerin alındığı makale */
  readonly kaynakca?: Kaynakca;
  /** Yalnız TR_LITERATUR kayıtlarında: baz çevirisi, farktan karbonhidrat, enerji ve sodyum hesabının notları */
  readonly hesap_notu?: readonly string[];
  /** 100 g yenilebilir kısım başına 29 öge değeri; ölçülmemiş değerler null */
  readonly d: readonly (number | null)[];
}

export interface BesinVerisi {
  readonly girdi: string;
  readonly ogeler: readonly OgeKodu[];
  readonly birim: string;
  readonly besinler: readonly Besin[];
}

export type BesinHaritasi = ReadonlyMap<string, Besin>;

export interface Kalem {
  /** Varsayılan 'besin' (geriye dönük uyumlu) */
  readonly tur?: 'besin' | 'yemek';
  /** tur='besin' için besinId; tur='yemek' için yemekId */
  readonly besinId: string;
  /** tur='besin' için gram; tur='yemek' için porsiyon*cig_g */
  readonly gram: number;
  /** tur='yemek' için porsiyon adedi (ör. 1, 1.5) */
  readonly porsiyon?: number;
  /** tur='yemek' ve kizartma_secilebilir için pişirme yöntemi (varsayılan 'firin') */
  readonly pisirmeYontemi?: PisirmeYontemi;
  /** Kullanıcı kızartma yağını elle değiştirdiyse (1 porsiyon başına g) */
  readonly elleYagGram?: number;
}

export interface Ogun {
  readonly id: string;
  readonly ad: string;
  readonly saat?: string;
  readonly kalemler: readonly Kalem[];
}

export interface Gun {
  readonly ogunler: readonly Ogun[];
}

export interface Kurallar {
  readonly hedefKcal?: number;
  readonly sodyumUst?: number;
  readonly notlar?: readonly string[];
  readonly sevmez?: readonly string[];
}

export interface OgeToplami {
  deger: number;
  eksikKalem: number;
}

export type BesinToplami = Record<OgeKodu, OgeToplami>;

export interface MakroYuzdeleri {
  readonly protein: number;
  readonly karbonhidrat: number;
  readonly yag: number;
  readonly proteinKcal: number;
  readonly karbonhidratKcal: number;
  readonly yagKcal: number;
  readonly eksikVeri: boolean;
}

export interface GrupEnerjiPayi {
  readonly grup: GrupKodu;
  readonly kcal: number;
  readonly yuzde: number;
}

export type UyariKodu =
  | 'enerji_yuksek'
  | 'sodyum_yuksek'
  | 'sodyum_eksik_veri'
  | 'sevmez_besin';

export interface Uyari {
  readonly kod: UyariKodu;
  readonly alan: OgeKodu | 'besin';
  readonly mesaj: string;
  readonly deger?: number;
  readonly sinir?: number;
  readonly eksikKalem?: number;
  readonly besinId?: string;
  readonly terim?: string;
}

export type KizartmaTipi =
  | 'et_galetasiz'
  | 'et_galetali'
  | 'patates'
  | 'patlican'
  | 'hamur'
  | 'diger';

export type PisirmeYontemi = 'firin' | 'kizartma';

export interface KizartmaKalemi {
  /** Kızartılan ham malzemenin gramajı (çiğ g) */
  readonly cigGram: number;
  /** Kızartılan malzemenin tipi (docs/KIZARTMA.md Kural 2) */
  readonly kizartmaTipi: KizartmaTipi;
  /** Tarifteki kızartma dışı yağ gramajı (g) */
  readonly normalYagGram: number;
  /** Tarifteki yag_kizartma satırlarının toplam gramajı (g); ayrı yazılmamışsa 0 */
  readonly kizartmaYagGram: number;
  /** Kullanıcı kızartma yağını elle değiştirdiyse bu değer kullanılır */
  readonly elleYagGram?: number;
}

export interface KizartmaEmilimSonucu {
  /** Pişirme sonucunda yemeğe giren toplam yağ gramajı (g) */
  readonly yagGram: number;
  /** Fırın/normal haline göre yağ değişimi (g; negatif olabilir) */
  readonly ekYagGram: number;
  /** Kızartma hesabı her zaman tahmini=true döner (fırında false) */
  readonly tahmini: boolean;
  /** Kullanıcı elle değiştirdiyse true */
  readonly elle: boolean;
  /** Kullanılan yöntem/kaynak etiketi */
  readonly yontemEtiketi: string;
  /** yag_kizartma satırı yoksa arayüzde gösterilecek açıklama notu */
  readonly not?: string;
}

export interface YemekMalzeme {
  readonly besin_id: string;
  readonly ad: string;
  readonly g_porsiyon: number;
  readonly sinif: string;
  readonly aralik: readonly [number, number];
  readonly yaklasik?: boolean;
  readonly kizartilan?: boolean;
  readonly kizartma_tipi?: KizartmaTipi;
}

export interface YemekKaynak {
  readonly belge: string;
  readonly sayfa: number;
  /** Aynı şablondan türeyen belgeler (ör. "meb"): yemekte tek kaynak sayılır. */
  readonly kopya_grubu?: string;
}

export interface YemekPorsiyon {
  readonly ad: string;
  readonly cig_g: number;
  readonly pismis_g: number | null;
  readonly pismis_kaynak: string;
}

export interface YemekOpsiyonel {
  readonly ad: string;
  readonly kac_kaynakta: number;
}

export type YemekDurumu = 'hazir' | 'zayif' | 'taslak';

export interface Yemek {
  readonly id: string;
  readonly ad: string;
  readonly kategori: string;
  readonly varyant: string;
  readonly durum: YemekDurumu;
  readonly pisirme_tipi: 'kizartma' | 'normal';
  readonly kizartma_secilebilir: boolean;
  readonly kaynak_sayisi: number;
  readonly kaynaklar: readonly YemekKaynak[];
  readonly porsiyon: YemekPorsiyon;
  readonly malzemeler: readonly YemekMalzeme[];
  readonly opsiyonel: readonly YemekOpsiyonel[];
  readonly uyarilar: readonly string[];
}

export interface YemekVerisi {
  readonly yemekler: readonly Yemek[];
}

export type YemekHaritasi = ReadonlyMap<string, Yemek>;
