import { describe, expect, it } from 'vitest';
import { rotaCoz } from './yonlendirme';
import { kaynakRotaHash, sartnameKisaAd, BOS_KAYNAK_VERISI } from './kaynaklar';

describe('rotaCoz: kaynaklar', () => {
  it('#/kaynaklar sayfasını çözer', () => {
    expect(rotaCoz('#/kaynaklar')).toEqual({ bolum: 'kaynaklar' });
    expect(rotaCoz('#/kaynaklar/')).toEqual({ bolum: 'kaynaklar' });
  });

  it('seçili kaynak kodunu çözer ve kaynakRotaHash ile gidip gelir', () => {
    expect(rotaCoz(kaynakRotaHash('alanya_univ_2024'))).toEqual({
      bolum: 'kaynaklar',
      secili: 'alanya_univ_2024',
    });
  });

  it('mevcut rotaları bozmaz', () => {
    expect(rotaCoz('#/diyet')).toEqual({ bolum: 'diyet' });
    expect(rotaCoz('')).toEqual({ bolum: 'veritabani', sayfa: 'liste' });
  });
});

describe('sartnameKisaAd', () => {
  const veri = {
    ...BOS_KAYNAK_VERISI,
    sartnameler: [
      {
        kod: 'alanya_univ_2024',
        kurum: 'Alanya Üniversitesi',
        il: 'Antalya',
        yil: '2024',
        porsiyon: 'yetişkin',
        kopya_grubu: '',
        yemek_sayisi: 79,
        baglanti: 'https://ornek',
      },
    ],
  };

  it('kodu kurum ve yıla çevirir', () => {
    expect(sartnameKisaAd('alanya_univ_2024', veri)).toBe('Alanya Üniversitesi, 2024');
  });

  it('listede olmayan kodu olduğu gibi döndürür', () => {
    expect(sartnameKisaAd('bilinmeyen_2020', veri)).toBe('bilinmeyen_2020');
  });
});
