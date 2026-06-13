"""
Module 6: Braking & Acceleration Distance
"""

import customtkinter as ctk
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

import theme
from widgets.input_row import InputRow
from widgets.result_panel import ResultPanel
from widgets.tabbed_module import TabbedModule
from calculations import braking_distance


class BrakingModule(TabbedModule):
    """Braking and acceleration distance module UI."""

    def __init__(self, parent, on_calculate=None, **kwargs):
        self.on_calculate = on_calculate
        self.inputs = {}
        super().__init__(parent, title_text="BRAKING & ACCELERATION DISTANCE", **kwargs)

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
            ("Number of cars", "", "10"),
            ("Weight per car", "tons", "30"),
            ("Rolling resistance", "lb/ton", "20"),
            ("Grade", "%", "1"),
            ("Initial speed", "mph", "15"),
            ("Target speed", "mph", "0"),
            ("Adhesion factor", "", "0.30"),
            ("Available stopping distance", "ft", ""),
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

        self.result_panel = ResultPanel(self.output_scroll, height=120)
        self.result_panel.grid(row=0, column=0, sticky="ew", pady=(0, 10))

        self.fig, self.ax = plt.subplots(figsize=(6, 3.2), dpi=100)
        self._setup_matplotlib()
        self.canvas = FigureCanvasTkAgg(self.fig, self.analysis_scroll)
        self.canvas.get_tk_widget().grid(row=0, column=0, sticky="nsew")

        self.show_failure_header("Failures & Suggestions")
        self.add_failure_message("Calculate to identify braking distance and safety checks.", "info")

    def _setup_matplotlib(self):
        theme.apply_mpl_style()
        theme.style_axes(self.ax)

    def calculate(self):
        try:
            for inp in self.inputs.values():
                inp.set_error(False)

            loco_weight = self.inputs["locomotive_weight"].get_float()
            num_cars = self.inputs["number_of_cars"].get_float()
            car_weight = self.inputs["weight_per_car"].get_float()
            rolling_resistance = self.inputs["rolling_resistance"].get_float()
            grade = self.inputs["grade"].get_float()
            initial_speed = self.inputs["initial_speed"].get_float()
            target_speed = self.inputs["target_speed"].get_float()
            adhesion = self.inputs["adhesion_factor"].get_float()

            available_distance = None
            if self.inputs["available_stopping_distance"].get_value():
                available_distance = self.inputs["available_stopping_distance"].get_float()

            result = braking_distance(
                loco_weight,
                num_cars,
                car_weight,
                rolling_resistance,
                grade,
                initial_speed,
                target_speed,
                adhesion,
                available_distance,
            )

            self.result_panel.clear()
            self.result_panel.add_header("BRAKING DISTANCE RESULTS")
            self.result_panel.add_divider()
            self.result_panel.add_result("Total weight", f"{result['total_weight_tons']:,.1f}", "tons")
            self.result_panel.add_result("Net braking force", f"{result['net_braking_force']:,.0f}", "lb")
            self.result_panel.add_result("Deceleration", f"{result['decel_ft_s2']:.2f}", "ft/s²")
            self.result_panel.add_result("Stopping distance", f"{result['stopping_distance_ft']:.1f}", "ft")
            self.result_panel.add_result("Time to stop", f"{result['time_to_stop_sec']:.1f}", "sec")
            if result['speed_end_mph'] is not None:
                self.result_panel.add_divider()
                self.result_panel.add_result("Speed at end", f"{result['speed_end_mph']:.2f}", "mph")
                self.result_panel.add_result("Can stop in time", "YES" if result['can_stop'] else "NO")

            self._draw_profile(result, initial_speed)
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

        if not result.get('can_stop', True):
            self.add_failure_message(
                "Train cannot stop within the available distance. Review grade, speed, and braking effort.",
                "warning",
            )
        else:
            self.add_failure_message("Calculated stopping capability is acceptable.", "ok")

        if result['decel_ft_s2'] > 2.0:
            self.add_failure_message(
                "Calculated deceleration is high. Verify adhesion and brake design for service conditions.",
                "warning",
            )
        else:
            self.add_failure_message("Deceleration is within a normal range for freight operation.", "ok")

        if result.get('available_distance_ft') is not None:
            if result['stopping_distance_ft'] > result['available_distance_ft']:
                self.add_failure_message(
                    "Stopping distance exceeds available clearance. Increase braking capacity or reduce speed.",
                    "warning",
                )
            else:
                self.add_failure_message("Stopping distance is within available clearance.", "ok")

    def get_inputs(self):
        return {key: inp.get_value() for key, inp in self.inputs.items()}

    def set_inputs(self, data):
        for key, inp in self.inputs.items():
            if key in data:
                inp.set_value(data[key])

    def _draw_profile(self, result, initial_speed):
        self.ax.clear()
        theme.style_axes(self.ax)

        v_init_fps = initial_speed * 5280 / 3600
        decel = result['decel_ft_s2']
        stop_dist = result['stopping_distance_ft']
        max_x = stop_dist
        if result.get('available_distance_ft') is not None:
            max_x = max(max_x, result['available_distance_ft'])

        distances = [x * max_x / 100.0 for x in range(101)]
        speeds = []
        for x in distances:
            remaining = max(v_init_fps**2 - 2 * decel * x, 0.0)
            speeds.append((remaining**0.5) * 3600 / 5280)

        self.ax.plot(distances, speeds, color=theme.ACCENT_PRIMARY, linewidth=2)
        self.ax.fill_between(distances, speeds, color=theme.ACCENT_PRIMARY, alpha=0.15)

        if result.get('available_distance_ft') is not None:
            self.ax.axvline(result['available_distance_ft'], color='red', linestyle='--', linewidth=2)
            self.ax.text(
                result['available_distance_ft'],
                max(speeds) * 0.9,
                'Available distance',
                color='red',
                rotation=90,
                va='top',
                ha='right',
            )

        self.ax.set_title('Speed vs Distance Profile', color=theme.TEXT_SECTION, fontsize=12)
        self.ax.set_xlabel('Distance (ft)', color=theme.TEXT_PRIMARY)
        self.ax.set_ylabel('Speed (mph)', color=theme.TEXT_PRIMARY)
        self.ax.tick_params(colors=theme.TEXT_LABEL)
        self.ax.grid(True, alpha=0.2, color=theme.BG_BORDER)
        self.canvas.draw()
