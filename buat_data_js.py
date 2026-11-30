"""Mengubah file CSV dataset menjadi data.js agar index.html bisa
dibuka langsung (double-click) tanpa server.

Pemakaian:
    python buat_data_js.py                      -> memakai dataset/dataset_audiora_final_15000.csv
    python buat_data_js.py path/ke/file.csv     -> memakai file lain
"""
import json
import sys

sumber = sys.argv[1] if len(sys.argv) > 1 else "dataset/dataset_audiora_final_15000.csv"

with open(sumber, "rb") as f:
    mentah = f.read()

try:
    teks = mentah.decode("utf-8-sig")
except UnicodeDecodeError:
    teks = mentah.decode("cp1252")  # file hasil simpan ulang Excel

with open("data.js", "w", encoding="utf-8") as f:
    f.write("window.AUDIORA_RAW = " + json.dumps(teks, ensure_ascii=False) + ";\n")

print("data.js dibuat dari", sumber, "-", max(teks.count("\n") - 1, 0), "baris data")
