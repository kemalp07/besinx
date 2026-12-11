import { OGE_KODLARI, type Besin, type GrupKodu, type KaynakKodu, type OgeKodu, type Yemek } from '../hesap/tipler';

export const GRUP_SIRASI: readonly GrupKodu[] = [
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
];

export const GRUP_KISA_ADLARI: Record<GrupKodu, string> = {
  tahil: 'Tahıl',
  baklagil: 'Baklagil',
  et: 'Et',
  sut: 'Süt',
  sebze: 'Sebze',
  meyve: 'Meyve',
  yag: 'Yağ',
  kuruyemis: 'Kuruyemiş',
  seker: 'Şeker',
  icecek: 'İçecek',
  baharat: 'Baharat',
};

const GRUP_ANAHTARLARI: Record<GrupKodu, readonly string[]> = {
  tahil: ['tahil', 'ekmek'],
  baklagil: ['baklagil', 'kurubaklagil', 'fasulye', 'mercimek'],
  et: ['et', 'balik', 'yumurta'],
  sut: ['sut', 'peynir', 'yogurt'],
  sebze: ['sebze'],
  meyve: ['meyve'],
  yag: ['yag', 'yaglar', 'zeytinyagi'],
  kuruyemis: ['kuruyemis', 'tohum', 'ceviz', 'findik'],
  seker: ['seker', 'tatli'],
  icecek: ['icecek'],
  baharat: ['baharat'],
};

/**
 * Arama kutusunda "/" ile başlayan grup kısaltmasını eşleştirir.
 * Örn: "/bak" -> ['baklagil'], "/" -> tüm 11 grup.
 */
export function grupKisaltmaAra(girdi: string): GrupKodu[] {
  const kirpilmis = girdi.trim();
  if (!kirpilmis.startsWith('/')) return [];
  const terim = turkceNormalize(kirpilmis.slice(1).trim());
  if (!terim) return [...GRUP_SIRASI];

  const onEk: GrupKodu[] = [];
  const iceren: GrupKodu[] = [];

  for (const kod of GRUP_SIRASI) {
    const adaylar = [kod, turkceNormalize(GRUP_KISA_ADLARI[kod]), ...GRUP_ANAHTARLARI[kod]];
    if (adaylar.some((a) => a.startsWith(terim))) {
      onEk.push(kod);
    } else if (adaylar.some((a) => a.includes(terim))) {
      iceren.push(kod);
    }
  }

  return [...onEk, ...iceren];
}

export interface OgeMeta {
  readonly kod: OgeKodu;
  readonly ad: string;
  readonly birim: string;
  readonly ondalik: number;
}

export const OGE_META: readonly OgeMeta[] = [
  { kod: 'enerji_kcal', ad: 'Enerji', birim: 'kcal', ondalik: 0 },
  { kod: 'su_g', ad: 'Su', birim: 'g', ondalik: 1 },
  { kod: 'protein_g', ad: 'Protein', birim: 'g', ondalik: 1 },
  { kod: 'yag_g', ad: 'Toplam yağ', birim: 'g', ondalik: 1 },
  { kod: 'doymus_yag_g', ad: 'Doymuş yağ', birim: 'g', ondalik: 1 },
  { kod: 'tekli_doymamis_g', ad: 'Tekli doymamış yağ', birim: 'g', ondalik: 1 },
  { kod: 'coklu_doymamis_g', ad: 'Çoklu doymamış yağ', birim: 'g', ondalik: 1 },
  { kod: 'kolesterol_mg', ad: 'Kolesterol', birim: 'mg', ondalik: 0 },
  { kod: 'karbonhidrat_g', ad: 'Karbonhidrat', birim: 'g', ondalik: 1 },
  { kod: 'seker_g', ad: 'Toplam şeker', birim: 'g', ondalik: 1 },
  { kod: 'lif_g', ad: 'Lif', birim: 'g', ondalik: 1 },
  { kod: 'sodyum_mg', ad: 'Sodyum', birim: 'mg', ondalik: 0 },
  { kod: 'potasyum_mg', ad: 'Potasyum', birim: 'mg', ondalik: 0 },
  { kod: 'kalsiyum_mg', ad: 'Kalsiyum', birim: 'mg', ondalik: 0 },
  { kod: 'magnezyum_mg', ad: 'Magnezyum', birim: 'mg', ondalik: 0 },
  { kod: 'fosfor_mg', ad: 'Fosfor', birim: 'mg', ondalik: 0 },
  { kod: 'demir_mg', ad: 'Demir', birim: 'mg', ondalik: 1 },
  { kod: 'cinko_mg', ad: 'Çinko', birim: 'mg', ondalik: 1 },
  { kod: 'vit_a_ug_rae', ad: 'A vitamini (RAE)', birim: 'µg', ondalik: 0 },
  { kod: 'vit_d_ug', ad: 'D vitamini', birim: 'µg', ondalik: 1 },
  { kod: 'vit_e_mg', ad: 'E vitamini', birim: 'mg', ondalik: 1 },
  { kod: 'vit_k_ug', ad: 'K vitamini', birim: 'µg', ondalik: 1 },
  { kod: 'vit_c_mg', ad: 'C vitamini', birim: 'mg', ondalik: 1 },
  { kod: 'tiamin_mg', ad: 'B1 vitamini', birim: 'mg', ondalik: 2 },
  { kod: 'riboflavin_mg', ad: 'B2 vitamini', birim: 'mg', ondalik: 2 },
  { kod: 'niasin_mg', ad: 'B3 vitamini', birim: 'mg', ondalik: 1 },
  { kod: 'vit_b6_mg', ad: 'B6 vitamini', birim: 'mg', ondalik: 2 },
  { kod: 'vit_b12_ug', ad: 'B12 vitamini', birim: 'µg', ondalik: 2 },
  { kod: 'folat_ug_dfe', ad: 'Folat (DFE)', birim: 'µg', ondalik: 0 },
];

export const KAYNAK_KISA: Record<KaynakKodu, string> = {
  BLS_4_0: 'BLS 4.0',
  USDA_FOUNDATION: 'USDA Fnd',
  USDA_SR: 'USDA SR',
  TR_LITERATUR: 'TR literatür',
};

const KAYNAK_ONCELIK: Record<KaynakKodu, number> = {
  BLS_4_0: 0,
  USDA_FOUNDATION: 1,
  USDA_SR: 2,
  TR_LITERATUR: 3,
};

const KOKEN_ETIKET: Record<string, string> = {
  analiz: 'analiz',
  'tarif hesabı': 'hesaplanmış değer',
  formül: 'hesaplanmış değer',
  'örnek hesap': 'hesaplanmış değer',
  'yeniden ölçekleme': 'hesaplanmış değer',
  ortalama: 'hesaplanmış değer',
  literatür: 'literatür',
  'başka veri tabanı': 'literatür',
  'etiket bilgisi': 'literatür',
  'benzer besinden alınmış': 'tahmin',
  'mantıksal sıfır': 'tahmin',
  'mantıksal varsayım': 'tahmin',
  'eser miktar': 'tahmin',
};

export function kokenEtiketi(koken: string): string {
  const temiz = koken.trim().toLocaleLowerCase('tr-TR');
  if (!temiz) return '';
  return KOKEN_ETIKET[temiz] ?? temiz;
}

const ENERJI_INDEKS = OGE_KODLARI.indexOf('enerji_kcal');

export function turkceNormalize(metin: string): string {
  return metin
    .toLocaleLowerCase('tr-TR')
    .replace(/ı/g, 'i')
    .replace(/ğ/g, 'g')
    .replace(/ü/g, 'u')
    .replace(/ş/g, 's')
    .replace(/ö/g, 'o')
    .replace(/ç/g, 'c')
    .normalize('NFD')
    .replace(/[\u0300-\u036f]/g, '');
}

/**
 * Türkçe ünsüz yumuşaması (k->g, p->b, t->d; ç zaten c) ve iyelik ekleri için
 * arama teriminin eşleşme varyantlarını üretir.
 * Örn: "ekmek" -> ["ekmek", "ekmeg"]; "ekmegi" -> ["ekmegi", "ekmeg", "ekmek"].
 */
export function kelimeVaryantlari(normKelime: string): string[] {
  const k = normKelime.trim();
  if (!k) return [];
  const set = new Set<string>([k]);

  // Sondaki sert ünsüzün yumuşamış hali (ekmek -> ekmeg, tavuk -> tavug, yogurt -> yogurd, kebap -> kebab)
  if (k.length >= 3) {
    const son = k[k.length - 1];
    const govde = k.slice(0, -1);
    if (son === 'k') set.add(`${govde}g`);
    else if (son === 'p') set.add(`${govde}b`);
    else if (son === 't') set.add(`${govde}d`);
  }

  // İyelik eki soyma (-si/-su/-i/-u/-in/-un) ve ters sertleştirme (ekmegi -> ekmeg -> ekmek)
  const ekler = ['si', 'su', 'i', 'u'];
  for (const ek of ekler) {
    if (k.length >= ek.length + 3 && k.endsWith(ek)) {
      const kok = k.slice(0, -ek.length);
      set.add(kok);
      const kokSon = kok[kok.length - 1];
      const kokGovde = kok.slice(0, -1);
      if (kokSon === 'g') set.add(`${kokGovde}k`);
      else if (kokSon === 'b') set.add(`${kokGovde}p`);
      else if (kokSon === 'd') set.add(`${kokGovde}t`);
    }
  }

  return [...set];
}

function kelimeEslesmeBul(adNorm: string, normKelime: string): {
  bulundu: boolean;
  kelimeBasi: boolean;
  birebir: boolean;
} {
  const varyantlar = kelimeVaryantlari(normKelime);
  let enIyiKelimeBasi = false;
  let birebir = false;
  let bulundu = false;

  for (let vi = 0; vi < varyantlar.length; vi += 1) {
    const v = varyantlar[vi];
    let ara = 0;
    while (ara < adNorm.length) {
      const idx = adNorm.indexOf(v, ara);
      if (idx === -1) break;
      bulundu = true;
      const basta = idx === 0 || /[\s,()/-]/.test(adNorm[idx - 1]);
      if (basta) {
        enIyiKelimeBasi = true;
        if (vi === 0) birebir = true;
      }
      ara = idx + 1;
    }
  }

  return { bulundu, kelimeBasi: enIyiKelimeBasi, birebir };
}

/**
 * Türkçe yönelme eki ("Kahvaltı'ya", "Öğle'ye", "Akşam'a", "Ara öğün'e").
 */
export function yonelmeEki(ad: string): string {
  const temiz = ad.trim();
  if (!temiz) return '';
  const kucuk = temiz.toLocaleLowerCase('tr-TR');
  const sonHarf = kucuk[kucuk.length - 1];
  const unluler = 'aeıioöuü';
  const kalin = 'aıou';
  let sonUnlu = 'a';
  for (let i = kucuk.length - 1; i >= 0; i -= 1) {
    if (unluler.includes(kucuk[i])) {
      sonUnlu = kucuk[i];
      break;
    }
  }
  const kaynastirma = unluler.includes(sonHarf) ? 'y' : '';
  const ek = kalin.includes(sonUnlu) ? 'a' : 'e';
  return `${temiz}'${kaynastirma}${ek}`;
}

export function sevmezEslesirMi(besin: Besin, sevmez: readonly string[]): boolean {
  if (sevmez.length === 0) return false;
  const adNorm = turkceNormalize(besin.ad_tr);
  for (const terim of sevmez) {
    const norm = turkceNormalize(terim.trim());
    if (norm.length > 0 && adNorm.includes(norm)) {
      return true;
    }
  }
  return false;
}

export interface AramaSonucu {
  readonly besin: Besin;
  readonly sevmez: boolean;
}

/**
 * Türkçe karakterden bağımsız besin araması.
 * - Aynı Türkçe ada sahip kayıtlarda BLS öncelikli tek kayıt gösterilir.
 * - Çekirdek (onay="evet") kayıtlar her zaman önce gelir.
 * - Eşleşme sırası:
 *   0: ilk virgülden/parantezden önceki kısım aranan terimle birebir eşleşen
 *   1: adın ilk kelimesi aranan terimle birebir eşleşen
 *   2: tüm kelimeler kelime başı eşleşen
 *   3: içerme eşleşmesi
 * - Aynı seviyede kısa ad önce.
 * - Sevmez listesindekiler sonda.
 */
/**
 * Seçili grupta boş aramada çekirdek besinleri (göz atma) döndürür.
 * Çekirdek (cekirdek=true) kayıtlar önce, kısa/temel adlar ve BLS kaynağı öncelikli.
 */
export function grupCekirdekBesinleri(
  grup: GrupKodu,
  besinler: readonly Besin[],
  sevmez: readonly string[] = [],
  limit = 8,
): AramaSonucu[] {
  interface Aday {
    besin: Besin;
    sevmez: boolean;
    cekirdek: boolean;
    uzunluk: number;
    durumSirasi: number;
    kaynakSirasi: number;
  }

  const tekilHarita = new Map<string, Aday>();

  for (const besin of besinler) {
    if (besin.grup !== grup) continue;
    const adNorm = turkceNormalize(besin.ad_tr);
    const aday: Aday = {
      besin,
      sevmez: sevmezEslesirMi(besin, sevmez),
      cekirdek: besin.cekirdek === true,
      uzunluk: besin.ad_tr.length,
      durumSirasi: besin.durum === 'cig' ? 0 : 1,
      kaynakSirasi: KAYNAK_ONCELIK[besin.kaynak],
    };

    const mevcut = tekilHarita.get(adNorm);
    if (!mevcut) {
      tekilHarita.set(adNorm, aday);
    } else {
      const adayDahaIyi =
        Number(aday.cekirdek) > Number(mevcut.cekirdek) ||
        (aday.cekirdek === mevcut.cekirdek && aday.kaynakSirasi < mevcut.kaynakSirasi);
      if (adayDahaIyi) {
        tekilHarita.set(adNorm, aday);
      }
    }
  }

  const adaylar = [...tekilHarita.values()];
  adaylar.sort(
    (a, b) =>
      Number(a.sevmez) - Number(b.sevmez) ||
      Number(b.cekirdek) - Number(a.cekirdek) ||
      a.durumSirasi - b.durumSirasi ||
      a.uzunluk - b.uzunluk ||
      a.kaynakSirasi - b.kaynakSirasi,
  );

  return adaylar.slice(0, limit).map(({ besin, sevmez: s }) => ({
    besin,
    sevmez: s,
  }));
}

export function besinAra(
  sorgu: string,
  besinler: readonly Besin[],
  sevmez: readonly string[] = [],
  limit = 6,
  grupFiltre: GrupKodu | null = null,
): AramaSonucu[] {
  const temiz = turkceNormalize(sorgu.trim());
  if (!temiz) {
    return grupFiltre ? grupCekirdekBesinleri(grupFiltre, besinler, sevmez, limit) : [];
  }

  const kelimeler = temiz.split(/\s+/).filter(Boolean);

  interface Aday {
    besin: Besin;
    adNorm: string;
    sevmez: boolean;
    cekirdek: boolean;
    seviye: number;
    uzunluk: number;
    durumSirasi: number;
    kaynakSirasi: number;
  }

  const tekilHarita = new Map<string, Aday>();

  for (const besin of besinler) {
    if (grupFiltre && besin.grup !== grupFiltre) continue;
    const adNorm = turkceNormalize(besin.ad_tr);
    let tumuVar = true;
    let hepsiKelimeBasi = true;

    for (const k of kelimeler) {
      const es = kelimeEslesmeBul(adNorm, k);
      if (!es.bulundu) {
        tumuVar = false;
        break;
      }
      if (!es.kelimeBasi) hepsiKelimeBasi = false;
    }

    if (!tumuVar) continue;

    const ilkParca = adNorm.split(/[,(]/)[0].trim();
    const ilkKelime = ilkParca.split(/[\s/-]+/)[0] ?? '';

    let seviye = 3;
    if (ilkParca === temiz) {
      seviye = 0;
    } else if (kelimeler.length === 1 && ilkKelime === temiz) {
      seviye = 1;
    } else if (hepsiKelimeBasi) {
      seviye = 2;
    }

    const aday: Aday = {
      besin,
      adNorm,
      sevmez: sevmezEslesirMi(besin, sevmez),
      cekirdek: besin.cekirdek === true,
      seviye,
      uzunluk: besin.ad_tr.length,
      durumSirasi: besin.durum === 'cig' ? 0 : 1,
      kaynakSirasi: KAYNAK_ONCELIK[besin.kaynak],
    };

    const mevcut = tekilHarita.get(adNorm);
    if (!mevcut) {
      tekilHarita.set(adNorm, aday);
    } else {
      // Aynı adlı kayıtlarda çekirdek veya kaynak önceliği (BLS > USDA Fnd > USDA SR) kazanır
      const adayDahaIyi =
        Number(aday.cekirdek) > Number(mevcut.cekirdek) ||
        (aday.cekirdek === mevcut.cekirdek && aday.kaynakSirasi < mevcut.kaynakSirasi);
      if (adayDahaIyi) {
        tekilHarita.set(adNorm, aday);
      }
    }
  }

  const adaylar = [...tekilHarita.values()];

  adaylar.sort(
    (a, b) =>
      Number(a.sevmez) - Number(b.sevmez) ||
      Number(b.cekirdek) - Number(a.cekirdek) ||
      a.seviye - b.seviye ||
      a.uzunluk - b.uzunluk ||
      a.durumSirasi - b.durumSirasi ||
      a.kaynakSirasi - b.kaynakSirasi,
  );

  return adaylar.slice(0, limit).map(({ besin, sevmez: s }) => ({
    besin,
    sevmez: s,
  }));
}

/**
 * Aynı alt gruptan, ±%25 enerji aralığında, besinin kendisi hariç en fazla 3 öneri.
 */
export function yerineOnerileri(
  hedef: Besin,
  besinler: readonly Besin[],
  sevmez: readonly string[] = [],
  limit = 3,
): Besin[] {
  const hedefKcal = hedef.d[ENERJI_INDEKS];
  if (hedefKcal === null || hedefKcal === undefined || hedefKcal <= 0) {
    return [];
  }

  const altSinir = hedefKcal * 0.75;
  const ustSinir = hedefKcal * 1.25;
  const hedefAdNorm = turkceNormalize(hedef.ad_tr);

  const adaylar: { besin: Besin; kaynakSirasi: number; fark: number }[] = [];

  for (const b of besinler) {
    if (b.id === hedef.id) continue;
    if (b.alt_grup !== hedef.alt_grup) continue;
    if (turkceNormalize(b.ad_tr) === hedefAdNorm) continue;
    if (sevmezEslesirMi(b, sevmez)) continue;

    const kcal = b.d[ENERJI_INDEKS];
    if (kcal === null || kcal === undefined) continue;
    if (kcal < altSinir || kcal > ustSinir) continue;

    adaylar.push({
      besin: b,
      kaynakSirasi: KAYNAK_ONCELIK[b.kaynak],
      fark: Math.abs(kcal - hedefKcal),
    });
  }

  adaylar.sort((a, b) => a.kaynakSirasi - b.kaynakSirasi || a.fark - b.fark);

  const sonuc: Besin[] = [];
  const gorulenAd = new Set<string>();
  for (const aday of adaylar) {
    const ad = turkceNormalize(aday.besin.ad_tr);
    if (gorulenAd.has(ad)) continue;
    gorulenAd.add(ad);
    sonuc.push(aday.besin);
    if (sonuc.length >= limit) break;
  }

  return sonuc;
}

export interface YemekAramaSonucu {
  readonly yemek: Yemek;
  readonly seviye: number;
}

/**
 * Türkçe karakterden bağımsız yemek araması.
 * Sıralama: tam eşleşme > kelime başı > içerme; aynı seviyede kısa ad ve hazır durum önce.
 */
export function yemekAra(
  sorgu: string,
  yemekler: readonly Yemek[],
  limit = 10,
): YemekAramaSonucu[] {
  const temiz = turkceNormalize(sorgu.trim());
  if (!temiz) return [];

  const kelimeler = temiz.split(/\s+/).filter(Boolean);
  const adaylar: { yemek: Yemek; seviye: number; durumSirasi: number; uzunluk: number }[] = [];

  for (const yemek of yemekler) {
    const adNorm = turkceNormalize(yemek.ad);
    let tumuVar = true;
    let hepsiKelimeBasi = true;
    for (const k of kelimeler) {
      const es = kelimeEslesmeBul(adNorm, k);
      if (!es.bulundu) {
        tumuVar = false;
        break;
      }
      if (!es.kelimeBasi) hepsiKelimeBasi = false;
    }
    if (!tumuVar) continue;

    let seviye = 3;
    if (adNorm === temiz) {
      seviye = 0;
    } else if (adNorm.startsWith(temiz)) {
      seviye = 1;
    } else if (hepsiKelimeBasi) {
      seviye = 2;
    }

    const durumSirasi = yemek.durum === 'hazir' ? 0 : yemek.durum === 'zayif' ? 1 : 2;
    adaylar.push({ yemek, seviye, durumSirasi, uzunluk: yemek.ad.length });
  }

  adaylar.sort(
    (a, b) =>
      a.seviye - b.seviye ||
      a.durumSirasi - b.durumSirasi ||
      a.uzunluk - b.uzunluk ||
      a.yemek.ad.localeCompare(b.yemek.ad, 'tr-TR'),
  );

  return adaylar.slice(0, limit).map(({ yemek, seviye }) => ({ yemek, seviye }));
}

export function sayiBicimle(deger: number, ondalik = 0): string {
  return deger.toLocaleString('tr-TR', {
    minimumFractionDigits: ondalik,
    maximumFractionDigits: ondalik,
  });
}
