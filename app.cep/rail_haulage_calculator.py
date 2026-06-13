"""
Rail Haulage Engineering Calculator
Based on: Mining Engineering Analysis, Chapter 8 - Rail and Belt Haulage Systems
Reference: Bethlehem Steel Company, 1958 | Brauns and Orr, 1968
"""

import math

# ─────────────────────────────────────────────
#  UTILITY
# ─────────────────────────────────────────────

def separator(char="─", width=60):
    print(char * width)

def header(title):
    separator()
    print(f"  {title}")
    separator()

def get_float(prompt, default=None):
    while True:
        try:
            raw = input(prompt + (f" [{default}]" if default is not None else "") + ": ").strip()
            if raw == "" and default is not None:
                return float(default)
            return float(raw)
        except ValueError:
            print("  ⚠  Please enter a valid number.")

def get_int(prompt, choices=None):
    while True:
        try:
            val = int(input(prompt + ": ").strip())
            if choices and val not in choices:
                print(f"  ⚠  Choose from: {choices}")
            else:
                return val
        except ValueError:
            print("  ⚠  Please enter a valid integer.")

def pause():
    input("\nPress Enter to continue...")

# ─────────────────────────────────────────────
#  MODULE 1 – TURNOUT DESIGN  (EQ 8.1 – 8.8)
# ─────────────────────────────────────────────

def turnout_design():
    header("TURNOUT DESIGN  (EQ 8.1 – 8.8)")
    print("""
Variables:
  A  = distance from actual frog point to its toe (in)
  B  = thickness of frog point (in)
  N  = frog number
  G  = gage (in)
  H  = heel spread of switch (in)
  L  = length of switch (in)
  P  = thickness of switch point (in)
  Cast frog adjustment: adds 10 in to E, D, and C
""")

    A = get_float("  A – actual frog-point to toe (in)")
    B = get_float("  B – frog point thickness (in)")
    N = get_float("  N – frog number")
    G = get_float("  G – gage (in)")
    H = get_float("  H – heel spread of switch (in)")
    L = get_float("  L – length of switch (in)")
    P = get_float("  P – thickness of switch point (in)")
    cast = input("  Cast frog used? (y/n) [n]: ").strip().lower() == "y"

    # EQ 8.1
    S_rad = math.asin((H - P) / L)
    S_deg = math.degrees(S_rad)

    # EQ 8.2
    F_rad = math.atan(1 / (2 * N))   # standard frog angle from frog number
    F_deg = math.degrees(F_rad)
    E = A - (B * N)
    if cast:
        E += 10

    # EQ 8.3
    num = G - H - E * math.sin(F_rad)
    denom = math.tan(0.5 * (F_rad + S_rad))
    X = (L * math.cos(S_rad)) + (num / denom) + E * math.cos(F_rad)

    # EQ 8.4
    Y = X + B * N

    # EQ 8.5
    R_num = G - H - E * math.sin(F_rad)
    R_den = 2 * math.sin(0.5 * (F_rad + S_rad)) * math.sin(0.5 * (F_rad - S_rad))
    R = R_num / R_den if R_den != 0 else float("inf")

    # EQ 8.6
    D = X - L - E
    if cast:
        D += 10

    # EQ 8.7  (F and S in radians)
    C = R * (F_rad - S_rad)
    if cast:
        C += 10

    # EQ 8.8
    MO = R - R * math.cos(0.5 * (F_rad - S_rad))

    print("\n  ── RESULTS ──────────────────────────────────")
    print(f"  Switch angle          S  = {S_deg:.4f}°")
    print(f"  Frog angle (derived)  F  = {F_deg:.4f}°")
    print(f"  Theoretical toe dist  E  = {E:.3f} in")
    print(f"  Theoretical lead      X  = {X:.3f} in")
    print(f"  Actual lead           Y  = {Y:.3f} in")
    print(f"  Radius of closure     R  = {R:.3f} in")
    print(f"  Straight closure rail D  = {D:.3f} in")
    print(f"  Curved closure rail   C  = {C:.3f} in")
    print(f"  Middle ordinate       MO = {MO:.3f} in")
    pause()

# ─────────────────────────────────────────────
#  MODULE 2 – LOCOMOTIVE TRACTIVE EFFORT
#             (EQ 8.9 – 8.13)
# ─────────────────────────────────────────────

ADHESION_TABLE = {
    1: ("Clear dry rails – starting/accelerating, unsanded", 0.30),
    2: ("Clear dry rails – starting/accelerating, sanded",   0.40),
    3: ("Clear dry rails – continuous running, unsanded",    0.25),
    4: ("Clear dry rails – continuous running, sanded",      0.35),
    5: ("Clear dry rails – locomotive braking, unsanded",    0.20),
    6: ("Clear dry rails – locomotive braking, sanded",      0.30),
    7: ("Wet rails, unsanded",                               0.15),
    8: ("Wet rails, sanded",                                 0.25),
}

def locomotive_tractive_effort():
    header("LOCOMOTIVE TRACTIVE-EFFORT CALCULATIONS  (EQ 8.9 – 8.13)")

    print("\n  Adhesion table (Table 8.2):")
    for k, (desc, val) in ADHESION_TABLE.items():
        print(f"    [{k}] {desc:50s}  adhesion = {val}")
    adh_choice = get_int("\n  Select track/rail condition", list(ADHESION_TABLE.keys()))
    adhesion = ADHESION_TABLE[adh_choice][1]

    print("\n  Enter locomotive parameters:")
    WL_tons = get_float("  Locomotive weight (tons)")
    FL = get_float("  Locomotive rolling resistance (lb/ton) [20=roller, 30=plain]", 20)

    print("\n  Enter train (cars + payload) parameters:")
    WT_tons = get_float("  Total train weight (tons, excluding locomotive)")
    FT = get_float("  Train rolling resistance (lb/ton) [20=roller, 30=plain]", 20)

    g = get_float("  Grade (%, positive = uphill for loaded direction)", 0)
    a = get_float("  Acceleration/deceleration rate (mphps)", 0.15)

    grade_favor = input("  Is grade in FAVOR of loads (downhill loaded)? (y/n) [n]: ").strip().lower() == "y"

    # Available tractive effort
    TE_available = WL_tons * 2000 * adhesion   # in pounds

    # Required TE – EQ 8.10 / 8.12
    if not grade_favor:
        TE_required = (WL_tons * (FL + 20 * g + 100 * a) +
                       WT_tons * (FT + 20 * g + 100 * a))
    else:
        TE_required = (WL_tons * (FL - 20 * g + 100 * a) +
                       WT_tons * (FT - 20 * g + 100 * a))

    print("\n  ── RESULTS ──────────────────────────────────")
    print(f"  Adhesion factor              = {adhesion}")
    print(f"  Available tractive effort    = {TE_available:,.1f} lb")
    print(f"  Required tractive effort     = {TE_required:,.1f} lb")
    if TE_available >= TE_required:
        print("  ✅ Locomotive CAN haul the trip.")
    else:
        deficit = TE_required - TE_available
        print(f"  ❌ Locomotive CANNOT haul the trip. Deficit = {deficit:,.1f} lb")

    # EQ 8.9 – HP for a given velocity
    calc_hp = input("\n  Calculate locomotive horsepower? (y/n) [y]: ").strip().lower()
    if calc_hp != "n":
        V = get_float("  Velocity (mph)")
        E_eff = get_float("  Transmission efficiency (0–1)", 0.85)
        HP = (TE_available * V) / (375 * E_eff)
        print(f"\n  Locomotive horsepower (EQ 8.9) = {HP:.2f} HP")

    pause()

# ─────────────────────────────────────────────
#  MODULE 3 – MOTOR DUTY CYCLE  (EQ 8.14 – 8.16)
# ─────────────────────────────────────────────

def motor_duty_cycle():
    header("LOCOMOTIVE MOTOR DUTY CYCLE  (EQ 8.14 – 8.16)")
    print("""
  This module calculates the RMS current (I_rms) over a duty cycle
  and checks it against temperature-corrected allowable amperage.
""")

    n = get_int("  Number of track segments in the duty cycle")
    I_sq_t_sum = 0.0
    total_time = 0.0

    for i in range(n):
        print(f"\n  Segment {i+1}:")
        I_i = get_float(f"    Amperage (A)")
        t_i = get_float(f"    Time (min)")
        I_sq_t_sum += I_i**2 * t_i
        total_time += t_i

    I_rms = math.sqrt(I_sq_t_sum / total_time) if total_time > 0 else 0

    print(f"\n  Total cycle time = {total_time:.2f} min")
    print(f"  I_rms            = {I_rms:.3f} A  (EQ 8.14)")

    # Altitude / ambient correction (EQ 8.15 / 8.16)
    do_corr = input("\n  Apply altitude / ambient temperature correction? (y/n) [n]: ").strip().lower()
    if do_corr == "y":
        elevation = get_float("  Elevation (ft)")
        ambient   = get_float("  Ambient temperature (°C)")
        Tc        = get_float("  Rated allowable temperature rise (°C)")

        # EQ 8.16 – altitude reduction
        alt_reduction = max(0.0, (elevation - 3300) / 330)  # % reduction
        Tp = Tc * (1 - alt_reduction / 100)

        # Ambient correction
        if ambient > 25:
            Tp -= (ambient - 25)

        print(f"\n  Altitude reduction    = {alt_reduction:.2f}%")
        print(f"  Corrected allowable temperature rise Tp = {Tp:.2f}°C")

        # EQ 8.15 needs two curve points
        print("\n  Enter two points from manufacturer's time-to-rise temperature curve:")
        H1 = get_float("  H1 (hours)")
        I1 = get_float("  I1 (amp)")
        H2 = get_float("  H2 (hours)")
        I2 = get_float("  I2 (amp)")
        HT = get_float("  Total operation time HT (hours)")

        try:
            W = math.log(((I1**2 * H2)**0.5 * (Tp / Tc))**2 / I2**2)
            Z = math.log(((I1**2 * H1)**0.5 * (Tp / Tc))**2 / I1**2)
            ln_I = ((math.log(HT) - W) * (math.log(I1) - math.log(I2))) / (Z - W) + math.log(I2)
            I_allowed = math.exp(ln_I)
            print(f"\n  Allowable RMS current (EQ 8.15) = {I_allowed:.3f} A")
            if I_rms <= I_allowed:
                print("  ✅ Motor operates within allowable limits.")
            else:
                print(f"  ❌ Motor may overheat. Excess = {I_rms - I_allowed:.3f} A")
        except Exception as e:
            print(f"  ⚠  Could not compute corrected current: {e}")

    pause()

# ─────────────────────────────────────────────
#  MODULE 4 – RAIL WEIGHT SELECTION (Table 8.1)
# ─────────────────────────────────────────────

RAIL_TABLE = {
    6:  (30, None),
    8:  (30, None),
    10: (40, 30),
    13: (60, 40),
    15: (60, 40),
    20: (60, 60),
    25: (70, 60),
    30: (80, 70),
    35: (85, 80),
    40: (90, 85),
    50: (100, 90),
}

def rail_selection():
    header("RAIL WEIGHT SELECTION  (Table 8.1)")
    print("  Source: Bethlehem Steel Company, 1958\n")
    loco_wt = get_float("  Locomotive weight (tons)")

    # Find nearest match
    keys = sorted(RAIL_TABLE.keys())
    closest = min(keys, key=lambda k: abs(k - loco_wt))
    four_whl, six_whl = RAIL_TABLE[closest]

    print(f"\n  Nearest standard locomotive weight: {closest} tons")
    print(f"  Suggested rail weight – 4-wheel loco : {four_whl} lb/yd")
    if six_whl:
        print(f"  Suggested rail weight – 6-wheel loco : {six_whl} lb/yd")
    else:
        print("  Suggested rail weight – 6-wheel loco : N/A")

    print("\n  Full Table 8.1:")
    print(f"  {'Loco wt (ton)':>14} {'4-wheel (lb/yd)':>16} {'6-wheel (lb/yd)':>16}")
    separator("-", 50)
    for k in keys:
        fw, sw = RAIL_TABLE[k]
        sw_str = str(sw) if sw else "—"
        print(f"  {k:>14} {fw:>16} {sw_str:>16}")
    pause()

# ─────────────────────────────────────────────
#  MAIN MENU
# ─────────────────────────────────────────────

MENU = {
    1: ("Turnout Design",                    turnout_design),
    2: ("Locomotive Tractive-Effort",        locomotive_tractive_effort),
    3: ("Locomotive Motor Duty Cycle",       motor_duty_cycle),
    4: ("Rail Weight Selection (Table 8.1)", rail_selection),
    0: ("Exit",                              None),
}

def main():
    while True:
        print("\n")
        separator("═")
        print("   RAIL HAULAGE ENGINEERING CALCULATOR")
        print("   Ref: Mining Engineering Analysis – Chapter 8")
        separator("═")
        for k, (label, _) in MENU.items():
            print(f"   [{k}]  {label}")
        separator()
        choice = get_int("  Select an option", list(MENU.keys()))

        if choice == 0:
            print("\n  Goodbye!\n")
            break

        _, func = MENU[choice]
        try:
            func()
        except KeyboardInterrupt:
            print("\n  (Cancelled – returning to menu)")

if __name__ == "__main__":
    main()