import os
import sys
from flask import Flask, request, jsonify, Response, send_file
from flask_cors import CORS
from fpdf import FPDF
import datetime
from io import BytesIO

# Add rail_gui to path for imports
project_root = os.path.dirname(os.path.abspath(__file__))
rail_gui_path = os.path.join(project_root, 'rail_gui')
if rail_gui_path not in sys.path:
    sys.path.insert(0, rail_gui_path)

from calculations import (
    calc_turnout, calc_tractive_effort, calc_fleet_sizing,
    calc_braking, calc_max_grade, calc_duty_cycle,
    calc_rail_weight, calc_advanced_duty_cycle
)
import calculations

STATIC_DIR = os.path.join(os.path.dirname(__file__), 'rail_gui')
app = Flask(__name__, static_folder=STATIC_DIR, static_url_path='/static')
CORS(app)

@app.route('/')
def index():
    html_path = os.path.join(STATIC_DIR, 'rail_haulage_calculator_2.html')
    return send_file(html_path)

@app.route('/api/turnout', methods=['POST'])
def api_turnout():
    try:
        d = request.get_json()
        result = calculations.calc_turnout(
            A    = float(d['A']),
            B    = float(d['B']),
            N    = float(d['N']),
            G    = float(d['G']),
            H    = float(d['H']),
            L    = float(d['L']),
            P    = float(d['P']),
            cast = bool(d.get('cast', False))
        )
        return jsonify({'status': 'ok', 'results': result})
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 400

@app.route('/api/tractive', methods=['POST'])
def api_tractive():
    data = request.get_json() or {}
    try:
        response = calculations.calc_tractive_effort(
            float(data.get('WL', 0)),
            float(data.get('FL', 0)),
            float(data.get('WT', 0)),
            float(data.get('FT', 0)),
            float(data.get('g', 0)),
            float(data.get('a', 0)),
            float(data.get('adhesion', 0)),
            data.get('direction', 'pull'),
            float(data.get('V', 0)) if data.get('V', None) not in [None, ''] else None,
            float(data.get('efficiency', 0.85))
        )
        return jsonify(response)
    except Exception as exc:
        return jsonify({'error': str(exc)}), 400

@app.route('/api/fleet', methods=['POST'])
def api_fleet():
    data = request.get_json() or {}
    try:
        response = calculations.calc_fleet_sizing(
            float(data.get('WL', 0)),
            float(data.get('adhesion', 0)),
            float(data.get('FR', 0)),
            float(data.get('g', 0)),
            float(data.get('a', 0)),
            float(data.get('car_capacity', 0)),
            float(data.get('car_tare', 0)),
            float(data.get('num_cars', 0)),
            float(data.get('speed', 0)),
            float(data.get('turnaround', 0)),
            float(data.get('distance', 8000)),
            float(data.get('shift_tonnage', 0)),
            float(data.get('hours', 8))
        )
        return jsonify(response)
    except Exception as exc:
        return jsonify({'error': str(exc)}), 400

@app.route('/api/braking', methods=['POST'])
def api_braking():
    data = request.get_json() or {}
    try:
        response = calculations.calc_braking(
            float(data.get('WL', 0)),
            float(data.get('num_cars', 0)),
            float(data.get('car_weight', 0)),
            float(data.get('rolling_res', 0)),
            float(data.get('grade', 0)),
            float(data.get('initial_speed', 0)),
            float(data.get('target_speed', 0)),
            float(data.get('adhesion', 0)),
            float(data.get('available_distance', 0)) if data.get('available_distance', None) not in [None, ''] else None
        )
        return jsonify(response)
    except Exception as exc:
        return jsonify({'error': str(exc)}), 400

@app.route('/api/maxgrade', methods=['POST'])
def api_maxgrade():
    data = request.get_json() or {}
    try:
        response = calculations.calc_max_grade(
            float(data.get('WL', 0)),
            float(data.get('WT', 0)),
            float(data.get('FL', 0)),
            float(data.get('FT', 0)),
            float(data.get('adhesion', 0)),
            data.get('mode', 'pull')
        )
        return jsonify(response)
    except Exception as exc:
        return jsonify({'error': str(exc)}), 400

@app.route('/api/dutycycle', methods=['POST'])
def api_dutycycle():
    data = request.get_json() or {}
    try:
        response = calculations.calc_duty_cycle(
            data.get('segments', []),
            float(data.get('loading_time', 0)),
            float(data.get('loading_amp', 0)),
            float(data.get('unloading_time', 0)),
            float(data.get('unloading_amp', 0)),
            float(data.get('elevation', 3300)),
            float(data.get('ambient_temp', 25)),
            float(data.get('Tc', 60))
        )
        return jsonify(response)
    except Exception as exc:
        return jsonify({'error': str(exc)}), 400

@app.route('/api/railweight', methods=['POST'])
def api_railweight():
    data = request.get_json() or {}
    try:
        response = calculations.calc_rail_weight(
            float(data.get('loco_weight', 0)),
            int(data.get('wheel_type', 4))
        )
        return jsonify(response)
    except Exception as exc:
        return jsonify({'error': str(exc)}), 400

@app.route('/api/advduty', methods=['POST'])
def api_advduty():
    data = request.get_json() or {}
    try:
        response = calculations.calc_advanced_duty_cycle(
            float(data.get('WL', 0)),
            int(data.get('num_cars', 0)),
            float(data.get('car_weight_loaded', 0)),
            float(data.get('rolling_res', 0)),
            float(data.get('max_speed', 0)),
            int(data.get('num_motors', 1)),
            float(data.get('rated_amp', 0)),
            data.get('segments', []),
            float(data.get('loading_time', 0)),
            float(data.get('loading_amp', 0)),
            float(data.get('unloading_time', 0)),
            float(data.get('unloading_amp', 0)),
            float(data.get('elevation', 3300)),
            float(data.get('ambient_temp', 25)),
            float(data.get('Tc', 60)),
            float(data.get('H1', 1)),
            float(data.get('I1', 200)),
            float(data.get('H2', 4)),
            float(data.get('I2', 150))
        )
        return jsonify(response)
    except Exception as exc:
        return jsonify({'error': str(exc)}), 400

@app.route('/api/export-pdf', methods=['POST'])
def export_pdf():
    data = request.get_json()
    module   = data.get('module', 'Unknown Module')
    results  = data.get('results', {})
    warnings = data.get('warnings', [])

    pdf = FPDF()
    pdf.add_page()
    pdf.set_margins(20, 20, 20)

    # ── Header bar
    pdf.set_fill_color(22, 27, 34)
    pdf.rect(0, 0, 210, 30, 'F')
    pdf.set_font('Helvetica', 'B', 14)
    pdf.set_text_color(230, 237, 243)
    pdf.set_xy(20, 10)
    pdf.cell(0, 10, 'RAIL HAULAGE ENGINEERING CALCULATOR', ln=True)

    # ── Subtitle
    pdf.set_font('Helvetica', '', 9)
    pdf.set_text_color(139, 148, 158)
    pdf.set_xy(20, 20)
    pdf.cell(0, 6, 'Mining Engineering Analysis - Chapter 8  |  Professional Report', ln=True)

    # ── Module title
    pdf.set_xy(20, 38)
    pdf.set_font('Helvetica', 'B', 13)
    pdf.set_text_color(56, 139, 253)
    pdf.cell(0, 8, module.upper(), ln=True)

    # ── Date
    pdf.set_font('Helvetica', '', 9)
    pdf.set_text_color(139, 148, 158)
    pdf.cell(0, 6, f'Generated: {datetime.datetime.now().strftime("%Y-%m-%d  %H:%M:%S")}', ln=True)

    # ── Divider
    pdf.set_draw_color(48, 54, 61)
    pdf.line(20, pdf.get_y() + 2, 190, pdf.get_y() + 2)
    pdf.ln(6)

    # ── Results section
    pdf.set_font('Helvetica', 'B', 10)
    pdf.set_text_color(56, 139, 253)
    pdf.cell(0, 7, 'CALCULATED RESULTS', ln=True)
    pdf.ln(2)

    pdf.set_font('Courier', '', 10)
    for key, val in results.items():
        pdf.set_text_color(139, 148, 158)
        pdf.cell(100, 7, str(key))
        pdf.set_text_color(57, 208, 160)
        if isinstance(val, float):
            pdf.cell(0, 7, f'{val:.4f}', ln=True)
        else:
            pdf.cell(0, 7, str(val), ln=True)

    # ── Warnings section
    if warnings:
        pdf.ln(4)
        pdf.set_font('Helvetica', 'B', 10)
        pdf.set_text_color(232, 179, 65)
        pdf.cell(0, 7, 'ENGINEERING CHECKS & WARNINGS', ln=True)
        pdf.ln(2)
        pdf.set_font('Helvetica', '', 9)
        for w in warnings:
            pdf.set_text_color(248, 81, 73)
            # Remove Unicode characters that Courier font doesn't support
            w_clean = ''.join(c if ord(c) < 128 else '?' for c in w)
            # Truncate if too long
            if len(w_clean) > 100:
                w_clean = w_clean[:97] + '...'
            pdf.cell(0, 6, f'  {w_clean}', ln=True)

    # ── Footer
    pdf.set_y(-20)
    pdf.set_font('Helvetica', '', 8)
    pdf.set_text_color(72, 79, 88)
    pdf.cell(0, 6,
        'Rail Haulage Engineering Calculator  |  Based on: Mining Engineering Analysis Ch.8  |  Bethlehem Steel Co. 1958',
        align='C')

    # ── Return as downloadable file
    pdf_bytes = pdf.output()
    filename = f'rail_report_{module.lower().replace(" ","_")}_{datetime.datetime.now().strftime("%Y%m%d_%H%M%S")}.pdf'
    return send_file(
        BytesIO(pdf_bytes),
        mimetype='application/pdf',
        as_attachment=True,
        download_name=filename
    )

if __name__ == '__main__':
    app.run(debug=True, port=5000)
