"""
SmartPark - Modul Inti Logika Bisnis & Struktur Data
Tugas Akhir Praktikum Progdas 2026 (Python + Tkinter)

Penerapan modul:
  M1 Variabel, tipe data, operator, I/O -> konstanta, konfigurasi tarif, kalkulasi
  M2 Pengkondisian                       -> validasi input, slot penuh, tarif maksimum
  M3 Perulangan                          -> while pada pencarian, for pada rekap & pengecekan
  M4 Fungsi & prosedur                   -> return, void, lambda, *args
  M5 OOP dasar                           -> class, constructor, encapsulation (private + property)
  M6 OOP lanjutan                        -> abstract class, inheritance, polymorphism, overriding
  M7 Struktur data linier                -> Queue (deque) antrean, Stack (list) riwayat/undo
"""

import math
from abc import ABC, abstractmethod
from collections import deque
from datetime import datetime

# ========================= MODUL 1: Variabel & Konstanta =========================
KAPASITAS = 10                  # jumlah slot parkir (int)
FORMAT_JAM = "%H:%M:%S"        # format tampilan waktu (str)

TARIF_INFO = {
    "Motor": {
        "awal": 2000,
        "per_jam": 1000,
        "retribusi": 0,
        "maks": 15000,
        "ringkas": "Rp 2rb + 1rb/j",
    },
    "Mobil": {
        "awal": 5000,
        "per_jam": 3000,
        "retribusi": 0,
        "maks": 50000,
        "ringkas": "Rp 5rb + 3rb/j",
    },
    "Truk": {
        "awal": 10000,
        "per_jam": 6000,
        "retribusi": 5000,
        "maks": 100000,
        "ringkas": "Rp 10rb + 6rb/j + 5rb",
    },
}


# ========================= MODUL 4: Fungsi & Prosedur =========================
def format_rupiah(angka):
    """Fungsi dengan return: ubah angka jadi format Rupiah."""
    return "Rp {:,}".format(int(angka)).replace(",", ".")


def hitung_total(*tarif):
    """Arbitrary arguments (*args): jumlahkan banyak tarif sekaligus."""
    return sum(tarif)


def tampilkan_log(pesan):
    """Prosedur (void): cetak log ke konsol."""
    print(f"[{datetime.now().strftime(FORMAT_JAM)}] {pesan}")


# Lambda: kunci pengurutan kendaraan berdasarkan waktu masuk
urut_waktu = lambda kendaraan: kendaraan.jam_masuk


# ========================= MODUL 5 & 6: Class, Abstraction, Inheritance =========================
class Kendaraan(ABC):
    """Abstract class: kerangka umum semua kendaraan."""
    JENIS = "Kendaraan"

    def __init__(self, plat, jam_masuk=None):          # constructor
        self.__plat = plat                              # private (encapsulation)
        self.__jam_masuk = jam_masuk or datetime.now()
        self.__slot = None                              # nomor slot 1..KAPASITAS

    @property
    def plat(self):
        return self.__plat

    @property
    def jam_masuk(self):
        return self.__jam_masuk

    @jam_masuk.setter
    def jam_masuk(self, nilai):
        self.__jam_masuk = nilai

    @property
    def slot(self):
        return self.__slot

    @slot.setter
    def slot(self, nilai):
        self.__slot = nilai

    def hitung_durasi_jam(self, jam_simulasi=None):
        """Durasi dibulatkan ke atas per jam, minimal 1 jam."""
        if jam_simulasi is not None:                    # M2: kondisi
            return jam_simulasi
        detik = (datetime.now() - self.__jam_masuk).total_seconds()
        return max(1, math.ceil(detik / 3600))

    @abstractmethod
    def hitung_tarif(self, jam):
        """Wajib di-override oleh kelas turunan."""


class Motor(Kendaraan):
    JENIS = "Motor"

    def hitung_tarif(self, jam):                        # method overriding
        tarif = 2000 + (jam - 1) * 1000
        return min(tarif, 15000)                        # batas maksimum per hari


class Mobil(Kendaraan):
    JENIS = "Mobil"

    def hitung_tarif(self, jam):
        tarif = 5000 + (jam - 1) * 3000
        return min(tarif, 50000)


class Truk(Kendaraan):
    JENIS = "Truk"

    def hitung_tarif(self, jam):
        tarif = 10000 + (jam - 1) * 6000 + 5000         # + biaya retribusi tetap
        return min(tarif, 100000)


# Pemetaan nama jenis -> kelas (polymorphism dipakai lewat satu antarmuka)
BUAT_KENDARAAN = {"Motor": Motor, "Mobil": Mobil, "Truk": Truk}


# ========================= MODUL 5 & 7: Logika Lahan Parkir =========================
class LahanParkir:
    def __init__(self, kapasitas=KAPASITAS):
        self.__kapasitas = kapasitas
        self.__parkir = []              # kendaraan yang sedang parkir
        self.__antrean = deque()        # QUEUE (FIFO): antrean saat lahan penuh
        self.__riwayat = []             # STACK (LIFO): riwayat aksi untuk undo
        self.__pendapatan = 0
        self.__total_keluar = 0

    # ---- properti (read-only) ----
    @property
    def kapasitas(self):
        return self.__kapasitas

    @property
    def parkir(self):
        return list(self.__parkir)

    @property
    def antrean(self):
        return list(self.__antrean)

    @property
    def riwayat(self):
        return list(self.__riwayat)

    @property
    def pendapatan(self):
        return self.__pendapatan

    @property
    def total_keluar(self):
        return self.__total_keluar

    @property
    def sisa_slot(self):
        return self.__kapasitas - len(self.__parkir)

    # ---- pencarian & utilitas (M3: while & for) ----
    def cari(self, plat):
        i = 0
        while i < len(self.__parkir):
            if self.__parkir[i].plat == plat:
                return self.__parkir[i]
            i += 1
        return None

    def sudah_terdaftar(self, plat):
        if self.cari(plat) is not None:
            return True
        for k in self.__antrean:                        # M3: for
            if k.plat == plat:
                return True
        return False

    def _slot_tersedia(self):
        terpakai = {k.slot for k in self.__parkir if k.slot is not None}
        for nomor in range(1, self.__kapasitas + 1):
            if nomor not in terpakai:
                return nomor
        return None

    def peta_slot(self):
        """Kembalikan list berisi status tiap slot 1..kapasitas."""
        hasil = [None] * self.__kapasitas
        for k in self.__parkir:
            if k.slot is not None and 1 <= k.slot <= self.__kapasitas:
                hasil[k.slot - 1] = k
        return hasil

    def rekap_jenis(self):
        """Hitung jumlah kendaraan per jenis yang sedang terparkir."""
        rekap = {jenis: 0 for jenis in BUAT_KENDARAAN}
        for k in self.__parkir:
            if k.JENIS in rekap:
                rekap[k.JENIS] += 1
        return rekap

    def estimasi_pendapatan_aktif(self, jam_simulasi=None):
        """Hitung total estimasi tarif seluruh kendaraan terparkir memakai *args."""
        daftar_tarif = [
            k.hitung_tarif(k.hitung_durasi_jam(jam_simulasi))
            for k in self.__parkir
        ]
        return hitung_total(*daftar_tarif)

    # ---- aksi utama ----
    def masuk(self, kendaraan):
        if self.sudah_terdaftar(kendaraan.plat):
            raise ValueError("Plat nomor sudah terdaftar di parkir atau antrean.")
        if self.sisa_slot > 0:
            kendaraan.slot = self._slot_tersedia()
            self.__parkir.append(kendaraan)
            self.__riwayat.append(("masuk", kendaraan))     # push stack
            return "parkir"
        kendaraan.slot = None
        self.__antrean.append(kendaraan)                    # enqueue
        self.__riwayat.append(("antri", kendaraan))
        return "antri"

    def keluar(self, plat, jam_simulasi=None):
        kendaraan = self.cari(plat)
        if kendaraan is None:
            raise ValueError("Kendaraan tidak ditemukan di area parkir.")
        jam = kendaraan.hitung_durasi_jam(jam_simulasi)
        tarif = kendaraan.hitung_tarif(jam)                 # polymorphism
        slot_bekas = kendaraan.slot
        self.__parkir.remove(kendaraan)
        kendaraan.slot = None
        self.__pendapatan += tarif
        self.__total_keluar += 1

        naik, jam_lama = None, None
        if self.__antrean:                                  # dequeue: antrean pertama naik
            naik = self.__antrean.popleft()
            jam_lama = naik.jam_masuk
            naik.jam_masuk = datetime.now()                 # tarif dihitung sejak masuk slot
            naik.slot = slot_bekas
            self.__parkir.append(naik)
        self.__riwayat.append(("keluar", kendaraan, tarif, naik, jam_lama, slot_bekas))
        return kendaraan, jam, tarif, naik

    def undo(self):
        if not self.__riwayat:
            raise ValueError("Tidak ada aksi yang bisa dibatalkan.")
        aksi = self.__riwayat.pop()                         # pop stack
        if aksi[0] == "masuk":
            kendaraan = aksi[1]
            self.__parkir.remove(kendaraan)
            kendaraan.slot = None
            return f"Undo: {kendaraan.plat} batal masuk."
        if aksi[0] == "antri":
            kendaraan = self.__antrean.pop()
            return f"Undo: {kendaraan.plat} batal antre."
        _, kendaraan, tarif, naik, jam_lama, slot_bekas = aksi  # aksi "keluar"
        if naik is not None:
            self.__parkir.remove(naik)
            naik.jam_masuk = jam_lama
            naik.slot = None
            self.__antrean.appendleft(naik)                 # kembali ke depan antrean
        self.__pendapatan -= tarif
        self.__total_keluar = max(0, self.__total_keluar - 1)
        kendaraan.slot = slot_bekas
        self.__parkir.append(kendaraan)
        return f"Undo: {kendaraan.plat} batal keluar ({format_rupiah(tarif)} dikembalikan)."
