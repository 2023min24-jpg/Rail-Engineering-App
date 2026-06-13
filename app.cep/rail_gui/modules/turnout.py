"""
Module 1: Turnout Design (EQ 8.1 – 8.8)
"""

import customtkinter as ctk
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import numpy as np

import theme
from widgets.input_row import InputRow
from widgets.result_panel import ResultPanel
from widgets.tabbed_module import TabbedModule
from calculations import turnout_design


class TurnoutModule(TabbedModule):
    """Turnout Design module UI"""

    def __init__(self, parent, on_calculate=None, **kwargs):
        self.on_calculate = on_calculate
        self.inputs = {}
        self.cast_frog_var = ctk.BooleanVar(value=False)
        super().__init__(parent, title_text="TURNOUT DESIGN", **kwargs)

    def build_tabs(self, title_text):
        title = ctk.CTkLabel(
            self.input_scroll,
            text=title_text,
            text_color=theme.TEXT_SECTION,
            font=theme.FONT_HEADER,
        )
        title.grid(row=0, column=0, sticky="w", pady=(0, 10))

        fields_config = [
            ("A – Actual frog-point to toe", "in", "1.5"),
            ("B – Frog point thickness", "in", "0.75"),
            ("N – Frog number", "", "6"),
            ("G – Gage", "in", "56.5"),
            ("H – Heel spread of switch", "in", "4.75"),
            ("L – Length of switch", "in", "18.0"),
            ("P – Thickness of switch point", "in", "0.625"),
        ]

        self.inputs = {}
        row_idx = 1
        for label, unit, default in fields_config:
            row = InputRow(self.input_scroll, label, unit, default)
            row.grid(row=row_idx, column=0, sticky="ew", pady=5)
            key = label.split(" – ")[0]
            self.inputs[key] = row
            row_idx += 1

        cast_frame = ctk.CTkFrame(self.input_scroll, fg_color="transparent")
        cast_frame.grid(row=row_idx, column=0, sticky="ew", pady=10)
        row_idx += 1

        cast_check = ctk.CTkCheckBox(
            cast_frame,
            text="Cast frog adjustment (+10 in)",
            variable=self.cast_frog_var,
            text_color=theme.TEXT_LABEL,
            fg_color=theme.ACCENT_PRIMARY,
            checkmark_color=theme.BG_MAIN,
        )
        cast_check.pack(side="left")

        calc_btn = ctk.CTkButton(
            self.input_scroll,
            text="CALCULATE",
            command=self.calculate,
            **theme.BUTTON_STYLE,
            height=theme.BUTTON_HEIGHT,
            font=theme.FONT_HEADER,
        )
        calc_btn.grid(row=row_idx, column=0, sticky="ew", pady=15)

        self.result_panel = ResultPanel(self.output_scroll, height=120)
        self.result_panel.grid(row=0, column=0, sticky="ew", pady=(0, 10))

        self.fig, self.ax = plt.subplots(figsize=(6, 3), dpi=100)
        self._setup_matplotlib()
        self.canvas = FigureCanvasTkAgg(self.fig, self.analysis_scroll)
        self.canvas.get_tk_widget().grid(row=0, column=0, sticky="nsew")

        self.show_failure_header("Failures & Suggestions")
        self.add_failure_message("Calculate to see engineering warnings and suggestions.", "info")

    def _setup_matplotlib(self):
        """Configure matplotlib figure styling"""
        theme.apply_mpl_style()
        theme.style_axes(self.ax)

    def calculate(self):
        """Perform turnout design calculation"""
        try:
            for inp in self.inputs.values():
                inp.set_error(False)

            A = self.inputs["A"].get_float()
            B = self.inputs["B"].get_float()
            N = self.inputs["N"].get_float()
            G = self.inputs["G"].get_float()
            H = self.inputs["H"].get_float()
            L = self.inputs["L"].get_float()
            P = self.inputs["P"].get_float()
            cast_frog = self.cast_frog_var.get()

            result = turnout_design(A, B, N, G, H, L, P, cast_frog)

            self.result_panel.clear()
            self.result_panel.add_header("TURNOUT GEOMETRY RESULTS")
            self.result_panel.add_divider()
            self.result_panel.add_result("Switch angle", f"{result['S_deg']:.4f}", "°")
            self.result_panel.add_result("Frog angle", f"{result['F_deg']:.4f}", "°")
            self.result_panel.add_result("Theoretical toe distance", f"{result['E']:.3f}", "in")
            self.result_panel.add_result("Theoretical lead", f"{result['X']:.3f}", "in")
            self.result_panel.add_result("Actual lead", f"{result['Y']:.3f}", "in")
            self.result_panel.add_result("Radius of closure", f"{result['R']:.3f}", "in")
            self.result_panel.add_result("Straight closure rail", f"{result['D']:.3f}", "in")
            self.result_panel.add_result("Curved closure rail", f"{result['C']:.3f}", "in")
            self.result_panel.add_result("Middle ordinate", f"{result['MO']:.3f}", "in")

            self._draw_turnout_schematic(result, N, G, H, L, P)
            self._populate_failures(result)

            if self.on_calculate:
                self.on_calculate()

        except ValueError as e:
            self.result_panel.clear()
            self.result_panel.add_line(f"Error: {e}", "fail")
            self.clear_failures()
            self.add_failure_message(str(e), "warning")

    def _populate_failures(self, result):
        self.clear_failures()
        self.show_failure_header("Engineering warnings and recommendations")

        if result['N'] < 4 or result['N'] > 12:
            self.add_failure_message(
                "Selected frog number is outside typical range. Verify the turnout configuration.",
                "warning",
            )
        else:
            self.add_failure_message("Frog number is within a standard design range.", "ok")

        if self.cast_frog_var.get():
            self.add_failure_message(
                "Cast frog adjustment is enabled. Check the clearance and installation details.",
                "info",
            )

        if result['X'] <= 0 or result['Y'] <= 0:
            self.add_failure_message(
                "Calculated lead values are low. Review the input dimensions for consistency.",
                "warning",
            )
        else:
            self.add_failure_message("Turnout geometry is within expected range.", "ok")

    def _draw_turnout_schematic(self, result, N, G, H, L, P):
        """Draw simplified 2D turnout schematic"""
        self.ax.clear()
        theme.style_axes(self.ax)

        S_rad = result["S_rad"]
        F_rad = result["F_rad"]
        X = result["X"]
        Y = result["Y"]
        R = result["R"]

        self.ax.plot([0, X], [0, 0], color=theme.ACCENT_PRIMARY, linewidth=2.5, label="Stock rail")

        switch_x = np.linspace(0, L * np.cos(S_rad), 50)
        switch_y = switch_x * np.tan(S_rad)
        self.ax.plot(switch_x, switch_y, color=theme.ACCENT_PRIMARY, linewidth=2.5, linestyle="--", label="Switch rail")

        theta_arc = np.linspace(S_rad - F_rad / 2, S_rad + F_rad / 2, 30)
        closure_x = X + R * np.sin(theta_arc)
        closure_y = -R * np.cos(theta_arc) + R
        self.ax.plot(closure_x, closure_y, color=theme.ACCENT_SECONDARY, linewidth=2.5, label="Closure rail")

        frog_x = X + Y * np.cos(F_rad)
        self.ax.plot(frog_x, 0, "o", color=theme.TEXT_ERROR, markersize=8, label="Frog point")

        self.ax.text(X / 2, -0.5, f"X={X:.1f}\"", ha="center", fontsize=10, color=theme.TEXT_LABEL)
        self.ax.text(L * np.cos(S_rad) / 2, L * np.sin(S_rad) / 2 + 0.3, f"L={L:.1f}\"",
                    ha="center", fontsize=10, color=theme.TEXT_LABEL)

        self.ax.set_xlabel("Distance (in)", color=theme.TEXT_PRIMARY)
        self.ax.set_ylabel("Offset (in)", color=theme.TEXT_PRIMARY)
        self.ax.set_title("Turnout Schematic (Top View)", color=theme.TEXT_SECTION, fontweight="bold")
        self.ax.grid(True, alpha=0.2, color=theme.BG_BORDER)
        self.ax.legend(loc="best", facecolor=theme.BG_PANEL, edgecolor=theme.BG_BORDER)

        self.canvas.draw()

    def get_inputs(self):
        """Return current input values as a dictionary"""
        return {
            "A": self.inputs["A"].get_value(),
            "B": self.inputs["B"].get_value(),
            "N": self.inputs["N"].get_value(),
            "G": self.inputs["G"].get_value(),
            "H": self.inputs["H"].get_value(),
            "L": self.inputs["L"].get_value(),
            "P": self.inputs["P"].get_value(),
            "cast_frog": self.cast_frog_var.get(),
        }

    def set_inputs(self, data):
        """Set input values from a dictionary"""
        if "A" in data:
            self.inputs["A"].set_value(data["A"])
        if "B" in data:
            self.inputs["B"].set_value(data["B"])
        if "N" in data:
            self.inputs["N"].set_value(data["N"])
        if "G" in data:
            self.inputs["G"].set_value(data["G"])
        if "H" in data:
            self.inputs["H"].set_value(data["H"])
        if "L" in data:
            self.inputs["L"].set_value(data["L"])
        if "P" in data:
            self.inputs["P"].set_value(data["P"])
        if "cast_frog" in data:
            self.cast_frog_var.set(data["cast_frog"])

