export type Rota =
  | { readonly bolum: 'veritabani'; readonly sayfa: 'liste' }
  | {
      readonly bolum: 'veritabani';
      readonly sayfa: 'besin';
      readonly besinId: string;
      readonly miktarParam?: string;
    }
  | {
      readonly bolum: 'veritabani';
      readonly sayfa: 'yemek';
      readonly yemekId: string;
      readonly miktarParam?: string;
    }
  | { readonly bolum: 'diyet' };

/**
 * Hash tabanlı basit yönlendirici (kütüphane yok).
 * Desteklenen rotalar:
 *   #/veritabani
 *   #/veritabani/besin/<id>
 *   #/veritabani/besin/<id>?m=150g
 *   #/veritabani/yemek/<id>
 *   #/veritabani/yemek/<id>?m=1.5p
 *   #/diyet
 */
export function rotaCoz(hash: string): Rota {
  const temiz = hash.replace(/^#/, '').trim();
  const [yolHam, sorguHam = ''] = temiz.split('?');
  const yol = yolHam.replace(/\/+$/, '') || '/veritabani';

  if (yol === '/diyet') {
    return { bolum: 'diyet' };
  }

  const yemekEslesme = yol.match(/^\/veritabani\/yemek\/(.+)$/);
  if (yemekEslesme) {
    let yemekId = yemekEslesme[1];
    try {
      yemekId = decodeURIComponent(yemekId);
    } catch {
      // bozuk encode varsa ham bırak
    }
    const params = new URLSearchParams(sorguHam);
    const m = params.get('m') ?? undefined;
    return {
      bolum: 'veritabani',
      sayfa: 'yemek',
      yemekId,
      miktarParam: m || undefined,
    };
  }

  const besinEslesme = yol.match(/^\/veritabani\/besin\/(.+)$/);
  if (besinEslesme) {
    let besinId = besinEslesme[1];
    try {
      besinId = decodeURIComponent(besinId);
    } catch {
      // bozuk encode varsa ham bırak
    }
    const params = new URLSearchParams(sorguHam);
    const m = params.get('m') ?? undefined;
    return {
      bolum: 'veritabani',
      sayfa: 'besin',
      besinId,
      miktarParam: m || undefined,
    };
  }

  return { bolum: 'veritabani', sayfa: 'liste' };
}

export function besinRotaHash(besinId: string, miktarParam?: string): string {
  const temel = `#/veritabani/besin/${encodeURIComponent(besinId)}`;
  if (!miktarParam) return temel;
  return `${temel}?m=${encodeURIComponent(miktarParam)}`;
}

export function yemekRotaHash(yemekId: string, miktarParam?: string): string {
  const temel = `#/veritabani/yemek/${encodeURIComponent(yemekId)}`;
  if (!miktarParam) return temel;
  return `${temel}?m=${encodeURIComponent(miktarParam)}`;
}
