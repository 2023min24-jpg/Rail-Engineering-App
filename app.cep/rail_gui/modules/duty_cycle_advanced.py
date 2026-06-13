"""
Module 8: Advanced Duty Cycle
"""

import customtkinter as ctk
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

import theme
from widgets.input_row import InputRow
from widgets.result_panel import ResultPanel
from widgets.tabbed_module import TabbedModule
from calculations import advanced_duty_cycle


class TrackSegmentRow(ctk.CTkFrame):
    """Track profile segment row: Length | Grade | Direction"""

    def __init__(self, parent, segment_num, on_delete=None, **kwargs):
        super().__init__(parent, fg_color=theme.BG_INPUT, **kwargs)

        self.segment_num = segment_num
        self.on_delete = on_delete

        self.grid_columnconfigure(1, weight=1)
        self.grid_columnconfigure(2, weight=1)

        num_label = ctk.CTkLabel(self, text=f"#{segment_num}", text_color=theme.TEXT_LABEL,
                                  font=theme.FONT_LABEL, width=30)
        num_label.grid(row=0, column=0, padx=5, pady=5)

        length_label = ctk.CTkLabel(self, text="Length (ft):", text_color=theme.TEXT_LABEL,
                                    font=theme.FONT_LABEL, width=80)
        length_label.grid(row=0, column=1, padx=5, pady=5, sticky="w")

        self.length_var = ctk.StringVar(value="1000")
        length_entry = ctk.CTkEntry(self, textvariable=self.length_var, width=70, height=28,
                                    **theme.ENTRY_STYLE, font=theme.FONT_LABEL)
        length_entry.grid(row=0, column=2, padx=5, pady=5, sticky="ew")

        grade_label = ctk.CTkLabel(self, text="Grade (%):", text_color=theme.TEXT_LABEL,
                                   font=theme.FONT_LABEL, width=80)
        grade_label.grid(row=0, column=3, padx=5, pady=5, sticky="w")

        self.grade_var = ctk.StringVar(value="0")
        grade_entry = ctk.CTkEntry(self, textvariable=self.grade_var, width=70, height=28,
                                   **theme.ENTRY_STYLE, font=theme.FONT_LABEL)
        grade_entry.grid(row=0, column=4, padx=5, pady=5, sticky="ew")

        direction_label = ctk.CTkLabel(self, text="Direction:", text_color=theme.TEXT_LABEL,
                                       font=theme.FONT_LABEL, width=80)
        direction_label.grid(row=0, column=5, padx=5, pady=5, sticky="w")

        self.direction_var = ctk.StringVar(value="Loaded")
        direction_combo = ctk.CTkComboBox(self, values=["Loaded", "Empty"], state="readonly",
                                         variable=self.direction_var, fg_color=theme.BG_INPUT,
                                         text_color=theme.TEXT_PRIMARY, button_color=theme.ACCENT_PRIMARY,
                                         dropdown_fg_color=theme.BG_PANEL, dropdown_text_color=theme.TEXT_PRIMARY,
                                         width=80)
        direction_combo.grid(row=0, column=6, padx=5, pady=5, sticky="ew")

        if on_delete:
            del_btn = ctk.CTkButton(self, text="✕", width=30, height=28, fg_color=theme.TEXT_ERROR,
                                   hover_color="#c41e3a", command=self.delete_row, font=theme.FONT_LABEL)
            del_btn.grid(row=0, column=7, padx=5, pady=5)

    def get_values(self):
        return float(self.length_var.get()), float(self.grade_var.get()), self.direction_var.get()

    def delete_row(self):
        if self.on_delete:
            self.on_delete(self)
        self.destroy()


class DutyCycleAdvancedModule(TabbedModule):
    """Advanced Duty Cycle module UI."""

    def __init__(self, parent, on_calculate=None, **kwargs):
        self.on_calculate = on_calculate
        self.segment_rows = []
        self.next_segment_num = 1
        self.inputs = {}
        super().__init__(parent, title_text="ADVANCED DUTY CYCLE", **kwargs)

    def build_tabs(self, title_text):
        title = ctk.CTkLabel(
            self.input_scroll,
            text=title_text,
            text_color=theme.TEXT_SECTION,
            font=theme.FONT_HEADER,
        )
        title.grid(row=0, column=0, sticky="w", pady=(0, 10))

        row_idx = 1
        sec_a_label = ctk.CTkLabel(self.input_scroll, text="A – LOCOMOTIVE & TRAIN", text_color=theme.TEXT_SECTION,
                                   font=theme.FONT_LABEL_BOLD)
        sec_a_label.grid(row=row_idx, column=0, sticky="w", pady=(0, 5))
        row_idx += 1

        for label, unit, default in [
            ("Locomotive weight", "tons", "80"),
            ("Number of cars", "", "10"),
            ("Car weight (loaded)", "tons", "30"),
            ("Rolling resistance", "lb/ton", "20"),
            ("Maximum speed", "mph", "12"),
            ("Number of motors", "", "2"),
            ("Rated amperage", "A", "200"),
        ]:
            row = InputRow(self.input_scroll, label, unit, default)
            row.grid(row=row_idx, column=0, sticky="ew", pady=5)
            self.inputs[label.lower().replace(" ", "_")] = row
            row_idx += 1

        sec_b_label = ctk.CTkLabel(self.input_scroll, text="B – TRACK PROFILE", text_color=theme.TEXT_SECTION,
                                   font=theme.FONT_LABEL_BOLD)
        sec_b_label.grid(row=row_idx, column=0, sticky="w", pady=(15, 5))
        row_idx += 1

        self.segment_container = ctk.CTkFrame(self.input_scroll, fg_color="transparent")
        self.segment_container.grid(row=row_idx, column=0, sticky="ew")
        self.segment_container.grid_columnconfigure(0, weight=1)
        row_idx += 1

        self._add_segment()

        btn_frame = ctk.CTkFrame(self.input_scroll, fg_color="transparent")
        btn_frame.grid(row=row_idx, column=0, sticky="ew", pady=10)

        add_btn = ctk.CTkButton(btn_frame, text="+ Add Segment", command=self._add_segment,
                               fg_color=theme.ACCENT_PRIMARY, hover_color=theme.ACCENT_HOVER,
                               height=32, font=theme.FONT_LABEL)
        add_btn.pack(side="left", padx=5)
        row_idx += 1

        sec_c_label = ctk.CTkLabel(self.input_scroll, text="C – DUTY CYCLE EVENTS", text_color=theme.TEXT_SECTION,
                                   font=theme.FONT_LABEL_BOLD)
        sec_c_label.grid(row=row_idx, column=0, sticky="w", pady=(15, 5))
        row_idx += 1

        for label, unit, default in [
            ("Loading time", "min", "5"),
            ("Loading amperage", "A", "150"),
            ("Unloading time", "min", "5"),
            ("Unloading amperage", "A", "150"),
        ]:
            row = InputRow(self.input_scroll, label, unit, default)
            row.grid(row=row_idx, column=0, sticky="ew", pady=5)
            self.inputs[label.lower().replace(" ", "_")] = row
            row_idx += 1

        sec_d_label = ctk.CTkLabel(self.input_scroll, text="D – CORRECTIONS (optional)", text_color=theme.TEXT_SECTION,
                                   font=theme.FONT_LABEL_BOLD)
        sec_d_label.grid(row=row_idx, column=0, sticky="w", pady=(15, 5))
        row_idx += 1

        for label, unit, default in [
            ("Elevation", "ft", "3300"),
            ("Ambient temperature", "°C", "25"),
            ("Rated temp rise Tc", "°C", "60"),
            ("H1 (curve point 1 time)", "hr", "1"),
            ("I1 (curve point 1 current)", "A", "200"),
            ("H2 (curve point 2 time)", "hr", "4"),
            ("I2 (curve point 2 current)", "A", "150"),
            ("Total operation time", "hr", "8"),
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

        self.fig, (self.ax1, self.ax2) = plt.subplots(2, 1, figsize=(6, 5), dpi=100)
        self._setup_matplotlib()
        self.canvas = FigureCanvasTkAgg(self.fig, self.analysis_scroll)
        self.canvas.get_tk_widget().grid(row=0, column=0, sticky="nsew")

        self.show_failure_header("Failures & Suggestions")
        self.add_failure_message("Calculate to confirm advanced duty cycle status and recommendations.", "info")

    def _setup_matplotlib(self):
        theme.apply_mpl_style()
        theme.style_axes(self.ax1)
        theme.style_axes(self.ax2)

    def _add_segment(self):
        seg = TrackSegmentRow(self.segment_container, self.next_segment_num, on_delete=self._remove_segment)
        self.segment_rows.append(seg)
        self.next_segment_num += 1
        self._layout_segments()

    def _remove_segment(self, segment):
        if segment in self.segment_rows:
            self.segment_rows.remove(segment)
            self._layout_segments()

    def _layout_segments(self):
        for idx, seg in enumerate(self.segment_rows):
            seg.grid(row=idx, column=0, sticky="ew", padx=10, pady=5)

    def calculate(self):
        try:
            if not self.segment_rows:
                raise ValueError("Add at least one track segment")

            for inp in self.inputs.values():
                inp.set_error(False)

            loco_weight = self.inputs["locomotive_weight"].get_float()
            num_cars = int(self.inputs["number_of_cars"].get_float())
            car_weight_loaded = self.inputs["car_weight_(loaded)"].get_float()
            rolling_resistance = self.inputs["rolling_resistance"].get_float()
            max_speed = self.inputs["maximum_speed"].get_float()
            num_motors = int(self.inputs["number_of_motors"].get_float())
            rated_amp = self.inputs["rated_amperage"].get_float()

            segments_data = []
            for seg in self.segment_rows:
                length, grade, direction = seg.get_values()
                segments_data.append((length, grade, direction))

            load_time = self.inputs["loading_time"].get_float()
            load_amp = self.inputs["loading_amperage"].get_float()
            unload_time = self.inputs["unloading_time"].get_float()
            unload_amp = self.inputs["unloading_amperage"].get_float()

            elevation = self.inputs["elevation"].get_float()
            ambient = self.inputs["ambient_temperature"].get_float()
            Tc = self.inputs["rated_temp_rise_tc"].get_float()
            H1 = self.inputs["h1_(curve_point_1_time)"].get_float()
            I1 = self.inputs["i1_(curve_point_1_current)"].get_float()
            H2 = self.inputs["h2_(curve_point_2_time)"].get_float()
            I2 = self.inputs["i2_(curve_point_2_current)"].get_float()
            HT = self.inputs["total_operation_time"].get_float()

            result = advanced_duty_cycle(
                loco_weight, num_cars, car_weight_loaded, rolling_resistance, max_speed,
                num_motors, rated_amp, segments_data, load_time, load_amp,
                unload_time, unload_amp, elevation, ambient, Tc, H1, I1, H2, I2, HT
            )

            self.result_panel.clear()
            self.result_panel.add_header("ADVANCED DUTY CYCLE RESULTS")
            self.result_panel.add_divider()
            self.result_panel.add_result("Total cycle time", f"{result['total_cycle_time']:.2f}", "min")
            self.result_panel.add_result("Loaded time", f"{result['loaded_time_total']:.2f}", "min")
            self.result_panel.add_result("Empty time", f"{result['empty_time_total']:.2f}", "min")
            self.result_panel.add_divider()
            self.result_panel.add_result("I_RMS per motor", f"{result['I_rms_per_motor']:.2f}", "A")
            self.result_panel.add_result("Allowable current", f"{result['I_allowed_per_motor']:.2f}", "A")
            self.result_panel.add_result("Margin", f"{result['margin']:.2f}", "A")
            self.result_panel.add_result("Status", result['status'], pass_fail="PASS" if result['status'] == "OK" else "FAIL")

            self._draw_charts(result)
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

        if result['status'] != "OK":
            self.add_failure_message(
                "Advanced duty cycle does not meet thermal or operational margins. Review loading and segment duty.",
                "warning",
            )
        else:
            self.add_failure_message("Advanced duty cycle status is acceptable.", "ok")

        if len(self.segment_rows) > 6:
            self.add_failure_message(
                "Large segment count may indicate excessive profile complexity. Simplify segments if possible.",
                "info",
            )

        if result['margin'] < 0:
            self.add_failure_message(
                "Negative margin indicates the motor is overloaded during the duty cycle.",
                "warning",
            )
        else:
            self.add_failure_message("Thermal margin is positive for the current profile.", "ok")

    def get_inputs(self):
        data = {key: inp.get_value() for key, inp in self.inputs.items()}
        data["segments"] = [
            {
                "length": seg.length_var.get(),
                "grade": seg.grade_var.get(),
                "direction": seg.direction_var.get(),
            }
            for seg in self.segment_rows
        ]
        return data

    def set_inputs(self, data):
        if "segments" in data:
            for seg in list(self.segment_rows):
                seg.destroy()
            self.segment_rows = []
            self.next_segment_num = 1
            for segment_data in data["segments"]:
                seg = TrackSegmentRow(self.segment_container, self.next_segment_num, on_delete=self._remove_segment)
                seg.length_var.set(segment_data.get("length", ""))
                seg.grade_var.set(segment_data.get("grade", ""))
                seg.direction_var.set(segment_data.get("direction", "Loaded"))
                self.segment_rows.append(seg)
                self.next_segment_num += 1
            self._layout_segments()

        for key, inp in self.inputs.items():
            if key in data:
                inp.set_value(data[key])

    def _draw_charts(self, result):
        self.ax1.clear()
        self.ax2.clear()
        theme.style_axes(self.ax1)
        theme.style_axes(self.ax2)

        segments = result["segment_details"]
        labels = [f"Seg {i+1}" for i in range(len(segments))]
        amperages = [seg["amperage"] for seg in segments]
        times = [seg["time_min"] for seg in segments]
        colors = [theme.ACCENT_PRIMARY if seg["direction"] == "Loaded" else theme.ACCENT_SECONDARY
                  for seg in segments]

        bars1 = self.ax1.bar(labels, amperages, color=colors, edgecolor=theme.BG_BORDER, linewidth=1.5)
        self.ax1.axhline(result["I_rms_per_motor"], color="orange", linestyle="--", linewidth=2, label="I_RMS")
        self.ax1.set_title("Amperage per Segment", color=theme.TEXT_SECTION, fontsize=11)
        self.ax1.set_ylabel("Amperage (A)", color=theme.TEXT_PRIMARY)
        self.ax1.tick_params(colors=theme.TEXT_LABEL)
        self.ax1.legend(facecolor=theme.BG_PANEL, edgecolor=theme.BG_BORDER)
        self.ax1.grid(True, alpha=0.2, color=theme.BG_BORDER)

        bars2 = self.ax2.bar(labels, times, color=colors, edgecolor=theme.BG_BORDER, linewidth=1.5)
        self.ax2.set_title("Time per Segment", color=theme.TEXT_SECTION, fontsize=11)
        self.ax2.set_ylabel("Time (min)", color=theme.TEXT_PRIMARY)
        self.ax2.set_xlabel("Segment", color=theme.TEXT_PRIMARY)
        self.ax2.tick_params(colors=theme.TEXT_LABEL)
        self.ax2.grid(True, alpha=0.2, color=theme.BG_BORDER)

        self.fig.tight_layout()
        self.canvas.draw()
