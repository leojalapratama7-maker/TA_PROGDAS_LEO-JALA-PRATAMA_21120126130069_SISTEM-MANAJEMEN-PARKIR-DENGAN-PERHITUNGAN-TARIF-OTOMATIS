"""Unit & smoke test untuk SmartPark (core logic + GUI Tkinter)."""

import unittest
from datetime import datetime, timedelta

from core import (
    LahanParkir,
    Mobil,
    Motor,
    Truk,
    format_rupiah,
    hitung_total,
    urut_waktu,
)
from main import AplikasiParkir


class TestSmartParkCore(unittest.TestCase):
    def test_fungsi_bantu(self):
        self.assertEqual(format_rupiah(15000), "Rp 15.000")
        self.assertEqual(hitung_total(2000, 5000, 15000), 22000)

    def test_tarif_dan_batas_maksimum(self):
        self.assertEqual(Motor("B1").hitung_tarif(1), 2000)
        self.assertEqual(Motor("B1").hitung_tarif(30), 15000)
        self.assertEqual(Mobil("B2").hitung_tarif(3), 11000)
        self.assertEqual(Mobil("B2").hitung_tarif(50), 50000)
        self.assertEqual(Truk("B3").hitung_tarif(1), 15000)
        self.assertEqual(Truk("B3").hitung_tarif(40), 100000)

    def test_masuk_antrean_keluar_dan_undo(self):
        lahan = LahanParkir(kapasitas=2)
        m1 = Motor("AB1111AA", datetime.now() - timedelta(hours=2))
        m2 = Mobil("AB2222BB")
        t1 = Truk("AB3333CC")

        self.assertEqual(lahan.masuk(m1), "parkir")
        self.assertEqual(m1.slot, 1)
        self.assertEqual(lahan.masuk(m2), "parkir")
        self.assertEqual(m2.slot, 2)
        self.assertEqual(lahan.masuk(t1), "antri")
        self.assertIsNone(t1.slot)
        self.assertEqual(lahan.sisa_slot, 0)

        with self.assertRaises(ValueError):
            lahan.masuk(Motor("AB3333CC"))

        keluar_k, jam, tarif, naik = lahan.keluar("AB1111AA", jam_simulasi=2)
        self.assertEqual(keluar_k.plat, "AB1111AA")
        self.assertEqual(jam, 2)
        self.assertEqual(tarif, 3000)
        self.assertIs(naik, t1)
        self.assertEqual(t1.slot, 1)
        self.assertEqual(lahan.pendapatan, 3000)
        self.assertEqual(len(lahan.antrean), 0)

        # Undo keluar mengembalikan t1 ke antrean depan dan memulihkan pendapatan
        msg = lahan.undo()
        self.assertIn("AB1111AA", msg)
        self.assertEqual(lahan.pendapatan, 0)
        self.assertEqual(m1.slot, 1)
        self.assertEqual(len(lahan.antrean), 1)
        self.assertEqual(lahan.antrean[0].plat, "AB3333CC")

        # Urut waktu lambda
        terurut = sorted(lahan.parkir, key=urut_waktu)
        self.assertEqual(terurut[0].plat, "AB1111AA")


class TestSmartParkGUI(unittest.TestCase):
    def test_gui_lifecycle_dan_tema(self):
        app = AplikasiParkir()
        try:
            app.update_idletasks()
            app.var_plat.set("b 1234 xyz")
            app.pilih_jenis("Mobil")
            app.var_durasi.set("2")
            app.aksi_masuk()

            self.assertEqual(len(app.lahan.parkir), 1)
            self.assertEqual(app.lahan.parkir[0].plat, "B 1234 XYZ")

            app.toggle_tema()
            self.assertEqual(app.mode_tema, "light")
            app.toggle_tema()
            self.assertEqual(app.mode_tema, "dark")

            app.tabel.selection_set("B 1234 XYZ")
            app.aksi_keluar()
            self.assertEqual(app.lahan.pendapatan, 8000)

            app.aksi_undo()
            self.assertEqual(app.lahan.pendapatan, 0)
            self.assertEqual(len(app.lahan.parkir), 1)
        finally:
            app.destroy()


if __name__ == "__main__":
    unittest.main(verbosity=2)
