"""
Tabbed module base class for consistent input/output/analysis/failures layout.
"""

import customtkinter as ctk

import theme


class TabbedModule(ctk.CTkFrame):
    """Base frame that builds the 4-tab layout for each module."""

    def __init__(self, parent, title_text="", **kwargs):
        super().__init__(parent, fg_color="transparent", **kwargs)

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # Custom underline tab bar implementation
        container = ctk.CTkFrame(self, fg_color="transparent")
        container.grid(row=0, column=0, sticky="nsew", padx=theme.CENTER_PANEL_PAD, pady=theme.CENTER_PANEL_PAD)
        container.grid_columnconfigure(0, weight=1)

        # Module title placeholder (modules may also add titles inside input area)
        self.module_title = ctk.CTkLabel(container, text="", text_color=theme.TEXT_SECTION, font=theme.FONT_HEADER)
        self.module_title.grid(row=0, column=0, sticky="w", pady=(0, 6))

        # Tab bar
        self._tabs_bar = ctk.CTkFrame(container, fg_color="transparent")
        self._tabs_bar.grid(row=1, column=0, sticky="ew")

        self._tab_buttons = {}
        self._tab_underlines = {}
        tab_names = ["INPUT", "OUTPUT", "ANALYSIS", "FAILURES & SUGGESTIONS"]
        for name in tab_names:
            btn_container = ctk.CTkFrame(self._tabs_bar, fg_color="transparent")
            btn_container.pack(side="left", padx=8)

            btn = ctk.CTkButton(btn_container, text=name, command=lambda n=name: self._set_tab(n), fg_color="transparent",
                                hover_color=theme.BG_PANEL, text_color=theme.TEXT_LABEL, height=30, corner_radius=0,
                                font=theme.FONT_LABEL)
            btn.pack(side="top")

            underline = ctk.CTkFrame(btn_container, height=2, fg_color="transparent")
            underline.pack(side="top", fill="x", pady=(4,0))

            self._tab_buttons[name] = btn
            self._tab_underlines[name] = underline

        # Content area for tabs
        self._content_area = ctk.CTkFrame(container, fg_color="transparent")
        self._content_area.grid(row=2, column=0, sticky="nsew", pady=(8,0))
        self._content_area.grid_columnconfigure(0, weight=1)

        # Keep compatible attributes expected by modules
        self.input_scroll = self._create_scrollable_tab("Input")
        self.output_scroll = self._create_scrollable_tab("Output")
        self.analysis_scroll = self._create_scrollable_tab("Analysis")
        self.failures_scroll = self._create_scrollable_tab("Failures & Suggestions")

        self._tab_frames = {
            "INPUT": self.input_scroll,
            "OUTPUT": self.output_scroll,
            "ANALYSIS": self.analysis_scroll,
            "FAILURES & SUGGESTIONS": self.failures_scroll,
        }

        # Default active tab
        self._active_tab = "INPUT"
        self._update_tab_styles()

        if hasattr(self, "build_tabs"):
            self.build_tabs(title_text)

    def _create_scrollable_tab(self, tab_name):
        # Create a scrollable frame and parent it to the content area so modules can pack widgets as before
        scroll_frame = ctk.CTkScrollableFrame(self._content_area, fg_color="transparent")
        scroll_frame.grid(row=0, column=0, sticky="nsew", padx=15, pady=15)
        scroll_frame.grid_columnconfigure(0, weight=1)
        scroll_frame.grid_rowconfigure(0, weight=1)
        return scroll_frame

    def clear_failures(self):
        for child in self.failures_scroll.winfo_children():
            child.destroy()

    def _set_tab(self, name):
        self._active_tab = name
        # auto-switch content visibility if needed (modules write into their scroll frames)
        self._update_tab_styles()

    def refresh_theme(self):
        """Refresh chart styling for theme changes."""
        try:
            if hasattr(self, "fig") and hasattr(self, "canvas"):
                self.fig.patch.set_facecolor(theme.MPL_FIGURE_BG)
                for ax in self.fig.axes:
                    theme.style_axes(ax)
                self.canvas.draw()
        except Exception:
            pass

    def _update_tab_styles(self):
        for frame in self._tab_frames.values():
            frame.grid_remove()

        active_frame = self._tab_frames.get(self._active_tab)
        if active_frame:
            active_frame.grid()

        for name, btn in self._tab_buttons.items():
            underline = self._tab_underlines.get(name)
            if name == self._active_tab:
                try:
                    btn.configure(text_color=theme.TEXT_PRIMARY, fg_color=theme.ACCENT_PRIMARY)
                    underline.configure(fg_color=theme.ACCENT_PRIMARY)
                except Exception:
                    pass
            else:
                try:
                    btn.configure(text_color=theme.TEXT_LABEL, fg_color="transparent")
                    underline.configure(fg_color="transparent")
                except Exception:
                    pass

    def add_failure_message(self, text, severity="info"):
        badge_color = theme.TEXT_SECTION
        body_color = theme.TEXT_PRIMARY
        if severity == "warning":
            badge_color = theme.TEXT_ERROR
            body_color = theme.TEXT_ERROR
        elif severity == "ok":
            badge_color = theme.TEXT_SUCCESS
            body_color = theme.TEXT_SUCCESS

        card = ctk.CTkFrame(
            self.failures_scroll,
            fg_color=theme.BG_PANEL,
            corner_radius=10,
            border_width=1,
            border_color=theme.BG_BORDER,
        )
        card.pack(fill="x", pady=8, padx=8)

        accent = ctk.CTkFrame(card, width=6, fg_color=badge_color)
        accent.pack(side="left", fill="y")

        body = ctk.CTkFrame(card, fg_color="transparent")
        body.pack(side="left", fill="both", expand=True, padx=10, pady=10)

        label = ctk.CTkLabel(
            body,
            text=text,
            text_color=body_color,
            font=theme.FONT_LABEL,
            wraplength=720,
            justify="left",
            anchor="w",
        )
        label.pack(fill="x")

    def show_failure_header(self, text):
        header = ctk.CTkLabel(
            self.failures_scroll,
            text=text,
            text_color=theme.TEXT_SECTION,
            font=theme.FONT_HEADER,
            anchor="w",
        )
        header.pack(fill="x", pady=(0, 10), padx=8, anchor="w")
