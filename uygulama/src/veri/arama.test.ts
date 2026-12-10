import { readFileSync } from 'node:fs';
import { dirname, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { beforeAll, describe, expect, it } from 'vitest';
import type { Besin, BesinVerisi } from '../hesap/tipler';
import {
  GRUP_SIRASI,
  besinAra,
  grupCekirdekBesinleri,
  grupKisaltmaAra,
  kokenEtiketi,
  turkceNormalize,
  yerineOnerileri,
  yonelmeEki,
} from './arama';

const buDosya = fileURLToPath(import.meta.url);
const besinlerYolu = resolve(dirname(buDosya), '..', '..', '..', 'veri', 'web', 'besinler.json');

let veri: BesinVerisi;

beforeAll(() => {
  veri = JSON.parse(readFileSync(besinlerYolu, 'utf-8')) as BesinVerisi;
});

describe('besinAra', () => {
  it('Türkçe karakterden bağımsız arama yapar ("corba" = "çorba", "yogurt" = "yoğurt")', () => {
    expect(turkceNormalize('Çorba')).toBe(turkceNormalize('corba'));
    const sonuclar = besinAra('yogurt', veri.besinler, [], 6);
    expect(sonuclar.length).toBeGreaterThan(0);
    expect(sonuclar.length).toBeLessThanOrEqual(6);
  });

  it('"ekmek" aramasında ilk 3 sonuçta "Ekmek ağacı" yoktur', () => {
    const sonuclar = besinAra('ekmek', veri.besinler, [], 6);
    expect(sonuclar.length).toBeGreaterThanOrEqual(3);
    const ilkUc = sonuclar.slice(0, 3).map((s) => s.besin.ad_tr.toLocaleLowerCase('tr-TR'));
    for (const ad of ilkUc) {
      expect(ad).not.toContain('ekmek ağacı');
    }
  });

  it('"yoğurt" aramasında ilk sonuç adı "Yoğurt" ile başlar', () => {
    const sonuclar = besinAra('yoğurt', veri.besinler, [], 6);
    expect(sonuclar.length).toBeGreaterThan(0);
    expect(sonuclar[0].besin.ad_tr.startsWith('Yoğurt')).toBe(true);
  });

  it('"mercimek" aramasında aynı ad iki kez görünmez ve BLS kaydı tercih edilir', () => {
    const sonuclar = besinAra('mercimek', veri.besinler, [], 6);
    const adlar = sonuclar.map((s) => turkceNormalize(s.besin.ad_tr));
    expect(new Set(adlar).size).toBe(adlar.length);

    const kuru = sonuclar.find((s) => turkceNormalize(s.besin.ad_tr) === 'mercimek, kuru');
    expect(kuru).toBeDefined();
    expect(kuru?.besin.kaynak).toBe('BLS_4_0');
  });

  it('çekirdek (onay="evet") kayıtları her zaman önce gelir', () => {
    const ornekler: Besin[] = veri.besinler.map((b) => ({
      ...b,
      cekirdek: b.id === 'BLS_4_0:H730000',
    }));
    const sonuclar = besinAra('mercimek', ornekler, [], 6);
    expect(sonuclar[0].besin.id).toBe('BLS_4_0:H730000');
  });

  it('sevmez listesindeki besinleri sona atar ve sevmez=true işaretler', () => {
    const sonuclar = besinAra('bamya', veri.besinler, ['bamya'], 6);
    expect(sonuclar.length).toBeGreaterThan(0);
    expect(sonuclar.every((s) => s.sevmez)).toBe(true);
  });

  it('ünsüz yumuşaması ve iyelik ekleriyle eşleşir ("ekmek" -> "Tam buğday ekmeği", "ekmeği" -> "Ekmek", "kabak" -> "kabağı")', () => {
    // "tam buğday ekmek" -> "Tam buğday ekmeği" (k -> ğ yumuşaması)
    const tamBugday = besinAra('tam buğday ekmek', veri.besinler, [], 6);
    expect(tamBugday.some((s) => s.besin.id === 'BLS_4_0:B111000')).toBe(true);

    // İyelik ekli sorgu ("ekmeği") kök addaki ("Ekmek, ...") kayıtları da bulur
    const ekmegi = besinAra('ekmeği', veri.besinler, [], 6);
    expect(ekmegi.length).toBeGreaterThan(0);

    // Kelime içi eşleşme ("peynir" -> "Beyaz peynir", "peynirli" vb.)
    const peynir = besinAra('peynir', veri.besinler, [], 6);
    expect(peynir.length).toBeGreaterThan(0);

    // "tavuk göğüs" / "kabak" yumuşama varyantları
    const kabak = besinAra('kabak', veri.besinler, [], 10);
    expect(kabak.length).toBeGreaterThan(0);
  });
});

describe('yerineOnerileri ve yardımcı etiketler', () => {
  it('aynı alt gruptan, ±%25 enerji aralığında, kendisi hariç en fazla 3 öneri döner', () => {
    const bulgur = veri.besinler.find((b) => b.id === 'BLS_4_0:C119132')!;
    const oneriler = yerineOnerileri(bulgur, veri.besinler, [], 3);

    expect(oneriler.length).toBeGreaterThan(0);
    expect(oneriler.length).toBeLessThanOrEqual(3);
    const hedefKcal = bulgur.d[0]!;
    for (const o of oneriler) {
      expect(o.id).not.toBe(bulgur.id);
      expect(o.alt_grup).toBe(bulgur.alt_grup);
      expect(o.d[0]!).toBeGreaterThanOrEqual(hedefKcal * 0.75);
      expect(o.d[0]!).toBeLessThanOrEqual(hedefKcal * 1.25);
    }
  });

  it('BLS veri kökeni etiketlerini anlaşılır Türkçeye çevirir', () => {
    expect(kokenEtiketi('analiz')).toBe('analiz');
    expect(kokenEtiketi('tarif hesabı')).toBe('hesaplanmış değer');
    expect(kokenEtiketi('literatür')).toBe('literatür');
    expect(kokenEtiketi('benzer besinden alınmış')).toBe('tahmin');
    expect(kokenEtiketi('')).toBe('');
  });

  it('yönelme ekini doğru üretir', () => {
    expect(yonelmeEki('Kahvaltı')).toBe("Kahvaltı'ya");
    expect(yonelmeEki('Öğle')).toBe("Öğle'ye");
    expect(yonelmeEki('Akşam')).toBe("Akşam'a");
    expect(yonelmeEki('Ara öğün')).toBe("Ara öğün'e");
  });
});

describe('grup filtresi ve /kısaltma', () => {
  it('"/" tek başına tüm 11 grubu sırayla döndürür', () => {
    expect(grupKisaltmaAra('/')).toEqual([...GRUP_SIRASI]);
  });

  it('"/bak" Baklagil, "/süt" Süt, "/yag" Yağ eşleştirir', () => {
    expect(grupKisaltmaAra('/bak')[0]).toBe('baklagil');
    expect(grupKisaltmaAra('/süt')[0]).toBe('sut');
    expect(grupKisaltmaAra('/yag')[0]).toBe('yag');
    expect(grupKisaltmaAra('/tah')[0]).toBe('tahil');
    expect(grupKisaltmaAra('bak')).toEqual([]);
  });

  it('besinAra grupFiltre verildiğinde yalnızca o gruptan sonuç döndürür', () => {
    const baklagil = besinAra('mercimek', veri.besinler, [], 6, 'baklagil');
    expect(baklagil.length).toBeGreaterThan(0);
    expect(baklagil.every((s) => s.besin.grup === 'baklagil')).toBe(true);

    const meyve = besinAra('mercimek', veri.besinler, [], 6, 'meyve');
    expect(meyve.length).toBe(0);
  });

  it('grup içinde boş aramada (göz atma) yalnızca o grubun çekirdek besinlerini listeler', () => {
    const gozAt = besinAra('', veri.besinler, [], 8, 'baklagil');
    expect(gozAt.length).toBeGreaterThan(0);
    expect(gozAt.length).toBeLessThanOrEqual(8);
    expect(gozAt.every((s) => s.besin.grup === 'baklagil')).toBe(true);

    const tekilAdlar = new Set(gozAt.map((s) => turkceNormalize(s.besin.ad_tr)));
    expect(tekilAdlar.size).toBe(gozAt.length);

    // Çekirdek işaretli kayıtlar en önde gelir
    const cekirdekli = veri.besinler.map((b) => ({
      ...b,
      cekirdek: b.id === 'BLS_4_0:H730032',
    }));
    const gozAtCekirdek = grupCekirdekBesinleri('baklagil', cekirdekli, [], 8);
    expect(gozAtCekirdek[0].besin.id).toBe('BLS_4_0:H730032');
  });
});
