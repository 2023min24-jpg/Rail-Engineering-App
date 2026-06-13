"""
Module 3: Motor Duty Cycle (EQ 8.14 – 8.16)
"""

import customtkinter as ctk
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import numpy as np

import theme
from widgets.input_row import InputRow
from widgets.result_panel import ResultPanel
from widgets.tabbed_module import TabbedModule
from calculations import motor_duty_cycle, motor_duty_cycle_corrected


class SegmentRow(ctk.CTkFrame):
    """A single duty cycle segment row with amperage and time inputs"""

    def __init__(self, parent, segment_num, on_delete=None, **kwargs):
        super().__init__(parent, fg_color=theme.BG_INPUT, **kwargs)

        self.segment_num = segment_num
        self.on_delete = on_delete

        self.grid_columnconfigure(1, weight=1)
        self.grid_columnconfigure(2, weight=1)

        num_label = ctk.CTkLabel(self, text=f"#{segment_num}", text_color=theme.TEXT_LABEL, font=theme.FONT_LABEL,
                                 width=30)
        num_label.grid(row=0, column=0, padx=5, pady=5)

        amp_label = ctk.CTkLabel(self, text="Amperage (A):", text_color=theme.TEXT_LABEL, font=theme.FONT_LABEL,
                                 width=100)
        amp_label.grid(row=0, column=1, padx=5, pady=5, sticky="w")

        self.amp_var = ctk.StringVar(value="100")
        amp_entry = ctk.CTkEntry(self, textvariable=self.amp_var, width=80, height=28, **theme.ENTRY_STYLE,
                                 font=theme.FONT_LABEL)
        amp_entry.grid(row=0, column=2, padx=5, pady=5, sticky="ew")

        time_label = ctk.CTkLabel(self, text="Time (min):", text_color=theme.TEXT_LABEL, font=theme.FONT_LABEL,
                                  width=100)
        time_label.grid(row=0, column=3, padx=5, pady=5, sticky="w")

        self.time_var = ctk.StringVar(value="10")
        time_entry = ctk.CTkEntry(self, textvariable=self.time_var, width=80, height=28, **theme.ENTRY_STYLE,
                                  font=theme.FONT_LABEL)
        time_entry.grid(row=0, column=4, padx=5, pady=5, sticky="ew")

        if on_delete:
            del_btn = ctk.CTkButton(self, text="✕", width=30, height=28, fg_color=theme.TEXT_ERROR,
                                     hover_color="#c41e3a", command=self.delete_row, font=theme.FONT_LABEL)
            del_btn.grid(row=0, column=5, padx=5, pady=5)

    def get_values(self):
        """Return (amperage, time) as floats"""
        return float(self.amp_var.get()), float(self.time_var.get())

    def delete_row(self):
        """Delete this row"""
        if self.on_delete:
            self.on_delete(self)
        self.destroy()


class DutyCycleModule(TabbedModule):
    """Motor Duty Cycle module UI"""

    def __init__(self, parent, on_calculate=None, **kwargs):
        self.on_calculate = on_calculate
        self.segment_rows = []
        self.next_segment_num = 1
        self.corr_var = ctk.BooleanVar(value=False)
        self.corr_inputs = {}
        super().__init__(parent, title_text="MOTOR DUTY CYCLE", **kwargs)

    def build_tabs(self, title_text):
        title = ctk.CTkLabel(
            self.input_scroll,
            text=title_text,
            text_color=theme.TEXT_SECTION,
            font=theme.FONT_HEADER,
        )
        title.grid(row=0, column=0, sticky="w", pady=(0, 10))

        seg_label = ctk.CTkLabel(self.input_scroll, text="DUTY CYCLE SEGMENTS", text_color=theme.TEXT_SECTION,
                                 font=theme.FONT_LABEL_BOLD)
        seg_label.grid(row=1, column=0, sticky="w", pady=(0, 10))

        self.segment_container = ctk.CTkFrame(self.input_scroll, fg_color="transparent")
        self.segment_container.grid(row=2, column=0, sticky="ew")
        self.segment_container.grid_columnconfigure(0, weight=1)

        self._add_segment()

        btn_frame = ctk.CTkFrame(self.input_scroll, fg_color="transparent")
        btn_frame.grid(row=3, column=0, sticky="w", pady=10)

        add_btn = ctk.CTkButton(btn_frame, text="+ Add Segment", command=self._add_segment,
                               fg_color=theme.ACCENT_PRIMARY, hover_color=theme.ACCENT_HOVER,
                               height=32, font=theme.FONT_LABEL)
        add_btn.pack(side="left", padx=5)

        corr_label = ctk.CTkLabel(self.input_scroll, text="ALTITUDE & TEMPERATURE CORRECTION (optional)",
                                  text_color=theme.TEXT_SECTION, font=theme.FONT_LABEL_BOLD)
        corr_label.grid(row=4, column=0, sticky="w", pady=(15, 10))

        corr_check = ctk.CTkCheckBox(
            self.input_scroll,
            text="Apply altitude/temperature correction",
            variable=self.corr_var,
            text_color=theme.TEXT_LABEL,
            fg_color=theme.ACCENT_PRIMARY,
            checkmark_color=theme.BG_MAIN,
        )
        corr_check.grid(row=5, column=0, sticky="w", pady=5)

        self.corr_frame = ctk.CTkFrame(self.input_scroll, fg_color="transparent")
        self.corr_frame.grid(row=6, column=0, sticky="ew", pady=10)
        self.corr_frame.grid_columnconfigure(0, weight=1)

        row_idx = 0
        for label, unit, default in [
            ("Elevation", "ft", "3300"),
            ("Ambient temperature", "°C", "25"),
            ("Rated allowable temp rise", "°C", "60"),
            ("H1 (curve point 1 time)", "hours", "1"),
            ("I1 (curve point 1 current)", "A", "200"),
            ("H2 (curve point 2 time)", "hours", "4"),
            ("I2 (curve point 2 current)", "A", "150"),
            ("Total operation time", "hours", "8"),
        ]:
            row = InputRow(self.corr_frame, label, unit, default)
            row.grid(row=row_idx, column=0, sticky="ew", pady=5)
            key = label.split(" ")[0]
            self.corr_inputs[key] = row
            row_idx += 1

        calc_btn = ctk.CTkButton(
            self.input_scroll,
            text="CALCULATE",
            command=self.calculate,
            **theme.BUTTON_STYLE,
            height=theme.BUTTON_HEIGHT,
            font=theme.FONT_HEADER,
        )
        calc_btn.grid(row=7, column=0, sticky="ew", pady=15)

        self.result_panel = ResultPanel(self.output_scroll, height=120)
        self.result_panel.grid(row=0, column=0, sticky="ew", pady=(0, 10))

        self.fig, self.ax = plt.subplots(figsize=(6, 3), dpi=100)
        self._setup_matplotlib()
        self.canvas = FigureCanvasTkAgg(self.fig, self.analysis_scroll)
        self.canvas.get_tk_widget().grid(row=0, column=0, sticky="nsew")

        self.show_failure_header("Failures & Suggestions")
        self.add_failure_message("Calculate to see duty cycle safety checks and recommendations.", "info")

    def _add_segment(self):
        seg = SegmentRow(self.segment_container, self.next_segment_num, on_delete=self._remove_segment)
        self.segment_rows.append(seg)
        self.next_segment_num += 1
        self._layout_segments()

    def _remove_segment(self, segment):
        if segment in self.segment_rows:
            self.segment_rows.remove(segment)
            self._layout_segments()

    def _layout_segments(self):
        for idx, seg in enumerate(self.segment_rows):
            seg.grid(row=idx, column=0, sticky="ew", pady=5)

    def _setup_matplotlib(self):
        theme.apply_mpl_style()
        theme.style_axes(self.ax)

    def calculate(self):
        try:
            if not self.segment_rows:
                raise ValueError("Add at least one segment")

            segments_data = []
            for seg in self.segment_rows:
                try:
                    amp, time = seg.get_values()
                    segments_data.append((amp, time))
                except ValueError:
                    raise ValueError(f"Invalid values in segment #{seg.segment_num}")

            result = motor_duty_cycle(segments_data)
            I_rms = result["I_rms"]
            total_time = result["total_time"]

            self.result_panel.clear()
            self.result_panel.add_header("MOTOR DUTY CYCLE RESULTS")
            self.result_panel.add_divider()
            self.result_panel.add_result("RMS Current", f"{I_rms:.3f}", "A")
            self.result_panel.add_result("Total cycle time", f"{total_time:.2f}", "min")

            if self.corr_var.get():
                try:
                    elevation = float(self.corr_inputs["Elevation"].get_value())
                    ambient = float(self.corr_inputs["Ambient"].get_value())
                    Tc = float(self.corr_inputs["Rated"].get_value())
                    H1 = float(self.corr_inputs["H1"].get_value())
                    I1 = float(self.corr_inputs["I1"].get_value())
                    H2 = float(self.corr_inputs["H2"].get_value())
                    I2 = float(self.corr_inputs["I2"].get_value())
                    HT = float(self.corr_inputs["Total"].get_value())

                    corr_result = motor_duty_cycle_corrected(I_rms, elevation, ambient, Tc, H1, I1, H2, I2, HT)

                    self.result_panel.add_divider()
                    self.result_panel.add_result("Altitude reduction", f"{corr_result['altitude_reduction_pct']:.2f}", "%")
                    self.result_panel.add_result("Corrected temp rise", f"{corr_result['Tp']:.2f}", "°C")
                    self.result_panel.add_result("Allowable RMS current", f"{corr_result['I_allowed']:.3f}", "A")
                    self.result_panel.add_result("Margin", f"{corr_result['margin']:.3f}", "A")
                    self.result_panel.add_result("Status", corr_result['pass_fail'], pass_fail=corr_result['pass_fail'])

                    self._draw_duty_cycle(segments_data, I_rms, corr_result['I_allowed'])
                    self._populate_failures(result, corr_result)
                except ValueError as e:
                    self.result_panel.add_line(f"Correction error: {e}", "fail")
                    self._draw_duty_cycle(segments_data, I_rms)
                    self._populate_failures(result, None)
            else:
                self._draw_duty_cycle(segments_data, I_rms)
                self._populate_failures(result, None)

            if self.on_calculate:
                self.on_calculate()

        except ValueError as e:
            self.result_panel.clear()
            self.result_panel.add_line(f"Error: {e}", "fail")
            self.clear_failures()
            self.add_failure_message(str(e), "warning")

    def _populate_failures(self, result, corr_result):
        self.clear_failures()
        self.show_failure_header("Failures & Suggestions")

        if result["I_rms"] > max(seg.get_values()[0] for seg in self.segment_rows):
            self.add_failure_message(
                "Calculated RMS current exceeds the highest individual segment current. Check segment balance.",
                "warning",
            )
        else:
            self.add_failure_message("Duty cycle current is consistent with segment loads.", "ok")

        if result["total_time"] > 120:
            self.add_failure_message(
                "Total duty cycle duration is long. Verify continuous duty capability and motor cooling.",
                "warning",
            )
        else:
            self.add_failure_message("Duty cycle duration is within a normal operational window.", "ok")

        if corr_result is not None:
            if corr_result["pass_fail"] != "PASS":
                self.add_failure_message(
                    "Thermal correction indicates a margin issue. Reduce current or extend cycle time.",
                    "warning",
                )
            else:
                self.add_failure_message("Corrected duty cycle is within allowable thermal limits.", "ok")
        else:
            self.add_failure_message(
                "Thermal correction was not applied. Use it for high-altitude or high-temperature operation.",
                "info",
            )

    def _draw_duty_cycle(self, segments_data, I_rms, I_allowed=None):
        self.ax.clear()
        theme.style_axes(self.ax)

        labels = [f"Seg {idx + 1}" for idx in range(len(segments_data))]
        amps = [seg[0] for seg in segments_data]
        times = [seg[1] for seg in segments_data]
        bars = self.ax.bar(labels, amps, color=theme.ACCENT_PRIMARY, edgecolor=theme.BG_BORDER, linewidth=1.5)
        if I_allowed is not None:
            self.ax.axhline(I_allowed, color=theme.TEXT_SUCCESS, linestyle=":", linewidth=2.5, label="Allowable")

        self.ax.set_title("Duty Cycle Amperage Profile", color=theme.TEXT_SECTION, fontsize=12)
        self.ax.set_ylabel("Amperage (A)", color=theme.TEXT_PRIMARY)
        self.ax.tick_params(colors=theme.TEXT_LABEL)
        self.ax.grid(True, alpha=0.2, color=theme.BG_BORDER)
        self.ax.legend(facecolor=theme.BG_PANEL, edgecolor=theme.BG_BORDER)

        for bar, val in zip(bars, amps):
            self.ax.text(bar.get_x() + bar.get_width() / 2., val, f"{val:.0f}", ha="center", va="bottom", fontsize=10, color=theme.TEXT_PRIMARY)

        self.canvas.draw()

    def get_inputs(self):
        """Return current input values as a dictionary"""
        segments = []
        for seg in self.segment_rows:
            try:
                amp, time = seg.get_values()
                segments.append({"amp": amp, "time": time})
            except:
                pass
        
        corr_data = {}
        if self.corr_var.get():
            for label, row in self.corr_inputs.items():
                corr_data[label] = row.get_value()

        return {
            "segments": segments,
            "apply_correction": self.corr_var.get(),
            "correction_data": corr_data,
        }

    def set_inputs(self, data):
        """Set input values from a dictionary"""
        # Clear and rebuild segments
        for seg in self.segment_rows:
            seg.destroy()
        self.segment_rows.clear()
        self.next_segment_num = 1

        if "segments" in data:
            for seg_data in data["segments"]:
                seg = SegmentRow(self.segment_container, self.next_segment_num, on_delete=self._remove_segment)
                seg.amp_var.set(str(seg_data.get("amp", 100)))
                seg.time_var.set(str(seg_data.get("time", 10)))
                self.segment_rows.append(seg)
                self.next_segment_num += 1
            self._layout_segments()

        if "apply_correction" in data:
            self.corr_var.set(data["apply_correction"])

        if "correction_data" in data:
            for label, value in data["correction_data"].items():
                if label in self.corr_inputs:
                    self.corr_inputs[label].set_value(value)

