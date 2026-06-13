"""
Session manager - handles saving, loading, and exporting module data
"""

import json
import os
from datetime import datetime

import report_generator


def save_session(module_data, file_path):
    """
    Save session data to .rhc (Rail Haulage Calculator) JSON file
    
    Args:
        module_data: dict with module names as keys and their input data as values
        file_path: str, path to save the file
    """
    session = {
        "version": "1.0",
        "timestamp": datetime.now().isoformat(),
        "modules": module_data,
    }
    
    try:
        with open(file_path, "w") as f:
            json.dump(session, f, indent=4)
        return True, "Session saved successfully"
    except IOError as e:
        return False, f"Error saving session: {e}"


def load_session(file_path):
    """
    Load session data from .rhc JSON file
    
    Returns:
        (success: bool, data: dict or None, message: str)
    """
    try:
        with open(file_path, "r") as f:
            session = json.load(f)
        
        modules = session.get("modules", {})
        return True, modules, "Session loaded successfully"
    except (json.JSONDecodeError, IOError) as e:
        return False, None, f"Error loading session: {e}"


def export_csv(module_data, file_path):
    """
    Export session results as CSV
    
    Args:
        module_data: dict with module names as keys and their result data as values
        file_path: str, path to save the CSV file
    """
    try:
        with open(file_path, "w", newline="") as f:
            # Write header
            f.write("Module,Input,Value,Unit\n")
            
            # Write data
            for module_name, inputs in module_data.items():
                for key, value in inputs.items():
                    f.write(f'"{module_name}","{key}","{value}",""\n')
        
        return True, "CSV exported successfully"
    except IOError as e:
        return False, f"Error exporting CSV: {e}"


def export_xlsx(module_data, file_path):
    """
    Export session results as Excel (.xlsx)
    Requires openpyxl
    
    Returns:
        (success: bool, message: str)
    """
    try:
        import openpyxl
        from openpyxl.styles import Font, PatternFill
        
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "Results"
        
        # Header
        ws["A1"] = "Module"
        ws["B1"] = "Input"
        ws["C1"] = "Value"
        ws["D1"] = "Unit"
        
        header_fill = PatternFill(start_color="0078d4", end_color="0078d4", fill_type="solid")
        header_font = Font(bold=True, color="FFFFFF")
        
        for col in ["A", "B", "C", "D"]:
            ws[f"{col}1"].fill = header_fill
            ws[f"{col}1"].font = header_font
        
        # Data
        row = 2
        for module_name, inputs in module_data.items():
            for key, value in inputs.items():
                ws[f"A{row}"] = module_name
                ws[f"B{row}"] = key
                ws[f"C{row}"] = value
                ws[f"D{row}"] = ""
                row += 1
        
        # Auto-adjust column widths
        ws.column_dimensions["A"].width = 25
        ws.column_dimensions["B"].width = 25
        ws.column_dimensions["C"].width = 15
        ws.column_dimensions["D"].width = 10
        
        wb.save(file_path)
        return True, "Excel file exported successfully"
        
    except ImportError:
        return False, "openpyxl not installed. Install with: pip install openpyxl"
    except Exception as e:
        return False, f"Error exporting Excel: {e}"


def export_txt(module_data, file_path):
    """
    Export session results as plain text
    
    Returns:
        (success: bool, message: str)
    """
    try:
        with open(file_path, "w") as f:
            f.write("=" * 60 + "\n")
            f.write("RAIL HAULAGE CALCULATOR - SESSION EXPORT\n")
            f.write(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write("=" * 60 + "\n\n")
            
            for module_name, inputs in module_data.items():
                f.write(f"\n{module_name}\n")
                f.write("-" * 40 + "\n")
                for key, value in inputs.items():
                    f.write(f"  {key}: {value}\n")
        
        return True, "Text file exported successfully"
    except IOError as e:
        return False, f"Error exporting text file: {e}"


def export_pdf(module_data, file_path, project_name="Rail Haulage Project"):
    """
    Export session results as PDF

    Returns:
        (success: bool, message: str)
    """
    return report_generator.export_pdf(module_data, file_path, project_name)
