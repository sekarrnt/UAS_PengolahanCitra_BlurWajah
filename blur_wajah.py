import sys
from pathlib import Path

import cv2

FOLDER = Path(__file__).resolve().parent
INPUT = FOLDER / "input"
OUTPUT = FOLDER / "output"
FOTO = {".jpg", ".jpeg", ".png", ".bmp"}
VIDEO = {".mp4", ".avi", ".mov", ".mkv"}

cascade = cv2.CascadeClassifier(str(FOLDER / "haarcascade_frontalface_default.xml"))


def blur_wajah(gambar):
    abu = cv2.equalizeHist(cv2.cvtColor(gambar, cv2.COLOR_BGR2GRAY))
    wajah = cascade.detectMultiScale(abu, scaleFactor=1.1, minNeighbors=5, minSize=(40, 40))
    for (x, y, w, h) in wajah:
        area = gambar[y:y + h, x:x + w]
        k = max(w, h) // 2 | 1  # ukuran kernel harus ganjil
        gambar[y:y + h, x:x + w] = cv2.GaussianBlur(area, (k, k), 0)
    return len(wajah)


def proses_foto(path):
    gambar = cv2.imread(str(path))
    if gambar is None:
        print(f"Gagal membaca {path.name}")
        return
    jumlah = blur_wajah(gambar)
    cv2.imwrite(str(OUTPUT / f"blur_{path.name}"), gambar)
    print(f"{path.name}: {jumlah} wajah diblur")


def proses_video(path):
    video = cv2.VideoCapture(str(path))
    fps = video.get(cv2.CAP_PROP_FPS) or 25
    ukuran = (int(video.get(cv2.CAP_PROP_FRAME_WIDTH)), int(video.get(cv2.CAP_PROP_FRAME_HEIGHT)))
    hasil = OUTPUT / f"blur_{path.stem}.mp4"
    penulis = cv2.VideoWriter(str(hasil), cv2.VideoWriter_fourcc(*"mp4v"), fps, ukuran)
    print(f"Memproses {path.name} ...")
    while True:
        ok, frame = video.read()
        if not ok:
            break
        blur_wajah(frame)
        penulis.write(frame)
    video.release()
    penulis.release()
    print(f"Selesai: {hasil.name} (tanpa suara)")


def webcam():
    kamera = cv2.VideoCapture(0)
    if not kamera.isOpened():
        print("Webcam tidak bisa dibuka. Tutup aplikasi lain yang memakai kamera.")
        return
    print("Tekan q untuk keluar, s untuk simpan gambar.")
    nomor = 1
    while True:
        ok, frame = kamera.read()
        if not ok:
            break
        blur_wajah(frame)
        cv2.imshow("Blur Wajah", frame)
        tombol = cv2.waitKey(1) & 0xFF
        if tombol == ord("q"):
            break
        if tombol == ord("s"):
            while (OUTPUT / f"webcam_{nomor}.jpg").exists():
                nomor += 1
            cv2.imwrite(str(OUTPUT / f"webcam_{nomor}.jpg"), frame)
            print(f"Tersimpan: webcam_{nomor}.jpg")
    kamera.release()
    cv2.destroyAllWindows()


def main():
    if cascade.empty():
        sys.exit("File XML gagal dimuat. Pindahkan folder ke path tanpa karakter khusus, misal C:\\blur_wajah")
    INPUT.mkdir(exist_ok=True)
    OUTPUT.mkdir(exist_ok=True)

    print("=== BLUR WAJAH OTOMATIS ===")
    print("1. Webcam")
    print("2. Semua foto/video di folder input")
    pilihan = input("Pilih (1/2): ").strip()

    if pilihan == "1":
        webcam()
    elif pilihan == "2":
        berkas = [p for p in sorted(INPUT.iterdir()) if p.suffix.lower() in FOTO | VIDEO]
        if not berkas:
            print("Folder input masih kosong. Masukkan foto/video dulu.")
        for p in berkas:
            proses_foto(p) if p.suffix.lower() in FOTO else proses_video(p)
    else:
        print("Pilihan tidak dikenal.")


if __name__ == "__main__":
    main()
