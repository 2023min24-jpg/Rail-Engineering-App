"""
Module 4: Rail Weight Selection (Table 8.1)
"""

import customtkinter as ctk
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import numpy as np

import theme
from widgets.input_row import InputRow
from widgets.result_panel import ResultPanel
from widgets.tabbed_module import TabbedModule
from calculations import rail_selection, RAIL_TABLE


class RailSelectionModule(TabbedModule):
    """Rail Weight Selection module UI"""

    def __init__(self, parent, on_calculate=None, **kwargs):
        self.on_calculate = on_calculate
        self.slider_var = ctk.DoubleVar(value=15)
        self.weight_input = None
        super().__init__(parent, title_text="RAIL WEIGHT SELECTION", **kwargs)

    def build_tabs(self, title_text):
        title = ctk.CTkLabel(
            self.input_scroll,
            text=title_text,
            text_color=theme.TEXT_SECTION,
            font=theme.FONT_HEADER,
        )
        title.grid(row=0, column=0, sticky="w", pady=(0, 10))

        info_label = ctk.CTkLabel(
            self.input_scroll,
            text="Based on Table 8.1 – Bethlehem Steel Company, 1958",
            text_color=theme.TEXT_LABEL,
            font=theme.FONT_LABEL,
            wraplength=400,
        )
        info_label.grid(row=1, column=0, sticky="ew", pady=(0, 15))

        loco_label = ctk.CTkLabel(self.input_scroll, text="LOCOMOTIVE WEIGHT", text_color=theme.TEXT_SECTION,
                                  font=theme.FONT_LABEL_BOLD)
        loco_label.grid(row=2, column=0, sticky="w", pady=(0, 10))

        slider_frame = ctk.CTkFrame(self.input_scroll, fg_color="transparent")
        slider_frame.grid(row=3, column=0, sticky="ew", pady=10)
        slider_frame.grid_columnconfigure(1, weight=1)

        slider_label = ctk.CTkLabel(slider_frame, text="Weight (tons):", text_color=theme.TEXT_LABEL,
                                    font=theme.FONT_LABEL, width=100)
        slider_label.grid(row=0, column=0, padx=5, sticky="w")

        self.weight_slider = ctk.CTkSlider(
            slider_frame,
            from_=6,
            to=50,
            variable=self.slider_var,
            command=self._on_slider_change,
            fg_color=theme.BG_INPUT,
            progress_color=theme.ACCENT_PRIMARY,
            button_color=theme.ACCENT_PRIMARY,
            button_hover_color=theme.ACCENT_HOVER,
        )
        self.weight_slider.grid(row=0, column=1, padx=10, sticky="ew")

        self.weight_display = ctk.CTkLabel(slider_frame, text="15", text_color=theme.ACCENT_SECONDARY,
                                          font=theme.FONT_RESULT, width=50)
        self.weight_display.grid(row=0, column=2, padx=5, sticky="e")

        weight_row = InputRow(self.input_scroll, "Or enter directly", "tons", "15")
        weight_row.grid(row=4, column=0, sticky="ew", pady=10)
        self.weight_input = weight_row

        calc_btn = ctk.CTkButton(
            self.input_scroll,
            text="SELECT RAIL WEIGHT",
            command=self.calculate,
            **theme.BUTTON_STYLE,
            height=theme.BUTTON_HEIGHT,
            font=theme.FONT_HEADER,
        )
        calc_btn.grid(row=5, column=0, sticky="ew", pady=15)

        self.result_panel = ResultPanel(self.output_scroll, height=120)
        self.result_panel.grid(row=0, column=0, sticky="ew", pady=(0, 10))

        self.fig, self.ax = plt.subplots(figsize=(6, 3.5), dpi=100)
        self._setup_matplotlib()
        self.canvas = FigureCanvasTkAgg(self.fig, self.analysis_scroll)
        self.canvas.get_tk_widget().grid(row=0, column=0, sticky="nsew")

        self.show_failure_header("Failures & Suggestions")
        self.add_failure_message("Calculate to see rail weight warnings and selection suggestions.", "info")

    def _setup_matplotlib(self):
        theme.apply_mpl_style()
        theme.style_axes(self.ax)

    def _on_slider_change(self, value):
        self.weight_display.configure(text=f"{float(value):.0f}")
        self.weight_input.set_value(f"{float(value):.0f}")

    def calculate(self):
        try:
            try:
                loco_wt = self.weight_input.get_float()
            except ValueError:
                loco_wt = float(self.slider_var.get())

            result = rail_selection(loco_wt)

            self.result_panel.clear()
            self.result_panel.add_header("RECOMMENDED RAIL WEIGHT")
            self.result_panel.add_divider()
            self.result_panel.add_line(f"Input locomotive weight:  {loco_wt:.1f} tons", "info")
            self.result_panel.add_line(f"Nearest standard weight:  {result['selected_weight']} tons", "info")
            self.result_panel.add_divider()
            self.result_panel.add_result("4-wheel locomotive", f"{result['four_wheel_rail']}", "lb/yd")

            if result["six_wheel_rail"]:
                self.result_panel.add_result("6-wheel locomotive", f"{result['six_wheel_rail']}", "lb/yd")
            else:
                self.result_panel.add_line("6-wheel locomotive:  N/A", "info")

            self._draw_rail_table(result["table"], result["selected_weight"])
            self._populate_failures(loco_wt, result)

            if self.on_calculate:
                self.on_calculate()

        except ValueError as e:
            self.result_panel.clear()
            self.result_panel.add_line(f"Error: {e}", "fail")
            self.clear_failures()
            self.add_failure_message(str(e), "warning")

    def _populate_failures(self, loco_wt, result):
        self.clear_failures()
        self.show_failure_header("Engineering warnings and recommendations")

        if loco_wt < 10:
            self.add_failure_message(
                "Light locomotive weights may require special flange and track support considerations.",
                "warning",
            )
        else:
            self.add_failure_message("Locomotive weight is within common rail selection ranges.", "ok")

        if abs(loco_wt - result['selected_weight']) > 5:
            self.add_failure_message(
                "Nearest standard rail weight differs from locomotive weight by more than 5 tons. Verify custom wheel loading.",
                "warning",
            )
        else:
            self.add_failure_message("Selected rail weight closely matches locomotive gross weight.", "ok")

        if result['six_wheel_rail']:
            self.add_failure_message("Six-wheel locomotive rail weight is available for heavier axle loads.", "ok")
        else:
            self.add_failure_message("6-wheel locomotive recommendation is not available for this weight. Confirm application.", "info")

    def _draw_rail_table(self, table, selected_weight):
        self.ax.clear()
        theme.style_axes(self.ax)
        self.ax.axis("off")

        headers = ["Locomotive\nWeight (ton)", "4-wheel\n(lb/yd)", "6-wheel\n(lb/yd)"]
        rows = []
        colors = []

        for weight in sorted(table.keys()):
            fw, sw = table[weight]
            sw_str = str(sw) if sw else "—"
            rows.append([str(weight), str(fw), sw_str])
            if weight == selected_weight:
                colors.append([theme.ACCENT_PRIMARY, theme.ACCENT_PRIMARY, theme.ACCENT_PRIMARY])
            else:
                colors.append([theme.BG_BORDER, theme.BG_BORDER, theme.BG_BORDER])

        table_obj = self.ax.table(cellText=rows, colLabels=headers, cellLoc='center', loc='center',
                                  bbox=[0, 0, 1, 1], colWidths=[0.33, 0.33, 0.33])

        table_obj.auto_set_font_size(False)
        table_obj.set_fontsize(10)

        for i in range(3):
            cell = table_obj[(0, i)]
            cell.set_facecolor(theme.ACCENT_PRIMARY)
            cell.set_text_props(weight='bold', color=theme.TEXT_PRIMARY)
            cell.set_edgecolor(theme.BG_BORDER)
            cell.set_linewidth(1.5)

        for i, row_colors in enumerate(colors, start=1):
            for j in range(3):
                cell = table_obj[(i, j)]
                cell.set_facecolor(theme.BG_PANEL)
                cell.set_text_props(color=theme.TEXT_PRIMARY)
                cell.set_edgecolor(row_colors[j])
                cell.set_linewidth(2 if row_colors[j] == theme.ACCENT_PRIMARY else 1)

        self.ax.set_title("Rail Weight Selection Table", color=theme.TEXT_SECTION, fontweight='bold',
                         pad=20, fontsize=14)

        self.canvas.draw()

    def get_inputs(self):
        """Return current input values as a dictionary"""
        return {
            "locomotive_weight": self.weight_input.get_value(),
        }

    def set_inputs(self, data):
        """Set input values from a dictionary"""
        if "locomotive_weight" in data:
            weight_val = float(data["locomotive_weight"])
            self.weight_input.set_value(str(weight_val))
            self.slider_var.set(weight_val)
            self.weight_display.configure(text=f"{weight_val:.0f}")

