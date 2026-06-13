"""
QUICK START GUIDE
Rail Haulage Engineering Calculator (GUI Edition)
"""

print("""
╔════════════════════════════════════════════════════════════════════════════╗
║                                                                            ║
║         RAIL HAULAGE ENGINEERING CALCULATOR – QUICK START                 ║
║                                                                            ║
║  A professional desktop GUI for rail haulage system analysis              ║
║  Based on Mining Engineering Analysis, Chapter 8                          ║
║                                                                            ║
╚════════════════════════════════════════════════════════════════════════════╝

┌────────────────────────────────────────────────────────────────────────────┐
│ 1. INSTALLATION                                                            │
└────────────────────────────────────────────────────────────────────────────┘

  Option A: Automatic Setup (Windows)
  ───────────────────────────────────
  1. Open Command Prompt in the rail_gui directory
  2. Run: setup.bat
  3. Wait for completion
  4. Run: python main.py

  Option B: Manual Setup (Windows, Mac, Linux)
  ──────────────────────────────────────────
  1. Open terminal in the rail_gui directory
  2. Run: pip install -r requirements.txt
  3. Run: python main.py

┌────────────────────────────────────────────────────────────────────────────┐
│ 2. LAUNCH THE APPLICATION                                                 │
└────────────────────────────────────────────────────────────────────────────┘

  From the command line in the rail_gui directory:
  
    $ python main.py

  A window will open at 1400×900 pixels (resizable).

┌────────────────────────────────────────────────────────────────────────────┐
│ 3. USING THE APPLICATION                                                  │
└────────────────────────────────────────────────────────────────────────────┘

  The interface has three panels:

  ┌─────────────────────────────────────────────────────────────────────┐
  │ TITLE BAR: "Rail Haulage Engineering Calculator"                   │
  ├──────────────┬──────────────────────┬───────────────────────────────┤
  │              │                      │                               │
  │   MODULES    │   INPUT FORM         │   RESULTS & DIAGRAM           │
  │              │                      │                               │
  │ • Turnout    │ Labeled input fields │ • Calculation results        │
  │ • Tractive   │ with units           │ • Color-coded status         │
  │ • Duty Cycle │ and validation       │ • Matplotlib diagram         │
  │ • Rail Wt.   │                      │ • Auto-scaling chart         │
  │              │ [CALCULATE] button   │                               │
  └──────────────┴──────────────────────┴───────────────────────────────┘

  Workflow:
  ─────────
  1. Click a module on the LEFT PANEL
  2. Enter parameters in the CENTER PANEL
  3. Click [CALCULATE] or press Enter
  4. View results & diagrams on the RIGHT PANEL
  5. Switch modules freely (no data loss)

┌────────────────────────────────────────────────────────────────────────────┐
│ 4. MODULE DESCRIPTIONS                                                    │
└────────────────────────────────────────────────────────────────────────────┘

  MODULE 1: TURNOUT DESIGN (EQ 8.1–8.8)
  ─────────────────────────────────────
  • Calculate turnout geometry from frog parameters
  • Inputs:  A, B, N, G, H, L, P, cast frog toggle
  • Outputs: S, F, E, X, Y, R, D, C, MO (all in inches)
  • Diagram: 2D top-view turnout schematic with labeled dimensions

  Example: Design a No. 6 frog turnout
  • Enter: A=1.5, B=0.75, N=6, G=56.5, H=4.75, L=18, P=0.625
  • Get: Switch angle (S), lead (X), radius (R), closure rails (C, D), etc.

  ───────────────────────────────────────────────────────────────────────

  MODULE 2: LOCOMOTIVE TRACTIVE EFFORT (EQ 8.9–8.13)
  ────────────────────────────────────────────────
  • Analyze locomotive hauling capability
  • Compare available vs required tractive effort
  • Optional: Calculate horsepower at given velocity
  • Inputs:  Locomotive weight, train weight, grade, adhesion condition
  • Outputs: Available TE, Required TE, pass/fail, horsepower
  • Diagram: Bar chart comparing Available vs Required TE

  Example: Can a 15-ton locomotive haul 80-ton train on 3% grade?
  • Locomotive:  15 tons, 20 lb/ton rolling resistance
  • Train:       80 tons, 20 lb/ton rolling resistance
  • Grade:       3% uphill, 0.15 mphps acceleration
  • Adhesion:    Clear dry rails, sanded (0.40)
  • Get:         Available TE = 12,000 lb, Required TE = 6,500 lb → PASS

  ───────────────────────────────────────────────────────────────────────

  MODULE 3: MOTOR DUTY CYCLE (EQ 8.14–8.16)
  ───────────────────────────────────────
  • Calculate RMS current over multi-segment duty cycle
  • Optional: Altitude/temperature correction with manufacturer curve data
  • Inputs:  Amperage & time for each cycle segment
  • Outputs: I_rms, total cycle time, allowable current (if corrected)
  • Diagram: Stepped current profile with I_rms and allowable threshold

  Example: Design motor for 3-segment duty cycle
  • Segment 1:  200 A for 10 min
  • Segment 2:  150 A for 15 min
  • Segment 3:  100 A for 5 min
  • Get:        I_rms = 147.2 A
  • Optional:   Altitude correction, temperature rise compensation

  ───────────────────────────────────────────────────────────────────────

  MODULE 4: RAIL WEIGHT SELECTION (Table 8.1)
  ──────────────────────────────────────────
  • Recommend rail weight based on locomotive weight
  • Reference: Bethlehem Steel Company, 1958
  • Interactive slider + direct numeric input
  • Inputs:  Locomotive weight (tons)
  • Outputs: Suggested rail weight (4-wheel & 6-wheel locomotives, lb/yd)
  • Table:   Full Table 8.1 with selected row highlighted

  Example: What rail weight for a 20-ton locomotive?
  • Enter/Drag: 20 tons
  • Get:        4-wheel loco: 60 lb/yd, 6-wheel loco: 60 lb/yd
  • See:        Full table showing 6–50 ton locomotives

┌────────────────────────────────────────────────────────────────────────────┐
│ 5. INPUT VALIDATION & ERROR HANDLING                                      │
└────────────────────────────────────────────────────────────────────────────┘

  ✓ All numeric fields validate on Enter or Calculate click
  ✓ Invalid input: Red border + error message
  ✓ Fixes appear automatically when you correct the field
  ✓ Required fields must have valid numbers
  ✓ Calculations only proceed if all inputs are valid

  Common errors:
  ─────────────
  • "Invalid input" → Not a valid number (check decimals, no letters)
  • "Division by zero" → Parameter is zero but shouldn't be
  • "Math domain error" → Input creates impossible math (e.g., sqrt of negative)

┌────────────────────────────────────────────────────────────────────────────┐
│ 6. DESIGN FEATURES                                                        │
└────────────────────────────────────────────────────────────────────────────┘

  Dark Theme (MATLAB/AutoCAD aesthetic)
  ─────────────────────────────────────
  • Main background:    #1e1e1e (dark gray)
  • Panels:             #252526 (slightly lighter)
  • Accent color:       #007acc (AutoCAD blue)
  • Result text:        #4ec9b0 (teal)
  • Error text:         #f44747 (red)
  • Success text:       #6a9955 (green)

  Typography
  ──────────
  • Font: Consolas/Courier New (monospace, engineering feel)
  • Labels: 12pt
  • Headers: 14pt bold
  • Results: 13pt bold

  Embedded Diagrams
  ─────────────────
  • Real-time matplotlib figures
  • Auto-scaling to window size
  • Professional grid and labels
  • Dark background matching UI

┌────────────────────────────────────────────────────────────────────────────┐
│ 7. FILE STRUCTURE                                                         │
└────────────────────────────────────────────────────────────────────────────┘

  rail_gui/
  ├── main.py                     ← RUN THIS FILE
  ├── app.py                      ← Main window & 3-panel layout
  ├── calculations.py             ← Pure math (all engineering equations)
  ├── theme.py                    ← Colors, fonts, styling
  ├── requirements.txt            ← Python dependencies
  ├── setup.bat                   ← Windows auto-installer
  ├── README.md                   ← Full documentation
  │
  ├── widgets/
  │   ├── input_row.py           ← Labeled input field widget
  │   └── result_panel.py        ← Result display widget
  │
  └── modules/
      ├── turnout.py             ← Module 1 (Turnout Design)
      ├── tractive_effort.py     ← Module 2 (Tractive Effort)
      ├── duty_cycle.py          ← Module 3 (Motor Duty Cycle)
      └── rail_selection.py      ← Module 4 (Rail Weight Selection)

┌────────────────────────────────────────────────────────────────────────────┐
│ 8. TROUBLESHOOTING                                                        │
└────────────────────────────────────────────────────────────────────────────┘

  Problem: "ModuleNotFoundError: No module named 'customtkinter'"
  Solution: Run:  pip install customtkinter

  Problem: Matplotlib errors
  Solution: Run:  pip install matplotlib

  Problem: Window doesn't appear
  Solution: Make sure you're in the rail_gui directory
            Try:  python -m main
            Or:   python ./main.py

  Problem: Buttons unresponsive
  Solution: This might be a rendering lag on first load
            Wait 2-3 seconds and try again

┌────────────────────────────────────────────────────────────────────────────┐
│ 9. EXAMPLE: COMPLETE TURNOUT DESIGN WORKFLOW                             │
└────────────────────────────────────────────────────────────────────────────┘

  1. Launch: python main.py
  2. Click "Turnout Design" in the left panel
  3. Enter parameters:
     • A = 1.5 in
     • B = 0.75 in
     • N = 6
     • G = 56.5 in
     • H = 4.75 in
     • L = 18 in
     • P = 0.625 in
     ☐ Cast frog unchecked
  4. Click [CALCULATE]
  5. Results appear:
     • Switch angle S = 15.2689°
     • Lead X = 42.156 in
     • Radius R = 280.234 in
     • etc.
  6. 2D schematic diagram updates in the right panel
  7. Try toggling cast frog, see E, D, C change by +10 in
  8. Switch to another module or recalculate

┌────────────────────────────────────────────────────────────────────────────┐
│ 10. REFERENCES                                                            │
└────────────────────────────────────────────────────────────────────────────┘

  All equations and tables from:
  • Mining Engineering Analysis, Chapter 8 – Rail and Belt Haulage Systems
  • Bethlehem Steel Company (1958) – Rail Weight Selection Table
  • Brauns and Orr (1968)

  Adhesion conditions from Table 8.2:
  • Clear dry rails: 0.25–0.40 depending on sanding & application
  • Wet rails: 0.15–0.25

╔════════════════════════════════════════════════════════════════════════════╗
║  Ready to start? Run: python main.py                                      ║
║  Full docs: See README.md in the rail_gui directory                       ║
╚════════════════════════════════════════════════════════════════════════════╝
""")
