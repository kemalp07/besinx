import type { ReactNode } from 'react';
import type { GrupKodu } from '../hesap/tipler';
import stiller from './GrupIsareti.module.css';

export const GRUP_ADLARI: Record<GrupKodu, string> = {
  tahil: 'Tahıl, ekmek',
  baklagil: 'Kurubaklagil',
  et: 'Et, balık, yumurta',
  sut: 'Süt ürünleri',
  sebze: 'Sebze',
  meyve: 'Meyve',
  yag: 'Yağlar',
  kuruyemis: 'Kuruyemiş, tohum',
  seker: 'Şeker, tatlı',
  icecek: 'İçecek',
  baharat: 'Baharat',
};

const IKON_YOLLARI: Record<GrupKodu, ReactNode> = {
  tahil: (
    <>
      <path d="M10 17.6V5.4" />
      <path d="M10 2.4C11.4 3.8 11.4 5.4 10 6.8C8.6 5.4 8.6 3.8 10 2.4Z" />
      <path d="M10 9.4C7.2 8.8 5.8 7 6 4.8C8 5.2 9.4 6.8 10 9.4Z" />
      <path d="M10 9.4C12.8 8.8 14.2 7 14 4.8C12 5.2 10.6 6.8 10 9.4Z" />
      <path d="M10 13.4C7.2 12.8 5.8 11 6 8.8C8 9.2 9.4 10.8 10 13.4Z" />
      <path d="M10 13.4C12.8 12.8 14.2 11 14 8.8C12 9.2 10.6 10.8 10 13.4Z" />
    </>
  ),
  baklagil: (
    <>
      <path d="M4.2 12.8C2.8 10.2 4.2 6.2 8.4 4.8C12.2 3.5 16.4 5 16.8 8.2C17.2 11 15 13 12.8 12.6C11.2 12.3 10.6 11.2 9.4 11.6C8.2 12 7.8 14.2 6.2 14.4C5.1 14.5 4.6 13.6 4.2 12.8Z" />
      <path d="M9.2 9.8C10.2 9.4 11.2 9.6 11.8 10.2" />
    </>
  ),
  et: (
    <>
      <path d="M10 2.5C13.2 2.5 15.8 7.5 15.8 11.6C15.8 15.2 13.3 17.5 10 17.5C6.7 17.5 4.2 15.2 4.2 11.6C4.2 7.5 6.8 2.5 10 2.5Z" />
      <circle cx="10" cy="12" r="2.8" />
    </>
  ),
  sut: (
    <>
      <path d="M7.5 2.5H12.5" />
      <path d="M8.2 2.5V5.2L6.2 7.8C5.9 8.2 5.8 8.7 5.8 9.2V16C5.8 16.9 6.5 17.5 7.4 17.5H12.6C13.5 17.5 14.2 16.9 14.2 16V9.2C14.2 8.7 14.1 8.2 13.8 7.8L11.8 5.2V2.5" />
      <path d="M6 9.5H14" />
    </>
  ),
  sebze: (
    <>
      <path d="M3.2 16.8L10.6 5.8C11.5 4.8 13.1 4.9 14.1 5.9C15.1 6.9 15.2 8.5 14.2 9.4L3.2 16.8Z" />
      <path d="M13.8 6.2L16.8 3.2" />
      <path d="M13.2 5.4L13.8 2.6" />
      <path d="M14.6 6.8L17.4 6.2" />
      <path d="M9.6 8.4L11.4 10.2" />
      <path d="M7.1 11.4L8.6 12.9" />
    </>
  ),
  meyve: (
    <>
      <path d="M10 6.2C8.4 4.8 4.4 5 4 9.2C3.6 13.6 6.6 17.4 8.8 17.2C9.5 17.1 9.8 16.7 10 16.7C10.2 16.7 10.5 17.1 11.2 17.2C13.4 17.4 16.4 13.6 16 9.2C15.6 5 11.6 4.8 10 6.2Z" />
      <path d="M10 6.2C10 4.5 10.6 3.2 11.8 2.5" />
    </>
  ),
  yag: (
    <>
      <path d="M8.6 2.4H11.4V4.2H8.6Z" />
      <path d="M8.8 4.2V7.2L5.6 10.6C5 11.3 4.8 12.1 4.8 13V15.4C4.8 16.6 5.8 17.5 7 17.5H13C14.2 17.5 15.2 16.6 15.2 15.4V13C15.2 12.1 15 11.3 14.4 10.6L11.2 7.2V4.2" />
      <path d="M5.2 12.2H14.8" />
    </>
  ),
  kuruyemis: (
    <>
      <path d="M10 2.6C11.4 4.2 15.6 6.4 15.6 11.4C15.6 15.2 13.2 17.4 10 17.4C6.8 17.4 4.4 15.2 4.4 11.4C4.4 6.4 8.6 4.2 10 2.6Z" />
      <path d="M4.8 12.8C7.4 14.4 12.6 14.4 15.2 12.8" />
    </>
  ),
  seker: (
    <>
      <path d="M10 2.6L16.4 6.2V13.8L10 17.4L3.6 13.8V6.2L10 2.6Z" />
      <path d="M3.6 6.2L10 9.8L16.4 6.2" />
      <path d="M10 9.8V17.4" />
    </>
  ),
  icecek: (
    <>
      <path d="M6.6 2.8H13.4" />
      <path d="M6.6 2.8C6.9 5.2 8.1 6.4 8.1 8.1C8.1 9.8 5.9 11.4 6.2 13.6C6.4 14.8 7.8 15.4 10 15.4C12.2 15.4 13.6 14.8 13.8 13.6C14.1 11.4 11.9 9.8 11.9 8.1C11.9 6.4 13.1 5.2 13.4 2.8" />
      <path d="M2.6 16.4C5.4 17.8 14.6 17.8 17.4 16.4" />
    </>
  ),
  baharat: (
    <>
      <path d="M2.5 9.8L9.6 12.2" />
      <path d="M9.6 12.2C10.4 14.6 12.6 15.8 15.2 15.2C16.8 14.8 17.8 13.6 17.5 12.4C15.2 12.8 12.2 12.8 9.6 12.2Z" />
      <path d="M12.2 9.4L13.6 8.2L14.4 9.8Z" />
      <path d="M15.4 9.2L16.8 8.4L16.6 10.2Z" />
      <path d="M13.6 6.2L15 5.4L15.4 7Z" />
    </>
  ),
};

interface GrupIsaretiProps {
  grup: GrupKodu;
  /** Liste satırlarında 'kare' (8px renk karesi); tabak açıklamasında 'ikon' (20px renkli işaret). */
  bicim?: 'kare' | 'ikon';
  dekoratif?: boolean;
}

/**
 * Besin grubu işareti.
 * Varsayılan olarak liste satırları için 8x8 px düz renk kare çizer;
 * `bicim="ikon"` verildiğinde 20x20 px grup renkli çizgi işareti çizer.
 */
export function GrupIsareti({ grup, bicim = 'kare', dekoratif = false }: GrupIsaretiProps) {
  const ad = GRUP_ADLARI[grup];

  if (bicim === 'ikon') {
    return (
      <svg
        viewBox="0 0 20 20"
        fill="none"
        stroke="currentColor"
        strokeWidth="1.5"
        strokeLinecap="round"
        strokeLinejoin="round"
        className={`${stiller.ikon} ${stiller[grup]}`}
        role={dekoratif ? undefined : 'img'}
        aria-label={dekoratif ? undefined : ad}
        aria-hidden={dekoratif ? true : undefined}
      >
        {!dekoratif && <title>{ad}</title>}
        {IKON_YOLLARI[grup]}
      </svg>
    );
  }

  return (
    <span
      className={`${stiller.kare} ${stiller[grup]}`}
      title={ad}
      role={dekoratif ? undefined : 'img'}
      aria-label={dekoratif ? undefined : ad}
      aria-hidden={dekoratif ? true : undefined}
    />
  );
}
