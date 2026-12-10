import type { Gun, Kurallar } from '../hesap/tipler';

export interface DanisanBaslik {
  readonly baslik: string;
}

export const ORNEK_DANISAN: DanisanBaslik = {
  baslik: 'Ayşe Hanım için · 12–18 Aralık · 2. hafta',
};

export const ORNEK_KURALLAR: Kurallar = {
  hedefKcal: 1600,
  sodyumUst: 2000,
  notlar: ['Diyabet'],
  sevmez: ['bamya'],
};

/**
 * Açılış örnek günü.
 * Tüm satırlar besinler.json içindeki gerçek kayıtlardır; uydurma değer yoktur:
 * - BLS_4_0:E111100  Tavuk yumurtası, çiğ
 * - USDA_SR:173420   Beyaz peynir, feta
 * - BLS_4_0:B111000  Tam buğday ekmeği
 * - BLS_4_0:H730032  Kırmızı mercimek, kuru, haşlanmış
 * - BLS_4_0:M121300  Yoğurt (koyu kıvamlı), en az %3,5 yağlı
 * - BLS_4_0:G561100  Domates, çiğ
 * - BLS_4_0:V4A6100  Tavuk göğsü, derisiz, çiğ
 * - BLS_4_0:C119132  Bulgur (durum buğdayı), haşlanmış
 * - BLS_4_0:Q120000  Zeytinyağı
 */
export function ornekGunOlustur(): Gun {
  return {
    ogunler: [
      {
        id: 'kahvalti',
        ad: 'Kahvaltı',
        kalemler: [
          { besinId: 'BLS_4_0:E111100', gram: 100 },
          { besinId: 'USDA_SR:173420', gram: 40 },
          { besinId: 'BLS_4_0:B111000', gram: 50 },
        ],
      },
      {
        id: 'ogle',
        ad: 'Öğle',
        kalemler: [
          { besinId: 'BLS_4_0:H730032', gram: 200 },
          { besinId: 'BLS_4_0:M121300', gram: 150 },
          { besinId: 'BLS_4_0:G561100', gram: 100 },
        ],
      },
      {
        id: 'aksam',
        ad: 'Akşam',
        kalemler: [
          { besinId: 'BLS_4_0:V4A6100', gram: 150 },
          { besinId: 'BLS_4_0:C119132', gram: 100 },
          { besinId: 'BLS_4_0:Q120000', gram: 10 },
        ],
      },
    ],
  };
}
