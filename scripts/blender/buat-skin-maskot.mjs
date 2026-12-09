// Generator tekstur skin 1024x1024 maskot anime kasual (@okesini-id) untuk UV character-medium.glb + kepala anime 3D.
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import {pathToFileURL} from 'node:url';
import sharp from 'sharp';

export const SVG_SKIN_MASKOT = `<svg width="1024" height="1024" viewBox="0 0 1024 1024" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <linearGradient id="skinGrad" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#F8C9B0"/>
      <stop offset="1" stop-color="#F0B99C"/>
    </linearGradient>
    <linearGradient id="irisGrad" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#222732"/>
      <stop offset="0.65" stop-color="#3B4556"/>
      <stop offset="1" stop-color="#5B677B"/>
    </linearGradient>
    <linearGradient id="tshirtGrad" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#AAA59F"/>
      <stop offset="1" stop-color="#98938D"/>
    </linearGradient>
    <linearGradient id="trousersGrad" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#4A494D"/>
      <stop offset="1" stop-color="#3C3B40"/>
    </linearGradient>
  </defs>

  <!-- ===== KEPALA & WAJAH ANIME JEPANG (0..639, 0..490, pusat depan cx=320) ===== -->
  <rect x="0" y="0" width="639" height="490" fill="url(#skinGrad)"/>
  <!-- Bayangan kulit kepala & tengkuk di bawah rambut 3D agar tidak bocor terang -->
  <rect x="0" y="0" width="639" height="106" fill="#2A2120"/>
  <path fill="#2A2120" d="M0 104 L132 104 Q146 210 120 336 L0 336 Z"/>
  <path fill="#2A2120" d="M639 104 L507 104 Q493 210 519 336 L639 336 Z"/>
  <!-- Bayangan halus di bawah dagu / leher -->
  <path fill="#E3A587" opacity="0.45" d="M240 422 Q320 446 400 422 L410 490 L230 490 Z"/>
  <!-- Detail bayangan telinga kiri/kanan pada sisi UV kepala -->
  <ellipse cx="177" cy="288" rx="16" ry="26" fill="#E6AB8E" opacity="0.55"/>
  <ellipse cx="463" cy="288" rx="16" ry="26" fill="#E6AB8E" opacity="0.55"/>

  <!-- Mata anime kanan (x=274, y=247) -->
  <path fill="#FFFFFF" d="M250 245 Q274 227 296 243 Q294 261 273 263 Q253 261 250 245 Z"/>
  <ellipse cx="275" cy="247" rx="14.5" ry="15.5" fill="url(#irisGrad)"/>
  <ellipse cx="275" cy="248" rx="6.8" ry="7.4" fill="#14171F"/>
  <circle cx="268.5" cy="240.5" r="4.2" fill="#FFFFFF"/>
  <circle cx="281.5" cy="253.5" r="2.1" fill="#FFFFFF" opacity="0.82"/>
  <path fill="none" stroke="#1A1B22" stroke-width="5.6" stroke-linecap="round" d="M247 244 Q273 224 298 241"/>
  <path fill="none" stroke="#3D312E" stroke-width="2.0" stroke-linecap="round" opacity="0.72" d="M257 261 Q274 265 290 260"/>
  <path fill="none" stroke="#C98C72" stroke-width="2.2" stroke-linecap="round" opacity="0.75" d="M255 228 Q275 219 294 228"/>

  <!-- Mata anime kiri (x=366, y=247) -->
  <path fill="#FFFFFF" d="M390 245 Q366 227 344 243 Q346 261 367 263 Q387 261 390 245 Z"/>
  <ellipse cx="365" cy="247" rx="14.5" ry="15.5" fill="url(#irisGrad)"/>
  <ellipse cx="365" cy="248" rx="6.8" ry="7.4" fill="#14171F"/>
  <circle cx="358.5" cy="240.5" r="4.2" fill="#FFFFFF"/>
  <circle cx="371.5" cy="253.5" r="2.1" fill="#FFFFFF" opacity="0.82"/>
  <path fill="none" stroke="#1A1B22" stroke-width="5.6" stroke-linecap="round" d="M393 244 Q367 224 342 241"/>
  <path fill="none" stroke="#3D312E" stroke-width="2.0" stroke-linecap="round" opacity="0.72" d="M383 261 Q366 265 350 260"/>
  <path fill="none" stroke="#C98C72" stroke-width="2.2" stroke-linecap="round" opacity="0.75" d="M385 228 Q365 219 346 228"/>

  <!-- Alis anime rapi -->
  <path fill="#2A2120" d="M248 209 Q274 198 299 207 Q297 214 292 213 Q273 206 250 214 Z"/>
  <path fill="#2A2120" d="M392 209 Q366 198 341 207 Q343 214 348 213 Q367 206 390 214 Z"/>

  <!-- Bayangan hidung mungil, rona pipi hangat, & senyum anime ramah -->
  <path fill="#DC9E82" opacity="0.65" d="M317 284 L323 284 L321 297 Q319 300 317 297 Z"/>
  <ellipse cx="256" cy="286" rx="16" ry="7.5" fill="#F29982" opacity="0.18"/>
  <ellipse cx="384" cy="286" rx="16" ry="7.5" fill="#F29982" opacity="0.18"/>
  <path fill="none" stroke="#8C4F42" stroke-width="4.2" stroke-linecap="round" d="M298 334 Q320 344 342 334"/>
  <path fill="none" stroke="#DFA184" stroke-width="2.4" stroke-linecap="round" opacity="0.55" d="M312 349 Q320 352 328 349"/>

  <!-- ===== BADAN: KAUS OBLONG LENGAN PENDEK ABU HANGAT + LENGAN BAWAH TERBUKA (0..639, 490..1024) ===== -->
  <!-- Lengan bawah kanan (0..160) & kiri (483..639) memakai kulit polos agar kaus berlengan pendek -->
  <rect x="0" y="490" width="160" height="534" fill="url(#skinGrad)"/>
  <rect x="483" y="490" width="156" height="534" fill="url(#skinGrad)"/>
  <!-- Badan & lengan pendek kaus (160..483) -->
  <rect x="160" y="490" width="323" height="534" fill="url(#tshirtGrad)"/>
  <!-- Hem ujung lengan pendek + bayangan halus di kulit -->
  <rect x="152" y="490" width="8" height="534" fill="#928D87"/>
  <rect x="144" y="490" width="8" height="534" fill="#000000" opacity="0.10"/>
  <rect x="483" y="490" width="8" height="534" fill="#928D87"/>
  <rect x="491" y="490" width="8" height="534" fill="#000000" opacity="0.10"/>
  <!-- Kerah crew-neck + bukaan leher sesuai UV bahu/dada Kenney -->
  <path fill="#8E8983" d="M320.35 714 L363 720 370 743 361 773 320.35 783 280 773 271 743 278 720 Z"/>
  <path fill="#F8C9B0" d="M320.35 723 L354 728 360 744 352 766 320.35 774 289 766 281 744 287 728 Z"/>
  <!-- Jahitan halus hem bawah kaus (depan & belakang) -->
  <rect x="160" y="490" width="323" height="14" fill="#8B8680"/>
  <rect x="160" y="998" width="323" height="26" fill="#8B8680"/>
  <line x1="160" y1="997" x2="483" y2="997" stroke="#7E7973" stroke-width="3"/>
  <!-- Tipografi dada depan "Oke, Sini." (pusat dada depan x=322, y=803..930) -->
  <text x="322" y="846" text-anchor="middle" font-family="Segoe UI, Arial, sans-serif" font-size="25" font-weight="800" letter-spacing="-0.4" fill="#232428">Oke, Sini.</text>
  <rect x="294" y="856" width="56" height="3.2" rx="1.6" fill="#232428" opacity="0.72"/>

  <!-- ===== SEPATU SNEAKERS PUTIH-ABU SOL GELAP, LENGAN BAWAH & TELAPAK (639..1024, 0..764) ===== -->
  <!-- Sol bawah sepatu gelap -->
  <rect x="639" y="0" width="385" height="134" fill="#32363C"/>
  <!-- Desain sneakers modern minimalis (sol gelap tepi, toe cap suede, panel samping bergaris, tali rapi) -->
  <g id="sepatu-desain">
    <!-- Latar tepi midsole gelap agar garis sol terbaca di depan & samping -->
    <rect x="639" y="134" width="185" height="390" fill="#32363C"/>
    <!-- Sepatu 1 (y: 144..308) -->
    <path fill="#E6E8EC" d="M652 146 L810 146 L804 206 L786 268 Q731 296 676 268 L658 206 Z"/>
    <!-- Kerah tumit charcoal -->
    <path fill="#363A42" d="M652 146 L810 146 L806 168 L656 168 Z"/>
    <!-- Panel samping bergaris diagonal (kiri & kanan sepatu) -->
    <path fill="#363A42" d="M659 194 L688 214 L685 232 L663 212 Z"/>
    <path fill="#7C828C" d="M664 218 L692 238 L689 250 L668 232 Z"/>
    <path fill="#363A42" d="M803 194 L774 214 L777 232 L799 212 Z"/>
    <path fill="#7C828C" d="M798 218 L770 238 L773 250 L794 232 Z"/>
    <!-- Toe cap suede abu hangat -->
    <path fill="#C9C5BE" d="M681 258 Q731 244 781 258 L774 275 Q731 294 688 275 Z"/>
    <!-- Lidah sepatu, eyestay gelap, & 4 tali putih rapi -->
    <path fill="#D2D6DC" d="M694 166 L768 166 L758 216 Q731 226 704 216 Z"/>
    <path fill="#454A54" d="M696 196 L706 196 L708 248 L698 248 Z"/>
    <path fill="#454A54" d="M756 196 L766 196 L764 248 L754 248 Z"/>
    <rect x="708" y="204" width="46" height="5.5" rx="2.75" fill="#F8FAFC"/>
    <rect x="708" y="216" width="46" height="5.5" rx="2.75" fill="#F8FAFC"/>
    <rect x="709" y="228" width="44" height="5.5" rx="2.75" fill="#F8FAFC"/>
    <rect x="711" y="240" width="40" height="5.5" rx="2.75" fill="#F8FAFC"/>

    <!-- Sepatu 2 (y: 320..484) -->
    <path fill="#E6E8EC" d="M652 322 L810 322 L804 382 L786 444 Q731 472 676 444 L658 382 Z"/>
    <path fill="#363A42" d="M652 322 L810 322 L806 344 L656 344 Z"/>
    <path fill="#363A42" d="M659 370 L688 390 L685 408 L663 388 Z"/>
    <path fill="#7C828C" d="M664 394 L692 414 L689 426 L668 408 Z"/>
    <path fill="#363A42" d="M803 370 L774 390 L777 408 L799 388 Z"/>
    <path fill="#7C828C" d="M798 394 L770 414 L773 426 L794 408 Z"/>
    <path fill="#C9C5BE" d="M681 434 Q731 420 781 434 L774 451 Q731 470 688 451 Z"/>
    <path fill="#D2D6DC" d="M694 342 L768 342 L758 392 Q731 402 704 392 Z"/>
    <path fill="#454A54" d="M696 372 L706 372 L708 424 L698 424 Z"/>
    <path fill="#454A54" d="M756 372 L766 372 L764 424 L754 424 Z"/>
    <rect x="708" y="380" width="46" height="5.5" rx="2.75" fill="#F8FAFC"/>
    <rect x="708" y="392" width="46" height="5.5" rx="2.75" fill="#F8FAFC"/>
    <rect x="709" y="404" width="44" height="5.5" rx="2.75" fill="#F8FAFC"/>
    <rect x="711" y="416" width="40" height="5.5" rx="2.75" fill="#F8FAFC"/>
  </g>

  <!-- Telapak tangan & pergelangan tangan polos kulit hangat -->
  <rect x="824" y="134" width="200" height="390" fill="url(#skinGrad)"/>
  <rect x="639" y="524" width="385" height="240" fill="url(#skinGrad)"/>

  <!-- ===== CELANA LURUS CHARCOAL (611..1024, 764..1024) ===== -->
  <rect x="611" y="764" width="413" height="260" fill="url(#trousersGrad)"/>
  <rect x="611" y="768" width="413" height="16" fill="#353438"/>
  <rect x="611" y="996" width="413" height="14" fill="#323136"/>
</svg>`;

// Wilayah wajah pada kanvas skin 1024x1024: x=224..416 (192px), y=184..376 (192px)
export const EKSPRESI_MASKOT = [
  'senyum',
  'kedip',
  'kaget',
  'teriak',
  'kesal',
  'mengernyit',
  'menggigil',
  'meringis',
];

const _HIDUNG_PIPI = `
  <path fill="#DC9E82" opacity="0.65" d="M317 284 L323 284 L321 297 Q319 300 317 297 Z"/>
  <ellipse cx="256" cy="286" rx="16" ry="7.5" fill="#F29982" opacity="0.18"/>
  <ellipse cx="384" cy="286" rx="16" ry="7.5" fill="#F29982" opacity="0.18"/>
`;

const _MATA_NORMAL = `
  <path fill="#FFFFFF" d="M250 245 Q274 227 296 243 Q294 261 273 263 Q253 261 250 245 Z"/>
  <ellipse cx="275" cy="247" rx="14.5" ry="15.5" fill="url(#irisGrad)"/>
  <ellipse cx="275" cy="248" rx="6.8" ry="7.4" fill="#14171F"/>
  <circle cx="268.5" cy="240.5" r="4.2" fill="#FFFFFF"/>
  <circle cx="281.5" cy="253.5" r="2.1" fill="#FFFFFF" opacity="0.82"/>
  <path fill="none" stroke="#1A1B22" stroke-width="5.6" stroke-linecap="round" d="M247 244 Q273 224 298 241"/>
  <path fill="none" stroke="#3D312E" stroke-width="2.0" stroke-linecap="round" opacity="0.72" d="M257 261 Q274 265 290 260"/>
  <path fill="none" stroke="#C98C72" stroke-width="2.2" stroke-linecap="round" opacity="0.75" d="M255 228 Q275 219 294 228"/>

  <path fill="#FFFFFF" d="M390 245 Q366 227 344 243 Q346 261 367 263 Q387 261 390 245 Z"/>
  <ellipse cx="365" cy="247" rx="14.5" ry="15.5" fill="url(#irisGrad)"/>
  <ellipse cx="365" cy="248" rx="6.8" ry="7.4" fill="#14171F"/>
  <circle cx="358.5" cy="240.5" r="4.2" fill="#FFFFFF"/>
  <circle cx="371.5" cy="253.5" r="2.1" fill="#FFFFFF" opacity="0.82"/>
  <path fill="none" stroke="#1A1B22" stroke-width="5.6" stroke-linecap="round" d="M393 244 Q367 224 342 241"/>
  <path fill="none" stroke="#3D312E" stroke-width="2.0" stroke-linecap="round" opacity="0.72" d="M383 261 Q366 265 350 260"/>
  <path fill="none" stroke="#C98C72" stroke-width="2.2" stroke-linecap="round" opacity="0.75" d="M385 228 Q365 219 346 228"/>
`;

const _EKSPRESI_SVG = {
  // 0: senyum ramah default (persis sama dengan SVG_SKIN_MASKOT)
  senyum: `
    ${_MATA_NORMAL}
    <path fill="#2A2120" d="M248 209 Q274 198 299 207 Q297 214 292 213 Q273 206 250 214 Z"/>
    <path fill="#2A2120" d="M392 209 Q366 198 341 207 Q343 214 348 213 Q367 206 390 214 Z"/>
    ${_HIDUNG_PIPI}
    <path fill="none" stroke="#8C4F42" stroke-width="4.2" stroke-linecap="round" d="M298 334 Q320 344 342 334"/>
    <path fill="none" stroke="#DFA184" stroke-width="2.4" stroke-linecap="round" opacity="0.55" d="M312 349 Q320 352 328 349"/>
  `,
  // 1: kedip natural (kelopak tertutup melengkung lembut)
  kedip: `
    <path fill="none" stroke="#1A1B22" stroke-width="5.8" stroke-linecap="round" d="M249 250 Q274 261 297 249"/>
    <path fill="none" stroke="#1A1B22" stroke-width="5.8" stroke-linecap="round" d="M391 250 Q366 261 343 249"/>
    <path fill="none" stroke="#C98C72" stroke-width="2.0" stroke-linecap="round" opacity="0.65" d="M255 239 Q274 234 293 239"/>
    <path fill="none" stroke="#C98C72" stroke-width="2.0" stroke-linecap="round" opacity="0.65" d="M385 239 Q366 234 347 239"/>
    <path fill="#2A2120" d="M248 213 Q274 203 299 211 Q297 218 292 217 Q273 210 250 218 Z"/>
    <path fill="#2A2120" d="M392 213 Q366 203 341 211 Q343 218 348 217 Q367 210 390 218 Z"/>
    ${_HIDUNG_PIPI}
    <path fill="none" stroke="#8C4F42" stroke-width="4.2" stroke-linecap="round" d="M298 334 Q320 344 342 334"/>
    <path fill="none" stroke="#DFA184" stroke-width="2.4" stroke-linecap="round" opacity="0.55" d="M312 349 Q320 352 328 349"/>
  `,
  // 2: kaget (mata melebar, pupil kecil, alis naik, mulut O)
  kaget: `
    <ellipse cx="274" cy="248" rx="23" ry="22" fill="#FFFFFF" stroke="#1A1B22" stroke-width="5.2"/>
    <ellipse cx="275" cy="249" rx="10.5" ry="11.5" fill="url(#irisGrad)"/>
    <circle cx="275" cy="249" r="4.6" fill="#14171F"/>
    <circle cx="270" cy="243" r="3.4" fill="#FFFFFF"/>

    <ellipse cx="366" cy="248" rx="23" ry="22" fill="#FFFFFF" stroke="#1A1B22" stroke-width="5.2"/>
    <ellipse cx="365" cy="249" rx="10.5" ry="11.5" fill="url(#irisGrad)"/>
    <circle cx="365" cy="249" r="4.6" fill="#14171F"/>
    <circle cx="360" cy="243" r="3.4" fill="#FFFFFF"/>

    <path fill="#2A2120" d="M246 198 Q274 185 301 198 Q299 205 293 204 Q274 193 248 204 Z"/>
    <path fill="#2A2120" d="M394 198 Q366 185 339 198 Q341 205 347 204 Q366 193 392 204 Z"/>
    ${_HIDUNG_PIPI}
    <ellipse cx="320" cy="338" rx="15" ry="19" fill="#6D2828" stroke="#3B1616" stroke-width="3.6"/>
    <ellipse cx="320" cy="347" rx="9" ry="6" fill="#E06D6D"/>
  `,
  // 3: teriak panik (mata lebar pupil titik, alis menukik cemas, mulut terbuka lebar)
  teriak: `
    <ellipse cx="274" cy="248" rx="24" ry="23" fill="#FFFFFF" stroke="#1A1B22" stroke-width="5.4"/>
    <circle cx="275" cy="249" r="7.5" fill="#14171F"/>
    <circle cx="271" cy="245" r="2.6" fill="#FFFFFF"/>

    <ellipse cx="366" cy="248" rx="24" ry="23" fill="#FFFFFF" stroke="#1A1B22" stroke-width="5.4"/>
    <circle cx="365" cy="249" r="7.5" fill="#14171F"/>
    <circle cx="361" cy="245" r="2.6" fill="#FFFFFF"/>

    <path fill="#2A2120" d="M246 212 Q274 202 301 194 Q302 202 296 204 Q274 211 248 219 Z"/>
    <path fill="#2A2120" d="M394 212 Q366 202 339 194 Q338 202 344 204 Q366 211 392 219 Z"/>
    ${_HIDUNG_PIPI}
    <path fill="#6D2424" stroke="#351313" stroke-width="3.8" d="M290 326 Q320 318 350 326 Q355 360 320 364 Q285 360 290 326 Z"/>
    <path fill="#FFFFFF" d="M296 327 Q320 322 344 327 L342 335 Q320 331 298 335 Z"/>
    <ellipse cx="320" cy="353" rx="16" ry="7.5" fill="#E06666"/>
  `,
  // 4: kesal / datar (mata setengah tertutup melirik atas, alis turun rata, mulut cemberut)
  kesal: `
    <g clip-path="url(#clip-kesal-bawah)">
      <path fill="#FFFFFF" d="M250 245 L296 245 Q294 261 273 263 Q253 261 250 245 Z"/>
      <ellipse cx="275" cy="249" rx="12.5" ry="12.0" fill="url(#irisGrad)"/>
      <circle cx="275" cy="248" r="5.5" fill="#14171F"/>
      <circle cx="270" cy="246" r="2.8" fill="#FFFFFF"/>

      <path fill="#FFFFFF" d="M390 245 L344 245 Q346 261 367 263 Q387 261 390 245 Z"/>
      <ellipse cx="365" cy="249" rx="12.5" ry="12.0" fill="url(#irisGrad)"/>
      <circle cx="365" cy="248" r="5.5" fill="#14171F"/>
      <circle cx="360" cy="246" r="2.8" fill="#FFFFFF"/>
    </g>
    <line x1="247" y1="245" x2="298" y2="245" stroke="#1A1B22" stroke-width="5.8" stroke-linecap="round"/>
    <line x1="342" y1="245" x2="393" y2="245" stroke="#1A1B22" stroke-width="5.8" stroke-linecap="round"/>

    <path fill="#2A2120" d="M248 214 L301 222 L299 229 L247 221 Z"/>
    <path fill="#2A2120" d="M392 214 L339 222 L341 229 L393 221 Z"/>
    ${_HIDUNG_PIPI}
    <path fill="none" stroke="#8C4F42" stroke-width="4.4" stroke-linecap="round" d="M300 342 Q320 331 340 342"/>
  `,
  // 5: mengernyit menahan tenaga (mata > < rapat, alis menukik, gigi terkatup)
  mengernyit: `
    <path fill="none" stroke="#1A1B22" stroke-width="6.2" stroke-linecap="round" stroke-linejoin="round" d="M250 236 L293 249 L250 262"/>
    <path fill="none" stroke="#1A1B22" stroke-width="6.2" stroke-linecap="round" stroke-linejoin="round" d="M390 236 L347 249 L390 262"/>
    <path fill="#2A2120" d="M249 208 L302 224 L298 231 L246 215 Z"/>
    <path fill="#2A2120" d="M391 208 L338 224 L342 231 L394 215 Z"/>
    ${_HIDUNG_PIPI}
    <rect x="294" y="328" width="52" height="20" rx="8" fill="#FFFFFF" stroke="#5D2A24" stroke-width="3.6"/>
    <line x1="296" y1="338" x2="344" y2="338" stroke="#8C4F42" stroke-width="2.4"/>
    <line x1="311" y1="329" x2="311" y2="347" stroke="#C8B6B0" stroke-width="2.0"/>
    <line x1="329" y1="329" x2="329" y2="347" stroke="#C8B6B0" stroke-width="2.0"/>
  `,
  // 6: menggigil kedinginan (rona pipi biru dingin, mata menyipit bergetar, mulut bergelombang)
  menggigil: `
    <ellipse cx="256" cy="286" rx="22" ry="12" fill="#7DD3FC" opacity="0.45"/>
    <ellipse cx="384" cy="286" rx="22" ry="12" fill="#7DD3FC" opacity="0.45"/>
    <path fill="none" stroke="#1A1B22" stroke-width="5.8" stroke-linecap="round" stroke-linejoin="round" d="M250 255 Q273 238 296 254"/>
    <path fill="none" stroke="#1A1B22" stroke-width="5.8" stroke-linecap="round" stroke-linejoin="round" d="M390 255 Q367 238 344 254"/>
    <path fill="#2A2120" d="M247 219 Q274 209 300 201 Q301 208 295 210 Q274 217 249 226 Z"/>
    <path fill="#2A2120" d="M393 219 Q366 209 340 201 Q339 208 345 210 Q366 217 391 226 Z"/>
    <path fill="#DC9E82" opacity="0.65" d="M317 284 L323 284 L321 297 Q319 300 317 297 Z"/>
    <path fill="#FFFFFF" stroke="#5D2A24" stroke-width="3.6" stroke-linejoin="round" d="M293 335 Q302 328 311 335 Q320 328 329 335 Q338 328 347 335 Q347 349 338 349 Q329 343 320 349 Q311 343 302 349 Q293 349 293 335 Z"/>
  `,
  // 7: meringis / malu (satu mata terpejam, satu mata melirik canggung, mulut bergelombang)
  meringis: `
    <path fill="none" stroke="#1A1B22" stroke-width="6.0" stroke-linecap="round" stroke-linejoin="round" d="M250 238 L293 249 L250 260"/>
    <path fill="#FFFFFF" d="M390 245 Q366 227 344 243 Q346 261 367 263 Q387 261 390 245 Z"/>
    <ellipse cx="365" cy="247" rx="13.5" ry="14.5" fill="url(#irisGrad)"/>
    <ellipse cx="365" cy="248" rx="6.2" ry="6.8" fill="#14171F"/>
    <circle cx="359" cy="241" r="3.8" fill="#FFFFFF"/>
    <path fill="none" stroke="#1A1B22" stroke-width="5.6" stroke-linecap="round" d="M393 244 Q367 224 342 241"/>
    <path fill="#2A2120" d="M248 214 Q274 205 299 213 Q297 220 292 219 Q273 212 250 220 Z"/>
    <path fill="#2A2120" d="M392 204 Q366 196 341 206 Q343 213 348 212 Q367 204 390 211 Z"/>
    ${_HIDUNG_PIPI}
    <path fill="none" stroke="#8C4F42" stroke-width="4.4" stroke-linecap="round" d="M294 338 Q307 330 320 338 Q333 346 346 336"/>
  `,
};

export const SVG_ATLAS_WAJAH = `<svg width="1024" height="512" viewBox="0 0 1024 512" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <!-- Warna kulit tepat sejajar skinGrad pada rentang y=184..376 (nol garis sambungan) -->
    <linearGradient id="faceSkinGrad" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#F5C3A8"/>
      <stop offset="1" stop-color="#F2BDA1"/>
    </linearGradient>
    <linearGradient id="irisGrad" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#222732"/>
      <stop offset="0.65" stop-color="#3B4556"/>
      <stop offset="1" stop-color="#5B677B"/>
    </linearGradient>
    <clipPath id="clip-kesal-bawah"><rect x="224" y="245" width="192" height="131"/></clipPath>
    ${EKSPRESI_MASKOT.map((_, idx) => {
      const col = idx % 4;
      const row = Math.floor(idx / 4);
      return `<clipPath id="cell-${idx}"><rect x="${col * 256}" y="${row * 256}" width="256" height="256"/></clipPath>`;
    }).join('\n    ')}
  </defs>
  ${EKSPRESI_MASKOT.map((nama, idx) => {
    const col = idx % 4;
    const row = Math.floor(idx / 4);
    const scale = 256 / 192;
    return `
  <g clip-path="url(#cell-${idx})">
    <rect x="${col * 256}" y="${row * 256}" width="256" height="256" fill="url(#faceSkinGrad)"/>
    <g transform="translate(${col * 256}, ${row * 256}) scale(${scale}) translate(-224, -184)">
      ${_EKSPRESI_SVG[nama]}
    </g>
  </g>`;
  }).join('')}
</svg>`;

export const buatSkinMaskot = async (outPath = path.join(os.tmpdir(), 'okesini-maskot-skin.png')) => {
  fs.mkdirSync(path.dirname(outPath), {recursive: true});
  await sharp(Buffer.from(SVG_SKIN_MASKOT)).resize(1024, 1024).png().toFile(outPath);
  return outPath;
};

export const buatAtlasWajah = async (outPath = path.resolve('assets/3d/maskot-wajah-atlas.png')) => {
  fs.mkdirSync(path.dirname(outPath), {recursive: true});
  await sharp(Buffer.from(SVG_ATLAS_WAJAH)).resize(1024, 512).png().toFile(outPath);
  return outPath;
};

if (process.argv[1] && import.meta.url === pathToFileURL(path.resolve(process.argv[1])).href) {
  const idx = process.argv.indexOf('--out');
  const target = idx >= 0 && process.argv[idx + 1] ? path.resolve(process.argv[idx + 1]) : undefined;
  const hasil = process.argv.includes('--atlas') ? await buatAtlasWajah(target) : await buatSkinMaskot(target);
  console.log(hasil);
}
