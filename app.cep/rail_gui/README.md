# Rail Haulage Engineering Calculator – GUI Edition

Professional desktop application for rail haulage system engineering analysis based on **Mining Engineering Analysis, Chapter 8**.

## Features

### 🔧 Four Engineering Modules

1. **Turnout Design** (EQ 8.1–8.8)
   - Calculate turnout geometry dimensions (lead, radius, closure rails, etc.)
   - 2D schematic diagram visualization
   - Cast frog adjustment support

2. **Locomotive Tractive Effort** (EQ 8.9–8.13)
   - Analyze available vs required tractive effort
   - Adhesion table selection (Table 8.2)
   - Grade and acceleration analysis
   - Horsepower calculation support
   - Pass/fail status indication

3. **Motor Duty Cycle** (EQ 8.14–8.16)
   - RMS current calculation over multi-segment duty cycles
   - Dynamic segment editor
   - Optional altitude/temperature correction
   - Current profile visualization
   - Allowable current threshold comparison

4. **Rail Weight Selection** (Table 8.1)
   - Automatic rail weight recommendation based on locomotive weight
   - Interactive slider + direct input
   - Bethlehem Steel Company 1958 reference table
   - 4-wheel and 6-wheel locomotive support

### 🎨 Design

- **MATLAB/AutoCAD-inspired dark theme** (#1e1e1e background, #007acc accent)
- **Professional monospace typography** (Consolas/Courier New)
- **Embedded Matplotlib diagrams** for each module
- **Responsive 3-panel layout** (Modules | Inputs | Results)
- **Real-time validation** with color-coded error feedback

## Installation

### Prerequisites
- Python 3.7+

### Setup

1. **Navigate to the project directory:**
   ```bash
   cd d:\app.cep\rail_gui
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```
   
   Or manually:
   ```bash
   pip install customtkinter matplotlib numpy
   ```

## Running the Application

From the project directory:

```bash
python main.py
```

The application window will open at 1400×900 resolution (resizable).

## Usage Guide

### Basic Workflow

1. **Select a module** from the left sidebar
2. **Enter input parameters** in the center panel
3. **Press CALCULATE** or Enter key in any field
4. **View results** and diagrams in the right panel
5. **Switch modules** without losing data (each module is independent)

### Module Examples

#### Turnout Design
- Input frog parameters (A, B, N, G, H, L, P)
- Toggle cast frog adjustment
- Get 9 dimensional outputs + schematic

#### Tractive Effort
- Enter locomotive and train specifications
- Select adhesion condition from Table 8.2
- Optionally calculate horsepower
- See bar chart comparing available vs required TE

#### Motor Duty Cycle
- Add/remove duty cycle segments
- Enter amperage and time for each segment
- Optional altitude/temperature correction with manufacturer curve data
- View stepped current profile with I_rms indicator

#### Rail Selection
- Drag slider or type locomotive weight directly
- Get recommended rail weights for 4-wheel and 6-wheel locomotives
- See full Table 8.1 with selected row highlighted

## File Structure

```
rail_gui/
├── main.py                     ← Entry point (run this)
├── app.py                      ← Main window & 3-panel layout
├── calculations.py             ← All engineering equations (pure math)
├── theme.py                    ← Color palette, fonts, styling constants
├── requirements.txt            ← Python dependencies
├── README.md                   ← This file
│
├── widgets/
│   ├── __init__.py
│   ├── input_row.py           ← Reusable labeled input field widget
│   └── result_panel.py        ← Reusable result display widget
│
└── modules/
    ├── __init__.py
    ├── turnout.py             ← Module 1 UI
    ├── tractive_effort.py     ← Module 2 UI
    ├── duty_cycle.py          ← Module 3 UI
    └── rail_selection.py      ← Module 4 UI
```

## Design Specifications

### Color Palette (MATLAB/AutoCAD Theme)

| Element | Color | Use |
|---------|-------|-----|
| Main background | #1e1e1e | Window background |
| Panel/sidebar | #252526 | Left panel, frames |
| Input field | #2d2d2d | Entry boxes |
| Border | #3c3c3c | Dividers, field borders |
| **Primary accent** | **#007acc** | Buttons, highlights |
| Button hover | #005f9e | Interactive feedback |
| Primary text | #d4d4d4 | General labels |
| Variable text | #9cdcfe | Input labels (MATLAB blue) |
| **Result values** | **#4ec9b0** | Output display (teal) |
| Error/warning | #f44747 | Invalid input, failures |
| Success | #6a9955 | Pass status |
| Section header | #569cd6 | Blue headers |

### Typography

- **Font:** Consolas (or Courier New fallback)
- **Label:** 12pt
- **Header:** 14pt bold
- **Results:** 13pt bold
- **Title:** 16pt bold

### Layout

- **Window minimum:** 1400×900 px (resizable)
- **Left panel:** 200px (module buttons)
- **Center panel:** 500px (input form, scrollable)
- **Right panel:** 450px (results + diagram)

## Data Validation

- All numeric fields validate on **Enter** key or **Calculate** button
- Invalid entries show **red border** with error message
- Required fields must contain valid numbers
- Fields auto-clear error state when corrected

## Keyboard Shortcuts

- **Enter** in any field: Trigger Calculate for current module
- **Tab** between fields
- **Module buttons** can be clicked or use standard window focus

## References

Engineering formulas and tables from:
- **Mining Engineering Analysis, Chapter 8** – Rail and Belt Haulage Systems
- **Bethlehem Steel Company** (1958) – Rail Weight Selection
- **Brauns and Orr** (1968)

## Notes

- All calculations use SI and Imperial units as specified per chapter
- Results display with appropriate precision (3–4 significant figures)
- Matplotlib figures auto-scale based on window size
- Each module is independent; switching doesn't clear other modules' state

---

**Version:** 1.0  
**Python:** 3.7+  
**Last Updated:** 2026
