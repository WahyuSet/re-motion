import test from 'node:test';
import assert from 'node:assert/strict';
import {cek3dKonteks} from '../../scripts/3d/cek.mjs';
import {ktxUji} from './bantu.mjs';

const RENCANA_OK = [
  '# Rencana',
  '',
  '## Peta Aksi',
  '| Shot | Klausa Narasi | Aktor | Aksi & Kontak Fisik di 3D | Gerak | Kata Pemicu |',
  '|---|---|---|---|---|---|',
  '| 3 | Saat kamu mendorong mobil | maskot | tangan dorong bumper | dorong-mobil | mendorong |',
].join('\n');

const PY_DORONG = `
@gerak("dorong-mobil")
def dorong_mobil(obj, mulai, selesai, frame_akhir):
    maskot_dorong(obj["maskot"], (0, 0, 0), (2, 0, 0), mulai, selesai, target=obj["mobil"])
`;

const PY_STATIS = `
@gerak("dorong-mobil")
def dorong_mobil(obj, mulai, selesai, frame_akhir):
    ubah(obj["mobil"], "location", (2, 0, 0), mulai, selesai)
`;

const PY_GESER_KAKU = `
@gerak("dorong-mobil")
def dorong_mobil(obj, mulai, selesai, frame_akhir):
    ubah(obj["maskot"], "location", (1, 0, 0), mulai, selesai)
`;

const buatSeri = async (ubah) =>
  cek3dKonteks(
    await ktxUji((k) => {
      k.script.mode = 'seri';
      k.script.scenes[2].narasi = 'Saat kamu mendorong mobil di jalan menanjak, roda masih berat.';
      k.kataJson['2'] = Array.from({length: 10}, (_, i) => [i * 0.4, (i + 1) * 0.4]);
      k.katalog.set.uji.gerak['dorong-mobil'] = {detik: 1.2, arti: 'maskot mendorong mobil ke depan'};
      k.katalog.set.uji.gerak['lampu-nyala'] = {detik: 1.0, arti: 'lampu jalan menyala terang'};
      k.data.klip = [{scene: 3, set: 'uji', kamera: 'l', isi: {}, gerak: [{jenis: 'dorong-mobil', di: 'mendorong'}]}];
      k.rencanaMd = RENCANA_OK;
      k.pythonSet = {'uji.py': PY_DORONG};
      return ubah?.(k) ?? k;
    }),
  );

test('mode seri yang selaras antara narasi, Peta Aksi, katalog, dan sendi maskot lolos bersih', async () => {
  assert.deepEqual(await buatSeri(), {errors: [], warnings: []});
});

test('A1 menolak stage mode seri tanpa gerak; hook statis tetap lolos dan non-seri tidak terpengaruh', async () => {
  const gagal = await buatSeri((k) => {
    k.data.klip[0].gerak = [];
  });
  assert.ok(gagal.errors.some((e) => e.includes('A1')), gagal.errors.join('\n'));

  const hookStatis = await buatSeri((k) => {
    k.data.klip = [{scene: 1, set: 'uji', kamera: 'k', isi: {mode: 'b'}, gerak: []}];
    k.rencanaMd = `${RENCANA_OK}\n| 1 | Kenapa bisa begitu | - | establishing | - | - |`;
  });
  assert.deepEqual(hookStatis, {errors: [], warnings: []});

  const nonSeri = await cek3dKonteks(
    await ktxUji((k) => {
      k.data.klip[0].gerak = [];
    }),
  );
  assert.deepEqual(nonSeri, {errors: [], warnings: []});
});

test('A2 memperingatkan rencana.md hilang, TODO, atau belum memetakan scene/gerak di Peta Aksi', async () => {
  const hilang = await buatSeri((k) => {
    k.rencanaMd = null;
  });
  assert.ok(hilang.warnings.some((w) => w.includes('A2')), hilang.warnings.join('\n'));

  const todo = await buatSeri((k) => {
    k.rencanaMd = `${RENCANA_OK}\nTODO lengkapi`;
  });
  assert.ok(todo.warnings.some((w) => w.includes('A2') && w.includes('TODO')), todo.warnings.join('\n'));

  const belumPeta = await buatSeri((k) => {
    k.rencanaMd = '# Rencana\n\n## Peta Aksi\n| Shot | Klausa | Gerak |\n|---|---|---|\n| 1 | Hook | - |';
  });
  assert.ok(belumPeta.warnings.some((w) => w.includes('A2') && w.includes('scene 3')), belumPeta.warnings.join('\n'));
});

test('A3 menolak narasi "kamu mendorong" bila gerak katalog tidak mencerminkan aksi tersebut', async () => {
  const salah = await buatSeri((k) => {
    k.data.klip[0].gerak = [{jenis: 'lampu-nyala', di: 'mendorong'}];
    k.rencanaMd = RENCANA_OK.replace('dorong-mobil', 'lampu-nyala');
  });
  assert.ok(salah.errors.some((e) => e.includes('A3') && e.includes('mendorong')), salah.errors.join('\n'));
});

test('A4 memperingatkan bila fungsi @gerak Python tidak memakai atau hanya menggeser maskot tanpa sendi', async () => {
  const tanpaMaskot = await buatSeri((k) => {
    k.pythonSet = {'uji.py': PY_STATIS};
  });
  assert.ok(tanpaMaskot.warnings.some((w) => w.includes('A4') && w.includes('tidak menggerakkan maskot')), tanpaMaskot.warnings.join('\n'));

  const kaku = await buatSeri((k) => {
    k.pythonSet = {'uji.py': PY_GESER_KAKU};
  });
  assert.ok(kaku.warnings.some((w) => w.includes('A4') && w.includes('tanpa helper sendi')), kaku.warnings.join('\n'));
});

test('A4 tidak tertipu oleh docstring maskot atau variabel non-maskot seperti kaki_lebar', async () => {
  const hanyaDocstring = await buatSeri((k) => {
    k.pythonSet = {
      'uji.py': `
@gerak("dorong-mobil")
def dorong_mobil(obj, mulai, selesai, frame_akhir):
    """maskot mendorong mobil ke depan"""
    ubah(obj["mobil"], "location", (2, 0, 0), mulai, selesai)
`,
    };
  });
  assert.ok(hanyaDocstring.warnings.some((w) => w.includes('A4') && w.includes('tidak menggerakkan maskot')), hanyaDocstring.warnings.join('\n'));

  const kakiNonMaskot = await buatSeri((k) => {
    k.pythonSet = {
      'uji.py': `
@gerak("dorong-mobil")
def dorong_mobil(obj, mulai, selesai, frame_akhir):
    kaki_lebar = obj.get("kaki_lebar")
    ubah(obj["maskot"], "location", (1, 0, 0), mulai, selesai)
`,
    };
  });
  assert.ok(kakiNonMaskot.warnings.some((w) => w.includes('A4') && w.includes('tanpa helper sendi')), kakiNonMaskot.warnings.join('\n'));
});

test('A3 memakai batas kata (menolak substring palsu) dan mengabaikan kalimat negasi', async () => {
  const substringPalsu = await buatSeri((k) => {
    k.script.scenes[2].narasi = 'Jadi kamu pasang pintu air di samping bendungan yang tinggi.';
    k.katalog.set.uji.gerak['pintu-angkat'] = {detik: 1.0, arti: 'pintu air terangkat membuka saluran'};
    k.data.klip[0].gerak = [{jenis: 'pintu-angkat', di: 'pasang'}];
    k.rencanaMd = RENCANA_OK.replace('dorong-mobil', 'pintu-angkat');
  });
  assert.ok(substringPalsu.errors.some((e) => e.includes('A3') && e.includes('pasang')), substringPalsu.errors.join('\n'));

  const negasi = await buatSeri((k) => {
    k.script.scenes[2].narasi = 'Jadi kamu tidak mendorong mobil saat lampu jalan menyala terang.';
    k.data.klip[0].gerak = [{jenis: 'lampu-nyala', di: 'lampu'}];
    k.rencanaMd = RENCANA_OK.replace('dorong-mobil', 'lampu-nyala');
  });
  assert.deepEqual(negasi, {errors: [], warnings: []});
});

test('A2 mendukung rentang shot di tabel Peta Aksi dan batas kata TODO', async () => {
  const rentang = await buatSeri((k) => {
    k.rencanaMd = [
      '# Rencana METODOLOGI',
      '',
      '## Peta Aksi',
      '| Shot | Klausa Narasi | Aktor | Aksi & Kontak Fisik di 3D | Gerak | Kata Pemicu |',
      '|---|---|---|---|---|---|',
      '| 2-4 | Saat kamu mendorong mobil | maskot | tangan dorong bumper | dorong-mobil | mendorong |',
    ].join('\n');
  });
  assert.deepEqual(rentang, {errors: [], warnings: []});
});

test('A4 tidak false-positive pada gerak non-maskot di scene multi-gerak yang sudah punya aksi sendi maskot', async () => {
  const multi = await buatSeri((k) => {
    k.data.klip[0].gerak = [
      {jenis: 'dorong-mobil', di: 'mendorong'},
      {jenis: 'lampu-nyala', di: 'jalan'},
    ];
    k.rencanaMd = `${RENCANA_OK}\n| 3 | di jalan menanjak | lampu | lampu nyala | lampu-nyala | jalan |`;
    k.pythonSet = {
      'uji.py': `${PY_DORONG}\n@gerak("lampu-nyala")\ndef lampu_nyala(obj, mulai, selesai, frame_akhir):\n    ubah(obj["lampu"], "location", (0, 0, 1), mulai, selesai)\n`,
    };
  });
  assert.deepEqual(multi, {errors: [], warnings: []});
});

test('A3 tidak false-positive pada kalimat deskriptif non-fisik seperti melengkung atau berdiri', async () => {
  const deskriptif = await buatSeri((k) => {
    k.script.scenes[2].narasi = 'Kalau kamu lihat baloknya melengkung, lampu jalan langsung menyala terang sekali.';
    k.kataJson['2'] = Array.from({length: 11}, (_, i) => [i * 0.4, (i + 1) * 0.4]);
    k.data.klip[0].gerak = [{jenis: 'lampu-nyala', di: 'lampu'}];
    k.rencanaMd = RENCANA_OK.replace('dorong-mobil', 'lampu-nyala');
  });
  assert.deepEqual(deskriptif, {errors: [], warnings: []});
});

test('A4 mengenali helper acting kepala dan reaksi maskot baru (maskot_lihat, maskot_kaget, maskot_sorak)', async () => {
  for (const helper of ['maskot_lihat(obj["maskot"], 20, 15, mulai, selesai)', 'maskot_kaget(obj["maskot"], mulai, selesai)', 'maskot_sorak(obj["maskot"], mulai, selesai)']) {
    const ok = await buatSeri((k) => {
      k.pythonSet = {
        'uji.py': `\n@gerak("dorong-mobil")\ndef dorong_mobil(obj, mulai, selesai, frame_akhir):\n    ${helper}\n`,
      };
    });
    assert.deepEqual(ok, {errors: [], warnings: []}, helper);
  }
});

test('A1-A4 tidak false-positive pada naskah observasi/simulasi niche bahaya atau rahasia tanpa verba kontak kamu', async () => {
  const observasi = await buatSeri((k) => {
    k.script.niche = 'rahasia';
    k.script.formatHook = 'kenapa';
    k.script.scenes[2].narasi = 'Saat truk mengerem mendadak, gulungan baja dua puluh ton siap menggelinding maju.';
    k.kataJson['2'] = Array.from({length: 12}, (_, i) => [i * 0.4, (i + 1) * 0.4]);
    k.data.klip[0].gerak = [{jenis: 'lampu-nyala', di: 'truk'}];
    k.rencanaMd = RENCANA_OK.replace('dorong-mobil', 'lampu-nyala');
    k.pythonSet = {
      'uji.py': `
@gerak("lampu-nyala")
def lampu_nyala(obj, mulai, selesai, frame_akhir):
    ubah(obj["lampu"], "location", (0, 0, 1), mulai, selesai)
`,
    };
  });
  assert.deepEqual(observasi, {errors: [], warnings: []});
});
