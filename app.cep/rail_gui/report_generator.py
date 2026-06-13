"""
Report generator for Rail Haulage Calculator.
Provides PDF export for module session data.
"""

from datetime import datetime

try:
    from fpdf import FPDF
except ImportError:  # pragma: no cover
    FPDF = None


def _format_value(value):
    if value is None:
        return ""
    if isinstance(value, bool):
        return "Yes" if value else "No"
    if isinstance(value, (list, tuple)):
        return ", ".join(str(_format_value(item)) for item in value)
    return str(value)


def _add_wrapped_text(pdf, text, indent=0, line_height=8, font_style="", font_size=10):
    pdf.set_font("Helvetica", font_style, font_size)
    indent_x = pdf.l_margin + indent
    pdf.set_x(indent_x)
    available_width = pdf.w - pdf.r_margin - indent_x
    pdf.multi_cell(available_width, line_height, text)


def _render_entry(pdf, key, value, indent=0):
    if isinstance(value, dict):
        _add_wrapped_text(pdf, f"{key}:", indent=indent, font_style="B")
        for sub_key, sub_value in value.items():
            _render_entry(pdf, sub_key, sub_value, indent=indent + 6)
    elif isinstance(value, (list, tuple)):
        _add_wrapped_text(pdf, f"{key}:", indent=indent, font_style="B")
        for idx, item in enumerate(value, 1):
            if isinstance(item, (dict, list, tuple)):
                _render_entry(pdf, f"{idx}.", item, indent=indent + 6)
            else:
                _add_wrapped_text(pdf, f"{idx}. {_format_value(item)}", indent=indent + 6)
    else:
        _add_wrapped_text(pdf, f"{key}: {_format_value(value)}", indent=indent)


def export_pdf(module_data, file_path, project_name="Rail Haulage Project"):
    """
    Export session results as a PDF file.

    Args:
        module_data: dict with module names as keys and their input/result data as values
        file_path: destination PDF path
        project_name: optional project title for the report

    Returns:
        (success: bool, message: str)
    """
    if FPDF is None:
        return False, "fpdf2 not installed. Install with: pip install fpdf2"

    try:
        pdf = FPDF()
        pdf.set_auto_page_break(auto=True, margin=15)
        pdf.add_page()

        pdf.set_font("Helvetica", "B", 16)
        pdf.cell(0, 10, "Rail Haulage Engineering Calculator", ln=True, align="C")
        pdf.ln(4)

        pdf.set_font("Helvetica", "", 12)
        pdf.cell(0, 8, f"Project: {project_name}", ln=True)
        pdf.cell(0, 8, f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", ln=True)
        pdf.ln(8)

        for module_name, inputs in module_data.items():
            pdf.set_font("Helvetica", "B", 12)
            pdf.cell(0, 8, module_name, ln=True)
            pdf.ln(1)

            pdf.set_font("Helvetica", "", 10)
            if not inputs:
                _add_wrapped_text(pdf, "No input data available.", indent=6)
            else:
                for input_name, input_value in inputs.items():
                    _render_entry(pdf, input_name, input_value, indent=6)

            pdf.ln(6)

        pdf.output(file_path)
        return True, "PDF exported successfully"
    except Exception as e:
        return False, f"Error exporting PDF: {e}"
