# Agen QC Video Review

Agen kedua Faudzy setelah Kapsul (agen caption fakta). Tugasnya satu:
menyiapkan bahan QC setiap video review sebelum dikirim, supaya cacat
(wajah terlihat, jari menyatu, motif berubah, model terlalu kurus)
ketahuan oleh Muse — bukan oleh Faudzy.

## Cara pakai

```bash
python3 agent.py contoh-biru.json
```

Input JSON berisi path video, format (`no-face` atau `motion-transfer`),
durasi yang diminta, jenis audio yang diminta (`silent`, `voiceover`,
atau `movement-sounds`), dan daftar detail khas produk.

## Hasil

Di folder `qc-out/<nama>/`:
- `frames-1s/` dan `frames-05s/` — frame per detik dan per 0,5 detik
- `contact-sheet.jpg` — semua frame 0,5 detik dalam satu gambar
- `laporan-qc.md` — cek teknis otomatis (durasi ffprobe, stream audio)
  plus checklist visual yang ditandai setelah contact sheet dilihat

## Aturan

- Agen ini tidak pernah mengklaim video bersih sendiri. Item visual
  hanya boleh ditandai setelah contact sheet benar-benar dilihat.
- Checklist lengkapnya ada di
  `workspace/goals/affiliate-product-review-videos/files/ceklist-qc-video-review.md`.
- Tanpa API key; hanya butuh ffmpeg dan ffprobe.
