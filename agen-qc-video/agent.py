#!/usr/bin/env python3
"""Agen QC video review (agen kedua setelah Kapsul).

Tugasnya satu: siapkan bahan QC sebelum video dikirim ke Faudzy.
- Cek teknis otomatis: file ada, durasi persis (ffprobe), stream audio
  sesuai brief (silent / voiceover / suara gerakan).
- Ambil frame 1 per detik + frame 0,5 detik, susun contact sheet.
- Tulis laporan QC markdown dengan checklist dari
  workspace/goals/affiliate-product-review-videos/files/ceklist-qc-video-review.md.
  Item visual (wajah, jari, motif, proporsi) ditandai manual oleh Muse
  setelah melihat contact sheet — agen ini tidak mengklaim bersih sendiri.

Tanpa API key. Butuh ffmpeg + ffprobe.

Pakai:
  python3 agent.py contoh-biru.json
Input JSON:
  {
    "video": "workspace/imagine_media/review-....mp4",
    "format": "no-face" | "motion-transfer",
    "expected_duration": 10,
    "expected_audio": "silent" | "voiceover" | "movement-sounds",
    "product_details": ["kerah renda putih", "kancing depan", ...],
    "out_dir": "qc-out/nama-video"
  }
"""
import json
import subprocess
import sys
from pathlib import Path

HOME = Path.home()


def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True)


def probe(video: Path):
    out = run(["ffprobe", "-v", "error", "-show_entries",
               "stream=codec_type,codec_name,duration", "-of", "json", str(video)])
    return json.loads(out.stdout)["streams"]


def main():
    spec = json.loads(Path(sys.argv[1]).read_text())
    video = Path(spec["video"])
    if not video.is_absolute():
        video = HOME / video
    out_dir = Path(spec.get("out_dir", f"qc-out/{video.stem}"))
    if not out_dir.is_absolute():
        out_dir = Path(__file__).parent / out_dir
    (out_dir / "frames-1s").mkdir(parents=True, exist_ok=True)
    (out_dir / "frames-05s").mkdir(parents=True, exist_ok=True)

    lines = [f"# Laporan QC — {video.name}", ""]
    if not video.exists():
        lines.append("HASIL: GAGAL — file video tidak ditemukan.")
        (out_dir / "laporan-qc.md").write_text("\n".join(lines))
        print("\n".join(lines))
        return

    streams = probe(video)
    vdur = float(next(s["duration"] for s in streams if s["codec_type"] == "video"))
    audio = [s for s in streams if s["codec_type"] == "audio"]
    exp_dur = spec["expected_duration"]
    dur_ok = abs(vdur - exp_dur) < 0.1
    lines += [
        "## Cek teknis (otomatis)",
        f"- File: `{video}`",
        f"- Durasi video: {vdur:.3f} dtk (diminta {exp_dur} dtk) — {'OK' if dur_ok else 'TIDAK SESUAI'}",
    ]
    exp_audio = spec.get("expected_audio", "silent")
    if exp_audio == "silent":
        lines.append(f"- Audio: diminta tanpa suara; stream audio {'TIDAK ADA — OK' if not audio else 'ADA — TIDAK SESUAI'}")
    else:
        if audio:
            adur = float(audio[0]["duration"])
            lines.append(f"- Audio ({exp_audio}): ada, durasi {adur:.3f} dtk — {'OK' if abs(adur - vdur) < 0.1 else 'PERIKSA: durasi audio beda dari video'}")
            lines.append("  Isi voiceover/suara gerakan tetap perlu didengar atau ditranskrip untuk memastikan hook+CTA utuh.")
        else:
            lines.append(f"- Audio ({exp_audio}): TIDAK ADA — TIDAK SESUAI")

    run(["ffmpeg", "-y", "-v", "error", "-i", str(video), "-vf", "fps=1",
         str(out_dir / "frames-1s" / "f%02d.jpg")])
    run(["ffmpeg", "-y", "-v", "error", "-i", str(video), "-vf", "fps=2",
         str(out_dir / "frames-05s" / "h%02d.jpg")])
    n1 = len(list((out_dir / "frames-1s").glob("*.jpg")))
    n05 = len(list((out_dir / "frames-05s").glob("*.jpg")))
    cols = 5
    rows = (n05 + cols - 1) // cols
    run(["ffmpeg", "-y", "-v", "error", "-i", str(out_dir / "frames-05s" / "h%02d.jpg"),
         "-filter_complex", f"scale=270:-1,tile={cols}x{rows}:margin=4:padding=4",
         "-frames:v", "1", "-update", "1", str(out_dir / "contact-sheet.jpg")])
    lines += [
        f"- Frame diambil: {n1} frame (1/dtk) + {n05} frame (0,5/dtk)",
        f"- Contact sheet: `{out_dir / 'contact-sheet.jpg'}`",
        "",
        "## Cek visual (tandai setelah melihat contact sheet)",
    ]
    if spec.get("format") == "motion-transfer":
        lines.append("- [ ] Wajah konsisten (format motion-transfer memang wajah terlihat): identitas, hijab/rambut, kacamata sama di semua frame; background foto terkunci, kamera diam.")
    else:
        lines += [
            "- [ ] Wajah tidak terlihat sama sekali (wajah/mata/hidung/bibir/dagu) di semua frame, termasuk momen membungkuk dan berputar menyamping.",
            "- [ ] Cermin di background tidak memantulkan wajah.",
        ]
    lines += [
        "- [ ] Jari tangan terpisah dan normal saat menggosok dada, menarik kain, memegang pakaian, gestur cepat; tidak ada jari menyatu/hilang.",
        "- [ ] Motif/warna/detail produk sama dari frame pertama sampai terakhir, dibandingkan dengan foto produk asli.",
    ]
    for d in spec.get("product_details", []):
        lines.append(f"  - [ ] Detail utuh: {d}")
    lines += [
        "- [ ] Proporsi badan sama dengan foto model/try-on asli (tidak dikuruskan/digemukkan).",
        "- [ ] Gerakan pelan dan santai dengan jeda tenang; urutan sesuai brief, tanpa gerakan tambahan.",
        "- [ ] Teks di video (kalau ada) terbaca, urut hook → poin produk → CTA, tanpa typo.",
        "",
        "## Kesimpulan",
        "- Status: (isi setelah cek visual) LULUS / ADA CACAT di detik ...",
        "- Catatan jujur soal batas cek: sampling 0,5 dtk; kilatan di bawah itu tidak tertangkap frame.",
    ]
    report = "\n".join(lines)
    (out_dir / "laporan-qc.md").write_text(report)
    print(report)


if __name__ == "__main__":
    main()
