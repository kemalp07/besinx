import stiller from './UstCubuk.module.css';

interface UstCubukProps {
  readonly aktifBolum: 'veritabani' | 'diyet';
}

export function UstCubuk({ aktifBolum }: UstCubukProps) {
  return (
    <nav className={stiller.cubuk} aria-label="Ana bölümler">
      <a href="#/veritabani" className={stiller.marka}>
        Besin
      </a>
      <div className={stiller.gezinme}>
        <a
          href="#/veritabani"
          className={`${stiller.baglanti} ${aktifBolum === 'veritabani' ? stiller.aktif : ''}`}
          aria-current={aktifBolum === 'veritabani' ? 'page' : undefined}
        >
          Veritabanı
        </a>
        <span className={stiller.nokta} aria-hidden="true">
          ·
        </span>
        <a
          href="#/diyet"
          className={`${stiller.baglanti} ${aktifBolum === 'diyet' ? stiller.aktif : ''}`}
          aria-current={aktifBolum === 'diyet' ? 'page' : undefined}
        >
          Diyet
        </a>
      </div>
    </nav>
  );
}
