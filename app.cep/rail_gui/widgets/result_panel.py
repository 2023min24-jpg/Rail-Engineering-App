"""
Reusable result panel widget
Displays calculation results in a styled text box
"""

import customtkinter as ctk
import tkinter as tk
import theme


class ResultPanel(ctk.CTkFrame):
    """Card-based result panel that displays results in a 2-column grid.

    Provides the same API as the previous textbox-based ResultPanel used
    throughout the app: `clear`, `add_header`, `add_divider`, `add_result`, `add_line`.
    """

    def __init__(self, parent, height=140, **kwargs):
        super().__init__(parent, fg_color="transparent", **kwargs)

        self.grid_columnconfigure(0, weight=1)
        self.container = ctk.CTkFrame(self, fg_color=theme.CONTENT_CARD_BG)
        self.container.grid(row=0, column=0, sticky="nsew")
        self._items_frame = ctk.CTkFrame(self.container, fg_color="transparent")
        self._items_frame.pack(fill="both", expand=True, padx=8, pady=8)

        self._stack_frame = ctk.CTkFrame(self._items_frame, fg_color="transparent")
        self._stack_frame.pack(fill="x", pady=(0, 10))
        self._grid_parent = ctk.CTkFrame(self._items_frame, fg_color="transparent")
        self._grid_parent.pack(fill="both", expand=True)
        self._grid_parent.grid_columnconfigure(0, weight=1)
        self._grid_parent.grid_columnconfigure(1, weight=1)

        self._card_count = 0

    def clear(self):
        for child in self._items_frame.winfo_children():
            child.destroy()

        self._stack_frame = ctk.CTkFrame(self._items_frame, fg_color="transparent")
        self._stack_frame.pack(fill="x", pady=(0, 10))
        self._grid_parent = ctk.CTkFrame(self._items_frame, fg_color="transparent")
        self._grid_parent.pack(fill="both", expand=True)
        self._grid_parent.grid_columnconfigure(0, weight=1)
        self._grid_parent.grid_columnconfigure(1, weight=1)

        self._card_count = 0

    def add_header(self, text):
        lbl = ctk.CTkLabel(self._stack_frame, text=text, text_color=theme.TEXT_SECTION, font=theme.FONT_HEADER, anchor="w")
        lbl.pack(fill="x", pady=(0,6))

    def add_divider(self):
        sep = tk.Frame(self._stack_frame, height=1, bg=theme.BG_BORDER)
        sep.pack(fill="x", pady=6)

    def add_result(self, key, value, unit="", pass_fail=None):
        """Add a result card. pass_fail can be 'PASS'/'FAIL' or 'HIGHLIGHT'."""
        # Determine styling
        if pass_fail == "PASS":
            val_color = theme.TEXT_SUCCESS
        elif pass_fail == "FAIL":
            val_color = theme.TEXT_ERROR
        else:
            val_color = theme.ACCENT_SECONDARY

        # Highlight spanning card
        is_highlight = (str(pass_fail).upper() == "HIGHLIGHT")
        # On first add in a new calculation, clear any previous cards to avoid duplicates
        if self._card_count == 0:
            for w in self._grid_parent.winfo_children():
                w.destroy()

        # Create card inside the grid parent but use pack() for vertical stacking
        card = ctk.CTkFrame(self._grid_parent, fg_color=theme.CONTENT_CARD_BG, corner_radius=6)
        content = ctk.CTkFrame(card, fg_color="transparent")
        content.pack(fill="both", expand=True, padx=8, pady=8)

        key_lbl = ctk.CTkLabel(content, text=key, text_color=theme.TEXT_LABEL, font=theme.FONT_LABEL, anchor="w")
        key_lbl.pack(side="left", anchor="w")

        val_text = f"{value} {unit}".strip()
        val_lbl = ctk.CTkLabel(content, text=val_text, text_color=val_color, font=theme.FONT_RESULT, anchor="e")
        val_lbl.pack(side="right", anchor="e")

        # Pack all cards vertically for consistent layout (avoids grid/pack mixing)
        card.pack(fill="x", padx=6, pady=6)
        self._card_count += 1

    def add_line(self, text, tag="info"):
        color = theme.TEXT_PRIMARY
        if tag == "fail":
            color = theme.TEXT_ERROR
        elif tag == "pass":
            color = theme.TEXT_SUCCESS
        lbl = ctk.CTkLabel(self._stack_frame, text=text, text_color=color, font=theme.FONT_LABEL, anchor="w")
        lbl.pack(fill="x", pady=2)

    def scroll_to_top(self):
        pass
