// Files the photo search needs to read text and barcodes on the visitor's phone (Tesseract, LSTM-only build, English
// "best_int" data, about 3 MB each for the engine and the language data). Served from our own domain under
// /vendor/tesseract/ and fetched only when someone takes a photo. Licence: Apache-2.0.
import {createRequire} from 'node:module';
import {dirname, join} from 'node:path';
import {readFile} from 'node:fs/promises';

const require = createRequire(import.meta.url);
import {existsSync} from 'node:fs';
// Package folder, also for packages whose "exports" hide package.json.
function pkgDir(name) {
  let d = dirname(require.resolve(name));
  while (!existsSync(join(d, 'package.json')) || !d.endsWith(join('node_modules', name))) {
    const up = dirname(d);
    if (up === d) throw new Error('package not found: ' + name);
    d = up;
  }
  return d;
}

export function tesseractFiles() {
  const js = pkgDir('tesseract.js'), core = pkgDir('tesseract.js-core'), eng = pkgDir('@tesseract.js-data/eng');
  return [
    ['vendor/tesseract/tesseract.esm.min.js', join(js, 'dist/tesseract.esm.min.js')],
    ['vendor/tesseract/worker.min.js', join(js, 'dist/worker.min.js')],
    ...['tesseract-core-lstm', 'tesseract-core-simd-lstm'].flatMap((n) => [
      ['vendor/tesseract/' + n + '.js', join(core, n + '.js')],
      ['vendor/tesseract/' + n + '.wasm', join(core, n + '.wasm')],
      ['vendor/tesseract/' + n + '.wasm.js', join(core, n + '.wasm.js')],
    ]),
    ['vendor/tesseract/lang/eng.traineddata.gz', join(eng, '4.0.0_best_int/eng.traineddata.gz')],
    ['vendor/tesseract/LICENSE.txt', join(js, 'LICENSE.md')],
    // Barcode reader for browsers without a built-in one (iPhone Safari, desktop Firefox): ZXing, MIT/Apache-2.0.
    ['vendor/barcode/ponyfill.js', join(pkgDir('barcode-detector'), 'dist/iife/ponyfill.js')],
    ['vendor/barcode/zxing_reader.wasm', join(pkgDir('zxing-wasm'), 'dist/reader/zxing_reader.wasm')],
    ['vendor/barcode/LICENSE.txt', join(pkgDir('barcode-detector'), 'LICENSE')],
  ];
}
export async function readTesseractFiles() {
  return Promise.all(tesseractFiles().map(async ([rel, path]) => [rel, await readFile(path)]));
}
