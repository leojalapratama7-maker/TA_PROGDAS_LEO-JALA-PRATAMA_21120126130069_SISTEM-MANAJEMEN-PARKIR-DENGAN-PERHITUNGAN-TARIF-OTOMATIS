"""
SmartPark - Aplikasi Manajemen Slot, Antrean, dan Tarif Parkir (GUI Modern)
Tugas Akhir Praktikum Progdas 2026 (Python + Tkinter)

Modul 8: Antarmuka GUI Modern dengan arsitektur Bento Dashboard,
Dark/Light Mode, Peta Slot Visual, Search & Filter, serta Struk Digital.
"""

import ctypes
from datetime import datetime
import tkinter as tk
from tkinter import messagebox, ttk

from core import (
    BUAT_KENDARAAN,
    FORMAT_JAM,
    KAPASITAS,
    TARIF_INFO,
    LahanParkir,
    format_rupiah,
    tampilkan_log,
    urut_waktu,
)
from ui_widgets import (
    FONT_FAMILY,
    MONO_FONT,
    THEMES,
    ModernButton,
    OccupancyBar,
    SlotTile,
    StrukDialog,
    badge_color,
    draw_rounded_rect,
)


def aktifkan_high_dpi():
    """Aktifkan rendering tajam pada layar Windows High-DPI."""
    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(1)
    except Exception:
        pass


class AplikasiParkir(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("SmartPark — Smart Parking Management System")
        self.geometry("1200x680")
        self.minsize(1040, 640)

        self.lahan = LahanParkir(KAPASITAS)
        self.mode_tema = "dark"
        self.theme = THEMES[self.mode_tema]

        # State form & filter
        self.var_plat = tk.StringVar()
        self.var_jenis = tk.StringVar(value="Motor")
        self.var_durasi = tk.StringVar()
        self.var_cari = tk.StringVar()
        self.filter_jenis = "Semua"
        self.urut_terbaru = False
        self.plat_terpilih = None

        self.var_plat.trace_add("write", self._on_plat_change)
        self.var_durasi.trace_add("write", lambda *_: (self._update_estimasi_form(), self._update_selected_strip()))
        self.var_cari.trace_add("write", lambda *_: self.refresh())

        self._style = ttk.Style(self)
        self._style.theme_use("clam")

        self._bangun_ui()
        self._ikat_shortcut()
        self.apply_theme()
        self.refresh()
        self._tick_waktu()

    # ========================= PEMBANGUNAN ANTARMUKA =========================
    def _bangun_ui(self):
        self.root_wrap = tk.Frame(self)
        self.root_wrap.pack(fill="both", expand=True, padx=16, pady=10)

        self._buat_header()
        self._buat_kpi_row()

        self.body = tk.Frame(self.root_wrap)
        self.body.pack(fill="both", expand=True, pady=(8, 8))
        self.body.columnconfigure(0, weight=0, minsize=310)
        self.body.columnconfigure(1, weight=1, minsize=480)
        self.body.columnconfigure(2, weight=0, minsize=250)
        self.body.rowconfigure(0, weight=1)

        self._buat_panel_kiri()
        self._buat_panel_tengah()
        self._buat_panel_kanan()
        self._buat_status_bar()

    def _buat_card(self, parent, padx=14, pady=12):
        frame = tk.Frame(parent, highlightthickness=1, padx=padx, pady=pady)
        return frame

    def _buat_header(self):
        self.header = tk.Frame(self.root_wrap)
        self.header.pack(fill="x", pady=(0, 8))

        kiri = tk.Frame(self.header)
        kiri.pack(side="left")

        self.logo_canvas = tk.Canvas(kiri, width=42, height=42, highlightthickness=0, bd=0)
        self.logo_canvas.pack(side="left", padx=(0, 12))

        judul_box = tk.Frame(kiri)
        judul_box.pack(side="left")
        baris_judul = tk.Frame(judul_box)
        baris_judul.pack(anchor="w")
        self.lbl_brand = tk.Label(baris_judul, text="SmartPark", font=(FONT_FAMILY, 17, "bold"))
        self.lbl_brand.pack(side="left")
        self.lbl_versi = tk.Label(baris_judul, text="PRO 2026", font=(FONT_FAMILY, 8, "bold"), padx=7, pady=2)
        self.lbl_versi.pack(side="left", padx=(8, 0))
        self.lbl_sub = tk.Label(
            judul_box,
            text="Manajemen Slot, Antrean FIFO, Undo Stack & Tarif Otomatis",
            font=(FONT_FAMILY, 9),
        )
        self.lbl_sub.pack(anchor="w")

        kanan = tk.Frame(self.header)
        kanan.pack(side="right")

        self.clock_pill = tk.Frame(kanan, highlightthickness=1, padx=12, pady=6)
        self.clock_pill.pack(side="left", padx=(0, 10))
        self.lbl_clock = tk.Label(self.clock_pill, text="00:00:00", font=(MONO_FONT, 11, "bold"))
        self.lbl_clock.pack()

        self.btn_tema = ModernButton(
            kanan,
            text="Mode Terang",
            command=self.toggle_tema,
            height=34,
            width=116,
            radius=10,
            font=(FONT_FAMILY, 9, "bold"),
        )
        self.btn_tema.pack(side="left")

    def _buat_kpi_row(self):
        self.kpi_row = tk.Frame(self.root_wrap)
        self.kpi_row.pack(fill="x")
        for i in range(4):
            self.kpi_row.columnconfigure(i, weight=1, uniform="kpi")

        # KPI 1: Slot Tersedia
        self.kpi_slot_card = self._buat_card(self.kpi_row, padx=12, pady=7)
        self.kpi_slot_card.grid(row=0, column=0, sticky="nsew", padx=(0, 6))
        self.lbl_kpi1_t = tk.Label(self.kpi_slot_card, text="SLOT TERSEDIA", font=(FONT_FAMILY, 8, "bold"))
        self.lbl_kpi1_t.pack(anchor="w")
        self.lbl_kpi_slot = tk.Label(self.kpi_slot_card, text="10 / 10", font=(FONT_FAMILY, 15, "bold"))
        self.lbl_kpi_slot.pack(anchor="w", pady=(1, 4))
        self.bar_okupansi = OccupancyBar(self.kpi_slot_card, self.theme["card"], self.theme["input_bg"], height=7)
        self.bar_okupansi.pack(fill="x")
        self.lbl_kpi_okupansi = tk.Label(self.kpi_slot_card, text="0% Terisi", font=(FONT_FAMILY, 8))
        self.lbl_kpi_okupansi.pack(anchor="w", pady=(2, 0))

        # KPI 2: Kendaraan Terparkir
        self.kpi_parkir_card = self._buat_card(self.kpi_row, padx=12, pady=7)
        self.kpi_parkir_card.grid(row=0, column=1, sticky="nsew", padx=4)
        self.lbl_kpi2_t = tk.Label(self.kpi_parkir_card, text="TERPARKIR SAAT INI", font=(FONT_FAMILY, 8, "bold"))
        self.lbl_kpi2_t.pack(anchor="w")
        self.lbl_kpi_parkir = tk.Label(self.kpi_parkir_card, text="0 Unit", font=(FONT_FAMILY, 15, "bold"))
        self.lbl_kpi_parkir.pack(anchor="w", pady=(1, 2))
        self.lbl_kpi_rekap = tk.Label(self.kpi_parkir_card, text="Motor 0  •  Mobil 0  •  Truk 0", font=(FONT_FAMILY, 8))
        self.lbl_kpi_rekap.pack(anchor="w")
        self.lbl_kpi_est_aktif = tk.Label(self.kpi_parkir_card, text="Potensi aktif: Rp 0", font=(FONT_FAMILY, 8))
        self.lbl_kpi_est_aktif.pack(anchor="w", pady=(1, 0))

        # KPI 3: Antrean FIFO
        self.kpi_antre_card = self._buat_card(self.kpi_row, padx=12, pady=7)
        self.kpi_antre_card.grid(row=0, column=2, sticky="nsew", padx=4)
        self.lbl_kpi3_t = tk.Label(self.kpi_antre_card, text="ANTREAN (QUEUE)", font=(FONT_FAMILY, 8, "bold"))
        self.lbl_kpi3_t.pack(anchor="w")
        self.lbl_kpi_antre = tk.Label(self.kpi_antre_card, text="0 Menunggu", font=(FONT_FAMILY, 15, "bold"))
        self.lbl_kpi_antre.pack(anchor="w", pady=(1, 2))
        self.lbl_kpi_next = tk.Label(self.kpi_antre_card, text="Antrean kosong", font=(FONT_FAMILY, 8))
        self.lbl_kpi_next.pack(anchor="w")

        # KPI 4: Pendapatan
        self.kpi_uang_card = self._buat_card(self.kpi_row, padx=12, pady=7)
        self.kpi_uang_card.grid(row=0, column=3, sticky="nsew", padx=(6, 0))
        self.lbl_kpi4_t = tk.Label(self.kpi_uang_card, text="TOTAL PENDAPATAN", font=(FONT_FAMILY, 8, "bold"))
        self.lbl_kpi4_t.pack(anchor="w")
        self.lbl_kpi_uang = tk.Label(self.kpi_uang_card, text="Rp 0", font=(FONT_FAMILY, 15, "bold"))
        self.lbl_kpi_uang.pack(anchor="w", pady=(1, 2))
        self.lbl_kpi_trx = tk.Label(self.kpi_uang_card, text="0 transaksi selesai", font=(FONT_FAMILY, 8))
        self.lbl_kpi_trx.pack(anchor="w")

    def _buat_panel_kiri(self):
        self.panel_kiri = tk.Frame(self.body)
        self.panel_kiri.grid(row=0, column=0, sticky="nsew", padx=(0, 10))

        # --- Card Form Input ---
        self.card_form = self._buat_card(self.panel_kiri, padx=12, pady=10)
        self.card_form.pack(fill="x", pady=(0, 8))

        self.lbl_form_title = tk.Label(self.card_form, text="Check-In & Simulasi", font=(FONT_FAMILY, 11, "bold"))
        self.lbl_form_title.pack(anchor="w", pady=(0, 6))

        self.lbl_plat_title = tk.Label(self.card_form, text="Plat Nomor Kendaraan", font=(FONT_FAMILY, 9))
        self.lbl_plat_title.pack(anchor="w")

        self.plat_wrap = tk.Frame(self.card_form, highlightthickness=1, padx=10, pady=5)
        self.plat_wrap.pack(fill="x", pady=(3, 8))
        self.entry_plat = tk.Entry(
            self.plat_wrap,
            textvariable=self.var_plat,
            relief="flat",
            bd=0,
            font=(MONO_FONT, 12, "bold"),
        )
        self.entry_plat.pack(fill="x")
        self.entry_plat.bind("<Return>", lambda _e: self.aksi_masuk())

        self.lbl_jenis_title = tk.Label(self.card_form, text="Jenis Kendaraan", font=(FONT_FAMILY, 9))
        self.lbl_jenis_title.pack(anchor="w", pady=(0, 4))

        self.jenis_row = tk.Frame(self.card_form)
        self.jenis_row.pack(fill="x", pady=(0, 10))
        self.jenis_cards = {}
        for idx, jenis in enumerate(BUAT_KENDARAAN):
            self.jenis_row.columnconfigure(idx, weight=1, uniform="jenis")
            c = tk.Frame(self.jenis_row, highlightthickness=1, padx=6, pady=6, cursor="hand2")
            c.grid(row=0, column=idx, sticky="nsew", padx=(0 if idx == 0 else 4, 0))
            lbl_n = tk.Label(c, text=jenis, font=(FONT_FAMILY, 9, "bold"), cursor="hand2")
            lbl_n.pack()
            lbl_r = tk.Label(c, text=TARIF_INFO[jenis]["ringkas"], font=(FONT_FAMILY, 7), cursor="hand2")
            lbl_r.pack()
            for w in (c, lbl_n, lbl_r):
                w.bind("<Button-1>", lambda _e, j=jenis: self.pilih_jenis(j))
            self.jenis_cards[jenis] = (c, lbl_n, lbl_r)

        # Durasi simulasi + quick chips
        durasi_head = tk.Frame(self.card_form)
        durasi_head.pack(fill="x")
        self.lbl_durasi_title = tk.Label(durasi_head, text="Durasi Simulasi (jam)", font=(FONT_FAMILY, 9))
        self.lbl_durasi_title.pack(side="left")
        self.lbl_durasi_opt = tk.Label(durasi_head, text="opsional", font=(FONT_FAMILY, 8))
        self.lbl_durasi_opt.pack(side="right")

        durasi_bar = tk.Frame(self.card_form)
        durasi_bar.pack(fill="x", pady=(4, 8))

        self.durasi_wrap = tk.Frame(durasi_bar, highlightthickness=1, padx=8, pady=4)
        self.durasi_wrap.pack(side="left")
        self.entry_durasi = tk.Entry(
            self.durasi_wrap,
            textvariable=self.var_durasi,
            width=6,
            relief="flat",
            bd=0,
            justify="center",
            font=(MONO_FONT, 10, "bold"),
        )
        self.entry_durasi.pack()

        self.chip_frame = tk.Frame(durasi_bar)
        self.chip_frame.pack(side="left", padx=(8, 0), fill="x", expand=True)
        self.durasi_chips = []
        for label, nilai in (("Auto", ""), ("1j", "1"), ("3j", "3"), ("5j", "5"), ("12j", "12")):
            lbl = tk.Label(
                self.chip_frame,
                text=label,
                font=(FONT_FAMILY, 8, "bold"),
                padx=7,
                pady=4,
                cursor="hand2",
            )
            lbl.pack(side="left", padx=2)
            lbl.bind("<Button-1>", lambda _e, v=nilai: self.var_durasi.set(v))
            self.durasi_chips.append(lbl)

        self.lbl_estimasi = tk.Label(
            self.card_form,
            text="Estimasi 1 jam: Rp 2.000 (Maks Rp 15.000)",
            font=(FONT_FAMILY, 8),
            anchor="w",
            padx=8,
            pady=4,
        )
        self.lbl_estimasi.pack(fill="x", pady=(0, 7))

        self.btn_masuk = ModernButton(
            self.card_form,
            text="+ Masuk Parkir",
            command=self.aksi_masuk,
            height=34,
            radius=9,
            font=(FONT_FAMILY, 10, "bold"),
        )
        self.btn_masuk.pack(fill="x", pady=(0, 5))

        self.btn_undo = ModernButton(
            self.card_form,
            text="Undo Aksi Terakhir (0)",
            command=self.aksi_undo,
            height=30,
            radius=8,
            font=(FONT_FAMILY, 9, "bold"),
        )
        self.btn_undo.pack(fill="x")

        # --- Card Info Tarif Singkat ---
        self.card_tarif = self._buat_card(self.panel_kiri, padx=12, pady=8)
        self.card_tarif.pack(fill="both", expand=True)

        self.lbl_tarif_title = tk.Label(self.card_tarif, text="Skema Tarif Resmi", font=(FONT_FAMILY, 9, "bold"))
        self.lbl_tarif_title.pack(anchor="w", pady=(0, 4))

        self.tarif_rows = []
        for jenis, info in TARIF_INFO.items():
            baris = tk.Frame(self.card_tarif, highlightthickness=1, padx=8, pady=4)
            baris.pack(fill="x", pady=2)
            lbl_j = tk.Label(baris, text=jenis, font=(FONT_FAMILY, 9, "bold"))
            lbl_j.pack(side="left")
            lbl_d = tk.Label(
                baris,
                text=f"{info['ringkas']}  •  Maks {format_rupiah(info['maks'])}",
                font=(FONT_FAMILY, 8),
            )
            lbl_d.pack(side="right")
            self.tarif_rows.append((jenis, baris, lbl_j, lbl_d))

    def _buat_panel_tengah(self):
        self.panel_tengah = tk.Frame(self.body)
        self.panel_tengah.grid(row=0, column=1, sticky="nsew", padx=(0, 10))
        self.panel_tengah.rowconfigure(0, weight=1)
        self.panel_tengah.rowconfigure(1, weight=0)
        self.panel_tengah.columnconfigure(0, weight=1)

        self.card_tabel = self._buat_card(self.panel_tengah, padx=14, pady=12)
        self.card_tabel.grid(row=0, column=0, sticky="nsew", pady=(0, 10))

        # Top toolbar: judul + search
        top = tk.Frame(self.card_tabel)
        top.pack(fill="x", pady=(0, 8))
        self.lbl_tabel_title = tk.Label(top, text="Kendaraan di Area Parkir", font=(FONT_FAMILY, 11, "bold"))
        self.lbl_tabel_title.pack(side="left")

        self.search_wrap = tk.Frame(top, highlightthickness=1, padx=8, pady=4)
        self.search_wrap.pack(side="right")
        self.lbl_search_icon = tk.Label(self.search_wrap, text="Cari:", font=(FONT_FAMILY, 8, "bold"))
        self.lbl_search_icon.pack(side="left", padx=(0, 4))
        self.entry_cari = tk.Entry(
            self.search_wrap,
            textvariable=self.var_cari,
            width=16,
            relief="flat",
            bd=0,
            font=(FONT_FAMILY, 9),
        )
        self.entry_cari.pack(side="left")

        # Filter pills + Sort button
        filter_bar = tk.Frame(self.card_tabel)
        filter_bar.pack(fill="x", pady=(0, 8))
        self.filter_pills = {}
        for opsi in ("Semua", "Motor", "Mobil", "Truk"):
            pill = tk.Label(
                filter_bar,
                text=opsi,
                font=(FONT_FAMILY, 8, "bold"),
                padx=10,
                pady=4,
                cursor="hand2",
            )
            pill.pack(side="left", padx=(0, 5))
            pill.bind("<Button-1>", lambda _e, o=opsi: self.set_filter(o))
            self.filter_pills[opsi] = pill

        self.lbl_sort = tk.Label(
            filter_bar,
            text="Urut: Terlama",
            font=(FONT_FAMILY, 8, "bold"),
            padx=9,
            pady=4,
            cursor="hand2",
        )
        self.lbl_sort.pack(side="right")
        self.lbl_sort.bind("<Button-1>", lambda _e: self.toggle_sort())

        # Treeview
        tree_wrap = tk.Frame(self.card_tabel)
        tree_wrap.pack(fill="both", expand=True)

        kolom = ("slot", "plat", "jenis", "masuk", "durasi", "estimasi")
        self.tabel = ttk.Treeview(tree_wrap, columns=kolom, show="headings", selectmode="browse", height=6)
        konfig_kolom = (
            ("slot", "Slot", 48, "center"),
            ("plat", "Plat Nomor", 108, "center"),
            ("jenis", "Jenis", 72, "center"),
            ("masuk", "Jam Masuk", 84, "center"),
            ("durasi", "Durasi", 66, "center"),
            ("estimasi", "Est. Tarif", 96, "e"),
        )
        for key, judul, lebar, anchor in konfig_kolom:
            self.tabel.heading(key, text=judul)
            self.tabel.column(key, width=lebar, anchor=anchor)

        self.scroll_tabel = ttk.Scrollbar(tree_wrap, orient="vertical", command=self.tabel.yview)
        self.tabel.configure(yscrollcommand=self.scroll_tabel.set)
        self.tabel.pack(side="left", fill="both", expand=True)
        self.scroll_tabel.pack(side="right", fill="y")

        self.tabel.bind("<<TreeviewSelect>>", self._on_tabel_select)
        self.tabel.bind("<Double-1>", lambda _e: self.aksi_keluar())

        # Bottom Checkout Strip
        self.checkout_strip = tk.Frame(self.card_tabel, highlightthickness=1, padx=12, pady=10)
        self.checkout_strip.pack(fill="x", pady=(10, 0))

        info_kiri = tk.Frame(self.checkout_strip)
        info_kiri.pack(side="left", fill="x", expand=True)
        self.lbl_sel_title = tk.Label(info_kiri, text="Belum ada kendaraan dipilih", font=(FONT_FAMILY, 9, "bold"))
        self.lbl_sel_title.pack(anchor="w")
        self.lbl_sel_sub = tk.Label(
            info_kiri,
            text="Pilih baris di tabel atau klik slot terisi untuk proses keluar",
            font=(FONT_FAMILY, 8),
        )
        self.lbl_sel_sub.pack(anchor="w")

        self.btn_keluar = ModernButton(
            self.checkout_strip,
            text="Keluar & Cetak Struk",
            command=self.aksi_keluar,
            height=36,
            width=168,
            radius=9,
            font=(FONT_FAMILY, 9, "bold"),
        )
        self.btn_keluar.pack(side="right")

        # --- Card Visual Slot Grid (5x2 di bawah tabel) ---
        self.card_slots = self._buat_card(self.panel_tengah, padx=14, pady=10)
        self.card_slots.grid(row=1, column=0, sticky="ew")

        slot_head = tk.Frame(self.card_slots)
        slot_head.pack(fill="x", pady=(0, 6))
        self.lbl_slot_title = tk.Label(slot_head, text="Peta Slot Parkir (A1–A10)", font=(FONT_FAMILY, 10, "bold"))
        self.lbl_slot_title.pack(side="left")
        self.lbl_slot_hint = tk.Label(slot_head, text="Klik slot terisi untuk pilih kendaraan", font=(FONT_FAMILY, 8))
        self.lbl_slot_hint.pack(side="right")

        self.slot_grid = tk.Frame(self.card_slots)
        self.slot_grid.pack(fill="x")
        for col in range(5):
            self.slot_grid.columnconfigure(col, weight=1, uniform="slotcol")

        self.slot_tiles = []
        for idx in range(KAPASITAS):
            tile = SlotTile(self.slot_grid, idx + 1, self.theme, on_select=self._pilih_plat_dari_slot)
            tile.grid(row=idx // 5, column=idx % 5, sticky="nsew", padx=3, pady=3)
            self.slot_tiles.append(tile)

    def _buat_panel_kanan(self):
        self.panel_kanan = tk.Frame(self.body)
        self.panel_kanan.grid(row=0, column=2, sticky="nsew")
        self.panel_kanan.rowconfigure(0, weight=1)
        self.panel_kanan.rowconfigure(1, weight=1)
        self.panel_kanan.columnconfigure(0, weight=1)

        # --- Queue Card (FIFO) ---
        self.card_antrean = self._buat_card(self.panel_kanan, padx=14, pady=12)
        self.card_antrean.grid(row=0, column=0, sticky="nsew", pady=(0, 10))

        q_head = tk.Frame(self.card_antrean)
        q_head.pack(fill="x", pady=(0, 8))
        self.lbl_q_title = tk.Label(q_head, text="Antrean Masuk", font=(FONT_FAMILY, 10, "bold"))
        self.lbl_q_title.pack(side="left")
        self.lbl_q_badge = tk.Label(q_head, text="QUEUE • FIFO", font=(FONT_FAMILY, 7, "bold"), padx=6, pady=2)
        self.lbl_q_badge.pack(side="right")

        self.list_antrean_wrap = tk.Frame(self.card_antrean)
        self.list_antrean_wrap.pack(fill="both", expand=True)

        # --- Stack Card (LIFO) ---
        self.card_riwayat = self._buat_card(self.panel_kanan, padx=14, pady=12)
        self.card_riwayat.grid(row=1, column=0, sticky="nsew")

        s_head = tk.Frame(self.card_riwayat)
        s_head.pack(fill="x", pady=(0, 8))
        self.lbl_s_title = tk.Label(s_head, text="Riwayat Undo", font=(FONT_FAMILY, 10, "bold"))
        self.lbl_s_title.pack(side="left")
        self.lbl_s_badge = tk.Label(s_head, text="STACK • LIFO", font=(FONT_FAMILY, 7, "bold"), padx=6, pady=2)
        self.lbl_s_badge.pack(side="right")

        self.list_riwayat_wrap = tk.Frame(self.card_riwayat)
        self.list_riwayat_wrap.pack(fill="both", expand=True)

    def _buat_status_bar(self):
        self.status_bar = tk.Frame(self.root_wrap, highlightthickness=1, padx=12, pady=7)
        self.status_bar.pack(fill="x")

        self.lbl_dot = tk.Label(self.status_bar, text="●", font=(FONT_FAMILY, 10))
        self.lbl_dot.pack(side="left", padx=(0, 6))
        self.lbl_status = tk.Label(self.status_bar, text="Sistem siap. Silakan input kendaraan masuk.", font=(FONT_FAMILY, 9))
        self.lbl_status.pack(side="left")

        self.lbl_shortcut = tk.Label(
            self.status_bar,
            text="Enter: Masuk  •  Del: Keluar  •  Ctrl+Z: Undo",
            font=(FONT_FAMILY, 8),
        )
        self.lbl_shortcut.pack(side="right")

    def _ikat_shortcut(self):
        self.bind("<Delete>", self._shortcut_keluar)
        self.bind("<Control-z>", self._shortcut_undo)
        self.bind("<Control-Z>", self._shortcut_undo)

    def _shortcut_keluar(self, event):
        if isinstance(event.widget, tk.Entry):
            return
        self.aksi_keluar()

    def _shortcut_undo(self, event):
        if isinstance(event.widget, tk.Entry):
            return
        self.aksi_undo()

    # ========================= TEMA & STYLING =========================
    def toggle_tema(self):
        self.mode_tema = "light" if self.mode_tema == "dark" else "dark"
        self.theme = THEMES[self.mode_tema]
        self.apply_theme()
        self.refresh()

    def apply_theme(self):
        t = self.theme
        self.configure(bg=t["bg"])
        self.root_wrap.configure(bg=t["bg"])
        self.header.configure(bg=t["bg"])
        self.kpi_row.configure(bg=t["bg"])
        self.body.configure(bg=t["bg"])
        self.panel_kiri.configure(bg=t["bg"])
        self.panel_tengah.configure(bg=t["bg"])
        self.panel_kanan.configure(bg=t["bg"])

        # Header widgets
        self.logo_canvas.configure(bg=t["bg"])
        self.logo_canvas.delete("all")
        draw_rounded_rect(self.logo_canvas, 1, 1, 41, 41, radius=11, fill=t["primary"], outline="")
        self.logo_canvas.create_text(21, 21, text="P", fill="#FFFFFF", font=(FONT_FAMILY, 18, "bold"))

        for frame in (self.logo_canvas.master, self.lbl_brand.master.master, self.lbl_brand.master, self.btn_tema.master):
            frame.configure(bg=t["bg"])

        self.lbl_brand.configure(bg=t["bg"], fg=t["text"])
        self.lbl_versi.configure(bg=t["primary_soft"], fg=t["primary"])
        self.lbl_sub.configure(bg=t["bg"], fg=t["text_sub"])

        self.clock_pill.configure(bg=t["card"], highlightbackground=t["border"])
        self.lbl_clock.configure(bg=t["card"], fg=t["text"])
        self.btn_tema.configure_style(
            text="Mode Terang" if self.mode_tema == "dark" else "Mode Gelap",
            bg_color=t["neutral_btn"],
            hover_color=t["neutral_hover"],
            fg_color=t["text"],
            border_color=t["border"],
            parent_bg=t["bg"],
        )

        # Cards
        cards = (
            self.kpi_slot_card, self.kpi_parkir_card, self.kpi_antre_card, self.kpi_uang_card,
            self.card_form, self.card_tarif, self.card_slots, self.card_tabel,
            self.card_antrean, self.card_riwayat,
        )
        for c in cards:
            c.configure(bg=t["card"], highlightbackground=t["border"])

        # KPI labels
        for lbl in (self.lbl_kpi1_t, self.lbl_kpi2_t, self.lbl_kpi3_t, self.lbl_kpi4_t):
            lbl.configure(bg=t["card"], fg=t["text_muted"])
        self.lbl_kpi_slot.configure(bg=t["card"], fg=t["text"])
        self.lbl_kpi_okupansi.configure(bg=t["card"], fg=t["text_sub"])
        self.lbl_kpi_parkir.configure(bg=t["card"], fg=t["text"])
        self.lbl_kpi_rekap.configure(bg=t["card"], fg=t["text_sub"])
        self.lbl_kpi_est_aktif.configure(bg=t["card"], fg=t["text_muted"])
        self.lbl_kpi_antre.configure(bg=t["card"], fg=t["warning"])
        self.lbl_kpi_next.configure(bg=t["card"], fg=t["text_sub"])
        self.lbl_kpi_uang.configure(bg=t["card"], fg=t["success"])
        self.lbl_kpi_trx.configure(bg=t["card"], fg=t["text_sub"])

        # Left form
        self.lbl_form_title.configure(bg=t["card"], fg=t["text"])
        self.lbl_plat_title.configure(bg=t["card"], fg=t["text_sub"])
        self.plat_wrap.configure(bg=t["input_bg"], highlightbackground=t["input_border"])
        self.entry_plat.configure(bg=t["input_bg"], fg=t["text"], insertbackground=t["text"])

        self.lbl_jenis_title.configure(bg=t["card"], fg=t["text_sub"])
        self.jenis_row.configure(bg=t["card"])
        self.lbl_durasi_title.master.configure(bg=t["card"])
        self.lbl_durasi_title.configure(bg=t["card"], fg=t["text_sub"])
        self.lbl_durasi_opt.configure(bg=t["card"], fg=t["text_muted"])
        self.durasi_wrap.master.configure(bg=t["card"])
        self.durasi_wrap.configure(bg=t["input_bg"], highlightbackground=t["input_border"])
        self.entry_durasi.configure(bg=t["input_bg"], fg=t["text"], insertbackground=t["text"])
        self.chip_frame.configure(bg=t["card"])
        for chip in self.durasi_chips:
            chip.configure(bg=t["neutral_btn"], fg=t["text_sub"])
        self.lbl_estimasi.configure(bg=t["card_alt"], fg=t["text_sub"])

        self.btn_undo.configure_style(
            bg_color=t["neutral_btn"],
            hover_color=t["neutral_hover"],
            fg_color=t["text"],
            border_color=t["border"],
            parent_bg=t["card"],
        )

        # Skema Tarif Card
        self.lbl_tarif_title.configure(bg=t["card"], fg=t["text"])
        for jenis, baris, lbl_j, lbl_d in self.tarif_rows:
            baris.configure(bg=t["card_alt"], highlightbackground=t["border"])
            lbl_j.configure(bg=t["card_alt"], fg=badge_color(t, jenis))
            lbl_d.configure(bg=t["card_alt"], fg=t["text_sub"])

        # Slot Grid
        self.lbl_slot_title.master.configure(bg=t["card"])
        self.lbl_slot_title.configure(bg=t["card"], fg=t["text"])
        self.lbl_slot_hint.configure(bg=t["card"], fg=t["text_muted"])
        self.slot_grid.configure(bg=t["card"])

        # Center Table Card
        self.lbl_tabel_title.master.configure(bg=t["card"])
        self.lbl_tabel_title.configure(bg=t["card"], fg=t["text"])
        self.search_wrap.configure(bg=t["input_bg"], highlightbackground=t["input_border"])
        self.lbl_search_icon.configure(bg=t["input_bg"], fg=t["text_muted"])
        self.entry_cari.configure(bg=t["input_bg"], fg=t["text"], insertbackground=t["text"])
        self.lbl_sort.master.configure(bg=t["card"])
        self.lbl_sort.configure(bg=t["neutral_btn"], fg=t["text_sub"])

        self.checkout_strip.configure(bg=t["card_alt"], highlightbackground=t["border"])
        self.lbl_sel_title.master.configure(bg=t["card_alt"])
        self.lbl_sel_title.configure(bg=t["card_alt"], fg=t["text"])
        self.lbl_sel_sub.configure(bg=t["card_alt"], fg=t["text_sub"])
        self.btn_keluar.configure_style(
            bg_color=t["danger"],
            hover_color=t["danger_hover"],
            fg_color="#FFFFFF",
            parent_bg=t["card_alt"],
        )

        # Treeview styling
        self._style.configure(
            "Smart.Treeview",
            background=t["row_even"],
            foreground=t["text"],
            fieldbackground=t["row_even"],
            borderwidth=0,
            rowheight=32,
            font=(FONT_FAMILY, 9),
        )
        self._style.map(
            "Smart.Treeview",
            background=[("selected", t["row_select"])],
            foreground=[("selected", "#FFFFFF")],
        )
        self._style.configure(
            "Smart.Treeview.Heading",
            background=t["card_alt"],
            foreground=t["text_sub"],
            borderwidth=0,
            relief="flat",
            padding=(6, 8),
            font=(FONT_FAMILY, 9, "bold"),
        )
        self._style.map("Smart.Treeview.Heading", background=[("active", t["neutral_btn"])])
        self._style.configure(
            "Vertical.TScrollbar",
            background=t["neutral_btn"],
            troughcolor=t["card"],
            borderwidth=0,
            arrowcolor=t["text_sub"],
        )
        self.tabel.configure(style="Smart.Treeview")
        self.scroll_tabel.configure(style="Vertical.TScrollbar")
        self.tabel.tag_configure("even", background=t["row_even"])
        self.tabel.tag_configure("odd", background=t["row_odd"])

        # Right panel
        self.lbl_q_title.master.configure(bg=t["card"])
        self.lbl_q_title.configure(bg=t["card"], fg=t["text"])
        self.lbl_q_badge.configure(bg=t["warning_soft"], fg=t["warning"])
        self.list_antrean_wrap.configure(bg=t["card"])

        self.lbl_s_title.master.configure(bg=t["card"])
        self.lbl_s_title.configure(bg=t["card"], fg=t["text"])
        self.lbl_s_badge.configure(bg=t["primary_soft"], fg=t["primary"])
        self.list_riwayat_wrap.configure(bg=t["card"])

        # Status bar
        self.status_bar.configure(bg=t["card"], highlightbackground=t["border"])
        self.lbl_dot.configure(bg=t["card"], fg=t["success"])
        self.lbl_status.configure(bg=t["card"], fg=t["text_sub"])
        self.lbl_shortcut.configure(bg=t["card"], fg=t["text_muted"])

        self._style_jenis_cards()
        self._style_filter_pills()
        self._update_estimasi_form()

    def _style_jenis_cards(self):
        t = self.theme
        aktif = self.var_jenis.get()
        for jenis, (c, lbl_n, lbl_r) in self.jenis_cards.items():
            if jenis == aktif:
                aksen = badge_color(t, jenis)
                bg = t["card_alt"]
                c.configure(bg=bg, highlightbackground=aksen, highlightthickness=2)
                lbl_n.configure(bg=bg, fg=aksen)
                lbl_r.configure(bg=bg, fg=t["text_sub"])
            else:
                bg = t["input_bg"]
                c.configure(bg=bg, highlightbackground=t["border"], highlightthickness=1)
                lbl_n.configure(bg=bg, fg=t["text"])
                lbl_r.configure(bg=bg, fg=t["text_muted"])

    def _style_filter_pills(self):
        t = self.theme
        for opsi, pill in self.filter_pills.items():
            if opsi == self.filter_jenis:
                pill.configure(bg=t["primary"], fg="#FFFFFF")
            else:
                pill.configure(bg=t["neutral_btn"], fg=t["text_sub"])

    # ========================= EVENT & HELPER =========================
    def _on_plat_change(self, *_):
        teks = self.var_plat.get()
        if teks != teks.upper():
            self.var_plat.set(teks.upper())

    def pilih_jenis(self, jenis):
        self.var_jenis.set(jenis)
        self._style_jenis_cards()
        self._update_estimasi_form()

    def set_filter(self, jenis):
        self.filter_jenis = jenis
        self._style_filter_pills()
        self.refresh()

    def toggle_sort(self):
        self.urut_terbaru = not self.urut_terbaru
        self.lbl_sort.configure(text="Urut: Terbaru" if self.urut_terbaru else "Urut: Terlama")
        self.refresh()

    def baca_durasi(self):
        teks = self.var_durasi.get().strip()
        if teks == "":
            return None
        if not teks.isdigit() or int(teks) < 1:
            raise ValueError("Durasi simulasi harus bilangan bulat >= 1.")
        return int(teks)

    def _update_estimasi_form(self):
        jenis = self.var_jenis.get()
        info = TARIF_INFO[jenis]
        teks = self.var_durasi.get().strip()
        jam = int(teks) if (teks.isdigit() and int(teks) >= 1) else 1
        contoh = BUAT_KENDARAAN[jenis]("PREVIEW").hitung_tarif(jam)
        label_jam = f"{jam} jam (simulasi)" if teks.isdigit() and int(teks) >= 1 else "1 jam awal"
        self.lbl_estimasi.configure(
            text=f"Estimasi {label_jam}: {format_rupiah(contoh)}  •  Maks {format_rupiah(info['maks'])}"
        )

    def _pilih_plat_dari_slot(self, plat):
        self.plat_terpilih = plat
        if self.tabel.exists(plat):
            self.tabel.selection_set(plat)
            self.tabel.see(plat)
        self._update_selected_strip()
        self._render_slot_tiles()

    def _on_tabel_select(self, _e):
        pilihan = self.tabel.selection()
        self.plat_terpilih = pilihan[0] if pilihan else None
        self._update_selected_strip()
        self._render_slot_tiles()

    def _tick_waktu(self):
        self.lbl_clock.configure(text=datetime.now().strftime(FORMAT_JAM))
        self.refresh(ringan=True)
        self.after(1000, self._tick_waktu)

    def status(self, pesan, level="success"):
        t = self.theme
        warna_map = {
            "success": t["success"],
            "warning": t["warning"],
            "error": t["danger"],
            "info": t["primary"],
        }
        self.lbl_dot.configure(fg=warna_map.get(level, t["success"]))
        self.lbl_status.configure(text=pesan)
        tampilkan_log(pesan)

    # ========================= REFRESH TAMPILAN =========================
    def refresh(self, ringan=False):
        t = self.theme
        kapasitas = self.lahan.kapasitas
        sisa = self.lahan.sisa_slot
        terisi = kapasitas - sisa
        rasio = terisi / kapasitas if kapasitas else 0.0

        # KPI 1: Slot & Okupansi
        self.lbl_kpi_slot.configure(text=f"{sisa} / {kapasitas}")
        if rasio >= 0.9:
            bar_color = t["danger"]
        elif rasio >= 0.6:
            bar_color = t["warning"]
        else:
            bar_color = t["success"]
        self.bar_okupansi.update_state(rasio, bar_color, t["card"], t["input_bg"])
        self.lbl_kpi_okupansi.configure(text=f"{int(rasio * 100)}% Terisi  •  {terisi} slot terpakai")

        # KPI 2: Terparkir & Rekap
        rekap = self.lahan.rekap_jenis()
        self.lbl_kpi_parkir.configure(text=f"{terisi} Unit")
        self.lbl_kpi_rekap.configure(
            text=f"Motor {rekap['Motor']}  •  Mobil {rekap['Mobil']}  •  Truk {rekap['Truk']}"
        )
        est_aktif = self.lahan.estimasi_pendapatan_aktif()
        self.lbl_kpi_est_aktif.configure(text=f"Potensi aktif: {format_rupiah(est_aktif)}")

        # KPI 3: Antrean
        antrean = self.lahan.antrean
        self.lbl_kpi_antre.configure(text=f"{len(antrean)} Menunggu")
        if antrean:
            self.lbl_kpi_next.configure(text=f"Berikutnya: {antrean[0].plat} ({antrean[0].JENIS})")
        else:
            self.lbl_kpi_next.configure(text="Antrean kosong")

        # KPI 4: Pendapatan
        self.lbl_kpi_uang.configure(text=format_rupiah(self.lahan.pendapatan))
        self.lbl_kpi_trx.configure(text=f"{self.lahan.total_keluar} transaksi selesai")

        # Tombol Masuk & Undo dinamis
        if sisa > 0:
            self.btn_masuk.configure_style(
                text="+ Masuk Parkir",
                bg_color=t["primary"],
                hover_color=t["primary_hover"],
                parent_bg=t["card"],
            )
        else:
            self.btn_masuk.configure_style(
                text="+ Masuk Antrean (Penuh)",
                bg_color=t["warning"],
                hover_color=t["warning_hover"],
                parent_bg=t["card"],
            )

        jml_undo = len(self.lahan.riwayat)
        self.btn_undo.configure_style(text=f"Undo Aksi Terakhir ({jml_undo})")
        self.btn_undo.set_disabled(jml_undo == 0)

        self._render_tabel()
        self._update_selected_strip()
        if not ringan:
            self._render_slot_tiles()
            self._render_antrean()
            self._render_riwayat()

    def _render_tabel(self):
        sebelum = self.plat_terpilih
        for baris in self.tabel.get_children():
            self.tabel.delete(baris)

        kueri = self.var_cari.get().strip().upper()
        daftar = sorted(self.lahan.parkir, key=urut_waktu, reverse=self.urut_terbaru)

        baris_tampil = 0
        for k in daftar:
            if self.filter_jenis != "Semua" and k.JENIS != self.filter_jenis:
                continue
            if kueri and kueri not in k.plat:
                continue
            jam = k.hitung_durasi_jam()
            est = k.hitung_tarif(jam)
            tag = "even" if baris_tampil % 2 == 0 else "odd"
            self.tabel.insert(
                "",
                "end",
                iid=k.plat,
                values=(
                    f"A{k.slot}" if k.slot else "-",
                    k.plat,
                    k.JENIS,
                    k.jam_masuk.strftime(FORMAT_JAM),
                    f"{jam} jam",
                    format_rupiah(est),
                ),
                tags=(tag,),
            )
            baris_tampil += 1

        if sebelum and self.tabel.exists(sebelum):
            self.tabel.selection_set(sebelum)

    def _update_selected_strip(self):
        pilihan = self.tabel.selection()
        plat = pilihan[0] if pilihan else None
        k = self.lahan.cari(plat) if plat else None
        if k is None:
            self.lbl_sel_title.configure(text="Belum ada kendaraan dipilih")
            self.lbl_sel_sub.configure(text="Pilih baris di tabel atau klik slot terisi untuk keluar")
            self.btn_keluar.set_disabled(True)
        else:
            try:
                durasi_pakai = self.baca_durasi()
            except ValueError:
                durasi_pakai = None
            jam = k.hitung_durasi_jam(durasi_pakai)
            tarif = k.hitung_tarif(jam)
            mode = "simulasi" if durasi_pakai is not None else "berjalan"
            self.lbl_sel_title.configure(text=f"Slot A{k.slot}  •  {k.plat} ({k.JENIS})")
            self.lbl_sel_sub.configure(text=f"Durasi {mode}: {jam} jam  •  Tagihan: {format_rupiah(tarif)}")
            self.btn_keluar.set_disabled(False)

    def _render_slot_tiles(self):
        peta = self.lahan.peta_slot()
        for idx, tile in enumerate(self.slot_tiles):
            k = peta[idx]
            terpilih = k is not None and k.plat == self.plat_terpilih
            tile.set_data(k, terpilih, self.theme)

    def _render_antrean(self):
        t = self.theme
        for child in self.list_antrean_wrap.winfo_children():
            child.destroy()

        antrean = self.lahan.antrean
        if not antrean:
            tk.Label(
                self.list_antrean_wrap,
                text="Belum ada antrean.\nKendaraan akan masuk sini\nsaat seluruh slot penuh.",
                bg=t["card"],
                fg=t["text_muted"],
                font=(FONT_FAMILY, 9),
                justify="center",
            ).pack(expand=True, pady=24)
            return

        for idx, k in enumerate(antrean[:4], start=1):
            row = tk.Frame(
                self.list_antrean_wrap,
                bg=t["card_alt"],
                highlightbackground=t["warning"] if idx == 1 else t["border"],
                highlightthickness=1,
                padx=10,
                pady=5,
            )
            row.pack(fill="x", pady=2)
            aksen = badge_color(t, k.JENIS)
            tk.Label(row, text=f"#{idx}", bg=t["card_alt"], fg=t["text_muted"], font=(MONO_FONT, 9, "bold")).pack(
                side="left", padx=(0, 8)
            )
            tk.Label(row, text=k.plat, bg=t["card_alt"], fg=t["text"], font=(MONO_FONT, 9, "bold")).pack(side="left")
            tk.Label(row, text=k.JENIS, bg=t["card_alt"], fg=aksen, font=(FONT_FAMILY, 8, "bold")).pack(
                side="left", padx=(8, 0)
            )
            if idx == 1:
                tk.Label(
                    row, text="NEXT", bg=t["warning_soft"], fg=t["warning"],
                    font=(FONT_FAMILY, 7, "bold"), padx=5, pady=1,
                ).pack(side="right")

        if len(antrean) > 4:
            tk.Label(
                self.list_antrean_wrap,
                text=f"+ {len(antrean) - 4} antrean lainnya...",
                bg=t["card"],
                fg=t["text_muted"],
                font=(FONT_FAMILY, 8),
            ).pack(pady=(3, 0))

    def _render_riwayat(self):
        t = self.theme
        for child in self.list_riwayat_wrap.winfo_children():
            child.destroy()

        riwayat = self.lahan.riwayat
        if not riwayat:
            tk.Label(
                self.list_riwayat_wrap,
                text="Stack riwayat kosong.\nSetiap transaksi masuk, antri,\ndan keluar tercatat di sini.",
                bg=t["card"],
                fg=t["text_muted"],
                font=(FONT_FAMILY, 9),
                justify="center",
            ).pack(expand=True, pady=24)
            return

        for idx, aksi in enumerate(reversed(riwayat[-4:])):
            jenis_aksi = aksi[0]
            if jenis_aksi == "masuk":
                tag, fg_tag, bg_tag = "MASUK", t["primary"], t["primary_soft"]
                ket = f"{aksi[1].plat} ({aksi[1].JENIS})"
            elif jenis_aksi == "antri":
                tag, fg_tag, bg_tag = "ANTRI", t["warning"], t["warning_soft"]
                ket = f"{aksi[1].plat} ({aksi[1].JENIS})"
            else:
                tag, fg_tag, bg_tag = "KELUAR", t["success"], t["success_soft"]
                ket = f"{aksi[1].plat} • {format_rupiah(aksi[2])}"

            row = tk.Frame(
                self.list_riwayat_wrap,
                bg=t["card_alt"],
                highlightbackground=t["primary"] if idx == 0 else t["border"],
                highlightthickness=1,
                padx=8,
                pady=5,
            )
            row.pack(fill="x", pady=2)
            tk.Label(row, text=tag, bg=bg_tag, fg=fg_tag, font=(FONT_FAMILY, 7, "bold"), padx=6, pady=1).pack(
                side="left", padx=(0, 8)
            )
            tk.Label(row, text=ket, bg=t["card_alt"], fg=t["text"], font=(FONT_FAMILY, 8, "bold")).pack(side="left")
            if idx == 0:
                tk.Label(row, text="TOP", bg=t["card_alt"], fg=t["primary"], font=(FONT_FAMILY, 7, "bold")).pack(
                    side="right"
                )

    # ========================= AKSI PENGGUNA =========================
    def aksi_masuk(self):
        plat = self.var_plat.get().strip().upper()
        if not plat:
            self.status("Plat nomor tidak boleh kosong.", level="warning")
            messagebox.showwarning("Peringatan", "Plat nomor tidak boleh kosong.")
            self.entry_plat.focus_set()
            return

        kendaraan = BUAT_KENDARAAN[self.var_jenis.get()](plat)
        try:
            hasil = self.lahan.masuk(kendaraan)
        except ValueError as err:
            self.status(str(err), level="error")
            messagebox.showerror("Gagal", str(err))
            return

        if hasil == "parkir":
            self.plat_terpilih = plat
            self.status(f"{plat} ({kendaraan.JENIS}) masuk ke Slot A{kendaraan.slot}.", level="success")
        else:
            self.status(f"Lahan penuh! {plat} ({kendaraan.JENIS}) masuk antrean FIFO.", level="warning")

        self.var_plat.set("")
        self.entry_plat.focus_set()
        self.refresh()

    def aksi_keluar(self):
        pilihan = self.tabel.selection()
        if not pilihan:
            self.status("Pilih kendaraan di tabel atau klik slot terlebih dahulu.", level="warning")
            return
        try:
            durasi_sim = self.baca_durasi()
            kendaraan, jam, tarif, naik = self.lahan.keluar(pilihan[0], durasi_sim)
        except ValueError as err:
            self.status(str(err), level="error")
            messagebox.showerror("Gagal", str(err))
            return

        self.plat_terpilih = naik.plat if naik is not None else None
        self.status(f"{kendaraan.plat} keluar ({jam} jam), bayar {format_rupiah(tarif)}.", level="success")
        self.refresh()
        StrukDialog(self, self.theme, kendaraan, jam, tarif, naik)

    def aksi_undo(self):
        try:
            pesan = self.lahan.undo()
        except ValueError as err:
            self.status(str(err), level="info")
            return
        self.plat_terpilih = None
        self.status(pesan, level="info")
        self.refresh()


if __name__ == "__main__":
    aktifkan_high_dpi()
    AplikasiParkir().mainloop()
