
import urllib.request
import urllib.parse
import urllib.error
import json
import csv
import time
import os

BASE_URL = "https://musicbrainz.org/ws/2/"
USER_AGENT = "AudioraStudentProject/1.0 (educational project)"

TARGET_DATA = 5000
PAGE_SIZE = 100
OUTPUT_FILE = "dataset_audiora_master.csv"
STATE_FILE = "progress_audiora.json"

KOLOM = [
    "judul_lagu",
    "artis",
    "tahun_rilis",
    "durasi_detik"
]

waktu_request_terakhir = 0


def ambil_json(url):
    global waktu_request_terakhir

    for percobaan in range(1, 4):
        # Memberi jeda minimal 1,1 detik antar-request
        jeda = 1.1 - (time.time() - waktu_request_terakhir)

        if jeda > 0:
            time.sleep(jeda)

        request = urllib.request.Request(
            url,
            headers={
                "User-Agent": USER_AGENT,
                "Accept": "application/json"
            }
        )

        try:
            with urllib.request.urlopen(
                request,
                timeout=30
            ) as response:
                hasil = json.loads(
                    response.read().decode("utf-8")
                )

                waktu_request_terakhir = time.time()
                return hasil

        except urllib.error.HTTPError as error:
            waktu_request_terakhir = time.time()
            print(f"Server memberikan HTTP {error.code}.")

            if error.code not in (429, 500, 502, 503, 504):
                raise

        except urllib.error.URLError as error:
            waktu_request_terakhir = time.time()
            print("Gangguan koneksi:", error.reason)

        if percobaan < 3:
            waktu_tunggu = 5 * percobaan
            print(f"Mencoba kembali dalam {waktu_tunggu} detik...")
            time.sleep(waktu_tunggu)

    raise Exception(
        "MusicBrainz belum bisa diakses setelah 3 percobaan."
    )


def ambil_artis(artist_credit):
    if not artist_credit:
        return ""

    return "".join(
        bagian.get("name", "")
        + bagian.get("joinphrase", "")
        for bagian in artist_credit
    ).strip()


def simpan_progress(offset, rilis_selesai, recording_tercatat):
    data_progress = {
        "offset": offset,
        "rilis_selesai": list(rilis_selesai),
        "recording_tercatat": list(recording_tercatat)
    }

    file_sementara = STATE_FILE + ".tmp"

    with open(file_sementara, "w", encoding="utf-8") as file:
        json.dump(data_progress, file)

    os.replace(file_sementara, STATE_FILE)


def muat_progress():
    if os.path.exists(STATE_FILE):
        with open(STATE_FILE, "r", encoding="utf-8") as file:
            progress = json.load(file)

        return (
            progress.get("offset", 0),
            set(progress.get("rilis_selesai", [])),
            set(progress.get("recording_tercatat", []))
        )

    return 0, set(), set()


def siapkan_csv():
    if not os.path.exists(OUTPUT_FILE):
        with open(
            OUTPUT_FILE,
            "w",
            newline="",
            encoding="utf-8-sig"
        ) as file:
            penulis = csv.DictWriter(
                file,
                fieldnames=KOLOM
            )
            penulis.writeheader()


def simpan_lagu(data):
    if not data:
        return

    with open(
        OUTPUT_FILE,
        "a",
        newline="",
        encoding="utf-8-sig"
    ) as file:
        penulis = csv.DictWriter(
            file,
            fieldnames=KOLOM
        )
        penulis.writerows(data)


def hitung_data():
    if not os.path.exists(OUTPUT_FILE):
        return 0

    with open(
        OUTPUT_FILE,
        "r",
        newline="",
        encoding="utf-8-sig"
    ) as file:
        return max(sum(1 for baris in csv.DictReader(file)), 0)


def proses_rilis(rilis_id, recording_tercatat):
    detail_url = (
        BASE_URL
        + "release/"
        + rilis_id
        + "?inc=recordings+artist-credits+media&fmt=json"
    )

    detail = ambil_json(detail_url)

    data_baru = []
    id_baru = set()

    for media in detail.get("media", []):
        for track in media.get("tracks", []):
            recording = track.get("recording", {})
            recording_id = recording.get("id")

            if recording_id and (
                recording_id in recording_tercatat
                or recording_id in id_baru
            ):
                continue

            judul = (
                track.get("title")
                or recording.get("title")
                or ""
            )

            artis = ambil_artis(
                track.get("artist-credit")
                or recording.get("artist-credit", [])
            )

            tanggal = (
                detail.get("date")
                or recording.get("first-release-date")
                or ""
            )

            tahun = tanggal[:4] if tanggal else ""

            durasi_ms = (
                track.get("length")
                or recording.get("length")
            )

            if (
                not judul
                or not artis
                or len(tahun) != 4
                or durasi_ms is None
                or durasi_ms <= 0
            ):
                continue

            data_baru.append({
                "judul_lagu": judul,
                "artis": artis,
                "tahun_rilis": tahun,
                "durasi_detik": round(durasi_ms / 1000)
            })

            if recording_id:
                id_baru.add(recording_id)

    return data_baru, id_baru


def ambil_dataset():
    siapkan_csv()

    offset, rilis_selesai, recording_tercatat = (
        muat_progress()
    )

    jumlah_data = hitung_data()

    print("===================================")
    print("       PENGAMBILAN DATA AUDIORA")
    print("===================================")
    print("Data yang sudah tersimpan:", jumlah_data)
    print("Target data:", TARGET_DATA)
    print("Melanjutkan dari offset:", offset)

    while jumlah_data < TARGET_DATA:

        parameter = urllib.parse.urlencode({
            "query": "country:ID",
            "fmt": "json",
            "limit": PAGE_SIZE,
            "offset": offset
        })

        url = BASE_URL + "release/?" + parameter

        print("\nMengambil halaman rilis...")
        hasil = ambil_json(url)

        daftar_rilis = hasil.get("releases", [])

        print("Jumlah rilis ditemukan:", len(daftar_rilis))

        if not daftar_rilis:
            print("Tidak ada rilis tambahan.")
            break

        for nomor, rilis in enumerate(daftar_rilis, start=1):

            if jumlah_data >= TARGET_DATA:
                break

            rilis_id = rilis.get("id")

            if not rilis_id or rilis_id in rilis_selesai:
                continue

            print(
                f"\nMemproses rilis {offset + nomor}: "
                f"{rilis.get('title')}"
            )

            # Jika gagal, program berhenti.
            # Jalankan kembali untuk melanjutkan dari progress terakhir.
            data_baru, id_baru = proses_rilis(
                rilis_id,
                recording_tercatat
            )

            sisa_target = TARGET_DATA - jumlah_data
            data_baru = data_baru[:sisa_target]

            simpan_lagu(data_baru)

            jumlah_data += len(data_baru)
            recording_tercatat.update(id_baru)
            rilis_selesai.add(rilis_id)

            print("Lagu baru:", len(data_baru))
            print("Total lagu tersimpan:", jumlah_data)

            # Simpan progress setelah setiap rilis
            simpan_progress(
                offset,
                rilis_selesai,
                recording_tercatat
            )

        # Berpindah ke halaman berikutnya
        offset += PAGE_SIZE

        simpan_progress(
            offset,
            rilis_selesai,
            recording_tercatat
        )

    print("\n===================================")
    print("PENGAMBILAN DATA SELESAI")
    print("Jumlah lagu:", hitung_data())
    print("File:", OUTPUT_FILE)
    print("===================================")


if __name__ == "__main__":
    ambil_dataset()