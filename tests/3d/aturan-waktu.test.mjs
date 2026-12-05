import test from 'node:test';
import assert from 'node:assert/strict';
import {cek3dKonteks} from '../../scripts/3d/cek.mjs';
import {ktxUji} from './bantu.mjs';

const cek = async (ubah) => cek3dKonteks(await ktxUji((k) => (ubah?.(k), k)));
const gerak = (k, daftar, isi = {}) => {
  k.data.klip[0].gerak = daftar;
  k.data.klip[0].isi = isi;
};

const kasus = [
  ['W1 kata.json tidak ada', (k) => { k.kataJson = null; }, ['W1']],
  ['W1 entri scene tidak ada', (k) => { delete k.kataJson['2']; }, ['W1']],
  ['W1 jumlah kata berbeda dari narasi', (k) => { k.kataJson['2'].pop(); }, ['W1', '8', '7']],
  ['W2 kata tidak ada', (k) => gerak(k, [{jenis: 'g1', di: 'zebra'}]), ['W2', 'maling', 'nyangkut']],
  ['W2 di kosong', (k) => gerak(k, [{jenis: 'g1'}]), ['W2']],
  ['W3 kemunculan berlebih', (k) => gerak(k, [{jenis: 'g1', di: 'maling', ke: 3}]), ['W3', '2 kali']],
  ['W4 gerak melewati akhir scene', (k) => {
    k.katalog.set.uji.gerak.g3.detik = 3;
    gerak(k, [{jenis: 'g3', di: 'diam'}], {mode: 'b'});
  }, ['W4']],
  ['W5 mulai sebelum gerak yang dibutuhkan selesai', (k) => gerak(k, [{jenis: 'g1', di: 'nyangkut'}, {jenis: 'g2', di: 'lalu'}]), ['W5', 'g1']],
];

for (const [nama, ubah, isi] of kasus) {
  test(nama, async () => {
    const {errors} = await cek(ubah);
    assert.ok(errors.some((e) => isi.every((t) => e.includes(t))), errors.join('\n') || 'tidak ada error');
  });
}

test('huruf besar, ke, dan frasa diterima; mulai boleh tepat saat gerak sebelumnya selesai', async () => {
  const {errors} = await cek((k) => gerak(k, [{jenis: 'g1', di: 'MALING', ke: 2}, {jenis: 'g2', di: 'lalu diam'}]));
  assert.deepEqual(errors, []);
});

test('W6 memperingatkan scene seri dengan 1 gerak saat SFX fisik terjadi >= 1.8 dtk kemudian atau scene panjang multi-kalimat', async () => {
  const siapkanSeri = (ubah) =>
    cek((k) => {
      k.script.mode = 'seri';
      k.script.scenes[2].narasi = 'Air laut melapukkan bambu. Begitu ditambah beban berat, rakitnya miring lalu tenggelam.';
      k.kataJson['2'] = Array.from({length: 12}, (_, i) => [i * 0.65, (i + 1) * 0.65]);
      k.script.scenes[2].sfx = [
        {name: 'crack', di: 'melapukkan'},
        {name: 'splash', di: 'tenggelam'},
      ];
      k.katalog.set.uji.gerak.g1 = {detik: 1.0, arti: 'bambu lapuk'};
      k.katalog.set.uji.gerak.g2 = {detik: 1.0, arti: 'rakit tenggelam'};
      k.data.klip = [{scene: 3, set: 'uji', kamera: 'l', isi: {}, gerak: [{jenis: 'g1', di: 'melapukkan'}]}];
      k.rencanaMd = '# R\n\n## Peta Aksi\n| Shot | Klausa | Gerak |\n|---|---|---|\n| 3 | lapuk | g1 g2 |';
      return ubah?.(k) ?? k;
    });

  const kenaSfx = await siapkanSeri();
  assert.ok(kenaSfx.warnings.some((w) => w.includes('W6') && w.includes('tenggelam')), kenaSfx.warnings.join('\n'));

  const kenaPanjang = await siapkanSeri((k) => {
    k.script.scenes[2].sfx = [{name: 'ding', di: 'tenggelam'}];
  });
  assert.ok(kenaPanjang.warnings.some((w) => w.includes('W6') && w.includes('multi-kalimat')), kenaPanjang.warnings.join('\n'));

  const multiBeat = await siapkanSeri((k) => {
    k.data.klip[0].gerak.push({jenis: 'g2', di: 'tenggelam'});
  });
  assert.ok(!multiBeat.warnings.some((w) => w.includes('W6')), multiBeat.warnings.join('\n'));
});
