import { copyFileSync, existsSync, mkdirSync, readdirSync } from 'node:fs';
import { dirname, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const buDosya = fileURLToPath(import.meta.url);
const uygulamaKoku = resolve(dirname(buDosya), '..');
const projeKoku = resolve(uygulamaKoku, '..');

// 1. besinler.json
const kaynak = resolve(projeKoku, 'veri', 'web', 'besinler.json');
const hedef = resolve(uygulamaKoku, 'public', 'besinler.json');

if (!existsSync(kaynak)) {
  console.error(`Kaynak dosya bulunamadı: ${kaynak}`);
  process.exit(1);
}

mkdirSync(dirname(hedef), { recursive: true });
copyFileSync(kaynak, hedef);
console.log(`Kopyalandı: ${kaynak} -> ${hedef}`);

// 1b. yemekler.json
const yemekKaynak = resolve(projeKoku, 'veri', 'web', 'yemekler.json');
const yemekHedef = resolve(uygulamaKoku, 'public', 'yemekler.json');
if (existsSync(yemekKaynak)) {
  copyFileSync(yemekKaynak, yemekHedef);
  console.log(`Kopyalandı: ${yemekKaynak} -> ${yemekHedef}`);
}

// 1c. kaynaklar.json
const kaynakListeKaynak = resolve(projeKoku, 'veri', 'web', 'kaynaklar.json');
const kaynakListeHedef = resolve(uygulamaKoku, 'public', 'kaynaklar.json');
if (existsSync(kaynakListeKaynak)) {
  copyFileSync(kaynakListeKaynak, kaynakListeHedef);
  console.log(`Kopyalandı: ${kaynakListeKaynak} -> ${kaynakListeHedef}`);
}

// 1d. olculer.json
const olcuKaynak = resolve(projeKoku, 'veri', 'web', 'olculer.json');
const olcuHedef = resolve(uygulamaKoku, 'public', 'olculer.json');
if (existsSync(olcuKaynak)) {
  copyFileSync(olcuKaynak, olcuHedef);
  console.log(`Kopyalandı: ${olcuKaynak} -> ${olcuHedef}`);
}

// 2. İkonlar (isaret/ ve cizim/ SVG'leri)
for (const klasor of ['isaret', 'cizim']) {
  const ikonKaynak = resolve(projeKoku, 'tasarim', 'ikonlar', klasor);
  const ikonHedef = resolve(uygulamaKoku, 'public', 'ikonlar', klasor);
  if (!existsSync(ikonKaynak)) continue;
  mkdirSync(ikonHedef, { recursive: true });
  const dosyalar = readdirSync(ikonKaynak).filter((f) => f.endsWith('.svg'));
  for (const dosya of dosyalar) {
    copyFileSync(resolve(ikonKaynak, dosya), resolve(ikonHedef, dosya));
  }
  console.log(`Kopyalandı: ${dosyalar.length} SVG -> public/ikonlar/${klasor}`);
}
