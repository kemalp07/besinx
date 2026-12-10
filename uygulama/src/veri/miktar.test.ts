import { describe, expect, it } from 'vitest';
import {
  besinDegerBicimle,
  degerOlcekle,
  miktarAyristir,
  miktarUrlMetni,
} from './miktar';
import { besinRotaHash, rotaCoz } from './yonlendirme';

describe('miktarAyristir', () => {
  it('tüm geçerli g/kg/mg ve birimsiz örnekleri doğru grama çevirir', () => {
    expect(miktarAyristir('100')?.gram).toBe(100);
    expect(miktarAyristir('100 g')?.gram).toBe(100);
    expect(miktarAyristir('100g')?.gram).toBe(100);
    expect(miktarAyristir('1 kg')?.gram).toBe(1000);
    expect(miktarAyristir('1,5 kg')?.gram).toBe(1500);
    expect(miktarAyristir('1.5 kg')?.gram).toBe(1500);
    expect(miktarAyristir('250 mg')?.gram).toBeCloseTo(0.25, 6);
    expect(miktarAyristir('0,5 g')?.gram).toBeCloseTo(0.5, 6);
  });

  it('geçersiz veya sıfır/negatif girişlerde null döner', () => {
    expect(miktarAyristir('')).toBeNull();
    expect(miktarAyristir('   ')).toBeNull();
    expect(miktarAyristir('abc')).toBeNull();
    expect(miktarAyristir('0')).toBeNull();
    expect(miktarAyristir('-50 g')).toBeNull();
    expect(miktarAyristir('100 xyz')).toBeNull();
    expect(miktarAyristir('1,2,3 g')).toBeNull();
  });

  it('isteğe bağlı ev ölçüsü sözlüğüyle genişletilebilir', () => {
    const sonuc = miktarAyristir('1 su bardağı', { 'su bardağı': 200 });
    expect(sonuc?.gram).toBe(200);
  });
});

describe('degerOlcekle ve besinDegerBicimle', () => {
  it('miktar değişince değerleri ölçekler, null değerleri asla 0 yapmaz', () => {
    expect(degerOlcekle(180, 1000)).toBe(1800);
    expect(degerOlcekle(13.5, 150)).toBeCloseTo(20.25, 6);
    expect(degerOlcekle(null, 1000)).toBeNull();
  });

  it('boş (null) değeri "—", gerçek 0 değeri "0" gösterir; küçük pozitifleri 0\'a yuvarlamaz', () => {
    expect(besinDegerBicimle(null, 'mg')).toBe('—');
    expect(besinDegerBicimle(0, 'mg')).toBe('0');
    expect(besinDegerBicimle(0.05, 'mg')).toBe('0,05');
    expect(besinDegerBicimle(0.004, 'mg')).toBe('0,004');
    expect(besinDegerBicimle(1800, 'kcal')).toBe('1.800');
  });

  it('miktarUrlMetni temiz URL parametresi üretir', () => {
    expect(miktarUrlMetni(150)).toBe('150g');
    expect(miktarUrlMetni(1000)).toBe('1kg');
  });
});

describe('rotaCoz (hash yönlendirme)', () => {
  it('veritabanı, besin detayı (?m= dahil) ve diyet rotalarını doğru çözer', () => {
    expect(rotaCoz('')).toEqual({ bolum: 'veritabani', sayfa: 'liste' });
    expect(rotaCoz('#/veritabani')).toEqual({ bolum: 'veritabani', sayfa: 'liste' });
    expect(rotaCoz('#/diyet')).toEqual({ bolum: 'diyet' });

    const hash = besinRotaHash('BLS_4_0:B111000', '150g');
    expect(hash).toBe('#/veritabani/besin/BLS_4_0%3AB111000?m=150g');
    expect(rotaCoz(hash)).toEqual({
      bolum: 'veritabani',
      sayfa: 'besin',
      besinId: 'BLS_4_0:B111000',
      miktarParam: '150g',
    });
  });
});
