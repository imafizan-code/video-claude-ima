# Preview: Garnier Bright Complete Clinical Serum, TikTok review

**Status: DRAF PREVIEW v5 (klip "No dark spot" sahaja digelapkan; klip lain kecerahan asal, gambar produk penuh & lebih besar). Belum final. Tunggu kelulusan sebelum final render.**

- Format: 1080×1920 (9:16), 30 fps, **56.15 s**
- Fail preview: `renders/PREVIEW_v5_garnier_review_draft.mp4` (kualiti draf)
- Dibina dengan HyperFrames 0.10.15: `index.html` + `compositions/*.html`, dijana oleh `tools/build.py`

## 1. Penemuan transkripsi (penting)

Saya mentranskrip semua 12 klip (Whisper large-v3, BM + EN). **Kebanyakan footage ialah B-roll tanpa suara.** Pertuturan sebenar yang ada hanya:

| Klip | Apa yang awak sebut (transkrip) | Digunakan |
|---|---|---|
| IMG_1781 | "No dark spot relapse ever again." | ✅ Hook |
| IMG_1777 | "Serum dia lembut." ("Okay, stop" dibuang) | ✅ |
| IMG_1805 | "Ada 3 mask, korang rasa aku nak cuba yang mana?" | ✅ |
| IMG_1806 | "Saya nak cuba yang ini… sebab teksturnya" (jeda 2.5 s dibuang) | ✅ |
| IMG_1807 | "Korang, fresh gila. Kalau muka korang kulit kering ke, I sangat recommend sangat. Tengok this one, texture dia. … Refreshing gila." (jeda 3 s dibuang) | ✅ |
| IMG_1788 / 1790 | "Second product… water gel, product yang cepat serap" (Super UV sunscreen) | ❌ di luar brief |
| IMG_1775, 1780, 1783, 1795, 1803 | tiada suara (bunyi latar sahaja) | B-roll sahaja |

**Akibatnya:** awak **tidak menyebut** "30X Vitamin C", "Tranexamic Acid", "Niacinamide", nama penuh serum atau nama mask secara lisan. Jadi pop-up ingredient tak boleh disegerakkan dengan suara. Ia disegerakkan dengan **visual**: awak memegang botol serum dan menggunakan dropper (IMG_1780). Saya **tidak** menjana suara AI untuk menggantikan suara awak.

## 2. Penyuntingan framing (sila semak)

Dalam footage asal, bahagian atas tudung berada pada y≈100–280 px, iaitu **di atas** safe zone TikTok (y ≥ 240–288). Tiada ruang "di atas kepala" untuk pop-up. Jadi untuk shot bercakap, footage diturunkan 340–440 px dan bahagian atas diisi latar kabur dari footage yang sama, dengan peralihan lembut. Wajah tidak diubah langsung; hanya kedudukan frame.

## 3. Timeline & timing pop-up

| Masa | Shot | Grafik / teks | Animasi | SFX |
|---|---|---|---|---|
| 0.08 | IMG_1775 pegang kotak serum | **STRUGGLING WITH DARK SPOTS?** | slam + shake | whoosh |
| 0.45 | 〃 | Sticker kotak serum (sebelah kepala) | pop + glow + sparkles | pop, sparkle |
| 1.96–4.68 | IMG_1781 bercakap | **NO DARK SPOT RELAPSE EVER AGAIN!**, perkataan muncul ikut suara (No 1.96 · Dark 2.64 · Spot 3.02 · Relapse 3.30 · Ever 3.72 · Again 4.28) | word pop | pop, sparkle |
| 4.85 | IMG_1780 pegang botol | **30X VITAMIN C** + ilustrasi citrus | pop-up + glow | pop, sparkle |
| 7.00 | IMG_1780 dropper | **TRANEXAMIC ACID: HELPS TARGET DARK SPOTS** | slide-in | whoosh |
| 9.20 | IMG_1780 sapu muka | **NIACINAMIDE: MAINTAINS SKIN BRIGHTNESS** | floating | pop |
| 11.2–12.8 | close-up dropper | (tiada grafik, muka penuh) | crossfade | |
| 12.85 | IMG_1777 tekstur atas tangan ("Serum dia lembut") | Sticker botol + **GARNIER BRIGHT COMPLETE CLINICAL SERUM** | pop + glow | pop |
| 16.0–18.0 | sapu serum ke pipi | (tiada grafik) | crossfade | |
| 18.75 | IMG_1805 "Ada **3 mask**" | 3 sticker mask di atas kepala | pop berturut | pop ×2, click |
| 22.45 | IMG_1806 tunjuk mask | **HYALURON+ BARRIER REPAIR SERUM MASK**: Hydrates & repairs skin barrier · Suitable for sensitive skin | slide-in | whoosh |
| 24.30 | IMG_1806 → close-up pek | **HYALURON GLASS SKIN JELLY SHEET MASK**: Glass-like glow in 15 minutes · Hydration & cooling sensation | slide-in | whoosh |
| 27.95 | "Saya nak cuba **yang ini**" | Sticker **HYALURONIC CRYOJELLY MASK** + anak panah | pop + glow + bounce | pop, sparkle |
| 30.20 | close-up pek CryoJelly | **-7°C INSTANT SKIN COOLING** | pop | whoosh, sparkle |
| 32.30 | IMG_1807 pakai mask ("fresh gila") | **INSTANT COOLING** | pop + bounce | pop |
| 36.40 | "kulit kering… recommend" | **DRY SKIN? HIGHLY RECOMMENDED** | pop | pop |
| 38.92 | "Tengok **this one**, texture dia" (punch-in tekstur) | Sticker CryoJelly + **JELLY TEXTURE** | pop | pop, sparkle |
| 41.25 | "**Refreshing** gila" | **15-MINUTE REFRESH** | pop | sparkle |
| 42.65 | Promo | **GARNIER 12.12 SALE!** · **1–12 DECEMBER** · **EXCLUSIVE BUNDLE DEALS** · Serum Bundle: Buy 2, Free 3x 7.5ml Mochi · Sheet Mask Deals: Buy 10, Free 10 · Available at Garnier Official Shopee & Lazada Stores. + ikon troli/beg/tag beranimasi | slam, slide | whoosh, pop |
| 50.65 | CTA | **DON'T MISS GARNIER 12.12 SALE!** · 5 produk · **SHOP NOW! at Garnier Official Shopee & Lazada Stores!** | pop + bounce | sparkle, pop, chime |

Tiada tanda harga: awak tidak menyebut harga, dan tiada harga atau diskaun direka.

## 4. Subtitle (ejaan untuk disemak)

Serum dia **lembut** ✨ · Ada **3 mask,** · korang rasa · aku nak cuba yang **mana?** · Saya nak cuba yang **ini,** · sebab **teksturnya** · Korang, · **fresh gila!** · Kalau muka korang · **kulit kering** ke, · I sangat **recommend** sangat. · Tengok this one, · **texture** dia. · **Refreshing** gila!

Ejaan nama produk dalam grafik: *Garnier Bright Complete Clinical Serum*, *Hyaluronic CryoJelly (Anti-Fatigue Jelly Sheet Mask)*, *Hyaluron+ Barrier Repair Serum Mask*, *Hyaluron Glass Skin Jelly Sheet Mask*. Semuanya disemak terhadap teks pada packaging dalam foto awak.

## 5. Safe zone & muka

- `hyperframes check --safe-zone tiktok`: **layout lulus**, tiada teks di luar zon TikTok (y 240–1260; di bawah y 840 hanya x 120–780).
- Subtitle dalam shot bercakap diletakkan **di atas kepala** (y 520–620), bukan di bawah, kerana dalam close-up muka/dagu awak memenuhi kawasan bawah sehingga y≈1500–1770.
- Pop-up tidak menutup muka, mata atau tudung dalam mana-mana frame yang disemak (lihat `review/` contact sheets).

## 6. Audio

- Suara asal awak dikekalkan (dibersihkan: high-pass + denoise + loudness −16 LUFS).
- Muzik latar: dijana secara lokal dengan MusicGen (soft upbeat beauty, 110 bpm), **tiada muzik berhak cipta**. Muzik direndahkan ke ~0.15 bila awak bercakap, ~0.34 pada B-roll.
- SFX pop / sparkle / whoosh / chime: pustaka HyperFrames (lesen Pixabay).
- Level hanya diukur, belum didengar oleh manusia. Sila dengar preview.

## 7. Perkara yang perlu keputusan awak

1. **Ingredient tidak disebut secara lisan**: OK dengan pop-up disegerakkan dengan visual? Atau awak mahu rakam voice-over pendek (cth. "30X Vitamin C, Tranexamic Acid, Niacinamide…") supaya saya boleh segerakkan dengan suara?
2. **Reframe (footage diturunkan + latar kabur di atas)**: OK?
3. **Gambar produk** ialah crop daripada foto awak sendiri (sticker card). Gambar Barrier Repair & Glass Skin sebahagiannya bertindih kerana dalam foto asal pek itu bertindan. Ada foto berasingan yang lebih jelas?
4. **Sunscreen Super UV & Salicylic Dry Touch Cream** ada dalam footage tetapi tiada dalam brief, jadi tidak dimasukkan. Mahu dimasukkan?
5. Promo & CTA ialah kad grafik penuh (tanpa wajah). OK, atau mahu wajah awak di belakang?
