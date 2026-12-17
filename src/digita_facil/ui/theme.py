"""Paletas (claro/escuro) e estilos ttk do aplicativo."""

from __future__ import annotations

import tkinter as tk
from dataclasses import dataclass
from tkinter import font as tkfont
from tkinter import ttk


@dataclass(frozen=True)
class Palette:
    name: str
    bg: str
    surface: str
    surface_alt: str
    border: str
    text: str
    muted: str
    accent: str
    accent_hover: str
    accent_text: str
    accent_soft: str
    success: str
    success_soft: str
    warning: str
    warning_soft: str
    danger: str
    danger_soft: str
    done_fg: str
    done_bg: str
    current_bg: str
    current_fg: str


LIGHT = Palette(
    name="light", bg="#F3F4F6", surface="#FFFFFF", surface_alt="#F9FAFB",
    border="#E2E5EA", text="#1F2328", muted="#6B7280",
    accent="#2563EB", accent_hover="#1D4ED8", accent_text="#FFFFFF", accent_soft="#DBEAFE",
    success="#15803D", success_soft="#DCFCE7", warning="#B45309", warning_soft="#FEF3C7",
    danger="#DC2626", danger_soft="#FEE2E2",
    done_fg="#15803D", done_bg="#ECFDF5", current_bg="#FCD34D", current_fg="#1F2328",
)

DARK = Palette(
    name="dark", bg="#111318", surface="#1B1E25", surface_alt="#22262E",
    border="#2E333D", text="#E6E8EB", muted="#9AA3AF",
    accent="#3B82F6", accent_hover="#60A5FA", accent_text="#FFFFFF", accent_soft="#1E3A5F",
    success="#4ADE80", success_soft="#14301F", warning="#FBBF24", warning_soft="#3A2C0B",
    danger="#F87171", danger_soft="#3B1717",
    done_fg="#4ADE80", done_bg="#12261A", current_bg="#CA8A04", current_fg="#111318",
)


def pick_font(root: tk.Misc, *candidates: str) -> str:
    available = set(tkfont.families(root))
    for name in candidates:
        if name in available:
            return name
    return "TkDefaultFont"


class Fonts:
    def __init__(self, root: tk.Misc):
        ui = pick_font(root, "Segoe UI Variable Text", "Segoe UI", "Helvetica")
        display = pick_font(root, "Segoe UI Variable Display", "Segoe UI Semibold", "Segoe UI", "Helvetica")
        emoji = pick_font(root, "Segoe UI Emoji", "Segoe UI Symbol", ui)
        self.body = (ui, 10)
        self.small = (ui, 9)
        self.bold = (ui, 10, "bold")
        self.button = (ui, 10)
        self.button_big = (ui, 11, "bold")
        self.title = (display, 16, "bold")
        self.section = (ui, 10, "bold")
        self.editor = (ui, 11)
        self.preview = (ui, 11)
        self.huge = (display, 40, "bold")
        self.stat = (display, 13, "bold")
        self.icon = (emoji, 11)


def apply_theme(root: tk.Misc, p: Palette, fonts: Fonts) -> None:
    root.configure(bg=p.bg)
    s = ttk.Style(root)
    s.theme_use("clam")

    s.configure(".", background=p.bg, foreground=p.text, font=fonts.body,
                bordercolor=p.border, lightcolor=p.bg, darkcolor=p.bg,
                troughcolor=p.border, focuscolor=p.accent, selectbackground=p.accent_soft,
                selectforeground=p.text, insertcolor=p.text)

    # Frames e rótulos
    s.configure("TFrame", background=p.bg)
    s.configure("Card.TFrame", background=p.surface, bordercolor=p.border,
                lightcolor=p.border, darkcolor=p.border, relief="solid", borderwidth=1)
    s.configure("Inner.TFrame", background=p.surface)
    s.configure("TLabel", background=p.bg, foreground=p.text)
    s.configure("Title.TLabel", font=fonts.title)
    s.configure("Muted.TLabel", foreground=p.muted, font=fonts.small)
    s.configure("Card.TLabel", background=p.surface)
    s.configure("CardMuted.TLabel", background=p.surface, foreground=p.muted, font=fonts.small)
    s.configure("Section.TLabel", background=p.surface, font=fonts.section)
    s.configure("Stat.TLabel", background=p.surface, font=fonts.stat)
    s.configure("Countdown.TLabel", background=p.surface, foreground=p.accent, font=fonts.huge)

    # Botões
    base_btn = dict(font=fonts.button, padding=(12, 6), relief="solid", borderwidth=1,
                    focusthickness=0, anchor="center")
    s.configure("TButton", background=p.surface, foreground=p.text, bordercolor=p.border,
                lightcolor=p.surface, darkcolor=p.surface, **base_btn)
    s.map("TButton",
          background=[("disabled", p.surface), ("pressed", p.border), ("active", p.surface_alt)],
          foreground=[("disabled", p.muted)],
          bordercolor=[("active", p.muted)],
          lightcolor=[("active", p.surface_alt)], darkcolor=[("active", p.surface_alt)])

    s.configure("Big.TButton", font=fonts.button_big, padding=(18, 9))

    for name, font, pad in (("Primary", fonts.button_big, (18, 9)), ("Accent", fonts.bold, (14, 7))):
        bg, hover, fg = p.accent, p.accent_hover, p.accent_text
        s.configure(f"{name}.TButton", background=bg, foreground=fg, bordercolor=bg,
                    lightcolor=bg, darkcolor=bg, **{**base_btn, "font": font, "padding": pad})
        s.map(f"{name}.TButton",
              background=[("disabled", p.border), ("pressed", hover), ("active", hover)],
              foreground=[("disabled", p.muted)],
              bordercolor=[("disabled", p.border), ("active", hover)],
              lightcolor=[("disabled", p.border), ("active", hover)],
              darkcolor=[("disabled", p.border), ("active", hover)])

    s.configure("Danger.TButton", background=p.surface, foreground=p.danger,
                bordercolor=p.border, lightcolor=p.surface, darkcolor=p.surface,
                **{**base_btn, "font": fonts.button_big, "padding": (18, 9)})
    s.map("Danger.TButton",
          background=[("disabled", p.surface), ("active", p.danger_soft)],
          foreground=[("disabled", p.muted)],
          bordercolor=[("active", p.danger)],
          lightcolor=[("active", p.danger_soft)], darkcolor=[("active", p.danger_soft)])

    s.configure("Ghost.TButton", background=p.bg, foreground=p.muted, bordercolor=p.bg,
                lightcolor=p.bg, darkcolor=p.bg, **{**base_btn, "padding": (8, 4)})
    s.map("Ghost.TButton",
          background=[("active", p.border)], foreground=[("active", p.text)],
          bordercolor=[("active", p.border)],
          lightcolor=[("active", p.border)], darkcolor=[("active", p.border)])

    s.configure("CardGhost.TButton", background=p.surface, foreground=p.muted,
                bordercolor=p.surface, lightcolor=p.surface, darkcolor=p.surface,
                **{**base_btn, "padding": (8, 4)})
    s.map("CardGhost.TButton",
          background=[("active", p.surface_alt)], foreground=[("active", p.text)],
          bordercolor=[("active", p.border)],
          lightcolor=[("active", p.surface_alt)], darkcolor=[("active", p.surface_alt)])

    # Controle segmentado (radiobuttons com cara de botão)
    s.configure("Segment.Toolbutton", background=p.surface_alt, foreground=p.text,
                bordercolor=p.border, lightcolor=p.surface_alt, darkcolor=p.surface_alt,
                padding=(14, 6), font=fonts.button, anchor="center", relief="flat",
                focusthickness=0)
    s.map("Segment.Toolbutton",
          background=[("selected", p.accent), ("active", p.border)],
          foreground=[("selected", p.accent_text)],
          bordercolor=[("selected", p.accent)],
          lightcolor=[("selected", p.accent)], darkcolor=[("selected", p.accent)])

    # Checkboxes e campos
    _checkbox_style(root, s, p)
    s.configure("TSpinbox", fieldbackground=p.surface_alt, background=p.surface,
                foreground=p.text, bordercolor=p.border, lightcolor=p.surface_alt,
                darkcolor=p.surface_alt, arrowcolor=p.muted, insertcolor=p.text, padding=(6, 3))
    s.map("TSpinbox", bordercolor=[("focus", p.accent)])

    # Progresso e rolagem
    s.configure("Horizontal.TProgressbar", troughcolor=p.border, background=p.accent,
                bordercolor=p.border, lightcolor=p.accent, darkcolor=p.accent, thickness=8)
    s.configure("Done.Horizontal.TProgressbar", troughcolor=p.border, background=p.success,
                bordercolor=p.border, lightcolor=p.success, darkcolor=p.success, thickness=8)
    s.configure("Vertical.TScrollbar", troughcolor=p.surface, background=p.border,
                bordercolor=p.surface, lightcolor=p.border, darkcolor=p.border,
                arrowcolor=p.muted, gripcount=0, arrowsize=12)
    s.map("Vertical.TScrollbar", background=[("active", p.muted)])

    root.option_add("*Menu.background", p.surface)
    root.option_add("*Menu.foreground", p.text)
    root.option_add("*Menu.activeBackground", p.accent)
    root.option_add("*Menu.activeForeground", p.accent_text)
    root.option_add("*Menu.relief", "flat")
    root.option_add("*Menu.font", fonts.body)


def _checkbox_images(root: tk.Misc, p: Palette):
    """Desenha caixas de seleção modernas (o indicador padrão do clam é datado)."""
    scale = root.winfo_fpixels("1i") / 96
    n = max(14, int(round(16 * scale)))

    def box(border: str, fill: str, check: str = None) -> tk.PhotoImage:
        img = tk.PhotoImage(master=root, width=n + 6, height=n)
        img.put(border, to=(1, 0, n - 1, n))
        img.put(border, to=(0, 1, n, n - 1))
        img.put(fill, to=(1, 1, n - 1, n - 1) if fill == border else (2, 1, n - 2, n - 1))
        if fill != border:
            img.put(fill, to=(1, 2, n - 1, n - 2))
        if check:
            pts = [(0.24, 0.52), (0.42, 0.70), (0.77, 0.30)]
            w = max(2, int(round(2 * scale)))
            for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
                steps = n * 2
                for i in range(steps + 1):
                    x = int((x0 + (x1 - x0) * i / steps) * n)
                    y = int((y0 + (y1 - y0) * i / steps) * n)
                    img.put(check, to=(x, y, min(n, x + w), min(n, y + w)))
        return img

    return (box(p.muted, p.surface), box(p.accent, p.accent, p.accent_text),
            box(p.border, p.surface_alt), box(p.border, p.border, p.muted),
            box(p.accent, p.surface))


def _checkbox_style(root: tk.Misc, s: ttk.Style, p: Palette) -> None:
    # Imagens e elemento são criados uma vez por paleta e mantidos vivos: o Tk
    # não guarda referência, e uma imagem coletada deixa o indicador em branco.
    cache = root.__dict__.setdefault("_checkbox_cache", {})
    element = f"{p.name}.Check.indicator"
    if p.name not in cache:
        off, on, off_dis, on_dis, hover = cache[p.name] = _checkbox_images(root, p)
        s.element_create(element, "image", off,
                         ("disabled", "selected", on_dis), ("disabled", off_dis),
                         ("selected", on), ("active", hover), sticky="w")
    s.layout("Card.TCheckbutton", [
        ("Checkbutton.padding", {"sticky": "nswe", "children": [
            (element, {"side": "left", "sticky": ""}),
            ("Checkbutton.label", {"side": "left", "sticky": "nswe"}),
        ]}),
    ])
    s.configure("Card.TCheckbutton", background=p.surface, foreground=p.text,
                padding=(0, 4), focusthickness=0)
    s.map("Card.TCheckbutton", background=[("active", p.surface)],
          foreground=[("disabled", p.muted)])


def style_text_widget(widget: tk.Text, p: Palette, font) -> None:
    widget.configure(bg=p.surface, fg=p.text, insertbackground=p.text,
                     selectbackground=p.accent_soft, selectforeground=p.text,
                     inactiveselectbackground=p.accent_soft,
                     relief="flat", borderwidth=0, highlightthickness=0, font=font)
