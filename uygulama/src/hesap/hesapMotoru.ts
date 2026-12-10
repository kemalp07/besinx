import {
  GRUP_KODLARI,
  OGE_KODLARI,
  type BesinHaritasi,
  type BesinToplami,
  type GrupEnerjiPayi,
  type GrupKodu,
  type Gun,
  type Kalem,
  type KizartmaEmilimSonucu,
  type KizartmaKalemi,
  type Kurallar,
  type MakroYuzdeleri,
  type Ogun,
  type PisirmeYontemi,
  type Uyari,
  type Yemek,
  type YemekHaritasi,
} from './tipler';

const ENERJI_INDEKS = OGE_KODLARI.indexOf('enerji_kcal');

function bosBesinToplami(): BesinToplami {
  const sonuc = {} as BesinToplami;
  for (const kod of OGE_KODLARI) {
    sonuc[kod] = { deger: 0, eksikKalem: 0 };
  }
  return sonuc;
}


function kalemleriCoz(kalemlerVeyaGun: readonly Kalem[] | Gun): readonly Kalem[] {
  if (Array.isArray(kalemlerVeyaGun)) {
    return kalemlerVeyaGun;
  }
  const gun = kalemlerVeyaGun as Gun;
  const hepsi: Kalem[] = [];
  for (const ogun of gun.ogunler) {
    for (const kalem of ogun.kalemler) {
      hepsi.push(kalem);
    }
  }
  return hepsi;
}

function turkceKucult(metin: string): string {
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

export interface CozulmusYemek {
  readonly kalemler: readonly Kalem[];
  readonly eksikMalzeme: number;
  readonly kizartmaSonucu?: KizartmaEmilimSonucu;
}

const VARSAYILAN_YAG_BESIN_ID = 'BLS_4_0:Q320000'; // Ayçiçek yağı

/**
 * Bir yemek kaydını porsiyon adedine ve pişirme yöntemine göre malzeme kalemlerine açar.
 * - Eşlenemeyen (besin_id boş) malzemeler sessizce atlanmaz; eksikMalzeme sayacına eklenir.
 * - Kızartma modunda C10a kurallarına göre yag_kizartma / elleYagGram ayarı uygulanır.
 */
export function yemekKalemleriCoz(
  yemek: Yemek,
  porsiyon = 1,
  pisirmeYontemi?: PisirmeYontemi,
  elleYagGram?: number,
): CozulmusYemek {
  if (!Number.isFinite(porsiyon) || porsiyon <= 0) {
    return { kalemler: [], eksikMalzeme: 0 };
  }

  const etkinYontem: PisirmeYontemi =
    yemek.pisirme_tipi === 'kizartma'
      ? 'kizartma'
      : yemek.kizartma_secilebilir && pisirmeYontemi === 'kizartma'
        ? 'kizartma'
        : 'firin';

  let normalYagGram = 0;
  let kizartmaYagGram = 0;
  let yagBesinId = VARSAYILAN_YAG_BESIN_ID;
  let kizartilanCigGram = 0;
  let kizartmaTipi: KizartmaKalemi['kizartmaTipi'] = 'diger';

  for (const m of yemek.malzemeler) {
    if (m.sinif === 'yag') {
      normalYagGram += m.g_porsiyon;
      if (m.besin_id) yagBesinId = m.besin_id;
    } else if (m.sinif === 'yag_kizartma') {
      kizartmaYagGram += m.g_porsiyon;
      if (m.besin_id) yagBesinId = m.besin_id;
    }
    if (m.kizartilan) {
      kizartilanCigGram += m.g_porsiyon;
      if (m.kizartma_tipi) {
        if (
          kizartmaTipi === 'diger' ||
          m.kizartma_tipi === 'patates' ||
          m.kizartma_tipi === 'patlican'
        ) {
          kizartmaTipi = m.kizartma_tipi;
        }
      }
    }
  }

  let kizartmaSonucu: KizartmaEmilimSonucu | undefined;
  if (yemek.pisirme_tipi === 'kizartma' || yemek.kizartma_secilebilir) {
    kizartmaSonucu = kizartmaEmilimi(
      {
        cigGram: kizartilanCigGram,
        kizartmaTipi,
        normalYagGram,
        kizartmaYagGram,
        elleYagGram,
      },
      etkinYontem,
    );
  }

  const kalemler: Kalem[] = [];
  let eksikMalzeme = 0;
  const yagDegisti =
    kizartmaSonucu !== undefined &&
    etkinYontem === 'kizartma' &&
    (kizartmaSonucu.elle || Math.abs(kizartmaSonucu.ekYagGram) > 1e-9);

  for (const m of yemek.malzemeler) {
    if (yagDegisti && (m.sinif === 'yag' || m.sinif === 'yag_kizartma')) {
      continue;
    }
    if (!m.besin_id) {
      eksikMalzeme += 1;
      continue;
    }
    const g = m.g_porsiyon * porsiyon;
    if (g > 0) {
      kalemler.push({ besinId: m.besin_id, gram: g });
    }
  }

  if (yagDegisti && kizartmaSonucu && kizartmaSonucu.yagGram > 0) {
    kalemler.push({
      besinId: yagBesinId,
      gram: kizartmaSonucu.yagGram * porsiyon,
    });
  }

  return { kalemler, eksikMalzeme, kizartmaSonucu };
}

function kalemleriGenislet(
  kalemler: readonly Kalem[],
  yemekler?: YemekHaritasi,
): { besinKalemleri: Kalem[]; eksikMalzeme: number } {
  const besinKalemleri: Kalem[] = [];
  let eksikMalzeme = 0;

  for (const kalem of kalemler) {
    if (kalem.tur === 'yemek') {
      const porsiyon = kalem.porsiyon ?? 1;
      if (!Number.isFinite(porsiyon) || porsiyon <= 0) continue;
      const yemek = yemekler?.get(kalem.besinId);
      if (!yemek) {
        throw new Error(`Bilinmeyen yemekId: ${kalem.besinId}`);
      }
      const cozulmus = yemekKalemleriCoz(
        yemek,
        porsiyon,
        kalem.pisirmeYontemi,
        kalem.elleYagGram,
      );
      for (const mk of cozulmus.kalemler) {
        besinKalemleri.push(mk);
      }
      eksikMalzeme += cozulmus.eksikMalzeme;
    } else {
      besinKalemleri.push(kalem);
    }
  }

  return { besinKalemleri, eksikMalzeme };
}

/**
 * Verilen kalem listesi için 29 besin ögesinin toplamını hesaplar.
 * - Uydurma değer üretmez, yuvarlama yapmaz.
 * - Bir kalemde öge değeri null ise toplam null olmaz; eksikKalem 1 artar.
 * - gram <= 0 olan kalemler toplama ve eksikKalem sayısına katılmaz.
 * - tur='yemek' kalemleri malzemelerine açılarak aynı doğruluk kaynağıyla hesaplanır.
 */
export function toplam(
  kalemler: readonly Kalem[],
  besinler: BesinHaritasi,
  yemekler?: YemekHaritasi,
): BesinToplami {
  const sonuc = bosBesinToplami();
  const { besinKalemleri, eksikMalzeme } = kalemleriGenislet(kalemler, yemekler);

  for (const kalem of besinKalemleri) {
    if (!Number.isFinite(kalem.gram) || kalem.gram <= 0) {
      continue;
    }

    const besin = besinler.get(kalem.besinId);
    if (!besin) {
      throw new Error(`Bilinmeyen besinId: ${kalem.besinId}`);
    }

    const oran = kalem.gram / 100;

    for (let i = 0; i < OGE_KODLARI.length; i += 1) {
      const kod = OGE_KODLARI[i];
      const hamDeger = besin.d[i];
      if (hamDeger === null || hamDeger === undefined) {
        sonuc[kod].eksikKalem += 1;
      } else {
        sonuc[kod].deger += hamDeger * oran;
      }
    }
  }

  if (eksikMalzeme > 0) {
    for (const kod of OGE_KODLARI) {
      sonuc[kod].eksikKalem += eksikMalzeme;
    }
  }

  return sonuc;
}

/**
 * Tek bir öğünün 29 besin ögesi toplamını hesaplar.
 */
export function ogunToplami(
  ogun: Ogun,
  besinler: BesinHaritasi,
  yemekler?: YemekHaritasi,
): BesinToplami {
  return toplam(ogun.kalemler, besinler, yemekler);
}

/**
 * Gündeki tüm öğünlerin 29 besin ögesi toplamını hesaplar.
 */
export function gunToplami(
  gun: Gun,
  besinler: BesinHaritasi,
  yemekler?: YemekHaritasi,
): BesinToplami {
  return toplam(kalemleriCoz(gun), besinler, yemekler);
}

/**
 * Makroların gerçek enerji toplamı içindeki enerji paylarını (%) hesaplar.
 * Protein × 4, karbonhidrat × 4, yağ × 9; gerçek kcal toplamına oranlanır.
 * Yuvarlama yapılmaz.
 */
export function makroYuzdeleri(besinToplami: BesinToplami): MakroYuzdeleri {
  const enerji = besinToplami.enerji_kcal.deger;
  const proteinKcal = besinToplami.protein_g.deger * 4;
  const karbonhidratKcal = besinToplami.karbonhidrat_g.deger * 4;
  const yagKcal = besinToplami.yag_g.deger * 9;
  const eksikVeri =
    besinToplami.enerji_kcal.eksikKalem > 0 ||
    besinToplami.protein_g.eksikKalem > 0 ||
    besinToplami.yag_g.eksikKalem > 0 ||
    besinToplami.karbonhidrat_g.eksikKalem > 0;

  if (enerji <= 0) {
    return {
      protein: 0,
      karbonhidrat: 0,
      yag: 0,
      proteinKcal: 0,
      karbonhidratKcal: 0,
      yagKcal: 0,
      eksikVeri,
    };
  }

  return {
    protein: (proteinKcal / enerji) * 100,
    karbonhidrat: (karbonhidratKcal / enerji) * 100,
    yag: (yagKcal / enerji) * 100,
    proteinKcal,
    karbonhidratKcal,
    yagKcal,
    eksikVeri,
  };
}

/**
 * Tabak dilimleri için her besin grubunun enerji payını (%) hesaplar.
 * Yalnızca enerjisi 0'dan büyük gruplar döndürülür, enerjisi büyükten küçüğe sıralanır.
 */
export function grupEnerjiPayi(
  kalemlerVeyaGun: readonly Kalem[] | Gun,
  besinler: BesinHaritasi,
  yemekler?: YemekHaritasi,
): GrupEnerjiPayi[] {
  const { besinKalemleri: kalemler } = kalemleriGenislet(kalemleriCoz(kalemlerVeyaGun), yemekler);
  const grupKcal = new Map<GrupKodu, number>();
  let toplamKcal = 0;

  for (const kalem of kalemler) {
    if (!Number.isFinite(kalem.gram) || kalem.gram <= 0) {
      continue;
    }

    const besin = besinler.get(kalem.besinId);
    if (!besin) {
      throw new Error(`Bilinmeyen besinId: ${kalem.besinId}`);
    }

    const enerji100g = besin.d[ENERJI_INDEKS];
    if (enerji100g === null || enerji100g === undefined) {
      continue;
    }

    const kcal = (enerji100g * kalem.gram) / 100;
    if (kcal <= 0) {
      continue;
    }

    grupKcal.set(besin.grup, (grupKcal.get(besin.grup) ?? 0) + kcal);
    toplamKcal += kcal;
  }

  if (toplamKcal <= 0) {
    return [];
  }

  const sonuc: GrupEnerjiPayi[] = [];
  for (const grup of GRUP_KODLARI) {
    const kcal = grupKcal.get(grup);
    if (kcal !== undefined && kcal > 0) {
      sonuc.push({
        grup,
        kcal,
        yuzde: (kcal / toplamKcal) * 100,
      });
    }
  }

  sonuc.sort((a, b) => b.kcal - a.kcal);
  return sonuc;
}


/**
 * Günlük diyet ile danışan kuralları arasındaki çelişkileri / eşik aşımlarını döndürür.
 * - hedefKcal: günlük enerji hedefin %10 üstüne çıkarsa uyarı
 * - sodyumUst: günlük sodyum sınırı aşılırsa uyarı
 * - sevmez: sevmez listesindeki bir terim ekli besin adında geçiyorsa uyarı
 */
export function uyarilar(
  gun: Gun,
  kurallar: Kurallar,
  besinler: BesinHaritasi,
  yemekler?: YemekHaritasi,
): Uyari[] {
  const sonuc: Uyari[] = [];
  const gunOzeti = gunToplami(gun, besinler, yemekler);

  if (kurallar.hedefKcal !== undefined && kurallar.hedefKcal > 0) {
    const sinir = kurallar.hedefKcal * 1.1;
    if (gunOzeti.enerji_kcal.deger > sinir) {
      sonuc.push({
        kod: 'enerji_yuksek',
        alan: 'enerji_kcal',
        mesaj: 'Enerji hedefin %10 üstünde',
        deger: gunOzeti.enerji_kcal.deger,
        sinir,
      });
    }
  }

  if (kurallar.sodyumUst !== undefined && kurallar.sodyumUst > 0) {
    if (gunOzeti.sodyum_mg.deger > kurallar.sodyumUst) {
      sonuc.push({
        kod: 'sodyum_yuksek',
        alan: 'sodyum_mg',
        mesaj: 'Sodyum sınırı aşıldı',
        deger: gunOzeti.sodyum_mg.deger,
        sinir: kurallar.sodyumUst,
      });
    }
    if (gunOzeti.sodyum_mg.eksikKalem > 0) {
      sonuc.push({
        kod: 'sodyum_eksik_veri',
        alan: 'sodyum_mg',
        mesaj: `${gunOzeti.sodyum_mg.eksikKalem} besinde sodyum verisi yok`,
        eksikKalem: gunOzeti.sodyum_mg.eksikKalem,
        sinir: kurallar.sodyumUst,
      });
    }
  }

  if (kurallar.sevmez && kurallar.sevmez.length > 0) {
    const normalizeTerimler = kurallar.sevmez
      .map((t) => ({ ham: t, norm: turkceKucult(t.trim()) }))
      .filter((t) => t.norm.length > 0);

    const goruldu = new Set<string>();
    const { besinKalemleri } = kalemleriGenislet(kalemleriCoz(gun), yemekler);
    for (const kalem of besinKalemleri) {
      if (!Number.isFinite(kalem.gram) || kalem.gram <= 0) {
        continue;
      }
      const besin = besinler.get(kalem.besinId);
      if (!besin) {
        continue;
      }
      const adNorm = turkceKucult(besin.ad_tr);
      for (const terim of normalizeTerimler) {
        if (adNorm.includes(terim.norm)) {
          const anahtar = `${besin.id}::${terim.norm}`;
          if (!goruldu.has(anahtar)) {
            goruldu.add(anahtar);
            sonuc.push({
              kod: 'sevmez_besin',
              alan: 'besin',
              mesaj: `Sevmez listesinde: ${terim.ham}`,
              besinId: besin.id,
              terim: terim.ham,
            });
          }
        }
      }
    }
  }

  return sonuc;
}

/**
 * docs/KIZARTMA.md Kural 2 + C10a (Bognár 2002, BFE-R-02-03):
 * Kızartma modunda tarifteki kızartma dışı yağ (normalYagGram) aynen kalır;
 * yag_kizartma satırları çıkarılır, yerine Bognár emilim tahmini girer.
 * Tipi üst sınır olan malzemede yag_kizartma satırı olduğu gibi kalır.
 * Yemekte yag_kizartma satırı yoksa hesap fırınla aynı çıkar ve açıklama notu döner.
 */
export function kizartmaEmilimi(
  kalem: KizartmaKalemi,
  yontem: PisirmeYontemi,
): KizartmaEmilimSonucu {
  const normalYag =
    Number.isFinite(kalem.normalYagGram) && kalem.normalYagGram > 0 ? kalem.normalYagGram : 0;
  const kizartmaYag =
    Number.isFinite(kalem.kizartmaYagGram) && kalem.kizartmaYagGram > 0
      ? kalem.kizartmaYagGram
      : 0;
  const firinToplamYag = normalYag + kizartmaYag;
  const cigGram = Number.isFinite(kalem.cigGram) && kalem.cigGram > 0 ? kalem.cigGram : 0;

  if (yontem === 'firin') {
    return {
      yagGram: firinToplamYag,
      ekYagGram: 0,
      tahmini: false,
      elle: false,
      yontemEtiketi: 'Fırında (tarifteki hal)',
    };
  }

  if (kalem.elleYagGram !== undefined && Number.isFinite(kalem.elleYagGram)) {
    const elleYag = Math.max(0, kalem.elleYagGram);
    return {
      yagGram: elleYag,
      ekYagGram: elleYag - firinToplamYag,
      tahmini: true,
      elle: true,
      yontemEtiketi: 'elle',
    };
  }

  if (kizartmaYag <= 0) {
    return {
      yagGram: firinToplamYag,
      ekYagGram: 0,
      tahmini: true,
      elle: false,
      yontemEtiketi: 'tarifteki yağ (ayrı kızartma yağı yok)',
      not: 'Bu tarifte kızartma yağı ayrı yazılmamış; seçim hesabı değiştirmiyor.',
    };
  }

  if (kalem.kizartmaTipi === 'et_galetasiz') {
    return {
      yagGram: normalYag,
      ekYagGram: -kizartmaYag,
      tahmini: true,
      elle: false,
      yontemEtiketi: 'Bognár 2002, Tablo 10, 12',
    };
  }

  if (kalem.kizartmaTipi === 'et_galetali') {
    const emilim = (cigGram / 100) * 5;
    const yeniYag = normalYag + emilim;
    return {
      yagGram: yeniYag,
      ekYagGram: yeniYag - firinToplamYag,
      tahmini: true,
      elle: false,
      yontemEtiketi: 'Bognár 2002, Tablo 11, 13, 21, 23',
    };
  }

  // patates (Tablo 31 orijinal PDF doğrulanmadı), patlican, hamur, diger -> üst sınır
  return {
    yagGram: firinToplamYag,
    ekYagGram: 0,
    tahmini: true,
    elle: false,
    yontemEtiketi: 'üst sınır — tarifteki yağın tamamı',
  };
}
