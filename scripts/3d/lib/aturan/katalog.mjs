// C1-C8: semua pilihan harus ada di katalog, valid skema kamera/suasana, dan bisa terlihat di klip.
import {isiLengkap} from '../katalog.mjs';

const pilihan = (obj) => Object.keys(obj).join(', ') || '(tidak ada)';
const SUASANA_SAH = ['siang', 'sore', 'malam', 'tegang', 'mendung', 'studio', 'emas'];
const GAYA_KAMERA_SAH = ['halus', 'linear', 'snappy', 'berat', 'whip'];
const adalahVec3 = (v) => Array.isArray(v) && v.length === 3 && v.every(Number.isFinite);
const adalahAngkaAtauPasang = (v) =>
  Number.isFinite(v) || (Array.isArray(v) && v.length === 2 && v.every(Number.isFinite));
const adalahPositifAtauPasang = (v) =>
  (Number.isFinite(v) && v > 0) || (Array.isArray(v) && v.length === 2 && v.every((n) => Number.isFinite(n) && n > 0));
const adalahFokusSah = (v) =>
  (typeof v === 'string' && v.trim().length > 0) ||
  (Array.isArray(v) && v.length > 0 && v.every((s) => typeof s === 'string' && s.trim().length > 0));

const cekSkemaKamera = (kamera, namaKamera, where, lapor) => {
  let sah = true;
  const err = (msg, fix) => {
    sah = false;
    lapor.err(where, msg, fix);
  };
  if (kamera.lensa !== undefined && !adalahPositifAtauPasang(kamera.lensa)) {
    err(
      `C8 lensa kamera "${namaKamera}" harus angka > 0 atau [awal, akhir] > 0.`,
      'Contoh: "lensa": 28 atau "lensa": [24, 36].',
    );
  }
  if (kamera.orbit !== undefined) {
    const o = kamera.orbit;
    if (!o || typeof o !== 'object' || !adalahVec3(o.pusat) || !adalahPositifAtauPasang(o.radius)) {
      err(
        `C8 konfigurasi orbit kamera "${namaKamera}" tidak valid.`,
        'Isi orbit dengan pusat: [x,y,z] dan radius > 0 (angka atau [awal, akhir]).',
      );
    }
    if (o?.pusat_ke !== undefined && !adalahVec3(o.pusat_ke)) {
      err(`C8 pusat_ke orbit kamera "${namaKamera}" harus vektor [x, y, z].`, 'Contoh: "pusat_ke": [0, 1, 2].');
    }
    if (o?.langkah !== undefined && (!Number.isInteger(o.langkah) || o.langkah < 2)) {
      err(`C8 langkah orbit kamera "${namaKamera}" harus bilangan bulat >= 2.`, 'Contoh: "langkah": 9.');
    }
    if (o?.sudut !== undefined && !adalahAngkaAtauPasang(o.sudut)) {
      err(`C8 sudut orbit kamera "${namaKamera}" harus angka atau [awal, akhir].`, 'Contoh: "sudut": [-45, 35].');
    }
    if (o?.elevasi !== undefined && !adalahAngkaAtauPasang(o.elevasi)) {
      err(`C8 elevasi orbit kamera "${namaKamera}" harus angka atau [awal, akhir].`, 'Contoh: "elevasi": [12, 40].');
    }
  }
  if (kamera.orbit !== undefined && kamera.jalur !== undefined) {
    err(`C8 kamera "${namaKamera}" tidak boleh menggabungkan orbit dan jalur sekaligus.`, 'Pilih salah satu: orbit atau jalur.');
  }
  if (kamera.jalur !== undefined && kamera.rentang !== undefined) {
    err(
      `C8 kamera "${namaKamera}" tidak boleh menggabungkan jalur dan rentang sekaligus.`,
      'Atur fase diam dan gerak langsung lewat fraksi tiap titik di jalur.',
    );
  }
  if (kamera.jalur !== undefined) {
    if (!Array.isArray(kamera.jalur) || kamera.jalur.length === 0) {
      err(`C8 jalur kamera "${namaKamera}" harus berupa daftar titik non-kosong.`, 'Contoh: "jalur": [{"fraksi": 0, "posisi": [0, -8, 2]}, ...].');
    } else {
      kamera.jalur.forEach((pt, idx) => {
        if (!pt || typeof pt !== 'object' || !Number.isFinite(pt.fraksi) || pt.fraksi < 0 || pt.fraksi > 1 || !adalahVec3(pt.posisi)) {
          err(
            `C8 titik jalur[${idx}] kamera "${namaKamera}" wajib punya fraksi [0..1] dan posisi [x, y, z].`,
            'Contoh: {"fraksi": 0.5, "posisi": [0, -6, 2]}.',
          );
        }
        if (idx > 0 && Number.isFinite(pt?.fraksi) && Number.isFinite(kamera.jalur[idx - 1]?.fraksi) && pt.fraksi < kamera.jalur[idx - 1].fraksi) {
          err(
            `C8 fraksi jalur[${idx}] kamera "${namaKamera}" (${pt.fraksi}) lebih kecil dari titik sebelumnya (${kamera.jalur[idx - 1].fraksi}).`,
            'Urutkan fraksi titik jalur secara menaik dari 0 ke 1.',
          );
        }
        if (pt?.lihat !== undefined && !adalahVec3(pt.lihat)) {
          err(`C8 lihat pada jalur[${idx}] kamera "${namaKamera}" harus vektor [x, y, z].`, 'Contoh: "lihat": [0, 0, 1].');
        }
        if (pt?.lensa !== undefined && (!Number.isFinite(pt.lensa) || pt.lensa <= 0)) {
          err(`C8 lensa pada jalur[${idx}] kamera "${namaKamera}" harus angka > 0.`, 'Contoh: "lensa": 32.');
        }
        if (pt?.roll !== undefined && !Number.isFinite(pt.roll)) {
          err(`C8 roll pada jalur[${idx}] kamera "${namaKamera}" harus angka derajat.`, 'Contoh: "roll": 5.');
        }
        if (pt?.gaya !== undefined && !GAYA_KAMERA_SAH.includes(pt.gaya)) {
          err(`C8 gaya pada jalur[${idx}] kamera "${namaKamera}" tidak valid.`, `Pilih: ${GAYA_KAMERA_SAH.join(', ')}.`);
        }
      });
    }
  }
  if (kamera.orbit === undefined && kamera.jalur === undefined) {
    if (!adalahVec3(kamera.dari) || !adalahVec3(kamera.ke) || !adalahVec3(kamera.lihat)) {
      err(
        `C8 kamera "${namaKamera}" wajib punya dari, ke, dan lihat berupa [x, y, z].`,
        'Tambahkan dari, ke, dan lihat, atau gunakan mode orbit/jalur.',
      );
    }
  }
  if (kamera.lihat_ke !== undefined && !adalahVec3(kamera.lihat_ke)) {
    err(`C8 lihat_ke kamera "${namaKamera}" harus vektor [x, y, z].`, 'Contoh: "lihat_ke": [2, 0, 1].');
  }
  if (
    kamera.rentang !== undefined &&
    (!Array.isArray(kamera.rentang) ||
      kamera.rentang.length !== 2 ||
      !kamera.rentang.every(Number.isFinite) ||
      kamera.rentang[0] < 0 ||
      kamera.rentang[1] > 1 ||
      kamera.rentang[0] >= kamera.rentang[1])
  ) {
    err(
      `C8 rentang kamera "${namaKamera}" harus [t0, t1] dengan 0 <= t0 < t1 <= 1.`,
      'Contoh: "rentang": [0.25, 0.75].',
    );
  }
  if (kamera.napas !== undefined && typeof kamera.napas !== 'boolean') {
    err(`C8 napas kamera "${namaKamera}" harus boolean (true/false).`, 'Contoh: "napas": false.');
  }
  if (kamera.motion_blur !== undefined && typeof kamera.motion_blur !== 'boolean') {
    err(`C8 motion_blur kamera "${namaKamera}" harus boolean (true/false).`, 'Contoh: "motion_blur": true.');
  }
  if (kamera.jangkar !== undefined && typeof kamera.jangkar !== 'boolean') {
    err(`C8 jangkar kamera "${namaKamera}" harus boolean (true/false).`, 'Contoh: "jangkar": true.');
  }
  if (kamera.roll !== undefined && !adalahAngkaAtauPasang(kamera.roll)) {
    err(`C8 roll kamera "${namaKamera}" harus angka derajat atau [awal, akhir].`, 'Contoh: "roll": 5 atau "roll": [0, 6].');
  }
  if (kamera.gaya_kamera !== undefined && !GAYA_KAMERA_SAH.includes(kamera.gaya_kamera)) {
    err(
      `C8 gaya_kamera "${kamera.gaya_kamera}" tidak valid.`,
      `Pilih: ${GAYA_KAMERA_SAH.join(', ')}.`,
    );
  }
  return sah;
};

const cekSuasana = (entri, where, lapor) => {
  if (entri.suasana === undefined) return true;
  if (SUASANA_SAH.includes(entri.suasana)) return true;
  lapor.err(where, `C7 suasana "${entri.suasana}" tidak terdaftar.`, `Pilih: ${SUASANA_SAH.join(', ')}.`);
  return false;
};

const cekSet = (ktx, entri, where, lapor) => {
  const set = ktx.katalog.set[entri.set];
  if (set) return set;
  const daftar = Object.entries(ktx.katalog.set)
    .map(([nama, s]) => `${nama} (${s.cocok_untuk})`)
    .join('; ');
  lapor.err(where, `C1 set "${entri.set}" tidak terdaftar.`, `Pilih salah satu: ${daftar}. Kalau tidak ada yang cocok, berhenti dan laporkan "butuh set baru".`);
  return null;
};

const cekIsi = (set, entri, where, lapor) => {
  let sah = true;
  for (const [kunci, nilai] of Object.entries(entri.isi ?? {})) {
    const def = set.isi[kunci];
    if (!def) {
      sah = false;
      lapor.err(where, `C3 isi "${kunci}" tidak terdaftar.`, `Kunci yang boleh: ${pilihan(set.isi)}.`);
    } else if (!def.pilihan.includes(nilai)) {
      sah = false;
      lapor.err(where, `C3 isi ${kunci} = "${nilai}" tidak terdaftar.`, `Pilih: ${def.pilihan.join(', ')}.`);
    }
  }
  return sah;
};

const cekGerak = (set, entri, where, lapor) => {
  const gerak = entri.gerak ?? [];
  const jenis = gerak.map((g) => g.jenis);
  const isi = isiLengkap(set, entri.isi);
  let sah = true;
  const err = (msg, fix) => {
    sah = false;
    lapor.err(where, msg, fix);
  };
  gerak.forEach((g, i) => {
    const j = g.jenis;
    const def = set.gerak[j];
    if (!def) return err(`C4 gerak "${j}" tidak terdaftar.`, `Pilih: ${pilihan(set.gerak)}.`);
    if (jenis.indexOf(j) !== i) err(`C4 gerak "${j}" ditulis lebih dari sekali.`, 'Sisakan satu.');
    if (def.fokus !== undefined && !adalahFokusSah(def.fokus)) {
      err(`C8 fokus gerak "${j}" di katalog harus nama objek atau array nama objek non-kosong.`, 'Contoh: "fokus": "bohlam-lampu-rumah".');
    }
    if (g.fokus !== undefined && !adalahFokusSah(g.fokus)) {
      err(`C8 fokus gerak "${j}" harus nama objek atau array nama objek non-kosong.`, 'Contoh: "fokus": "bohlam-lampu-rumah".');
    }
    for (const b of def.butuh ?? []) {
      if (!jenis.includes(b)) err(`C5 gerak "${j}" butuh gerak "${b}" di klip yang sama.`, `Tambahkan {"jenis": "${b}", "di": "<kata>"} sebelum "${j}".`);
    }
    for (const [kunci, boleh] of Object.entries(def.syarat_isi ?? {})) {
      if (!boleh.includes(isi[kunci])) {
        err(`C6 gerak "${j}" tidak akan terlihat dengan ${kunci} = "${isi[kunci]}".`, `Ubah isi ${kunci} menjadi ${boleh.join(' atau ')}, atau hapus gerak ini.`);
      }
    }
  });
  return sah;
};

/** Kembalikan hanya entri yang lolos, supaya aturan waktu tidak membaca pilihan yang salah. */
export const cekKatalog = (ktx, lapor) => {
  const klip = (ktx.data.klip ?? []).filter((entri) => {
    const where = `klip scene ${entri.scene}`;
    const set = cekSet(ktx, entri, where, lapor);
    if (!set) return false;
    const kamera = set.kamera[entri.kamera];
    let sah = true;
    if (!kamera || kamera.prop) {
      sah = false;
      const boleh = Object.keys(set.kamera).filter((k) => !set.kamera[k].prop);
      lapor.err(where, `C2 kamera "${entri.kamera}" tidak bisa dipakai untuk klip.`, `Pilih: ${boleh.join(', ')}.`);
    } else if (!cekSkemaKamera(kamera, entri.kamera, where, lapor)) {
      sah = false;
    }
    const suasanaSah = cekSuasana(entri, where, lapor);
    const isiSah = cekIsi(set, entri, where, lapor);
    const gerakSah = isiSah && cekGerak(set, entri, where, lapor);
    return sah && suasanaSah && isiSah && gerakSah;
  });

  const gambar = (ktx.data.gambar ?? []).filter((entri) => {
    const where = `gambar "${entri.nama}"`;
    const set = cekSet(ktx, entri, where, lapor);
    if (!set) return false;
    let sah = true;
    const cam = set.kamera[entri.kamera];
    if (entri.penuh) {
      if (!cam || cam.prop) {
        sah = false;
        const boleh = Object.keys(set.kamera).filter((k) => !set.kamera[k].prop);
        lapor.err(where, `C2 kamera "${entri.kamera}" tidak bisa dipakai untuk gambar penuh.`, `Pilih: ${boleh.join(', ')}.`);
      } else if (!cekSkemaKamera(cam, entri.kamera, where, lapor)) {
        sah = false;
      }
    } else if (!cam?.prop) {
      sah = false;
      const boleh = Object.keys(set.kamera).filter((k) => set.kamera[k].prop);
      lapor.err(where, `C2 kamera "${entri.kamera}" tidak bisa dipakai untuk gambar.`, `Pilih: ${boleh.join(', ') || 'set lain yang punya kamera prop'}.`);
    } else if (!cekSkemaKamera(cam, entri.kamera, where, lapor)) {
      sah = false;
    }
    return cekSuasana(entri, where, lapor) && cekIsi(set, entri, where, lapor) && sah;
  });

  return {klip, gambar};
};
