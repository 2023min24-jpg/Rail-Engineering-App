"""
Module 5: Fleet Sizing
"""

import customtkinter as ctk
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

import theme
from widgets.input_row import InputRow
from widgets.result_panel import ResultPanel
from widgets.tabbed_module import TabbedModule
from calculations import fleet_sizing


class FleetSizingModule(TabbedModule):
    """Fleet Sizing module UI"""

    def __init__(self, parent, on_calculate=None, **kwargs):
        self.on_calculate = on_calculate
        self.inputs = {}
        super().__init__(parent, title_text="FLEET SIZING", **kwargs)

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
            ("Locomotive weight", "tons", "80"),
            ("Adhesion factor", "", "0.30"),
            ("Rolling resistance", "lb/ton", "20"),
            ("Grade", "%", "1"),
            ("Acceleration rate", "mphps", "0.15"),
            ("Car capacity", "tons", "30"),
            ("Car tare weight", "tons", "10"),
            ("Number of cars per trip", "", "12"),
            ("Average trip speed", "mph", "12"),
            ("Turnaround delay per trip", "min", "20"),
            ("Trip distance", "ft", "8000"),
            ("Shift tonnage", "tons", "1200"),
            ("Operating hours per shift", "hr", "8"),
        ]:
            row = InputRow(self.input_scroll, label, unit, default)
            row.grid(row=row_idx, column=0, sticky="ew", pady=5)
            self.inputs[label.lower().replace(" ", "_")] = row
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

        self.result_panel = ResultPanel(self.output_scroll, height=140)
        self.result_panel.grid(row=0, column=0, sticky="ew", pady=(0, 10))

        self.fig, self.ax = plt.subplots(figsize=(6, 3.2), dpi=100)
        self._setup_matplotlib()
        self.canvas = FigureCanvasTkAgg(self.fig, self.analysis_scroll)
        self.canvas.get_tk_widget().grid(row=0, column=0, sticky="nsew")

        self.show_failure_header("Failures & Suggestions")
        self.add_failure_message("Calculate to review fleet sizing status and recommendations.", "info")

    def _setup_matplotlib(self):
        theme.apply_mpl_style()
        theme.style_axes(self.ax)

    def calculate(self):
        try:
            for inp in self.inputs.values():
                inp.set_error(False)

            loco_weight = self.inputs["locomotive_weight"].get_float()
            adhesion_factor = self.inputs["adhesion_factor"].get_float()
            rolling_resistance = self.inputs["rolling_resistance"].get_float()
            grade = self.inputs["grade"].get_float()
            accel_rate = self.inputs["acceleration_rate"].get_float()
            car_capacity = self.inputs["car_capacity"].get_float()
            car_tare = self.inputs["car_tare_weight"].get_float()
            cars_per_trip = self.inputs["number_of_cars_per_trip"].get_float()
            avg_speed = self.inputs["average_trip_speed"].get_float()
            turnaround_delay = self.inputs["turnaround_delay_per_trip"].get_float()
            trip_distance = self.inputs["trip_distance"].get_float()
            shift_tonnage = self.inputs["shift_tonnage"].get_float()
            operating_hours = self.inputs["operating_hours_per_shift"].get_float()

            result = fleet_sizing(
                loco_weight,
                adhesion_factor,
                rolling_resistance,
                grade,
                accel_rate,
                car_capacity,
                car_tare,
                cars_per_trip,
                avg_speed,
                turnaround_delay,
                trip_distance,
                shift_tonnage,
                operating_hours,
            )

            self.result_panel.clear()
            self.result_panel.add_header("FLEET SIZING RESULTS")
            self.result_panel.add_divider()
            self.result_panel.add_result("Available TE", f"{result['available_te']:,.0f}", "lb", pass_fail=result['pass_fail'])
            self.result_panel.add_result("Required TE", f"{result['required_te']:,.0f}", "lb")
            self.result_panel.add_result("Status", result['pass_fail'], pass_fail=result['pass_fail'])
            self.result_panel.add_divider()
            self.result_panel.add_result("Payload per trip", f"{result['payload_per_trip']:,.1f}", "tons")
            self.result_panel.add_result("Round trip time", f"{result['round_trip_time']:.2f}", "min")
            self.result_panel.add_result("Trips per shift", f"{result['trips_per_shift']:.2f}", "trips")
            self.result_panel.add_result("Tons per loco/shift", f"{result['tons_per_loco_per_shift']:.1f}", "tons")
            self.result_panel.add_result("Locos needed", f"{result['locos_needed']}")

            self._draw_chart(result)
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

        if result['pass_fail'] != "PASS":
            self.add_failure_message(
                "Available tractive effort is insufficient for the desired payload. Reduce train weight or increase locomotive capability.",
                "warning",
            )
        else:
            self.add_failure_message("Fleet sizing meets the required tonnage for the shift.", "ok")

        if result['trips_per_shift'] < 1:
            self.add_failure_message(
                "Expected trips per shift are below 1. Review turnaround time, speed, and trip distance.",
                "warning",
            )
        else:
            self.add_failure_message("Operational trip frequency is viable for the planned shift.", "ok")

        if result['locos_needed'] > 5:
            self.add_failure_message(
                "Required locomotive count is high. Consider optimizing train size or increasing individual locomotive capacity.",
                "warning",
            )

    def get_inputs(self):
        return {key: inp.get_value() for key, inp in self.inputs.items()}

    def set_inputs(self, data):
        for key, inp in self.inputs.items():
            if key in data:
                inp.set_value(data[key])

    def _draw_chart(self, result):
        self.ax.clear()
        theme.style_axes(self.ax)

        categories = ["Tons per loco", "Shift tonnage"]
        values = [result["tons_per_loco_per_shift"], float(self.inputs["shift_tonnage"].get_value())]
        colors = [theme.ACCENT_PRIMARY, theme.ACCENT_SECONDARY]

        bars = self.ax.bar(categories, values, color=colors, edgecolor=theme.BG_BORDER, linewidth=1.5)

        for bar, val in zip(bars, values):
            self.ax.text(
                bar.get_x() + bar.get_width() / 2,
                val + max(values) * 0.02,
                f"{val:,.1f}",
                ha="center",
                va="bottom",
                fontsize=11,
                color=theme.TEXT_PRIMARY,
                weight="bold",
            )

        self.ax.set_title("Fleet Capacity vs Shift Requirement", color=theme.TEXT_SECTION, fontsize=12)
        self.ax.set_ylabel("Tonnage", color=theme.TEXT_PRIMARY)
        self.ax.set_ylim(0, max(values) * 1.2 if max(values) > 0 else 1)
        self.ax.spines["top"].set_visible(False)
        self.ax.spines["right"].set_visible(False)
        self.ax.spines["left"].set_color(theme.BG_BORDER)
        self.ax.spines["bottom"].set_color(theme.BG_BORDER)
        self.ax.tick_params(colors=theme.TEXT_LABEL)

        self.ax.text(
            0.5,
            0.95,
            f"Locomotives required: {result['locos_needed']}",
            transform=self.ax.transAxes,
            ha="center",
            va="top",
            color=theme.TEXT_SUCCESS if result['pass_fail'] == "PASS" else theme.TEXT_ERROR,
            fontsize=11,
            fontweight="bold",
        )

        self.canvas.draw()
