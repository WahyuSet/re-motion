# Rencana: Pesawat Terbang

Isi berurutan: Hook -> Narasi -> Komedi -> Peta Visual. Panduan: .claude/skills/video-explainer/referensi/hook-judul.md dan narasi.md
Patokan terdekat: **kabel-kendor** (fisika/teknik, scene `stage` saja). Bedanya: bukan dua keadaan siang/malam,
tapi salah kaprah teori (udara harus ketemu lagi) lalu sebab-akibat (sayap dorong udara ke bawah, udara dorong sayap ke atas)
dan syarat kecepatan.

## Hook
| # | Rumus | Narasi hook | baris1 | baris2 | Konkret | Kontras | Dekat | Penasaran | Visual0 | Total |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | kontras-angka | Pesawat seberat tujuh puluh ton, kok bisa ngambang di udara? | PESAWAT 70 TON | KOK BISA TERBANG? | 2 | 2 | 1 | 2 | 2 | 9 |
| 2 | bocoran | Yang ngangkat pesawat itu bukan mesinnya, tapi udara yang didorong sayap. | YANG NGANGKAT PESAWAT | BUKAN MESINNYA? | 1 | 2 | 1 | 1 | 1 | 6 |
| 3 | salah-kaprah | Kamu kira udara di atas sayap nungguin temannya, padahal gak pernah ketemu. | UDARA DI SAYAP PESAWAT | GAK PERNAH KETEMU? | 1 | 2 | 1 | 2 | 1 | 7 |
| 4 | taruhan | Pesawat yang kamu naiki pas mudik ternyata cuma ditahan udara. | PESAWAT MUDIKMU | CUMA DITAHAN UDARA? | 1 | 1 | 2 | 2 | 2 | 8 |
| 5 | kok-kenapa | Pesawat lebih berat dari truk, kok bisa terbang tanpa baling-baling atas? | PESAWAT LEBIH BERAT | DARI TRUK, KOK TERBANG? | 2 | 2 | 1 | 2 | 1 | 8 |

Terpilih: #1

## Thumbnail
Subjek lengkap: pesawat terbang
Gambar: props/pesawat-terbang-pesawat.png
Uji 1 detik: orang yang cuma lihat gambarnya tahu ini soal pesawat penumpang yang sedang terbang

## Narasi
### Scene 1 (hook)
Pesawat seberat *tujuh puluh ton*, kok bisa ngambang di udara?

### Scene 2 (stage, salah kaprah)
Banyak yang diajarin, udara di atas sayap harus *ngebut* biar ketemu lagi di belakang. Udaranya kayak takut ketinggalan *bus study tour*. Kenyataannya, udara atas malah *sampai duluan*, gak nungguin yang bawah.

### Scene 3 (beat)
Oke, *sini gue jelasin* cara sayap ngangkat pesawat.

### Scene 4 (stage, fakta inti)
Sayap pesawat dipasang agak *miring*. Pas pesawat melaju, sayapnya *nyendok* udara lalu dorong ke bawah. Udara itu balas dorong sayap ke atas. Dorongan ke atas ini namanya *gaya angkat*.

### Scene 5 (stage, syarat kecepatan)
Masalahnya, gaya angkat cuma kuat kalau pesawatnya *ngebut*. Makanya pesawat lari dulu di landasan sampai *dua ratus tujuh puluh lima* kilometer per jam. Pelan dikit, pesawatnya cuma jadi *angkot bersayap*.

### Scene 6 (stage, penutup)
Jadi pesawat itu bukan ngambang di udara. Makin ngebut, makin banyak udara yang didorong ke bawah. Sepanjang jalan, sayapnya sibuk *nyendokin udara*.

## Komedi
| # | Jenis | Kalimat joke | Punchline | Visual gag |
|---|---|---|---|---|
| 1 | personifikasi | Udaranya kayak takut ketinggalan bus study tour. | bus study tour | Bus study tour penuh anak sekolah melambai (props/pesawat-terbang-bus.png, 380px) drop di tengah tepat di kata "bus" + SFX `boing` + teks celetukan "Takut ditinggal!"; bus bertahan sampai kata "nungguin" di kalimat berikutnya. |
| 2 | hiperbola | Pelan dikit, pesawatnya cuma jadi angkot bersayap. | angkot bersayap | Angkot biru bersayap pesawat (props/pesawat-terbang-angkot.png, 400px) drop di tengah tepat di kata "angkot" + SFX `fahh` + shake; scene tahan 30 frame. |
| 3 | twist | Sepanjang jalan, sayapnya sibuk nyendokin udara. | nyendokin udara | Sendok raksasa menyendok awan (props/pesawat-terbang-sendok.png, 380px) drop di tengah tepat di kata "nyendokin" + SFX `boing` + wiggle; membalik "ngambang" di hook. Scene terakhir tahan 24 frame + tahan otomatis 1 detik. |

## Peta Visual
### Scene 1
| Klausa | Visual | File | Aksi |
|---|---|---|---|
| Pesawat seberat *tujuh puluh ton*, | pesawat penumpang + beban besi berlabel "70 TON" | props/pesawat-terbang-pesawat.png, props/pesawat-terbang-beban.png, teks "70 TON" | wiggle pesawat@seberat, drop beban@tujuh (boom), pulse teks@ton |
| kok bisa ngambang di udara? | pesawat naik melayang + kucing kaget + tanda tanya | props/meme-kucing-kaget.png, simbol tanya | slide-left kucing@kok, move pesawat@ngambang, pop tanya@udara |

### Scene 2
| Klausa | Visual | File | Aksi |
|---|---|---|---|
| Banyak yang diajarin, | kucing guru menjelaskan | props/meme-kucing-guru.png | slide-up kucing delay 0, wiggle@diajarin |
| udara di atas sayap harus *ngebut* | penampang sayap + angin lewat di atasnya | props/pesawat-terbang-sayap.png, props/pesawat-terbang-angin.png | pop sayap@udara, slide-right angin@ngebut, move angin@ngebut |
| biar ketemu lagi di belakang. | teks "HARUS KETEMU?" | teks | pop teks@ketemu, wiggle@belakang |
| Udaranya kayak takut ketinggalan *bus study tour*. | gag bus study tour + teks celetukan | props/pesawat-terbang-bus.png, teks "Takut ditinggal!" | drop bus@bus (boing), pop teks@study, wiggle bus@tour |
| Kenyataannya, | penampang sayap muncul lagi | props/pesawat-terbang-sayap.png | pop sayap@Kenyataannya |
| udara atas malah *sampai duluan*, | angin di atas sayap melesat ke ujung | props/pesawat-terbang-angin.png | slide-right angin@udara atas, move angin@duluan |
| gak nungguin yang bawah. | silang + sayap bergetar | simbol silang | silang@gak (slap), shake sayap@nungguin |

### Scene 3 (beat)
| Klausa | Visual | File | Aksi |
|---|---|---|---|
| Oke, *sini gue jelasin* cara sayap ngangkat pesawat. | kucing menjelaskan | props/meme-kucing-jelasin.png | wiggle@jelasin |

### Scene 4
| Klausa | Visual | File | Aksi |
|---|---|---|---|
| Sayap pesawat dipasang agak *miring*. | penampang sayap memiring | props/pesawat-terbang-sayap.png | slide-right sayap delay 0, move toRotate@miring |
| Pas pesawat melaju, | pesawat kecil melaju di pojok | props/pesawat-terbang-pesawat.png | slide-left pesawat@Pas, move@melaju |
| sayapnya *nyendok* udara lalu dorong ke bawah. | angin di bawah sayap + panah ke bawah | props/pesawat-terbang-angin.png, simbol panah | slide-right angin@nyendok, pop panah@dorong, move angin@bawah |
| Udara itu balas dorong sayap ke atas. | panah ke atas + sayap lompat | simbol panah | pop panah@balas, jump sayap@atas |
| Dorongan ke atas ini namanya *gaya angkat*. | teks "GAYA ANGKAT" | teks | drop teks@gaya (boom), pulse@angkat |

### Scene 5
| Klausa | Visual | File | Aksi |
|---|---|---|---|
| Masalahnya, gaya angkat cuma kuat kalau pesawatnya *ngebut*. | pesawat di landasan + teks "HARUS NGEBUT" | props/pesawat-terbang-lepas-landas.png, teks | slide-right pesawat delay 0, pop teks@ngebut, shake pesawat@ngebut |
| Makanya pesawat lari dulu di landasan | pesawat melaju di landasan | props/pesawat-terbang-lepas-landas.png | move pesawat@lari |
| sampai *dua ratus tujuh puluh lima* kilometer per jam. | spidometer + teks "275 km/jam" | props/pesawat-terbang-spidometer.png, teks | pop spidometer@dua, pop teks@lima, wiggle@jam |
| Pelan dikit, | spidometer turun + kucing speechless nongol | props/meme-kucing-titik.png | peek kucing@Pelan |
| pesawatnya cuma jadi *angkot bersayap*. | gag angkot bersayap | props/pesawat-terbang-angkot.png | drop angkot@angkot (fahh), shake@bersayap |

### Scene 6
| Klausa | Visual | File | Aksi |
|---|---|---|---|
| Jadi pesawat itu bukan ngambang di udara. | pesawat + teks "BUKAN NGAMBANG" | props/pesawat-terbang-pesawat.png, teks | grow-up pesawat delay 0, pop teks@bukan, wiggle@ngambang |
| Makin ngebut, | pesawat maju | props/pesawat-terbang-pesawat.png | move pesawat@ngebut |
| makin banyak udara yang didorong ke bawah. | angin + panah ke bawah | props/pesawat-terbang-angin.png, simbol panah | slide-right angin@udara, pop panah@bawah |
| Sepanjang jalan, | pesawat terus melaju | props/pesawat-terbang-pesawat.png | move pesawat@Sepanjang |
| sayapnya sibuk *nyendokin udara*. | gag sendok raksasa menyendok awan + kucing jempol | props/pesawat-terbang-sendok.png, props/meme-kucing-jempol.png | drop sendok@nyendokin (boing), wiggle@udara, pop jempol@sibuk |
