# Kapsul — Agen Caption Video Fakta (versi simpel)

Agen pertama kamu. Tugasnya cuma satu: bikin caption siap posting dari judul + daftar fakta video.

## Yang ada di sini
- `RULES.md` — peran, aturan, dan format output agen. Ini "otak" versi simpelnya.
- `agent.py` — kode agen, bisa dijalankan tanpa API key.
- `contoh-tata-surya.json` — contoh input video Tata Surya.
- `contoh-cacing.json` — contoh input video Cacing.

## Cara pakai (2 menit)
```bash
cd agent-caption-fakta
python3 agent.py --file contoh-tata-surya.json
python3 agent.py --file contoh-cacing.json
```

Atau langsung dari baris perintah:
```bash
python3 agent.py --judul "3 Fakta Gila Tata Surya" \
  --fakta "Di Venus, 1 hari lebih lama dari 1 tahun — 243 hari vs 225 hari" \
  --fakta "Di Neptunus & Uranus, hujannya berlian"
```

Outputnya: teks cover + caption lengkap dengan hashtag, siap copy-paste ke TikTok / Reels / Shorts.

## Cara menaikkan level agen ini
1. **Ganti mesinnya ke LLM:** di `agent.py`, ganti fungsi `buat_caption()` dengan panggilan ke API OpenAI / Claude / Gemini, dan pakai isi `RULES.md` sebagai system prompt. Input dan outputnya tetap sama.
2. **Tambah agen kedua:** buat folder baru, misalnya `agent-qc-video/`, dengan `RULES.md` sendiri. Agen QC bertugas mengecek muka dan tangan di video, seperti yang kita lakukan untuk video outfit.
3. **Hubungkan keduanya:** buat satu file `bridge.py` sederhana yang meneruskan pesan dari satu agen ke agen lain, dan menyimpan riwayat chat di satu file JSON. Itu sudah jadi versi mini dari Bridge Realis di screenshot kamu.

## Batasan versi simpel ini
- Tidak membuat video dan tidak memposting otomatis.
- Tidak menambah fakta baru — hanya memakai fakta yang kamu berikan.
- Tidak butuh internet atau API key untuk jalan.
