"""
Main application window and 3-panel layout manager
"""

import customtkinter as ctk
import tkinter as tk
from tkinter import filedialog, simpledialog, messagebox
import json
import os

import theme
import config
import templates
import session_manager
from modules.turnout import TurnoutModule
from modules.tractive_effort import TractiveEffortModule
from modules.duty_cycle import DutyCycleModule
from modules.rail_selection import RailSelectionModule
from modules.fleet_sizing import FleetSizingModule
from modules.braking import BrakingModule
from modules.max_grade import MaxGradeModule
from modules.duty_cycle_advanced import DutyCycleAdvancedModule


class MainApp(ctk.CTk):
    """Main application window with 3-panel layout, theme toggle, and toolbar"""

    def __init__(self):
        super().__init__()

        # Configure window
        self.title("Rail Haulage Engineering Calculator")
        self.geometry(f"{theme.WINDOW_MIN_WIDTH}x{theme.WINDOW_MIN_HEIGHT}")
        self.minsize(theme.WINDOW_MIN_WIDTH, theme.WINDOW_MIN_HEIGHT)

        # Set appearance mode
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")

        # Load saved theme
        saved_theme = config.get_theme()
        self.current_theme_name = saved_theme
        if saved_theme == "light":
            theme.set_theme(theme.LIGHT_THEME)
        else:
            theme.set_theme(theme.DARK_THEME)

        # Main background color
        self.configure(fg_color=theme.BG_MAIN)

        # Module registry
        self.modules_classes = {
            "Turnout Design":        TurnoutModule,
            "Tractive Effort":       TractiveEffortModule,
            "Motor Duty Cycle":      DutyCycleModule,
            "Rail Weight Selection": RailSelectionModule,
            "Fleet Sizing":          FleetSizingModule,
            "Braking & Accel Distance": BrakingModule,
            "Max Grade Analysis":     MaxGradeModule,
            "Advanced Duty Cycle":    DutyCycleAdvancedModule,
        }
        self.current_module = None
        self.modules = {name: None for name in self.modules_classes}
        self.module_buttons = {}
        self.current_frame = None

        # Create main frame
        main_frame = ctk.CTkFrame(self, fg_color=theme.BG_MAIN)
        main_frame.pack(fill="both", expand=True)

        # ──────────────────────────────────────────
        #  HEADER BAR (compact, left title + right theme toggle)
        # ──────────────────────────────────────────

        header_frame = ctk.CTkFrame(main_frame, fg_color=theme.HEADER_BG, height=theme.HEADER_HEIGHT)
        header_frame.pack(fill="x", padx=0, pady=0)
        header_frame.pack_propagate(False)
        self.header_frame = header_frame

        # Left: icon + title + version
        header_left = ctk.CTkFrame(header_frame, fg_color="transparent")
        header_left.pack(side="left", fill="both", expand=True, padx=16)

        title_row = ctk.CTkFrame(header_left, fg_color="transparent")
        title_row.pack(side="left", anchor="w")

        icon_label = ctk.CTkLabel(title_row, text="⚙", font=theme.FONT_TITLE, text_color=theme.TEXT_SECTION)
        icon_label.pack(side="left", padx=(0, 8))

        title_stack = ctk.CTkFrame(title_row, fg_color="transparent")
        title_stack.pack(side="left")

        title_text = ctk.CTkLabel(title_stack, text="Rail Haulage Calculator", font=theme.FONT_TITLE, text_color=theme.TEXT_PRIMARY)
        title_text.pack(side="top", anchor="w")

        version_text = ctk.CTkLabel(title_stack, text="v2.0", font=theme.FONT_SUBTITLE, text_color=theme.TEXT_LABEL)
        version_text.pack(side="top", anchor="w")

        # Right: slim theme toggle (pill)
        theme_icon = "🌙" if self.current_theme_name == "dark" else "☀"
        self.theme_button = ctk.CTkButton(
            header_frame,
            text=f"{theme_icon}  {'Dark' if self.current_theme_name=='dark' else 'Light'}",
            command=self._toggle_theme,
            fg_color="transparent",
            hover_color=theme.ACCENT_HOVER,
            text_color=theme.TEXT_PRIMARY,
            width=90,
            height=28,
            corner_radius=16,
            font=theme.FONT_LABEL,
        )
        self.theme_button.pack(side="right", padx=16, pady=12)

        # Bottom border line for header
        border_line = ctk.CTkFrame(main_frame, fg_color=theme.HEADER_BORDER_BOTTOM, height=1)
        border_line.pack(fill="x", padx=0)

        # ──────────────────────────────────────────
        #  TOOLBAR
        # ──────────────────────────────────────────

        toolbar = ctk.CTkFrame(main_frame, fg_color=theme.BG_PANEL, height=theme.TOOLBAR_HEIGHT)
        toolbar.pack(fill="x", padx=0, pady=0)
        toolbar.pack_propagate(False)

        # Compact icon+text buttons grouped with separators
        group_frame = ctk.CTkFrame(toolbar, fg_color="transparent")
        group_frame.pack(side="left", padx=12, pady=6)

        def _make_icon_btn(parent, text, command):
            btn = ctk.CTkButton(parent, text=text, command=command, fg_color="transparent",
                                hover_color=theme.ACCENT_HOVER, text_color=theme.TEXT_PRIMARY,
                                height=30, corner_radius=6, font=theme.FONT_LABEL)
            return btn

        # Group 1
        btn_open = _make_icon_btn(group_frame, "📂 Open", self._on_open_session)
        btn_open.pack(side="left", padx=(0,6))
        btn_save = _make_icon_btn(group_frame, "💾 Save", self._on_save_session)
        btn_save.pack(side="left", padx=(0,12))

        # Separator
        sep1 = ctk.CTkFrame(group_frame, width=1, fg_color=theme.BG_BORDER)
        sep1.pack(side="left", padx=(0,12), fill="y")

        # Group 2
        btn_templates = _make_icon_btn(group_frame, "📋 Templates", self._on_load_template)
        btn_templates.pack(side="left", padx=(12,6))
        btn_export = _make_icon_btn(group_frame, "🖨 Export PDF", self._on_export_report)
        btn_export.pack(side="left", padx=(0,12))

        sep2 = ctk.CTkFrame(group_frame, width=1, fg_color=theme.BG_BORDER)
        sep2.pack(side="left", padx=(0,12), fill="y")

        # Group 3
        btn_reset = _make_icon_btn(group_frame, "🔄 Reset", self._on_reset_module)
        btn_reset.pack(side="left", padx=(12,0))

        # ──────────────────────────────────────────
        #  3-PANEL LAYOUT
        # ──────────────────────────────────────────

        content_frame = ctk.CTkFrame(main_frame, fg_color=theme.BG_MAIN)
        content_frame.pack(fill="both", expand=True, padx=0, pady=0)
        content_frame.grid_columnconfigure(1, weight=1)
        content_frame.grid_rowconfigure(0, weight=1)

        # LEFT PANEL – Module selector
        self.left_panel = self._create_left_panel(content_frame)
        self.left_panel.grid(row=0, column=0, sticky="ns", padx=0, pady=0)

        # CENTER PANEL – Input form (will be populated dynamically)
        self.center_panel = ctk.CTkFrame(content_frame, fg_color=theme.BG_MAIN)
        self.center_panel.grid(row=0, column=1, sticky="nsew", padx=0, pady=0)
        self.center_panel.grid_columnconfigure(0, weight=1)
        self.center_panel.grid_rowconfigure(0, weight=1)

        # RIGHT PANEL – Results and diagram
        self.right_panel = ctk.CTkFrame(content_frame, fg_color=theme.BG_MAIN)
        self.right_panel.grid(row=0, column=2, sticky="ns", padx=0, pady=0)

        # Module instances
        self.modules = {
            "Turnout Design": TurnoutModule(self.center_panel, on_calculate=self._on_calculate),
            "Tractive Effort": TractiveEffortModule(self.center_panel, on_calculate=self._on_calculate),
            "Motor Duty Cycle": DutyCycleModule(self.center_panel, on_calculate=self._on_calculate),
            "Rail Weight Selection": RailSelectionModule(self.center_panel, on_calculate=self._on_calculate),
            "Fleet Sizing": FleetSizingModule(self.center_panel, on_calculate=self._on_calculate),
            "Braking & Accel Distance": BrakingModule(self.center_panel, on_calculate=self._on_calculate),
            "Max Grade Analysis": MaxGradeModule(self.center_panel, on_calculate=self._on_calculate),
            "Advanced Duty Cycle": DutyCycleAdvancedModule(self.center_panel, on_calculate=self._on_calculate),
        }

        # Store references to module buttons for styling
        self.module_buttons = {}

        # Load default module
        self.current_module = None
        self._load_module("Turnout Design")

        self.status_frame = ctk.CTkFrame(main_frame, fg_color=theme.BG_PANEL, height=theme.STATUSBAR_HEIGHT)
        self.status_frame.pack(fill="x", padx=0, pady=0)
        self.status_frame.pack_propagate(False)

        self.status_label = ctk.CTkLabel(
            self.status_frame,
            text="Ready",
            text_color=theme.TEXT_LABEL,
            font=theme.FONT_LABEL,
            anchor="w",
        )
        self.status_label.pack(side="left", padx=16)
        self._set_status("Viewing Turnout Design")

    def _toggle_theme(self):
        """Toggle between light and dark themes"""
        if self.current_theme_name == "dark":
            ctk.set_appearance_mode("light")
            theme.set_theme(theme.LIGHT_THEME)
            self.current_theme_name = "light"
            self.theme_button.configure(text="🌙 Dark")
        else:
            ctk.set_appearance_mode("dark")
            theme.set_theme(theme.DARK_THEME)
            self.current_theme_name = "dark"
            self.theme_button.configure(text="☀ Light")

        # Save preference
        config.set_theme(self.current_theme_name)

        # Update all UI colors
        self._apply_theme_to_ui()
        self._refresh_module_themes()

    def _apply_theme_to_ui(self):
        """Apply current theme to all UI elements"""
        # Update main frame
        self.configure(fg_color=theme.BG_MAIN)

        # Update all panels and child widgets
        for widget in self.winfo_children():
            self._update_widget_theme(widget)

    def _refresh_module_themes(self):
        """Refresh charts and matplotlib styling for all modules."""
        theme.apply_mpl_style()
        for module in self.modules.values():
            if hasattr(module, "refresh_theme"):
                module.refresh_theme()

    def _update_widget_theme(self, widget):
        """Recursively update widget colors based on current theme"""
        try:
            if hasattr(widget, "configure"):
                cfg = widget.configure()

                if "fg_color" in cfg:
                    if widget == self.left_panel:
                        widget.configure(fg_color=theme.SIDEBAR_BG)
                    elif widget in (self.center_panel, self.right_panel, self.status_frame):
                        widget.configure(fg_color=theme.BG_MAIN if widget != self.status_frame else theme.BG_PANEL)

                if "text_color" in cfg:
                    if widget == self.status_label:
                        widget.configure(text_color=theme.TEXT_LABEL)
                    else:
                        widget.configure(text_color=theme.TEXT_PRIMARY)

                if widget.__class__.__name__ == "CTkButton":
                    if "hover_color" in cfg:
                        widget.configure(hover_color=theme.ACCENT_HOVER)
                    if "text_color" in cfg:
                        widget.configure(text_color=theme.TEXT_PRIMARY)

                if widget.__class__.__name__ in ("CTkEntry", "CTkComboBox"):
                    if "fg_color" in cfg:
                        widget.configure(fg_color=theme.BG_INPUT)
                    if "border_color" in cfg:
                        widget.configure(border_color=theme.BG_BORDER)
                    if "text_color" in cfg:
                        widget.configure(text_color=theme.TEXT_PRIMARY)
                    if "placeholder_text_color" in cfg:
                        widget.configure(placeholder_text_color="#666666")

        except Exception:
            pass

        try:
            for child in widget.winfo_children():
                self._update_widget_theme(child)
        except Exception:
            pass


    def _create_left_panel(self, parent):
        """Create left sidebar with module buttons"""
        left = ctk.CTkFrame(parent, fg_color=theme.SIDEBAR_BG, width=theme.LEFT_PANEL_WIDTH)
        left.pack_propagate(False)

        # Scrollable container for module buttons (keeps buttons visible when many)
        sidebar_scroll = ctk.CTkScrollableFrame(
            left,
            fg_color="transparent",
        )
        sidebar_scroll.pack(fill="both", expand=True, padx=0, pady=0)

        # MODULES label above buttons
        ctk.CTkLabel(
            sidebar_scroll,
            text="MODULES",
            font=("Segoe UI", 10, "bold"),
            text_color="#6b8cae",
        ).pack(anchor="w", padx=12, pady=(12, 6))

        # Module buttons (compact)
        for module_name in self.modules.keys():
            container = ctk.CTkFrame(sidebar_scroll, fg_color="transparent")
            container.pack(fill="x", padx=0, pady=0)
            container.grid_columnconfigure(1, weight=1)

            accent = ctk.CTkFrame(container, width=3, fg_color="transparent")
            accent.pack(side="left", fill="y")

            btn = ctk.CTkButton(
                container,
                text=module_name,
                command=lambda name=module_name: self._load_module(name),
                fg_color="transparent",
                hover_color=theme.ACCENT_HOVER,
                text_color=theme.TEXT_PRIMARY,
                height=36,
                font=("Segoe UI", 12),
                corner_radius=6,
                anchor="w",
            )
            btn.pack(fill="x", padx=8, pady=3, side="left", expand=True)

            self.module_buttons[module_name] = {"button": btn, "accent": accent}

        # Footer note
        footer = ctk.CTkLabel(sidebar_scroll, text="Mining Eng. Analysis — Ch. 8", text_color=theme.SIDEBAR_TEXT, font=theme.FONT_SUBTITLE)
        footer.pack(side="bottom", pady=12, padx=theme.LEFT_PANEL_PAD, anchor="w")

        return left

    def _load_module(self, module_name):
        """Load a module into the center panel"""
        # Hide all modules
        for name, module in self.modules.items():
            module.grid_remove()

        # Show selected module
        self.current_module = module_name
        self.modules[module_name].grid(row=0, column=0, sticky="nsew")

        # Update title
        self.title(f"Rail Haulage Calculator – {module_name}")

        # Update button styling (highlight active) — set accent bar on active
        for name, widgets in self.module_buttons.items():
            btn = widgets.get("button")
            accent = widgets.get("accent")
            if name == module_name:
                try:
                    btn.configure(fg_color=theme.ACCENT_PRIMARY, text_color=theme.TEXT_PRIMARY)
                except Exception:
                    pass
                try:
                    accent.configure(fg_color=theme.ACCENT_PRIMARY)
                except Exception:
                    pass
            else:
                try:
                    btn.configure(fg_color="transparent", text_color=theme.SIDEBAR_TEXT)
                except Exception:
                    pass
                try:
                    accent.configure(fg_color="transparent")
                except Exception:
                    pass

        self._set_status(f"Viewing {module_name}")

    def _on_calculate(self):
        """Called after any module calculates"""
        self._set_status("Calculating...")
        # Show a brief calculating indicator then switch to Output tab
        try:
            self._show_temp_status("Calculating...", duration=300)
        except Exception:
            pass

        # After brief delay, switch module to OUTPUT tab
        try:
            if self.current_module and self.modules.get(self.current_module):
                self.after(320, lambda: [
                    self.modules[self.current_module]._set_tab("OUTPUT"),
                    self._set_status("Results ready"),
                ])
        except Exception:
            pass

    def _set_status(self, text):
        try:
            if hasattr(self, "status_label"):
                self.status_label.configure(text=text)
        except Exception:
            pass

    def _show_temp_status(self, text, duration=300):
        """Show a short-lived status label in the header area."""
        # remove existing
        try:
            if hasattr(self, "_temp_status") and self._temp_status:
                self._temp_status.destroy()
        except Exception:
            pass

        lbl = ctk.CTkLabel(self.header_frame, text=text, text_color=theme.TEXT_PRIMARY, fg_color=theme.ACCENT_PRIMARY, corner_radius=6, font=theme.FONT_LABEL)
        lbl.pack(side="right", padx=(8, 12), pady=10)
        self._temp_status = lbl

        def _hide():
            try:
                lbl.destroy()
            except Exception:
                pass

        self.after(duration, _hide)

    # ─────────────────────────────────────────────
    #  TOOLBAR BUTTON HANDLERS
    # ─────────────────────────────────────────────

    def _on_open_session(self):
        """Open a saved session file"""
        file_path = filedialog.askopenfilename(
            title="Open Session",
            filetypes=[("RHC Files", "*.rhc"), ("All Files", "*.*")]
        )
        if file_path:
            success, data, message = session_manager.load_session(file_path)
            if success:
                messagebox.showinfo("Success", f"Session loaded: {message}")
                # TODO: Populate current module with loaded data
            else:
                messagebox.showerror("Error", f"Failed to load session: {message}")

    def _on_save_session(self):
        """Save current session to file"""
        if not self.current_module:
            messagebox.showwarning("Warning", "No module loaded")
            return

        file_path = filedialog.asksaveasfilename(
            title="Save Session",
            defaultextension=".rhc",
            filetypes=[("RHC Files", "*.rhc"), ("All Files", "*.*")]
        )
        if file_path:
            # TODO: Gather data from current module
            module_data = {"current_module": self.current_module}
            session_manager.save_session(module_data, file_path)
            messagebox.showinfo("Success", f"Session saved to {os.path.basename(file_path)}")

    def _on_load_template(self):
        """Load a pre-configured template"""
        template_names = templates.get_template_names()
        if not template_names:
            messagebox.showwarning("Warning", "No templates available")
            return

        # Simple dialog to select template
        template_choice = simpledialog.askstring(
            "Load Template",
            f"Available templates:\n{chr(10).join(template_names)}\n\nEnter template name:"
        )

        if template_choice and template_choice in template_names:
            template_data = templates.get_template_for_module(template_choice, self.current_module)
            if template_data:
                # TODO: Populate current module with template data
                messagebox.showinfo("Success", f"Template '{template_choice}' loaded")
            else:
                messagebox.showinfo("Info", f"No data for module in '{template_choice}' template")
        elif template_choice:
            messagebox.showerror("Error", f"Template '{template_choice}' not found")

    def _on_export_report(self):
        """Export current session as report"""
        if not self.current_module:
            messagebox.showwarning("Warning", "No module loaded")
            return

        # Ask for export format
        format_choice = simpledialog.askstring(
            "Export Report",
            "Format (csv/xlsx/txt/pdf):"
        )

        if not format_choice:
            return

        file_ext = f".{format_choice.lower()}" if format_choice else ".pdf"
        file_path = filedialog.asksaveasfilename(
            title="Export Report",
            defaultextension=file_ext,
            filetypes=[
                ("CSV Files", "*.csv"),
                ("Excel Files", "*.xlsx"),
                ("Text Files", "*.txt"),
                ("PDF Files", "*.pdf"),
            ]
        )

        if file_path:
            # TODO: Gather data from current module
            module_data = {"current_module": self.current_module}
            
            format_lower = format_choice.lower() if format_choice else "pdf"
            try:
                if format_lower == "csv":
                    session_manager.export_csv(module_data, file_path)
                elif format_lower == "xlsx":
                    session_manager.export_xlsx(module_data, file_path)
                elif format_lower == "txt":
                    session_manager.export_txt(module_data, file_path)
                elif format_lower == "pdf":
                    project_name = simpledialog.askstring("Project Name", "Enter project name:")
                    session_manager.export_pdf(module_data, file_path, project_name or "Report")
                else:
                    messagebox.showerror("Error", f"Unsupported format: {format_choice}")
                    return
                
                messagebox.showinfo("Success", f"Report exported to {os.path.basename(file_path)}")
            except Exception as e:
                messagebox.showerror("Error", f"Export failed: {str(e)}")

    def _on_reset_module(self):
        """Reset current module to defaults"""
        if not self.current_module:
            messagebox.showwarning("Warning", "No module loaded")
            return

        if messagebox.askyesno("Confirm", "Reset all inputs to defaults?"):
            # TODO: Call set_inputs() on current module with default values
            messagebox.showinfo("Success", "Module reset to defaults")



if __name__ == "__main__":
    app = MainApp()
    app.mainloop()
