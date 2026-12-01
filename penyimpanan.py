import json
from pathlib import Path

FILE = Path(__file__).with_name("data.json")


def baca_data():
    if FILE.exists():
        with open(FILE, "r", encoding="utf-8") as file:
            return json.load(file)

    return {
        "daftar_obat": [],
        "stok_obat": {}
    }


def simpan_data(data):
    with open(FILE, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=4, ensure_ascii=False)