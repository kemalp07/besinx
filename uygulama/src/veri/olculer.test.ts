import { readFileSync } from 'node:fs';
import { dirname, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { describe, expect, it } from 'vitest';
import { miktarAyristir } from './miktar';
import { besinOlculeri, olcuBirimAdi, olcuGramMetni, olcuSozluguOlustur, type OlcuVerisi } from './olculer';

const buDosya = fileURLToPath(import.meta.url);
const olcuYolu = resolve(dirname(buDosya), '..', '..', '..', 'veri', 'web', 'olculer.json');
const veri = JSON.parse(readFileSync(olcuYolu, 'utf-8')) as OlcuVerisi;

describe('ev ölçüleri', () => {
  it('pirinç: 1 su bardağı 156 g, "2 su bardağı" 312 g olur', () => {
    const pirinc = besinOlculeri('USDA_SR:168877', veri);
    const sozluk = olcuSozluguOlustur(pirinc);
    expect(sozluk['su bardağı']).toBe(156);
    expect(miktarAyristir('2 su bardağı', sozluk)?.gram).toBe(312);
    expect(miktarAyristir('1 Su  Bardağı', sozluk)?.gram).toBe(156);
  });

  it('nitelikli ölçü (parantezli) yazılarak da seçilebilir', () => {
    const sozluk = olcuSozluguOlustur([{ ad: '1 su bardağı (doğranmış)', g: 135, kaynak: 'x' }]);
    expect(miktarAyristir('1 su bardağı (doğranmış)', sozluk)?.gram).toBe(135);
  });

  it('ölçüsü olmayan besin boş liste döner; düz gram girişi bozulmaz', () => {
    expect(besinOlculeri('YOK:1', veri)).toEqual([]);
    expect(miktarAyristir('150 g', {})?.gram).toBe(150);
    expect(miktarAyristir('1 su bardağı', {})).toBeNull();
  });

  it('BLS çekirdek besinine ödünç ölçü kaynağıyla gelir', () => {
    const zeytinyagi = besinOlculeri('BLS_4_0:Q120000', veri);
    expect(zeytinyagi.length).toBeGreaterThan(0);
    expect(zeytinyagi[0].kaynak.startsWith('benzer USDA besininden')).toBe(true);
  });

  it('yardımcılar', () => {
    expect(olcuBirimAdi('1 Orta Boy')).toBe('orta boy');
    expect(olcuGramMetni(8.5)).toBe('8,5');
  });
});
