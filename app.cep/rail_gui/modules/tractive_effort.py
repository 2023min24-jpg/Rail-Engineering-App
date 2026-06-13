"""
Module 2: Locomotive Tractive Effort (EQ 8.9 – 8.13)
"""

import customtkinter as ctk
import tkinter as tk
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import numpy as np

import theme
from widgets.input_row import InputRow
from widgets.result_panel import ResultPanel
from widgets.tabbed_module import TabbedModule
from calculations import locomotive_tractive_effort, ADHESION_TABLE


class TractiveEffortModule(TabbedModule):
    """Locomotive Tractive Effort module UI"""

    def __init__(self, parent, on_calculate=None, **kwargs):
        self.on_calculate = on_calculate
        self.inputs = {}
        self.grade_favor_var = ctk.StringVar(value="against")
        self.adhesion_combo = None
        super().__init__(parent, title_text="TRACTIVE EFFORT", **kwargs)

    def build_tabs(self, title_text):
        title = ctk.CTkLabel(
            self.input_scroll,
            text=title_text,
            text_color=theme.TEXT_SECTION,
            font=theme.FONT_HEADER,
        )
        title.grid(row=0, column=0, sticky="w", pady=(0, 10))

        self.inputs = {}
        row_idx = 1

        loco_label = ctk.CTkLabel(self.input_scroll, text="LOCOMOTIVE", text_color=theme.TEXT_SECTION,
                                   font=theme.FONT_LABEL_BOLD)
        loco_label.grid(row=row_idx, column=0, sticky="w", pady=(0, 5))
        row_idx += 1

        row = InputRow(self.input_scroll, "Weight", "tons", "15")
        row.grid(row=row_idx, column=0, sticky="ew", pady=5)
        self.inputs["WL"] = row
        row_idx += 1

        row = InputRow(self.input_scroll, "Rolling resistance", "lb/ton", "20")
        row.grid(row=row_idx, column=0, sticky="ew", pady=5)
        self.inputs["FL"] = row
        row_idx += 1

        train_label = ctk.CTkLabel(self.input_scroll, text="TRAIN (excluding loco)", text_color=theme.TEXT_SECTION,
                                   font=theme.FONT_LABEL_BOLD)
        train_label.grid(row=row_idx, column=0, sticky="w", pady=(15, 5))
        row_idx += 1

        row = InputRow(self.input_scroll, "Weight", "tons", "80")
        row.grid(row=row_idx, column=0, sticky="ew", pady=5)
        self.inputs["WT"] = row
        row_idx += 1

        row = InputRow(self.input_scroll, "Rolling resistance", "lb/ton", "20")
        row.grid(row=row_idx, column=0, sticky="ew", pady=5)
        self.inputs["FT"] = row
        row_idx += 1

        grade_label = ctk.CTkLabel(self.input_scroll, text="TRACK CONDITIONS", text_color=theme.TEXT_SECTION,
                                   font=theme.FONT_LABEL_BOLD)
        grade_label.grid(row=row_idx, column=0, sticky="w", pady=(15, 5))
        row_idx += 1

        row = InputRow(self.input_scroll, "Grade", "%", "0")
        row.grid(row=row_idx, column=0, sticky="ew", pady=5)
        self.inputs["grade"] = row
        row_idx += 1

        grade_favor_frame = ctk.CTkFrame(self.input_scroll, fg_color="transparent")
        grade_favor_frame.grid(row=row_idx, column=0, sticky="w", pady=10)
        row_idx += 1

        rb1 = ctk.CTkRadioButton(grade_favor_frame, text="Against loads (uphill)",
                                 variable=self.grade_favor_var, value="against",
                                 text_color=theme.TEXT_LABEL)
        rb1.pack(side="left", padx=5)
        rb2 = ctk.CTkRadioButton(grade_favor_frame, text="In favor (downhill)",
                                 variable=self.grade_favor_var, value="favor",
                                 text_color=theme.TEXT_LABEL)
        rb2.pack(side="left", padx=5)

        row = InputRow(self.input_scroll, "Acceleration/deceleration", "mphps", "0.15")
        row.grid(row=row_idx, column=0, sticky="ew", pady=5)
        self.inputs["accel"] = row
        row_idx += 1

        adhesion_label = ctk.CTkLabel(self.input_scroll, text="ADHESION", text_color=theme.TEXT_SECTION,
                                      font=theme.FONT_LABEL_BOLD)
        adhesion_label.grid(row=row_idx, column=0, sticky="w", pady=(15, 5))
        row_idx += 1

        adhesion_options = [f"{k}: {ADHESION_TABLE[k][0]}" for k in sorted(ADHESION_TABLE.keys())]
        self.adhesion_combo = ctk.CTkComboBox(
            self.input_scroll,
            values=adhesion_options,
            state="readonly",
            fg_color=theme.BG_INPUT,
            text_color=theme.TEXT_PRIMARY,
            button_color=theme.ACCENT_PRIMARY,
            dropdown_fg_color=theme.BG_PANEL,
            dropdown_text_color=theme.TEXT_PRIMARY,
        )
        self.adhesion_combo.set(adhesion_options[0])
        self.adhesion_combo.grid(row=row_idx, column=0, sticky="ew", pady=5)
        row_idx += 1

        hp_label = ctk.CTkLabel(self.input_scroll, text="HORSEPOWER CALCULATION (optional)", text_color=theme.TEXT_SECTION,
                                 font=theme.FONT_LABEL_BOLD)
        hp_label.grid(row=row_idx, column=0, sticky="w", pady=(15, 5))
        row_idx += 1

        row = InputRow(self.input_scroll, "Velocity (leave blank to skip)", "mph", "")
        row.grid(row=row_idx, column=0, sticky="ew", pady=5)
        self.inputs["velocity"] = row
        row_idx += 1

        row = InputRow(self.input_scroll, "Transmission efficiency", "", "0.85")
        row.grid(row=row_idx, column=0, sticky="ew", pady=5)
        self.inputs["eff"] = row
        row_idx += 1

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
        self.add_failure_message("Calculate to see engineering checks, warnings, and suggestions.", "info")

    def _setup_matplotlib(self):
        """Configure matplotlib figure styling"""
        theme.apply_mpl_style()
        theme.style_axes(self.ax)

    def calculate(self):
        """Perform tractive effort calculation"""
        try:
            for inp in self.inputs.values():
                inp.set_error(False)

            WL = self.inputs["WL"].get_float()
            FL = self.inputs["FL"].get_float()
            WT = self.inputs["WT"].get_float()
            FT = self.inputs["FT"].get_float()
            grade = self.inputs["grade"].get_float()
            accel = self.inputs["accel"].get_float()
            grade_favor = self.grade_favor_var.get() == "favor"

            adhesion_idx = int(self.adhesion_combo.get().split(":")[0])
            adhesion = ADHESION_TABLE[adhesion_idx][1]

            velocity = None
            if self.inputs["velocity"].get_value():
                velocity = self.inputs["velocity"].get_float()

            eff = self.inputs["eff"].get_float() if self.inputs["eff"].get_value() else 0.85

            result = locomotive_tractive_effort(WL, FL, WT, FT, grade, accel, adhesion, grade_favor, velocity, eff)

            self.result_panel.clear()
            self.result_panel.add_header("TRACTIVE EFFORT RESULTS")
            self.result_panel.add_divider()
            self.result_panel.add_result("Available TE", f"{result['available_te']:,.0f}", "lb")
            self.result_panel.add_result("Required TE", f"{result['required_te']:,.0f}", "lb")
            self.result_panel.add_result("Excess/Deficit", f"{result['te_excess']:,.0f}", "lb")
            self.result_panel.add_result("Status", result['pass_fail'], pass_fail=result['pass_fail'])

            if result["horsepower"]:
                self.result_panel.add_divider()
                self.result_panel.add_result("Horsepower", f"{result['horsepower']:.2f}", "HP")

            self._draw_te_chart(result["available_te"], result["required_te"])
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

        if result['available_te'] < result['required_te']:
            self.add_failure_message(
                "Available tractive effort is less than required. Reduce train weight or add locomotives.",
                "warning",
            )
        else:
            self.add_failure_message(
                "Tractive effort capacity is sufficient for the current load and grade.",
                "ok",
            )

        grade = self.inputs['grade'].get_float()
        if grade > 3.0:
            self.add_failure_message(
                "Grade above 3% is steep for heavy trains. Consider helpers or easing the route.",
                "warning",
            )
        else:
            self.add_failure_message("Grade is within acceptable operating range.", "ok")

        adhesion = ADHESION_TABLE[int(self.adhesion_combo.get().split(":")[0])][1]
        if adhesion < 0.25:
            self.add_failure_message(
                "Adhesion factor is low. Wet rails or poor wheel conditions may reduce traction.",
                "warning",
            )
        else:
            self.add_failure_message("Adhesion is within a reasonable range.", "ok")

        if self.inputs['accel'].get_float() > 0.3:
            self.add_failure_message(
                "Acceleration above 0.3 mph/s may be aggressive for loaded freight.",
                "warning",
            )

    def _draw_te_chart(self, available, required):
        """Draw bar chart comparing available vs required TE"""
        self.ax.clear()
        theme.style_axes(self.ax)

        categories = ["Available", "Required"]
        values = [available, required]
        colors = [theme.ACCENT_PRIMARY, theme.ACCENT_SECONDARY]

        bars = self.ax.bar(categories, values, color=colors, edgecolor=theme.BG_BORDER, linewidth=1.5)

        for bar, val in zip(bars, values):
            height = bar.get_height()
            self.ax.text(bar.get_x() + bar.get_width() / 2., height,
                        f'{val:,.0f} lb',
                        ha='center', va='bottom', fontsize=11, color=theme.TEXT_PRIMARY, weight='bold')

        self.ax.set_title('Available vs Required Tractive Effort', color=theme.TEXT_SECTION, fontsize=12)
        self.ax.set_ylabel('TE (lb)', color=theme.TEXT_PRIMARY)
        self.ax.set_ylim(0, max(values) * 1.15 if max(values) > 0 else 1)
        self.ax.spines['top'].set_visible(False)
        self.ax.spines['right'].set_visible(False)
        self.ax.tick_params(colors=theme.TEXT_LABEL)
        self.ax.grid(True, alpha=0.2, color=theme.BG_BORDER)

        self.canvas.draw()

    def get_inputs(self):
        """Return current input values as a dictionary"""
        adhesion_key = None
        if self.adhesion_combo:
            combo_text = self.adhesion_combo.get()
            for key in sorted(ADHESION_TABLE.keys()):
                if f"{key}: {ADHESION_TABLE[key][0]}" == combo_text:
                    adhesion_key = key
                    break

        return {
            "WL": self.inputs["WL"].get_value(),
            "FL": self.inputs["FL"].get_value(),
            "WT": self.inputs["WT"].get_value(),
            "FT": self.inputs["FT"].get_value(),
            "grade": self.inputs["grade"].get_value(),
            "grade_favor": self.grade_favor_var.get(),
            "accel": self.inputs["accel"].get_value(),
            "adhesion": adhesion_key,
            "hp_check": self.inputs.get("hp_check", ctk.BooleanVar()).get() if "hp_check" in self.inputs else False,
            "hp_required": self.inputs.get("hp_required", "").get_value() if "hp_required" in self.inputs else "",
        }

    def set_inputs(self, data):
        """Set input values from a dictionary"""
        if "WL" in data:
            self.inputs["WL"].set_value(data["WL"])
        if "FL" in data:
            self.inputs["FL"].set_value(data["FL"])
        if "WT" in data:
            self.inputs["WT"].set_value(data["WT"])
        if "FT" in data:
            self.inputs["FT"].set_value(data["FT"])
        if "grade" in data:
            self.inputs["grade"].set_value(data["grade"])
        if "grade_favor" in data:
            self.grade_favor_var.set(data["grade_favor"])
        if "accel" in data:
            self.inputs["accel"].set_value(data["accel"])
        if "adhesion" in data and self.adhesion_combo:
            adhesion_key = data["adhesion"]
            if adhesion_key in ADHESION_TABLE:
                combo_text = f"{adhesion_key}: {ADHESION_TABLE[adhesion_key][0]}"
                self.adhesion_combo.set(combo_text)
        if "hp_required" in data and "hp_required" in self.inputs:
            self.inputs["hp_required"].set_value(data["hp_required"])

