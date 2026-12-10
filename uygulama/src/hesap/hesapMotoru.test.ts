import { readFileSync } from 'node:fs';
import { dirname, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { beforeAll, describe, expect, it } from 'vitest';
import {
  OGE_KODLARI,
  grupEnerjiPayi,
  gunToplami,
  kizartmaEmilimi,
  makroYuzdeleri,
  ogunToplami,
  toplam,
  uyarilar,
  type BesinHaritasi,
  type BesinVerisi,
  type Gun,
  type Kurallar,
} from './index';

const buDosya = fileURLToPath(import.meta.url);
const besinlerYolu = resolve(dirname(buDosya), '..', '..', '..', 'veri', 'web', 'besinler.json');

let veri: BesinVerisi;
let besinler: BesinHaritasi;

beforeAll(() => {
  veri = JSON.parse(readFileSync(besinlerYolu, 'utf-8')) as BesinVerisi;
  const harita = new Map(veri.besinler.map((b) => [b.id, b]));
  besinler = harita;
});

describe('besinler.json şema uyumu', () => {
  it('OGE_KODLARI besinler.json ogeler dizisiyle birebir eşleşir', () => {
    expect([...veri.ogeler]).toEqual([...OGE_KODLARI]);
    expect(veri.ogeler).toHaveLength(29);
  });
});

describe('elle hesaplanmış 3 örnek gün (gerçek besinler.json kayıtlarıyla)', () => {
  it('Örnek Gün 1: dengeli 3 öğünlü gün, öğün ve gün toplamları, makrolar ve tabak payları', () => {
    // 100 g kaynak değerleri (besinler.json):
    // BLS_4_0:E111100 Tavuk yumurtası, çiğ      -> kcal:135, prot:13.175, yag:9,     kh:0.34,  lif:0,     na:154,   ca:52,    fe:1.8
    // USDA_SR:173420  Beyaz peynir, feta        -> kcal:265, prot:14.21,  yag:21.49, kh:3.88,  lif:0,     na:1139,  ca:493,   fe:0.65
    // BLS_4_0:B111000 Tam buğday ekmeği         -> kcal:180, prot:7.554,  yag:0.86,  kh:31.9,  lif:6.825, na:462,   ca:31.3,  fe:1.978
    // BLS_4_0:G561100 Domates, çiğ              -> kcal:22,  prot:0.95,   yag:0.11,  kh:3.25,  lif:1.3,   na:4,     ca:10,    fe:0.2
    // BLS_4_0:H730032 Kırmızı mercimek, haşl.   -> kcal:113, prot:8.8,    yag:0.76,  kh:16.3,  lif:3,     na:2,     ca:13,    fe:2.13
    // BLS_4_0:C119132 Bulgur, haşlanmış         -> kcal:152, prot:5.5,    yag:0.9,   kh:29.1,  lif:3,     na:4,     ca:14,    fe:0.4
    // BLS_4_0:M121300 Yoğurt %3,5 yağlı         -> kcal:67,  prot:3.3,    yag:3.5,   kh:4.8,   lif:0,     na:50,    ca:120,   fe:0.05
    // BLS_4_0:V4A6100 Tavuk göğsü, derisiz, çiğ -> kcal:109, prot:21.81,  yag:2.42,  kh:0,     lif:0,     na:59.6,  ca:4.5,   fe:0.414
    // BLS_4_0:Q120000 Zeytinyağı                -> kcal:899, prot:0,      yag:99.9,  kh:0,     lif:0,     na:1.49,  ca:0.232, fe:0.132
    // BLS_4_0:F110100 Elma, çiğ                 -> kcal:58,  prot:0.424,  yag:0.5,   kh:11.7,  lif:2.275, na:1,     ca:5,     fe:0.1

    const gun1: Gun = {
      ogunler: [
        {
          id: 'kahvalti',
          ad: 'Kahvaltı',
          kalemler: [
            { besinId: 'BLS_4_0:E111100', gram: 100 },
            { besinId: 'USDA_SR:173420', gram: 50 },
            { besinId: 'BLS_4_0:B111000', gram: 50 },
            { besinId: 'BLS_4_0:G561100', gram: 100 },
          ],
        },
        {
          id: 'ogle',
          ad: 'Öğle',
          kalemler: [
            { besinId: 'BLS_4_0:H730032', gram: 200 },
            { besinId: 'BLS_4_0:C119132', gram: 150 },
            { besinId: 'BLS_4_0:M121300', gram: 200 },
          ],
        },
        {
          id: 'aksam',
          ad: 'Akşam',
          kalemler: [
            { besinId: 'BLS_4_0:V4A6100', gram: 150 },
            { besinId: 'BLS_4_0:Q120000', gram: 10 },
            { besinId: 'BLS_4_0:F110100', gram: 150 },
          ],
        },
      ],
    };

    const kahvalti = ogunToplami(gun1.ogunler[0], besinler);
    expect(kahvalti.enerji_kcal.deger).toBeCloseTo(379.5, 6);
    expect(kahvalti.protein_g.deger).toBeCloseTo(25.007, 6);
    expect(kahvalti.yag_g.deger).toBeCloseTo(20.285, 6);
    expect(kahvalti.karbonhidrat_g.deger).toBeCloseTo(21.48, 6);
    expect(kahvalti.sodyum_mg.deger).toBeCloseTo(958.5, 6);

    const ogle = ogunToplami(gun1.ogunler[1], besinler);
    expect(ogle.enerji_kcal.deger).toBeCloseTo(588, 6);

    const aksam = ogunToplami(gun1.ogunler[2], besinler);
    expect(aksam.enerji_kcal.deger).toBeCloseTo(340.4, 6);

    const gun = gunToplami(gun1, besinler);
    expect(gun.enerji_kcal.deger).toBeCloseTo(1307.9, 6);
    expect(gun.protein_g.deger).toBeCloseTo(90.808, 6);
    expect(gun.yag_g.deger).toBeCloseTo(44.525, 6);
    expect(gun.karbonhidrat_g.deger).toBeCloseTo(124.88, 6);
    expect(gun.lif_g.deger).toBeCloseTo(18.625, 6);
    expect(gun.sodyum_mg.deger).toBeCloseTo(1159.549, 6);
    expect(gun.kalsiyum_mg.deger).toBeCloseTo(625.4232, 6);
    expect(gun.demir_mg.deger).toBeCloseTo(9.0582, 6);
    expect(gun.enerji_kcal.eksikKalem).toBe(0);

    // Makro yüzdeleri: gerçek kcal (1307.9) üzerinden, yuvarlama yok
    const makro = makroYuzdeleri(gun);
    expect(makro.proteinKcal).toBeCloseTo(90.808 * 4, 6);
    expect(makro.karbonhidratKcal).toBeCloseTo(124.88 * 4, 6);
    expect(makro.yagKcal).toBeCloseTo(44.525 * 9, 6);
    expect(makro.protein).toBeCloseTo(((90.808 * 4) / 1307.9) * 100, 6);
    expect(makro.karbonhidrat).toBeCloseTo(((124.88 * 4) / 1307.9) * 100, 6);
    expect(makro.yag).toBeCloseTo(((44.525 * 9) / 1307.9) * 100, 6);
    expect(makro.eksikVeri).toBe(false);

    // Grup enerji payları
    const paylar = grupEnerjiPayi(gun1, besinler);
    expect(paylar.map((p) => p.grup)).toEqual([
      'tahil',
      'et',
      'sut',
      'baklagil',
      'yag',
      'meyve',
      'sebze',
    ]);
    expect(paylar[0].kcal).toBeCloseTo(318, 6);
    expect(paylar[0].yuzde).toBeCloseTo((318 / 1307.9) * 100, 6);
    expect(paylar[1].kcal).toBeCloseTo(298.5, 6);
    expect(paylar[2].kcal).toBeCloseTo(266.5, 6);
    expect(paylar.reduce((s, p) => s + p.yuzde, 0)).toBeCloseTo(100, 6);

    // Kurallara uygun -> uyarı yok
    const kurallar: Kurallar = {
      hedefKcal: 1600,
      sodyumUst: 2000,
      notlar: ['Diyabet', 'Laktozsuz'],
      sevmez: ['bamya'],
    };
    expect(uyarilar(gun1, kurallar, besinler)).toEqual([]);
  });

  it('Örnek Gün 2: yüksek enerji ve yüksek sodyum günü (her iki eşik uyarısını tetikler)', () => {
    // 100 g kaynak değerleri (besinler.json):
    // USDA_SR:173420  Beyaz peynir, feta   -> kcal:265, na:1139
    // BLS_4_0:B511000 Buğday ekmeği, küçük -> kcal:280, na:731
    // BLS_4_0:H120100 Ceviz                -> kcal:721, na:0
    // BLS_4_0:C119100 Bulgur, çiğ          -> kcal:353, na:11
    // BLS_4_0:Q120000 Zeytinyağı           -> kcal:899, na:1.49

    const gun2: Gun = {
      ogunler: [
        {
          id: 'kahvalti',
          ad: 'Kahvaltı',
          kalemler: [
            { besinId: 'USDA_SR:173420', gram: 120 },
            { besinId: 'BLS_4_0:B511000', gram: 150 },
            { besinId: 'BLS_4_0:H120100', gram: 50 },
          ],
        },
        {
          id: 'ogle',
          ad: 'Öğle',
          kalemler: [
            { besinId: 'BLS_4_0:C119100', gram: 200 },
            { besinId: 'BLS_4_0:Q120000', gram: 20 },
          ],
        },
      ],
    };

    const gun = gunToplami(gun2, besinler);
    expect(gun.enerji_kcal.deger).toBeCloseTo(1984.3, 6);
    expect(gun.sodyum_mg.deger).toBeCloseTo(2485.598, 6);

    const gunUyarilari = uyarilar(
      gun2,
      { hedefKcal: 1600, sodyumUst: 2000 },
      besinler,
    );
    expect(gunUyarilari.map((u) => u.kod)).toEqual(['enerji_yuksek', 'sodyum_yuksek']);
    expect(gunUyarilari[0].sinir).toBeCloseTo(1760, 6);
    expect(gunUyarilari[1].sinir).toBe(2000);
  });

  it('Örnek Gün 3: ara öğünlü bitkisel gün ve sevmez listesi uyarısı', () => {
    // 100 g kaynak değerleri (besinler.json):
    // BLS_4_0:B111000 Tam buğday ekmeği        -> kcal:180, prot:7.554, yag:0.86, kh:31.9, lif:6.825
    // BLS_4_0:H120100 Ceviz                    -> kcal:721, prot:16.07, yag:70.6, kh:3,    lif:4.6
    // BLS_4_0:F110100 Elma, çiğ                -> kcal:58,  prot:0.424, yag:0.5,  kh:11.7, lif:2.275
    // BLS_4_0:H730000 Kırmızı mercimek, kuru   -> kcal:334, prot:25.6,  yag:2.17, kh:48.8, lif:8.5
    // BLS_4_0:G530132 Bamya, haşlanmış         -> kcal:23,  prot:1.8,   yag:0.2,  kh:2,    lif:3.1
    // BLS_4_0:Q120000 Zeytinyağı               -> kcal:899, prot:0,     yag:99.9, kh:0,    lif:0

    const gun3: Gun = {
      ogunler: [
        {
          id: 'kahvalti',
          ad: 'Kahvaltı',
          kalemler: [
            { besinId: 'BLS_4_0:B111000', gram: 80 },
            { besinId: 'BLS_4_0:H120100', gram: 30 },
          ],
        },
        {
          id: 'ara',
          ad: 'Ara öğün',
          saat: '15:30',
          kalemler: [{ besinId: 'BLS_4_0:F110100', gram: 200 }],
        },
        {
          id: 'aksam',
          ad: 'Akşam',
          kalemler: [
            { besinId: 'BLS_4_0:H730000', gram: 100 },
            { besinId: 'BLS_4_0:G530132', gram: 200 },
            { besinId: 'BLS_4_0:Q120000', gram: 15 },
          ],
        },
      ],
    };

    const gun = gunToplami(gun3, besinler);
    expect(gun.enerji_kcal.deger).toBeCloseTo(991.15, 6);
    expect(gun.protein_g.deger).toBeCloseTo(40.9122, 6);
    expect(gun.yag_g.deger).toBeCloseTo(40.423, 6);
    expect(gun.karbonhidrat_g.deger).toBeCloseTo(102.62, 6);
    expect(gun.lif_g.deger).toBeCloseTo(26.09, 6);

    const gunUyarilari = uyarilar(
      gun3,
      { hedefKcal: 1600, sodyumUst: 2000, sevmez: ['Bamya'] },
      besinler,
    );
    expect(gunUyarilari).toHaveLength(1);
    expect(gunUyarilari[0].kod).toBe('sevmez_besin');
    expect(gunUyarilari[0].besinId).toBe('BLS_4_0:G530132');
  });
});

describe('null davranışı ve eksikKalem sayacı', () => {
  it('enerjisi dolu ama başka ögesi null olan kalemlerde toplam null olmaz, eksikKalem doğru sayılır', () => {
    // BLS_4_0:E111100        Tavuk yumurtası, çiğ  -> kcal: 135, demir: 1.8,  sodyum: 154,  lif: 0
    // BLS_4_0:R554000        Asetik asit % 60      -> kcal: 180, demir: null, sodyum: null, lif: 0
    // BLS_4_0:R466000        Elma pektini, kuru    -> kcal: 186, demir: null, sodyum: null, lif: 24
    // USDA_FOUNDATION:331960 Tavuk göğsü, pişmiş   -> kcal: 166, demir: 0.49, sodyum: 47,   lif: null
    const sonuc = toplam(
      [
        { besinId: 'BLS_4_0:E111100', gram: 100 },
        { besinId: 'BLS_4_0:R554000', gram: 10 },
        { besinId: 'BLS_4_0:R466000', gram: 20 },
        { besinId: 'USDA_FOUNDATION:331960', gram: 100 },
      ],
      besinler,
    );

    // Demir: 1.8 + 0.49 = 2.29; 2 besinde null
    expect(sonuc.demir_mg.deger).toBeCloseTo(2.29, 6);
    expect(sonuc.demir_mg.eksikKalem).toBe(2);

    // Sodyum: 154 + 47 = 201; 2 besinde null
    expect(sonuc.sodyum_mg.deger).toBeCloseTo(201, 6);
    expect(sonuc.sodyum_mg.eksikKalem).toBe(2);

    // Lif: 0 + 0 + (24 * 0.2) = 4.8; 1 besinde null
    expect(sonuc.lif_g.deger).toBeCloseTo(4.8, 6);
    expect(sonuc.lif_g.eksikKalem).toBe(1);

    // Enerji: hepsinde dolu -> 135 + 18 + 37.2 + 166 = 356.2; eksikKalem = 0
    expect(sonuc.enerji_kcal.deger).toBeCloseTo(356.2, 6);
    expect(sonuc.enerji_kcal.eksikKalem).toBe(0);
  });

  it('tüm kalemlerde bir öge null ise değer 0, eksikKalem kalem sayısına eşit olur', () => {
    // BLS_4_0:R458000 ve BLS_4_0:R459000 ikisinde de vit_d_ug null
    const sonuc = toplam(
      [
        { besinId: 'BLS_4_0:R458000', gram: 10 },
        { besinId: 'BLS_4_0:R459000', gram: 20 },
      ],
      besinler,
    );

    expect(sonuc.vit_d_ug.deger).toBe(0);
    expect(sonuc.vit_d_ug.eksikKalem).toBe(2);
  });

  it('makroYuzdeleri enerji/protein/yağ/karbonhidratta eksik varsa eksikVeri=true döner', () => {
    // USDA_FOUNDATION:746775 İyotlu sofra tuzu -> kcal: 0, protein/yağ/karbonhidrat: null
    const sonuc = toplam(
      [
        { besinId: 'BLS_4_0:E111100', gram: 100 },
        { besinId: 'USDA_FOUNDATION:746775', gram: 2 },
      ],
      besinler,
    );

    const makro = makroYuzdeleri(sonuc);
    expect(makro.eksikVeri).toBe(true);
    expect(makro.protein).toBeCloseTo(((13.175 * 4) / 135) * 100, 6);
  });
});

describe('sıfır gram ve aynı besinin iki kez eklenmesi', () => {
  it('sıfır gram toplama ve eksikKalem sayısına katılmaz', () => {
    const sonuc = toplam(
      [
        { besinId: 'BLS_4_0:E111100', gram: 0 },
        { besinId: 'BLS_4_0:R466000', gram: 0 },
      ],
      besinler,
    );

    for (const kod of OGE_KODLARI) {
      expect(sonuc[kod].deger).toBe(0);
      expect(sonuc[kod].eksikKalem).toBe(0);
    }
    expect(makroYuzdeleri(sonuc)).toEqual({
      protein: 0,
      karbonhidrat: 0,
      yag: 0,
      proteinKcal: 0,
      karbonhidratKcal: 0,
      yagKcal: 0,
      eksikVeri: false,
    });
    expect(
      grupEnerjiPayi([{ besinId: 'BLS_4_0:E111100', gram: 0 }], besinler),
    ).toEqual([]);
  });

  it('aynı besin aynı öğünde veya farklı öğünlerde iki kez eklenince değerler toplanır', () => {
    const ayniOgunde = toplam(
      [
        { besinId: 'BLS_4_0:B111000', gram: 50 },
        { besinId: 'BLS_4_0:B111000', gram: 75 },
      ],
      besinler,
    );
    const tekKalem = toplam(
      [{ besinId: 'BLS_4_0:B111000', gram: 125 }],
      besinler,
    );

    for (const kod of OGE_KODLARI) {
      expect(ayniOgunde[kod].deger).toBeCloseTo(tekKalem[kod].deger, 6);
      expect(ayniOgunde[kod].eksikKalem).toBe(tekKalem[kod].eksikKalem);
    }

    // Farklı öğünlerde aynı besin (null ögeli kayıtla: BLS_4_0:R466000 -> demir: null, lif: 24)
    const gun: Gun = {
      ogunler: [
        {
          id: 'kahvalti',
          ad: 'Kahvaltı',
          kalemler: [{ besinId: 'BLS_4_0:R466000', gram: 10 }],
        },
        {
          id: 'aksam',
          ad: 'Akşam',
          kalemler: [{ besinId: 'BLS_4_0:R466000', gram: 15 }],
        },
      ],
    };
    const sonuc = gunToplami(gun, besinler);
    expect(sonuc.lif_g.deger).toBeCloseTo(24 * 0.25, 6);
    expect(sonuc.demir_mg.eksikKalem).toBe(2);
  });
});

describe('uyarı sınırları ve uç durumlar', () => {
  it('enerji tam hedef*%110 sınırındayken uyarı vermez, üstüne çıkınca verir', () => {
    // BLS_4_0:B111000 -> 180 kcal / 100g. 1000 g = 1800 kcal.
    const gun: Gun = {
      ogunler: [
        {
          id: 'o1',
          ad: 'Öğün',
          kalemler: [{ besinId: 'BLS_4_0:B111000', gram: 1000 }],
        },
      ],
    };

    // hedef = 1800 / 1.1 -> sınır tam 1800 -> aşım yok
    expect(uyarilar(gun, { hedefKcal: 1800 / 1.1 }, besinler)).toEqual([]);
    // hedef = 1600 -> sınır 1760 -> 1800 > 1760 -> uyarı var
    expect(uyarilar(gun, { hedefKcal: 1600 }, besinler).map((u) => u.kod)).toEqual([
      'enerji_yuksek',
    ]);
  });

  it('sodyumUst tanımlıyken sodyumu null kalem varsa sodyum_eksik_veri uyarısı üretir', () => {
    const gun: Gun = {
      ogunler: [
        {
          id: 'o1',
          ad: 'Öğün',
          kalemler: [
            { besinId: 'BLS_4_0:E111100', gram: 100 }, // sodyum: 154
            { besinId: 'BLS_4_0:R554000', gram: 10 },  // sodyum: null
            { besinId: 'BLS_4_0:R466000', gram: 20 },  // sodyum: null
          ],
        },
      ],
    };

    const sonuc = uyarilar(gun, { sodyumUst: 2000 }, besinler);
    expect(sonuc).toHaveLength(1);
    expect(sonuc[0]).toMatchObject({
      kod: 'sodyum_eksik_veri',
      alan: 'sodyum_mg',
      eksikKalem: 2,
      sinir: 2000,
    });

    // sodyumUst tanımlı değilse sodyum_eksik_veri uyarısı üretilmez
    expect(uyarilar(gun, {}, besinler)).toEqual([]);
  });

  it('bilinmeyen besinId için açık hata fırlatır', () => {
    expect(() =>
      toplam([{ besinId: 'YOK:123', gram: 100 }], besinler),
    ).toThrow('Bilinmeyen besinId: YOK:123');
  });
});

describe('kizartmaEmilimi (docs/KIZARTMA.md + C10a)', () => {
  it('yag_kizartma satırlı köftede kızartma modu = fırın modu − kızartma yağı (et_galetasiz, emilim 0)', () => {
    const kalem = {
      cigGram: 100,
      kizartmaTipi: 'et_galetasiz' as const,
      normalYagGram: 5,
      kizartmaYagGram: 25,
    };
    const firin = kizartmaEmilimi(kalem, 'firin');
    const kizartma = kizartmaEmilimi(kalem, 'kizartma');

    expect(firin.yagGram).toBeCloseTo(30, 6);
    expect(firin.tahmini).toBe(false);
    expect(kizartma.yagGram).toBeCloseTo(firin.yagGram - 25, 6);
    expect(kizartma.yagGram).toBeCloseTo(5, 6);
    expect(kizartma.ekYagGram).toBeCloseTo(-25, 6);
    expect(kizartma.tahmini).toBe(true);
    expect(kizartma.elle).toBe(false);
    expect(kizartma.yontemEtiketi).toBe('Bognár 2002, Tablo 10, 12');
  });

  it('yag_kizartma satırı yoksa hesap fırınla aynı çıkar ve açıklama notu döner', () => {
    const kalem = {
      cigGram: 104.8,
      kizartmaTipi: 'et_galetasiz' as const,
      normalYagGram: 10.5,
      kizartmaYagGram: 0,
    };
    const firin = kizartmaEmilimi(kalem, 'firin');
    const kizartma = kizartmaEmilimi(kalem, 'kizartma');

    expect(kizartma.yagGram).toBeCloseTo(firin.yagGram, 6);
    expect(kizartma.ekYagGram).toBe(0);
    expect(kizartma.tahmini).toBe(true);
    expect(kizartma.not).toBe(
      'Bu tarifte kızartma yağı ayrı yazılmamış; seçim hesabı değiştirmiyor.',
    );
  });

  it('yag_kizartma satırlı galetalı köftede kızartma yağı çıkar, 5 g / 100 g çiğ emilim girer', () => {
    const sonuc = kizartmaEmilimi(
      {
        cigGram: 120,
        kizartmaTipi: 'et_galetali',
        normalYagGram: 5,
        kizartmaYagGram: 30,
      },
      'kizartma',
    );

    expect(sonuc.yagGram).toBeCloseTo(5 + 6, 6);
    expect(sonuc.ekYagGram).toBeCloseTo(11 - 35, 6);
    expect(sonuc.tahmini).toBe(true);
    expect(sonuc.yontemEtiketi).toBe('Bognár 2002, Tablo 11, 13, 21, 23');
  });

  it('patlıcan kızartmada (üst sınır) yag_kizartma satırı olduğu gibi kalır ve tahmini=true döner', () => {
    const sonuc = kizartmaEmilimi(
      {
        cigGram: 180,
        kizartmaTipi: 'patlican',
        normalYagGram: 6,
        kizartmaYagGram: 20,
      },
      'kizartma',
    );

    expect(sonuc.yagGram).toBeCloseTo(26, 6);
    expect(sonuc.ekYagGram).toBe(0);
    expect(sonuc.tahmini).toBe(true);
    expect(sonuc.elle).toBe(false);
    expect(sonuc.yontemEtiketi).toContain('üst sınır');
  });

  it('elle değiştirilen yağ değeri elle=true etiketiyle döner', () => {
    const sonuc = kizartmaEmilimi(
      {
        cigGram: 180,
        kizartmaTipi: 'patlican',
        normalYagGram: 6,
        kizartmaYagGram: 20,
        elleYagGram: 15,
      },
      'kizartma',
    );

    expect(sonuc.yagGram).toBe(15);
    expect(sonuc.tahmini).toBe(true);
    expect(sonuc.elle).toBe(true);
    expect(sonuc.yontemEtiketi).toBe('elle');
  });
});

describe('yemek kalemi hesabı (Adım D)', () => {
  it('yemek kalemiyle gün toplamı malzemeleri tek tek eklemekle birebir aynıdır', () => {
    const ornekYemek = {
      id: 'mercimek-test-kurum',
      ad: 'Mercimek çorbası',
      kategori: '01',
      varyant: 'kurum',
      durum: 'hazir' as const,
      pisirme_tipi: 'normal' as const,
      kizartma_secilebilir: false,
      kaynak_sayisi: 5,
      kaynaklar: [],
      porsiyon: { ad: '1 porsiyon', cig_g: 50, pismis_g: 165, pismis_kaynak: '' },
      malzemeler: [
        { besin_id: 'BLS_4_0:H730000', ad: 'Kırmızı mercimek', g_porsiyon: 30, sinif: 'baklagil', aralik: [25, 35] as const },
        { besin_id: 'BLS_4_0:G480100', ad: 'Soğan, çiğ', g_porsiyon: 10, sinif: 'sebze', aralik: [8, 12] as const },
        { besin_id: 'BLS_4_0:Q320000', ad: 'Ayçiçek yağı', g_porsiyon: 10, sinif: 'yag', aralik: [8, 12] as const },
      ],
      opsiyonel: [],
      uyarilar: ['pişirme kayıpları hesaba katılmadı'],
    };
    const yemekHaritasi = new Map([[ornekYemek.id, ornekYemek]]);

    const yemekliGun: Gun = {
      ogunler: [
        {
          id: 'ogle',
          ad: 'Öğle',
          kalemler: [
            { tur: 'yemek', besinId: ornekYemek.id, gram: 75, porsiyon: 1.5 },
          ],
        },
      ],
    };
    const tekTekGun: Gun = {
      ogunler: [
        {
          id: 'ogle',
          ad: 'Öğle',
          kalemler: [
            { besinId: 'BLS_4_0:H730000', gram: 45 },
            { besinId: 'BLS_4_0:G480100', gram: 15 },
            { besinId: 'BLS_4_0:Q320000', gram: 15 },
          ],
        },
      ],
    };

    const yemekSonuc = gunToplami(yemekliGun, besinler, yemekHaritasi);
    const tekSonuc = gunToplami(tekTekGun, besinler);

    for (const kod of OGE_KODLARI) {
      expect(yemekSonuc[kod].deger).toBeCloseTo(tekSonuc[kod].deger, 6);
      expect(yemekSonuc[kod].eksikKalem).toBe(tekSonuc[kod].eksikKalem);
    }
  });

  it('eşlenmemiş malzemesi olan yemek toplamda eksikKalem sayacını artırır', () => {
    const eksikYemek = {
      id: 'eksik-test-kurum',
      ad: 'Eksik malzeme test',
      kategori: '01',
      varyant: 'kurum',
      durum: 'taslak' as const,
      pisirme_tipi: 'normal' as const,
      kizartma_secilebilir: false,
      kaynak_sayisi: 2,
      kaynaklar: [],
      porsiyon: { ad: '1 porsiyon', cig_g: 50, pismis_g: null, pismis_kaynak: '' },
      malzemeler: [
        { besin_id: 'BLS_4_0:Q320000', ad: 'Ayçiçek yağı', g_porsiyon: 10, sinif: 'yag', aralik: [10, 10] as const },
        { besin_id: '', ad: 'Bilinmeyen malzeme', g_porsiyon: 40, sinif: 'diger', aralik: [40, 40] as const },
      ],
      opsiyonel: [],
      uyarilar: ['eşlenmemiş malzeme: Bilinmeyen malzeme'],
    };
    const yemekHaritasi = new Map([[eksikYemek.id, eksikYemek]]);
    const sonuc = toplam(
      [{ tur: 'yemek', besinId: eksikYemek.id, gram: 50, porsiyon: 1 }],
      besinler,
      yemekHaritasi,
    );
    expect(sonuc.enerji_kcal.eksikKalem).toBe(1);
    expect(sonuc.enerji_kcal.deger).toBeGreaterThan(0);
  });
});
