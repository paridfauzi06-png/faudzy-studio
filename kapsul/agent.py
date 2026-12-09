#!/usr/bin/env python3
"""
Kapsul — Agen Caption Video Fakta (versi simpel, tanpa API key)

Cara pakai:
  python3 agent.py --judul "3 Fakta Gila Tata Surya" \
    --fakta "Di Venus, 1 hari lebih lama dari 1 tahun — 243 hari vs 225 hari" \
    --fakta "Di Neptunus & Uranus, hujannya berlian" \
    --fakta "Matahari menguasai 99,86% massa tata surya"

  python3 agent.py --file contoh-tata-surya.json
  python3 agent.py --file contoh-cacing.json

File JSON contoh:
  {"judul": "...", "fakta": ["...", "..."], "topik": "tata surya"}
"""
import argparse
import json
import sys

EMOJI_NUM = ["1️⃣", "2️⃣", "3️⃣", "4️⃣", "5️⃣"]

HASHTAG_MAP = {
    "tata surya": ["#FaktaSains", "#TataSurya", "#Astronomi", "#LuarAngkasa"],
    "venus": ["#Venus"],
    "neptunus": ["#Neptunus"],
    "cacing": ["#FaktaHewan", "#Cacing", "#HewanUnik"],
    "mariana": ["#PalungMariana"],
    "palung": ["#PalungMariana"],
    "everest": ["#Everest", "#GunungEverest"],
    "laut": ["#Lautan", "#Samudra"],
    "hewan": ["#FaktaHewan", "#HewanUnik"],
    "saturnus": ["#Saturnus"],
    "di bulan": ["#Bulan"],
    "bintang neutron": ["#BintangNeutron"],
    "luar angkasa": ["#LuarAngkasa", "#Astronomi"],
    "sains": ["#FaktaSains", "#Sains", "#BelajarSains"],
}

BASE_HASHTAGS = ["#FaktaUnik", "#BelajarSains"]


def pilih_hashtag(judul, fakta):
    teks = (judul + " " + " ".join(fakta)).lower()
    tags = []
    for kunci, daftar in HASHTAG_MAP.items():
        if kunci in teks:
            for t in daftar:
                if t not in tags:
                    tags.append(t)
    for t in BASE_HASHTAGS:
        if t not in tags:
            tags.append(t)
    if "#FaktaSains" not in tags:
        tags.insert(0, "#FaktaSains")
    return tags[:9]


def buat_cover(judul, fakta):
    # Ambil klausa paling mengejutkan: potongan fakta yang mengandung angka,
    # panjangnya 15-42 karakter, supaya tidak terpotong di tengah kata.
    for f in fakta:
        for pemisah in ["—", ",", ":"]:
            for klausa in f.split(pemisah):
                inti = klausa.strip().rstrip(".!").strip()
                # Buang kata pembuka seperti "Di Venus" kalau klausa terlalu panjang,
                # tapi pertahankan kalau masih muat.
                if 15 <= len(inti) <= 42 and any(c.isdigit() for c in inti):
                    return inti.upper() + " ?!"
    for f in fakta:
        if any(c.isdigit() for c in f):
            inti = f.strip().rstrip(".!")
            if len(inti) > 42:
                inti = inti[:42].strip().rsplit(" ", 1)[0]
            return inti.upper() + " ?!"
    inti = judul.strip().upper()
    if len(inti) > 42:
        inti = inti[:42].strip().rsplit(" ", 1)[0]
    return inti + " ?!"


def buat_caption(judul, fakta):
    judul_bersih = judul.strip().rstrip("!.")
    hook = f"{judul_bersih.upper()}! 🤯"
    baris = [hook]
    for i, f in enumerate(fakta[:5]):
        baris.append(f"{EMOJI_NUM[i]} {f.strip()}")
    baris.append("Fakta mana yang paling bikin kamu kaget? Tulis di komentar! 👇")
    tags = pilih_hashtag(judul, fakta)
    baris.append(" ".join(tags))
    return "\n".join(baris)


def main():
    p = argparse.ArgumentParser(description="Kapsul — Agen Caption Video Fakta")
    p.add_argument("--judul", help="Judul video")
    p.add_argument("--fakta", action="append", default=[], help="Satu fakta (bisa dipakai berulang)")
    p.add_argument("--file", help="File JSON berisi judul dan fakta")
    args = p.parse_args()

    judul = args.judul
    fakta = list(args.fakta)

    if args.file:
        with open(args.file, encoding="utf-8") as fh:
            data = json.load(fh)
        judul = data.get("judul", judul)
        fakta = data.get("fakta", fakta)

    if not judul or not fakta:
        print("Kapsul: saya hanya membuat caption video fakta.")
        print("Pakai: python3 agent.py --judul \"...\" --fakta \"...\" --fakta \"...\"")
        print("Atau: python3 agent.py --file contoh-tata-surya.json")
        sys.exit(1)

    cover = buat_cover(judul, fakta)
    caption = buat_caption(judul, fakta)

    print(f"Teks cover: {cover}")
    print()
    print(caption)


if __name__ == "__main__":
    main()
