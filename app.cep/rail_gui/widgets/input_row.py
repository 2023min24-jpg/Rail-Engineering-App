"""
Reusable input row widget
Labeled entry field with unit annotation
"""

import customtkinter as ctk
import theme


class InputRow(ctk.CTkFrame):
    """
    A labeled input row: [Label] [Entry Field] [Unit]
    Inherits from CTkFrame for easy layout management.
    """

    def __init__(self, parent, label_text, unit_text="", default_value="", **kwargs):
        super().__init__(parent, fg_color="transparent", **kwargs)

        self.label_text = label_text
        self.unit_text = unit_text
        self.entry_var = ctk.StringVar(value=default_value)
        self.error_state = False

        # Label
        self.label = ctk.CTkLabel(
            self,
            text=label_text,
            text_color=theme.TEXT_LABEL,
            font=theme.FONT_LABEL,
            anchor="w",
            width=140,
        )
        self.label.pack(side="left", padx=(0, 10), fill="x", expand=False)

        # Entry field
        self.entry = ctk.CTkEntry(
            self,
            textvariable=self.entry_var,
            width=theme.ENTRY_WIDTH,
            height=theme.ENTRY_HEIGHT,
            **theme.ENTRY_STYLE,
            font=theme.FONT_LABEL,
        )
        self.entry.pack(side="left", padx=5)

        # Focus behavior: show accent border on focus
        def _on_focus_in(event):
            try:
                self.entry.configure(border_color=theme.ACCENT_PRIMARY, border_width=2)
            except Exception:
                pass

        def _on_focus_out(event):
            try:
                self.entry.configure(border_color=self.default_border, border_width=1)
            except Exception:
                pass

        self.entry.bind("<FocusIn>", _on_focus_in)
        self.entry.bind("<FocusOut>", _on_focus_out)

        # Unit label
        if unit_text:
            self.unit = ctk.CTkLabel(
                self,
                text=unit_text,
                text_color=theme.TEXT_LABEL,
                font=theme.FONT_LABEL,
                width=50,
            )
            self.unit.pack(side="left", padx=(5, 0))

        # Error state tracking
        self.default_border = theme.BG_BORDER

    def set_error(self, is_error=True, message=""):
        """
        Set error state (red border, error tooltip)
        """
        self.error_state = is_error
        if is_error:
            self.entry.configure(border_color=theme.TEXT_ERROR, border_width=2)
        else:
            self.entry.configure(border_color=self.default_border, border_width=1)

    def get_float(self):
        """Get entry value as float, raise ValueError if invalid"""
        try:
            return float(self.entry_var.get().strip())
        except ValueError:
            self.set_error(True, "Invalid number")
            raise ValueError(f"Invalid input in {self.label_text}")

    def get_int(self):
        """Get entry value as int"""
        try:
            return int(float(self.entry_var.get().strip()))
        except ValueError:
            self.set_error(True, "Invalid integer")
            raise ValueError(f"Invalid input in {self.label_text}")

    def get_value(self):
        """Get raw string value"""
        return self.entry_var.get().strip()

    def set_value(self, value):
        """Set value"""
        self.entry_var.set(str(value))
        self.set_error(False)

    def clear(self):
        """Clear the field"""
        self.entry_var.set("")
        self.set_error(False)

    def focus(self):
        """Focus the entry field"""
        self.entry.focus()
