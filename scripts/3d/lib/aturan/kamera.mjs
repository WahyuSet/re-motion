// K1-K3: menjaga variasi sudut kamera (azimuth 360°, elevasi vertikal, & anti-kembar berurutan) pada mode seri.

const rentangAngka = (nilai, bawaan = 0) => {
  if (Array.isArray(nilai) && nilai.length === 2) return [Number(nilai[0]), Number(nilai[1])];
  const v = Number(nilai ?? bawaan);
  return [v, v];
};

const sudutDariVektor = (pos, lihat) => {
  const dx = pos[0] - lihat[0];
  const dy = pos[1] - lihat[1];
  const dz = pos[2] - lihat[2];
  const dist = Math.hypot(dx, dy, dz);
  const az = (Math.atan2(dx, -dy) * 180) / Math.PI;
  const el = (Math.atan2(dz, Math.hypot(dx, dy)) * 180) / Math.PI;
  return {az, el, dist};
};

export const deltaSudut = (a, b) => ((((b - a + 540) % 360) + 360) % 360) - 180;

export const metrikKamera = (cam) => {
  if (cam.orbit && !cam.jalur) {
    const [r0, r1] = rentangAngka(cam.orbit.radius, 8);
    const [az0, az1] = rentangAngka(cam.orbit.sudut, 0);
    const [el0, el1] = rentangAngka(cam.orbit.elevasi, 12).map((e) => Math.max(-82, Math.min(82, e)));
    return {az0, az1, el0, el1, dist0: r0, dist1: r1, sapuan: Math.abs(az1 - az0)};
  }
  if (Array.isArray(cam.jalur) && cam.jalur.length > 0) {
    const p0 = cam.jalur[0].posisi;
    const p1 = cam.jalur[cam.jalur.length - 1].posisi;
    const l0 = cam.jalur[0].lihat ?? cam.lihat ?? [0, 0, 0];
    const l1 = cam.jalur[cam.jalur.length - 1].lihat ?? l0;
    const s0 = sudutDariVektor(p0, l0);
    const s1 = sudutDariVektor(p1, l1);
    return {az0: s0.az, az1: s1.az, el0: s0.el, el1: s1.el, dist0: s0.dist, dist1: s1.dist, sapuan: Math.abs(deltaSudut(s0.az, s1.az))};
  }
  const p0 = cam.dari ?? [0, -8, 2];
  const p1 = cam.ke ?? p0;
  const l0 = cam.lihat ?? [0, 0, 0];
  const l1 = cam.lihat_ke ?? l0;
  const s0 = sudutDariVektor(p0, l0);
  const s1 = sudutDariVektor(p1, l1);
  return {az0: s0.az, az1: s1.az, el0: s0.el, el1: s1.el, dist0: s0.dist, dist1: s1.dist, sapuan: Math.abs(deltaSudut(s0.az, s1.az))};
};

export const cekKamera = (ktx, klip, lapor) => {
  if (ktx.script?.mode !== 'seri' || klip.length < 4) return;
  const urut = [...klip].sort((a, b) => a.scene - b.scene);
  const info = urut.map((entri) => {
    const cam = ktx.katalog.set[entri.set]?.kamera[entri.kamera];
    return {entri, m: metrikKamera(cam)};
  });

  // K1: >= 75% shot terkumpul di koridor depan sempit (-25°..+25°).
  const depan = info.filter(
    ({m}) => Math.abs(deltaSudut(0, m.az0)) <= 25 && Math.abs(deltaSudut(0, m.az1)) <= 25 && m.sapuan <= 50,
  ).length;
  if (depan / info.length >= 0.75) {
    lapor.warn(
      'kamera',
      `K1 ${depan} dari ${info.length} shot hanya menembak dari koridor depan (-25°..+25°).`,
      'Variasikan kuadran sudut lewat kamera samping (+45°..+90° / -45°..-90°), OTS/belakang (±135°), atau mode orbit di katalog.json.',
    );
  }

  // K2: pada episode >= 6 shot, wajib ada variasi elevasi vertikal nyata & minimal 1 shot high-angle (>= 35°).
  if (info.length >= 6) {
    const semuaEl = info.flatMap(({m}) => [m.el0, m.el1]);
    const elMin = Math.min(...semuaEl);
    const elMax = Math.max(...semuaEl);
    if (elMax - elMin < 25 || elMax < 35) {
      lapor.warn(
        'kamera',
        `K2 rentang elevasi kamera terlalu datar (${Math.round(elMin)}°..${Math.round(elMax)}°).`,
        'Tambahkan minimal 1 shot high-angle / bird\'s-eye (>= 35°, mis. +55°) dan low-angle mendongak (<= 0°) agar sudut vertikal bervariasi.',
      );
    }
  }

  // K3: dua shot berurutan tidak boleh kembar (azimuth, elevasi, & jarak hampir identik tanpa sapuan orbit).
  for (let i = 1; i < info.length; i++) {
    const a = info[i - 1];
    const b = info[i];
    const dAz = Math.abs(deltaSudut(a.m.az0, b.m.az0));
    const dEl = Math.abs(b.m.el0 - a.m.el0);
    const dDist = Math.abs(b.m.dist0 - a.m.dist0) / Math.max(0.5, a.m.dist0, b.m.dist0);
    const sapuan = Math.max(a.m.sapuan, b.m.sapuan);
    if (dAz < 15 && dEl < 10 && dDist < 0.25 && sapuan < 20) {
      lapor.warn(
        `klip scene ${b.entri.scene}`,
        `K3 sudut kamera terlalu mirip dengan scene ${a.entri.scene} (Δaz=${Math.round(dAz)}°, Δel=${Math.round(dEl)}°).`,
        `Geser sudut azimuth (>= 15°), ubah elevasi (>= 10°), ubah jarak (>= 25%), atau pakai gerak orbit pada kamera "${b.entri.kamera}".`,
      );
    }
  }
};
