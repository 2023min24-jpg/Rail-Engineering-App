"""
Module 7: Maximum Grade Analysis
"""

import customtkinter as ctk
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

import theme
from widgets.input_row import InputRow
from widgets.result_panel import ResultPanel
from widgets.tabbed_module import TabbedModule
from calculations import max_grade_analysis


class MaxGradeModule(TabbedModule):
    """Maximum grade analysis module UI."""

    def __init__(self, parent, on_calculate=None, **kwargs):
        self.on_calculate = on_calculate
        self.inputs = {}
        self.mode_var = ctk.StringVar(value="A")
        super().__init__(parent, title_text="MAXIMUM GRADE ANALYSIS", **kwargs)

    def build_tabs(self, title_text):
        title = ctk.CTkLabel(
            self.input_scroll,
            text=title_text,
            text_color=theme.TEXT_SECTION,
            font=theme.FONT_HEADER,
        )
        title.grid(row=0, column=0, sticky="w", pady=(0, 10))

        row_idx = 1
        for label, unit, default in [
            ("Locomotive weight WL", "tons", "80"),
            ("Train weight WT", "tons", "200"),
            ("Loco rolling resistance FL", "lb/ton", "20"),
            ("Train rolling resistance FT", "lb/ton", "20"),
            ("Adhesion factor", "", "0.30"),
        ]:
            row = InputRow(self.input_scroll, label, unit, default)
            row.grid(row=row_idx, column=0, sticky="ew", pady=5)
            self.inputs[label.lower().replace(" ", "_")] = row
            row_idx += 1

        mode_frame = ctk.CTkFrame(self.input_scroll, fg_color="transparent")
        mode_frame.grid(row=row_idx, column=0, sticky="w", pady=(10, 5))

        mode_label = ctk.CTkLabel(mode_frame, text="Mode:", text_color=theme.TEXT_SECTION,
                                  font=theme.FONT_LABEL_BOLD)
        mode_label.pack(side="left", padx=(0, 10))

        mode_a = ctk.CTkRadioButton(mode_frame, text="A: Max grade without deceleration",
                                    variable=self.mode_var, value="A",
                                    text_color=theme.TEXT_LABEL)
        mode_a.pack(side="left", padx=5)
        mode_b = ctk.CTkRadioButton(mode_frame, text="B: Max downgrade where braking is impossible",
                                    variable=self.mode_var, value="B",
                                    text_color=theme.TEXT_LABEL)
        mode_b.pack(side="left", padx=5)

        calc_btn = ctk.CTkButton(
            self.input_scroll,
            text="CALCULATE",
            command=self.calculate,
            **theme.BUTTON_STYLE,
            height=theme.BUTTON_HEIGHT,
            font=theme.FONT_HEADER,
        )
        calc_btn.grid(row=row_idx + 1, column=0, sticky="ew", pady=15)

        self.result_panel = ResultPanel(self.output_scroll, height=120)
        self.result_panel.grid(row=0, column=0, sticky="ew", pady=(0, 10))

        self.fig, self.ax = plt.subplots(figsize=(6, 3.2), dpi=100)
        self._setup_matplotlib()
        self.canvas = FigureCanvasTkAgg(self.fig, self.analysis_scroll)
        self.canvas.get_tk_widget().grid(row=0, column=0, sticky="nsew")

        self.show_failure_header("Failures & Suggestions")
        self.add_failure_message("Calculate to evaluate maximum grade capability and warnings.", "info")

    def _setup_matplotlib(self):
        theme.apply_mpl_style()
        theme.style_axes(self.ax)

    def calculate(self):
        try:
            for inp in self.inputs.values():
                inp.set_error(False)

            WL = self.inputs["locomotive_weight_wl"].get_float()
            WT = self.inputs["train_weight_wt"].get_float()
            FL = self.inputs["loco_rolling_resistance_fl"].get_float()
            FT = self.inputs["train_rolling_resistance_ft"].get_float()
            adhesion = self.inputs["adhesion_factor"].get_float()
            mode = self.mode_var.get()

            result = max_grade_analysis(WL, WT, FL, FT, adhesion, mode)

            self.result_panel.clear()
            self.result_panel.add_header("MAX GRADE ANALYSIS RESULTS")
            self.result_panel.add_divider()
            self.result_panel.add_result("Available TE", f"{result['available_te']:,.0f}", "lb")
            self.result_panel.add_result("Maximum grade", f"{result['max_grade_pct']:.3f}", "%")
            self.result_panel.add_divider()
            self.result_panel.add_line(result['interpretation'], "info")

            self._draw_chart(WL, WT, FL, FT, result)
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
        self.show_failure_header("Failures & Suggestions")

        if result['max_grade_pct'] < 0:
            self.add_failure_message(
                "Computed grade is negative. Check input consistency and adhesion assumptions.",
                "warning",
            )
        else:
            self.add_failure_message("Maximum grade calculation completed successfully.", "ok")

        if self.mode_var.get() == "B":
            self.add_failure_message(
                "Mode B assumes no braking capability on downgrade. Use only for emergency descent planning.",
                "warning",
            )
        else:
            self.add_failure_message("Mode A is appropriate for normal uphill grade analysis.", "ok")

        if result['available_te'] <= 0:
            self.add_failure_message(
                "Available tractive effort is too low for this train configuration. Inspect locomotive adhesion and resistance.",
                "warning",
            )

    def get_inputs(self):
        inputs = {key: inp.get_value() for key, inp in self.inputs.items()}
        inputs["mode"] = self.mode_var.get()
        return inputs

    def set_inputs(self, data):
        for key, inp in self.inputs.items():
            if key in data:
                inp.set_value(data[key])
        if "mode" in data:
            self.mode_var.set(data["mode"])

    def _draw_chart(self, WL, WT, FL, FT, result):
        self.ax.clear()
        theme.style_axes(self.ax)

        total_weight = WL + WT
        grade_center = result['max_grade_pct']
        grade_min = grade_center - 5.0
        grade_max = grade_center + 5.0
        grades = np.linspace(grade_min, grade_max, 200)
        required_te = WL * FL + WT * FT + 20 * total_weight * grades

        self.ax.plot(grades, required_te, color=theme.ACCENT_PRIMARY, linewidth=2)
        self.ax.axhline(result['available_te'], color=theme.ACCENT_SECONDARY, linestyle='--', linewidth=2)
        self.ax.axvline(result['max_grade_pct'], color=theme.TEXT_SUCCESS, linestyle='--', linewidth=2)
        self.ax.scatter([result['max_grade_pct']], [result['available_te']], color=theme.TEXT_SUCCESS, zorder=10)

        self.ax.set_title('Grade vs Required TE', color=theme.TEXT_SECTION, fontsize=12)
        self.ax.set_xlabel('Grade (%)', color=theme.TEXT_PRIMARY)
        self.ax.set_ylabel('Required TE (lb)', color=theme.TEXT_PRIMARY)
        self.ax.tick_params(colors=theme.TEXT_LABEL)
        self.ax.grid(True, alpha=0.2, color=theme.BG_BORDER)

        self.canvas.draw()
