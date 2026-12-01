"""
SmartPark - Komponen UI & Tema Modern (Pure Tkinter)
Menyediakan palet Dark/Light Mode, tombol rounded interaktif,
peta slot parkir visual, progress bar kapasitas, dan modal struk digital.
"""

import platform
import tkinter as tk
from core import FORMAT_JAM, format_rupiah

FONT_FAMILY = "Segoe UI" if platform.system() == "Windows" else "Helvetica"
MONO_FONT = "Consolas" if platform.system() == "Windows" else "Courier"

THEMES = {
    "dark": {
        "bg": "#0B0F19",
        "card": "#131A2A",
        "card_alt": "#182235",
        "border": "#22304A",
        "input_bg": "#0D1321",
        "input_border": "#2B3B59",
        "text": "#F8FAFC",
        "text_sub": "#94A3B8",
        "text_muted": "#64748B",
        "primary": "#3B82F6",
        "primary_hover": "#2563EB",
        "primary_soft": "#172554",
        "success": "#10B981",
        "success_hover": "#059669",
        "success_soft": "#064E3B",
        "warning": "#F59E0B",
        "warning_hover": "#D97706",
        "warning_soft": "#451A03",
        "danger": "#EF4444",
        "danger_hover": "#DC2626",
        "danger_soft": "#450A0A",
        "neutral_btn": "#1E293B",
        "neutral_hover": "#2B3A52",
        "row_even": "#131A2A",
        "row_odd": "#162033",
        "row_select": "#1D4ED8",
        "badge_motor": "#06B6D4",
        "badge_mobil": "#8B5CF6",
        "badge_truk": "#F97316",
    },
    "light": {
        "bg": "#F1F5F9",
        "card": "#FFFFFF",
        "card_alt": "#F8FAFC",
        "border": "#CBD5E1",
        "input_bg": "#F8FAFC",
        "input_border": "#CBD5E1",
        "text": "#0F172A",
        "text_sub": "#475569",
        "text_muted": "#64748B",
        "primary": "#2563EB",
        "primary_hover": "#1D4ED8",
        "primary_soft": "#DBEAFE",
        "success": "#059669",
        "success_hover": "#047857",
        "success_soft": "#D1FAE5",
        "warning": "#D97706",
        "warning_hover": "#B45309",
        "warning_soft": "#FEF3C7",
        "danger": "#DC2626",
        "danger_hover": "#B91C1C",
        "danger_soft": "#FEE2E2",
        "neutral_btn": "#E2E8F0",
        "neutral_hover": "#CBD5E1",
        "row_even": "#FFFFFF",
        "row_odd": "#F8FAFC",
        "row_select": "#2563EB",
        "badge_motor": "#0891B2",
        "badge_mobil": "#7C3AED",
        "badge_truk": "#EA580C",
    },
}


def badge_color(theme, jenis):
    """Ambil warna aksen per jenis kendaraan."""
    mapping = {
        "Motor": theme["badge_motor"],
        "Mobil": theme["badge_mobil"],
        "Truk": theme["badge_truk"],
    }
    return mapping.get(jenis, theme["primary"])


def draw_rounded_rect(canvas, x1, y1, x2, y2, radius=10, **kwargs):
    """Gambar persegi panjang bersudut membulat di Canvas."""
    r = min(radius, (x2 - x1) / 2, (y2 - y1) / 2)
    points = [
        x1 + r, y1,
        x2 - r, y1,
        x2, y1,
        x2, y1 + r,
        x2, y2 - r,
        x2, y2,
        x2 - r, y2,
        x1 + r, y2,
        x1, y2,
        x1, y2 - r,
        x1, y1 + r,
        x1, y1,
    ]
    return canvas.create_polygon(points, smooth=True, **kwargs)


class ModernButton(tk.Canvas):
    """Tombol modern bersudut membulat dengan efek hover dan dukungan tema."""

    def __init__(
        self,
        parent,
        text,
        command=None,
        bg_color="#3B82F6",
        hover_color="#2563EB",
        fg_color="#FFFFFF",
        border_color=None,
        parent_bg="#131A2A",
        height=38,
        radius=10,
        font=(FONT_FAMILY, 10, "bold"),
        width=None,
    ):
        super().__init__(
            parent,
            width=width if width is not None else 120,
            height=height,
            bg=parent_bg,
            highlightthickness=0,
            bd=0,
            cursor="hand2",
        )
        self._text = text
        self._command = command
        self._bg = bg_color
        self._hover = hover_color
        self._fg = fg_color
        self._border = border_color
        self._parent_bg = parent_bg
        self._radius = radius
        self._font = font
        self._hovered = False
        self._disabled = False

        self.bind("<Configure>", lambda _e: self._render())
        self.bind("<Enter>", self._on_enter)
        self.bind("<Leave>", self._on_leave)
        self.bind("<ButtonRelease-1>", self._on_click)

    def configure_style(
        self,
        text=None,
        bg_color=None,
        hover_color=None,
        fg_color=None,
        border_color=None,
        parent_bg=None,
    ):
        if text is not None:
            self._text = text
        if bg_color is not None:
            self._bg = bg_color
        if hover_color is not None:
            self._hover = hover_color
        if fg_color is not None:
            self._fg = fg_color
        if border_color is not None or parent_bg is not None:
            self._border = border_color
        if parent_bg is not None:
            self._parent_bg = parent_bg
            self.configure(bg=parent_bg)
        self._render()

    def set_disabled(self, disabled):
        self._disabled = bool(disabled)
        self.configure(cursor="arrow" if self._disabled else "hand2")
        self._render()

    def _on_enter(self, _e):
        if not self._disabled:
            self._hovered = True
            self._render()

    def _on_leave(self, _e):
        self._hovered = False
        self._render()

    def _on_click(self, event):
        if self._disabled or self._command is None:
            return
        w, h = self.winfo_width(), self.winfo_height()
        if 0 <= event.x <= w and 0 <= event.y <= h:
            self._command()

    def _render(self):
        self.delete("all")
        w = max(self.winfo_width(), 40)
        h = max(self.winfo_height(), 24)
        fill = self._hover if (self._hovered and not self._disabled) else self._bg
        outline = self._border if self._border else fill
        draw_rounded_rect(
            self, 1, 1, w - 2, h - 2,
            radius=self._radius,
            fill=fill,
            outline=outline,
            width=1,
        )
        fg = self._fg if not self._disabled else "#94A3B8"
        self.create_text(w / 2, h / 2, text=self._text, fill=fg, font=self._font)


class OccupancyBar(tk.Canvas):
    """Progress bar visual untuk tingkat keterisian slot parkir."""

    def __init__(self, parent, parent_bg, track_color, height=10):
        super().__init__(parent, width=160, height=height, bg=parent_bg, highlightthickness=0, bd=0)
        self._track = track_color
        self._fill = "#10B981"
        self._ratio = 0.0
        self.bind("<Configure>", lambda _e: self._render())

    def update_state(self, ratio, fill_color, parent_bg=None, track_color=None):
        self._ratio = max(0.0, min(1.0, ratio))
        self._fill = fill_color
        if parent_bg:
            self.configure(bg=parent_bg)
        if track_color:
            self._track = track_color
        self._render()

    def _render(self):
        self.delete("all")
        w = max(self.winfo_width(), 20)
        h = max(self.winfo_height(), 8)
        r = h / 2
        draw_rounded_rect(self, 0, 0, w, h, radius=r, fill=self._track, outline="")
        if self._ratio > 0:
            fill_w = max(h, int(w * self._ratio))
            draw_rounded_rect(self, 0, 0, fill_w, h, radius=r, fill=self._fill, outline="")


class SlotTile(tk.Canvas):
    """Kartu mini interaktif untuk satu slot parkir (A1..A10)."""

    def __init__(self, parent, nomor, theme, on_select=None):
        super().__init__(
            parent,
            width=96,
            height=40,
            bg=theme["card"],
            highlightthickness=0,
            bd=0,
        )
        self.nomor = nomor
        self._theme = theme
        self._kendaraan = None
        self._selected = False
        self._hovered = False
        self._on_select = on_select

        self.bind("<Configure>", lambda _e: self._render())
        self.bind("<Enter>", self._on_enter)
        self.bind("<Leave>", self._on_leave)
        self.bind("<ButtonRelease-1>", self._on_click)

    def set_data(self, kendaraan, selected, theme):
        self._kendaraan = kendaraan
        self._selected = selected
        self._theme = theme
        self.configure(
            bg=theme["card"],
            cursor="hand2" if kendaraan is not None else "arrow",
        )
        self._render()

    def _on_enter(self, _e):
        if self._kendaraan is not None:
            self._hovered = True
            self._render()

    def _on_leave(self, _e):
        self._hovered = False
        self._render()

    def _on_click(self, _e):
        if self._kendaraan is not None and self._on_select is not None:
            self._on_select(self._kendaraan.plat)

    def _render(self):
        self.delete("all")
        w = max(self.winfo_width(), 60)
        h = max(self.winfo_height(), 46)
        t = self._theme

        if self._kendaraan is None:
            fill = t["input_bg"]
            outline = t["border"]
            width = 1
            dot_color = t["success"]
        else:
            fill = t["card_alt"]
            accent = badge_color(t, self._kendaraan.JENIS)
            if self._selected:
                outline = t["primary"]
                width = 2
            elif self._hovered:
                outline = accent
                width = 2
            else:
                outline = t["border"]
                width = 1
            dot_color = accent

        draw_rounded_rect(self, 1, 1, w - 2, h - 2, radius=9, fill=fill, outline=outline, width=width)
        self.create_oval(9, 8, 16, 15, fill=dot_color, outline="")
        self.create_text(
            21, 11,
            text=f"A{self.nomor}",
            anchor="w",
            fill=t["text_sub"],
            font=(FONT_FAMILY, 8, "bold"),
        )
        if self._kendaraan is None:
            self.create_text(
                w / 2, 30,
                text="Kosong",
                fill=t["text_muted"],
                font=(FONT_FAMILY, 8),
            )
        else:
            plat = self._kendaraan.plat
            tampil = plat if len(plat) <= 10 else plat[:9] + "…"
            self.create_text(
                w / 2, 29,
                text=tampil,
                fill=t["text"],
                font=(MONO_FONT, 8, "bold"),
            )


class StrukDialog(tk.Toplevel):
    """Modal struk pembayaran parkir digital yang modern dan rapi."""

    def __init__(self, parent, theme, kendaraan, jam, tarif, naik=None):
        super().__init__(parent)
        self.title("Struk Parkir Digital")
        self.configure(bg=theme["bg"])
        self.resizable(False, False)
        self.transient(parent)
        self.grab_set()

        card = tk.Frame(
            self,
            bg=theme["card"],
            highlightbackground=theme["border"],
            highlightthickness=1,
            padx=24,
            pady=20,
        )
        card.pack(padx=16, pady=16, fill="both", expand=True)

        # Header badge
        accent = badge_color(theme, kendaraan.JENIS)
        tk.Label(
            card,
            text="  STRUK PEMBAYARAN PARKIR  ",
            bg=theme["success_soft"],
            fg=theme["success"],
            font=(FONT_FAMILY, 9, "bold"),
            padx=8,
            pady=4,
        ).pack(pady=(0, 8))

        tk.Label(
            card,
            text=kendaraan.plat,
            bg=theme["card"],
            fg=theme["text"],
            font=(MONO_FONT, 20, "bold"),
        ).pack()

        tk.Label(
            card,
            text=f"Kendaraan {kendaraan.JENIS}",
            bg=theme["card"],
            fg=accent,
            font=(FONT_FAMILY, 10, "bold"),
        ).pack(pady=(2, 12))

        tk.Frame(card, bg=theme["border"], height=1).pack(fill="x", pady=6)

        detail_frame = tk.Frame(card, bg=theme["card"])
        detail_frame.pack(fill="x", pady=6)

        baris = [
            ("Jam Masuk", kendaraan.jam_masuk.strftime(FORMAT_JAM)),
            ("Durasi Parkir", f"{jam} jam"),
            ("Status", "Lunas / Keluar"),
        ]
        for idx, (label, val) in enumerate(baris):
            tk.Label(
                detail_frame, text=label, bg=theme["card"], fg=theme["text_sub"],
                font=(FONT_FAMILY, 10),
            ).grid(row=idx, column=0, sticky="w", pady=3)
            tk.Label(
                detail_frame, text=val, bg=theme["card"], fg=theme["text"],
                font=(FONT_FAMILY, 10, "bold"),
            ).grid(row=idx, column=1, sticky="e", pady=3)
        detail_frame.columnconfigure(0, weight=1)
        detail_frame.columnconfigure(1, weight=1)

        tk.Frame(card, bg=theme["border"], height=1).pack(fill="x", pady=8)

        total_box = tk.Frame(card, bg=theme["card_alt"], padx=14, pady=10)
        total_box.pack(fill="x", pady=4)
        tk.Label(
            total_box, text="Total Bayar", bg=theme["card_alt"],
            fg=theme["text_sub"], font=(FONT_FAMILY, 9),
        ).pack(side="left")
        tk.Label(
            total_box, text=format_rupiah(tarif), bg=theme["card_alt"],
            fg=theme["success"], font=(FONT_FAMILY, 15, "bold"),
        ).pack(side="right")

        if naik is not None:
            info_naik = tk.Frame(card, bg=theme["warning_soft"], padx=12, pady=8)
            info_naik.pack(fill="x", pady=(10, 0))
            tk.Label(
                info_naik,
                text=f"Antrean Naik: {naik.plat} ({naik.JENIS}) -> Slot A{naik.slot}",
                bg=theme["warning_soft"],
                fg=theme["warning"],
                font=(FONT_FAMILY, 9, "bold"),
            ).pack()

        btn = ModernButton(
            card,
            text="Selesai & Tutup",
            command=self.destroy,
            bg_color=theme["primary"],
            hover_color=theme["primary_hover"],
            parent_bg=theme["card"],
            height=38,
            width=260,
        )
        btn.pack(pady=(16, 0), fill="x")

        self.bind("<Return>", lambda _e: self.destroy())
        self.bind("<Escape>", lambda _e: self.destroy())
        self._center(parent)

    def _center(self, parent):
        self.update_idletasks()
        px = parent.winfo_rootx() + parent.winfo_width() // 2
        py = parent.winfo_rooty() + parent.winfo_height() // 2
        w, h = self.winfo_width(), self.winfo_height()
        self.geometry(f"+{max(20, px - w // 2)}+{max(20, py - h // 2)}")
