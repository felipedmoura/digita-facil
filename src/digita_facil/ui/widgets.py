"""Componentes reutilizáveis da interface."""

from __future__ import annotations

import tkinter as tk
from tkinter import ttk
from typing import Callable, Iterable, Tuple

from .theme import Palette


class Tooltip:
    """Dica que aparece ao parar o mouse sobre um widget."""

    DELAY_MS = 450

    def __init__(self, widget: tk.Widget, text: str, palette: Callable[[], Palette], font):
        self.widget = widget
        self.text = text
        self._palette = palette
        self._font = font
        self._tip = None
        self._after = None
        widget.bind("<Enter>", self._schedule, add="+")
        widget.bind("<Leave>", self._hide, add="+")
        widget.bind("<ButtonPress>", self._hide, add="+")

    def _schedule(self, _e=None):
        self._cancel()
        self._after = self.widget.after(self.DELAY_MS, self._show)

    def _cancel(self):
        if self._after:
            self.widget.after_cancel(self._after)
            self._after = None

    def _show(self):
        p = self._palette()
        x = self.widget.winfo_rootx() + 8
        y = self.widget.winfo_rooty() + self.widget.winfo_height() + 6
        self._tip = tw = tk.Toplevel(self.widget)
        tw.wm_overrideredirect(True)
        tw.attributes("-topmost", True)
        tw.configure(bg=p.border)
        tk.Label(tw, text=self.text, justify="left", wraplength=320, bg=p.surface_alt,
                 fg=p.text, font=self._font, padx=10, pady=6).pack(padx=1, pady=1)
        tw.wm_geometry(f"+{x}+{y}")

    def _hide(self, _e=None):
        self._cancel()
        if self._tip:
            self._tip.destroy()
            self._tip = None


class StatusPill(tk.Label):
    """Etiqueta arredondada (visualmente) que indica o estado atual."""

    def __init__(self, master, font, **kw):
        super().__init__(master, font=font, padx=10, pady=3, bd=0, **kw)

    def set(self, text: str, fg: str, bg: str) -> None:
        self.configure(text=text, fg=fg, bg=bg)


class Segmented(ttk.Frame):
    """Grupo de opções exclusivas no estilo "pílula" (radiobuttons)."""

    def __init__(self, master, variable: tk.StringVar, options: Iterable[Tuple[str, str]],
                 style: str = "Inner.TFrame", command: Callable[[], None] = None):
        super().__init__(master, style=style)
        self.buttons = {}
        for i, (value, label) in enumerate(options):
            b = ttk.Radiobutton(self, text=label, value=value, variable=variable,
                                style="Segment.Toolbutton", command=command, takefocus=False)
            b.grid(row=0, column=i, sticky="nsew", padx=(0 if i == 0 else 2, 0))
            self.columnconfigure(i, weight=1, uniform="seg")
            self.buttons[value] = b

    def set_state(self, enabled: bool) -> None:
        for b in self.buttons.values():
            b.state(["!disabled"] if enabled else ["disabled"])


def card(master, padding=(14, 12)) -> ttk.Frame:
    """Moldura com fundo de "cartão"; devolve o frame interno para o conteúdo."""
    outer = ttk.Frame(master, style="Card.TFrame", padding=1)
    inner = ttk.Frame(outer, style="Inner.TFrame", padding=padding)
    inner.pack(fill="both", expand=True)
    inner.outer = outer  # type: ignore[attr-defined]
    return inner
