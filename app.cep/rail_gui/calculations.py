"""
Engineering calculations module
Contains all equation implementations from Chapter 8
No I/O or GUI logic – purely mathematical functions
"""

import math

# ─────────────────────────────────────────────
#  MODULE 1 – TURNOUT DESIGN  (EQ 8.1 – 8.8)
# ─────────────────────────────────────────────

def calc_turnout(A, B, N, G, H, L, P, cast=False):
    """
    Turnout Design calculations
    Reference: Mining Engineering Analysis Chapter 8
    Source: Bethlehem Steel Company 1958

    Variables:
        A  = distance from actual frog point to its toe (inches)
        B  = thickness of frog point (inches)
        N  = frog number (dimensionless)
        G  = gage (inches)
        H  = heel spread of switch (inches)
        L  = length of switch (inches)
        P  = thickness of switch point (inches)
        cast = True if cast frog is used (adds 10 in to E, D, C)
    """

    # EQ 8.1 — Switch angle S in radians and degrees
    S_rad = math.asin((H - P) / L)
    S_deg = math.degrees(S_rad)

    # Frog angle F derived from frog number N
    # Standard formula: F = arctan(1 / (2*N))
    F_rad = math.atan(1.0 / (2.0 * N))
    F_deg = math.degrees(F_rad)

    # EQ 8.2 — Theoretical toe distance E
    # Note: A is distance from ACTUAL frog point to toe
    # E = A - (B * N), add 10 in if cast frog
    E = A - (B * N)
    if cast:
        E += 10.0

    # Intermediate value used in EQ 8.3 and EQ 8.5
    # numerator = G - H - E * sin(F)
    numerator = G - H - E * math.sin(F_rad)

    # EQ 8.3 — Theoretical lead X
    # X = (L * cos(S)) + (numerator / tan(0.5*(F+S))) + E * cos(F)
    half_FplusS = 0.5 * (F_rad + S_rad)
    tan_half_FplusS = math.tan(half_FplusS)
    X = (L * math.cos(S_rad)) + (numerator / tan_half_FplusS) + (E * math.cos(F_rad))

    # EQ 8.4 — Actual lead Y
    Y = X + (B * N)

    # EQ 8.5 — Radius of curved closure rail R
    # R = numerator / (2 * sin(0.5*(F+S)) * sin(0.5*(F-S)))
    half_FminusS = 0.5 * (F_rad - S_rad)
    sin_half_FplusS  = math.sin(half_FplusS)
    sin_half_FminusS = math.sin(half_FminusS)
    denominator_R = 2.0 * sin_half_FplusS * sin_half_FminusS
    if abs(denominator_R) < 1e-10:
        R = 0.0
    else:
        R = numerator / denominator_R

    # EQ 8.6 — Length of straight closure rail D
    # D = X - L - E, add 10 in if cast frog
    D = X - L - E
    if cast:
        D += 10.0

    # EQ 8.7 — Length of curved closure rail C
    # C = R * (F - S)   NOTE: F and S must be in RADIANS
    C = R * (F_rad - S_rad)
    if cast:
        C += 10.0

    # EQ 8.8 — Middle ordinate MO
    # MO = R - R * cos(0.5 * (F - S))
    MO = R - R * math.cos(half_FminusS)

    return {
        'S_deg': round(S_deg, 4),
        'F_deg': round(F_deg, 4),
        'E':     round(E,     4),
        'X':     round(X,     4),
        'Y':     round(Y,     4),
        'R':     round(R,     4),
        'D':     round(D,     4),
        'C':     round(C,     4),
        'MO':    round(MO,    4),
        'cast_adjustment': cast
    }


# ─────────────────────────────────────────────
#  MODULE 2 – LOCOMOTIVE TRACTIVE EFFORT
#             (EQ 8.9 – 8.13)
# ─────────────────────────────────────────────

ADHESION_TABLE = {
    1: ("Clear dry – starting/accel, unsanded", 0.30),
    2: ("Clear dry – starting/accel, sanded", 0.40),
    3: ("Clear dry – running, unsanded", 0.25),
    4: ("Clear dry – running, sanded", 0.35),
    5: ("Clear dry – braking, unsanded", 0.20),
    6: ("Clear dry – braking, sanded", 0.30),
    7: ("Wet rails, unsanded", 0.15),
    8: ("Wet rails, sanded", 0.25),
}


def locomotive_tractive_effort(WL_tons, FL, WT_tons, FT, grade_pct, accel_mphps,
                                adhesion_coeff, grade_favor, velocity_mph=None, eff=0.85):
    """
    Calculate locomotive tractive effort and horsepower.
    
    Args:
        WL_tons: Locomotive weight (tons)
        FL: Locomotive rolling resistance (lb/ton)
        WT_tons: Train weight excluding locomotive (tons)
        FT: Train rolling resistance (lb/ton)
        grade_pct: Grade percentage
        accel_mphps: Acceleration (mphps)
        adhesion_coeff: Adhesion coefficient (0.15–0.40)
        grade_favor: Boolean, True if grade in favor of loads (downhill)
        velocity_mph: Optional, velocity for HP calculation
        eff: Transmission efficiency (0–1)
    
    Returns:
        dict with keys: available_te, required_te, te_excess, pass_fail,
                       horsepower (if velocity provided)
    """
    try:
        # Available tractive effort
        TE_available = WL_tons * 2000 * adhesion_coeff

        # Required TE – EQ 8.10 / 8.12
        if not grade_favor:
            TE_required = (WL_tons * (FL + 20 * grade_pct + 100 * accel_mphps) +
                          WT_tons * (FT + 20 * grade_pct + 100 * accel_mphps))
        else:
            TE_required = (WL_tons * (FL - 20 * grade_pct + 100 * accel_mphps) +
                          WT_tons * (FT - 20 * grade_pct + 100 * accel_mphps))

        te_excess = TE_available - TE_required
        pass_fail = "PASS" if te_excess >= 0 else "FAIL"

        result = {
            "available_te": TE_available,
            "required_te": TE_required,
            "te_excess": te_excess,
            "pass_fail": pass_fail,
            "horsepower": None,
        }

        # EQ 8.9 – calculate HP if velocity provided
        if velocity_mph is not None and velocity_mph > 0:
            HP = (TE_available * velocity_mph) / (375 * eff)
            result["horsepower"] = HP

        return result
    except Exception as e:
        raise ValueError(f"Tractive effort calculation error: {e}")


def fleet_sizing(loco_weight_tons, adhesion_factor, rolling_resistance_lb_per_ton,
                 grade_pct, accel_mphps, car_capacity_tons, car_tare_tons,
                 cars_per_trip, avg_speed_mph, turnaround_delay_min,
                 trip_distance_ft=8000, shift_tonnage_tons=0, operating_hours=8):
    """
    Calculate fleet sizing metrics for a locomotive fleet.

    Args:
        loco_weight_tons: Locomotive weight in tons
        adhesion_factor: Adhesion factor (decimal)
        rolling_resistance_lb_per_ton: Rolling resistance in lb/ton
        grade_pct: Grade percentage
        accel_mphps: Acceleration rate in mph per second
        car_capacity_tons: Car capacity in tons
        car_tare_tons: Car tare weight in tons
        cars_per_trip: Number of cars per trip
        avg_speed_mph: Average trip speed in mph
        turnaround_delay_min: Turnaround delay per trip in minutes
        trip_distance_ft: Trip distance in feet
        shift_tonnage_tons: Required tonnage per shift
        operating_hours: Operating hours per shift

    Returns:
        dict with fleet sizing results
    """
    try:
        payload_per_trip = cars_per_trip * car_capacity_tons
        total_train_weight = loco_weight_tons + cars_per_trip * (car_capacity_tons + car_tare_tons)
        available_te = loco_weight_tons * 2000 * adhesion_factor
        required_te = total_train_weight * (rolling_resistance_lb_per_ton + 20 * grade_pct + 100 * accel_mphps)

        if avg_speed_mph <= 0:
            raise ValueError("Average speed must be greater than zero")

        travel_time_one_way = trip_distance_ft / (avg_speed_mph * 5280 / 60)
        round_trip_time = (2 * travel_time_one_way) + turnaround_delay_min

        if round_trip_time <= 0:
            raise ValueError("Round trip time must be greater than zero")

        trips_per_shift = (operating_hours * 60) / round_trip_time
        tons_per_loco_per_shift = trips_per_shift * payload_per_trip

        if tons_per_loco_per_shift <= 0:
            raise ValueError("Tons per loco per shift must be greater than zero")

        locos_needed = math.ceil(shift_tonnage_tons / tons_per_loco_per_shift)
        pass_fail = "PASS" if available_te >= required_te else "FAIL"

        return {
            "payload_per_trip": payload_per_trip,
            "total_train_weight": total_train_weight,
            "available_te": available_te,
            "required_te": required_te,
            "pass_fail": pass_fail,
            "travel_time_one_way": travel_time_one_way,
            "round_trip_time": round_trip_time,
            "trips_per_shift": trips_per_shift,
            "tons_per_loco_per_shift": tons_per_loco_per_shift,
            "locos_needed": locos_needed,
        }
    except Exception as e:
        raise ValueError(f"Fleet sizing calculation error: {e}")


def max_grade_analysis(WL_tons, WT_tons, FL, FT, adhesion_factor, mode="A"):
    """
    Calculate maximum grade analysis.

    Args:
        WL_tons: Locomotive weight in tons
        WT_tons: Train weight excluding locomotive in tons
        FL: Loco rolling resistance in lb/ton
        FT: Train rolling resistance in lb/ton
        adhesion_factor: Adhesion factor (decimal)
        mode: 'A' or 'B'

    Returns:
        dict with available_te, max_grade_pct, and interpretation
    """
    try:
        available_te = WL_tons * 2000 * adhesion_factor
        total_weight = WL_tons + WT_tons
        if total_weight <= 0:
            raise ValueError("Total weight must be greater than zero")

        if mode == "A":
            max_grade = (available_te - WL_tons * FL - WT_tons * FT) / (20 * total_weight)
            interpretation = (
                "Maximum uphill grade the locomotive can pull without decelerating."
                if max_grade >= 0 else
                "The locomotive cannot sustain any uphill grade without decelerating."
            )
        elif mode == "B":
            max_grade = (WL_tons * FL + WT_tons * FT) / (20 * total_weight)
            interpretation = (
                "Maximum downgrade magnitude where braking becomes impossible on sanded rails."
                if max_grade >= 0 else
                "No downgrade condition results in braking failure with these inputs."
            )
        else:
            raise ValueError("Invalid mode for max grade analysis")

        return {
            "available_te": available_te,
            "max_grade_pct": max_grade,
            "interpretation": interpretation,
            "mode": mode,
            "total_weight": total_weight,
        }
    except Exception as e:
        raise ValueError(f"Max grade analysis calculation error: {e}")


# ─────────────────────────────────────────────
#  MODULE 6 – BRAKING & ACCELERATION DISTANCE


def braking_distance(loco_weight_tons, num_cars, car_weight_tons,
                      rolling_resistance_lb_per_ton, grade_pct,
                      initial_speed_mph, target_speed_mph,
                      adhesion_factor, available_distance_ft=None):
    """
    Calculate braking and acceleration distance metrics.

    Args:
        loco_weight_tons: Locomotive weight (tons)
        num_cars: Number of cars
        car_weight_tons: Weight per car (tons)
        rolling_resistance_lb_per_ton: Rolling resistance (lb/ton)
        grade_pct: Grade percentage (positive uphill, negative downhill)
        initial_speed_mph: Initial speed (mph)
        target_speed_mph: Target speed (mph, 0 for full stop)
        adhesion_factor: Adhesion factor (decimal)
        available_distance_ft: Optional available stopping distance (ft)

    Returns:
        dict with braking calculation results
    """
    try:
        if initial_speed_mph < 0 or target_speed_mph < 0:
            raise ValueError("Speeds must be non-negative")

        if target_speed_mph >= initial_speed_mph:
            raise ValueError("Target speed must be less than initial speed for braking calculations")

        total_weight_tons = loco_weight_tons + (num_cars * car_weight_tons)
        net_braking_force = total_weight_tons * 2000 * adhesion_factor - total_weight_tons * (rolling_resistance_lb_per_ton + 20 * abs(grade_pct))
        mass_slugs = total_weight_tons * 2000 / 32.2

        if mass_slugs <= 0:
            raise ValueError("Total weight must be greater than zero")

        decel_ft_s2 = net_braking_force / mass_slugs
        if decel_ft_s2 <= 0:
            raise ValueError("Calculated deceleration is zero or negative; brake effort insufficient")

        v_i_fps = initial_speed_mph * 5280 / 3600
        v_f_fps = target_speed_mph * 5280 / 3600

        stopping_distance_ft = max(0.0, (v_i_fps**2 - v_f_fps**2) / (2 * decel_ft_s2))
        time_to_stop_sec = max(0.0, (v_i_fps - v_f_fps) / decel_ft_s2)

        speed_end_mph = None
        can_stop = None
        if available_distance_ft is not None:
            if available_distance_ft < 0:
                raise ValueError("Available stopping distance must be non-negative")

            remaining_energy = v_i_fps**2 - 2 * decel_ft_s2 * available_distance_ft
            speed_end_fps = math.sqrt(max(0.0, remaining_energy))
            speed_end_mph = speed_end_fps * 3600 / 5280
            can_stop = stopping_distance_ft <= available_distance_ft

        return {
            "total_weight_tons": total_weight_tons,
            "net_braking_force": net_braking_force,
            "decel_ft_s2": decel_ft_s2,
            "stopping_distance_ft": stopping_distance_ft,
            "time_to_stop_sec": time_to_stop_sec,
            "speed_end_mph": speed_end_mph,
            "can_stop": can_stop,
            "available_distance_ft": available_distance_ft,
        }
    except Exception as e:
        raise ValueError(f"Braking distance calculation error: {e}")


# ─────────────────────────────────────────────
#  MODULE 3 – MOTOR DUTY CYCLE  (EQ 8.14 – 8.16)
# ─────────────────────────────────────────────

def motor_duty_cycle(segments_data):
    """
    Calculate RMS current over duty cycle.
    
    Args:
        segments_data: List of tuples (amperage_A, time_min) for each segment
    
    Returns:
        dict with keys: I_rms, total_time
    """
    try:
        I_sq_t_sum = 0.0
        total_time = 0.0

        for I_i, t_i in segments_data:
            I_sq_t_sum += I_i**2 * t_i
            total_time += t_i

        I_rms = math.sqrt(I_sq_t_sum / total_time) if total_time > 0 else 0

        return {
            "I_rms": I_rms,
            "total_time": total_time,
        }
    except Exception as e:
        raise ValueError(f"Motor duty cycle calculation error: {e}")


def motor_duty_cycle_corrected(I_rms, elevation_ft, ambient_c, Tc, H1, I1, H2, I2, HT):
    """
    Calculate corrected allowable current with altitude/temperature compensation.
    
    Args:
        I_rms: RMS current (A)
        elevation_ft: Elevation (feet)
        ambient_c: Ambient temperature (°C)
        Tc: Rated allowable temperature rise (°C)
        H1, I1, H2, I2: Points from manufacturer's curve
        HT: Total operation time (hours)
    
    Returns:
        dict with keys: I_allowed, pass_fail, margin
    """
    try:
        # EQ 8.16 – altitude reduction
        alt_reduction = max(0.0, (elevation_ft - 3300) / 330)  # % reduction
        Tp = Tc * (1 - alt_reduction / 100)

        # Ambient correction
        if ambient_c > 25:
            Tp -= (ambient_c - 25)

        # EQ 8.15 – interpolation on manufacturer curve
        W = math.log(((I1**2 * H2)**0.5 * (Tp / Tc))**2 / I2**2)
        Z = math.log(((I1**2 * H1)**0.5 * (Tp / Tc))**2 / I1**2)
        
        if abs(Z - W) < 1e-10:
            raise ValueError("Invalid curve points: Z ≈ W")
        
        ln_I = ((math.log(HT) - W) * (math.log(I1) - math.log(I2))) / (Z - W) + math.log(I2)
        I_allowed = math.exp(ln_I)

        margin = I_allowed - I_rms
        pass_fail = "PASS" if margin >= 0 else "FAIL"

        return {
            "I_allowed": I_allowed,
            "pass_fail": pass_fail,
            "margin": margin,
            "altitude_reduction_pct": alt_reduction,
            "Tp": Tp,
        }
    except Exception as e:
        raise ValueError(f"Motor correction calculation error: {e}")


def advanced_duty_cycle(loco_weight_tons, num_cars, car_weight_loaded_tons,
                        rolling_resistance_lb_per_ton, max_speed_mph,
                        num_motors, rated_amperage,
                        segments_data, load_time_min, load_amperage,
                        unload_time_min, unload_amperage,
                        elevation_ft=3300, ambient_c=25, Tc=60,
                        H1=1, I1=200, H2=4, I2=150, HT=8):
    """
    Calculate advanced duty cycle with track profile and load/unload events.

    Args:
        loco_weight_tons: Locomotive weight in tons
        num_cars: Number of cars
        car_weight_loaded_tons: Weight per loaded car in tons
        rolling_resistance_lb_per_ton: Rolling resistance in lb/ton
        max_speed_mph: Maximum speed in mph
        num_motors: Number of motors on locomotive
        rated_amperage: Rated amperage per motor (A)
        segments_data: List of tuples (length_ft, grade_pct, direction)
                      where direction is 'Loaded' or 'Empty'
        load_time_min: Loading time in minutes
        load_amperage: Amperage during loading (A)
        unload_time_min: Unloading time in minutes
        unload_amperage: Amperage during unloading (A)
        elevation_ft: Elevation in feet
        ambient_c: Ambient temperature in °C
        Tc: Rated allowable temperature rise in °C
        H1, I1, H2, I2, HT: Manufacturer curve points and operation time

    Returns:
        dict with segment details, cycle metrics, and thermal status
    """
    try:
        # Calculate max TE from loco adhesion (assume 0.25 adhesion for max TE)
        max_te = loco_weight_tons * 2000 * 0.25

        # Build segment list with calculations
        segment_details = []
        loaded_time_total = 0.0
        empty_time_total = 0.0
        I_sq_t_loaded = 0.0
        I_sq_t_empty = 0.0

        for length_ft, grade_pct, direction in segments_data:
            if direction == "Loaded":
                weight = loco_weight_tons + num_cars * car_weight_loaded_tons
            else:  # Empty
                weight = loco_weight_tons

            te_segment = weight * (rolling_resistance_lb_per_ton + 20 * abs(grade_pct))
            if max_speed_mph <= 0:
                raise ValueError("Max speed must be greater than zero")

            time_min = length_ft / (max_speed_mph * 5280 / 60)
            i_segment = (te_segment / max_te) * rated_amperage if max_te > 0 else 0

            segment_details.append({
                "length_ft": length_ft,
                "grade_pct": grade_pct,
                "direction": direction,
                "weight": weight,
                "te_segment": te_segment,
                "time_min": time_min,
                "amperage": i_segment,
            })

            if direction == "Loaded":
                loaded_time_total += time_min
                I_sq_t_loaded += i_segment**2 * time_min
            else:
                empty_time_total += time_min
                I_sq_t_empty += i_segment**2 * time_min

        # Build full cycle: loaded + unload + empty + load
        total_time = loaded_time_total + unload_time_min + empty_time_total + load_time_min
        I_sq_t_total = I_sq_t_loaded + (unload_amperage**2 * unload_time_min) + \
                       I_sq_t_empty + (load_amperage**2 * load_time_min)

        if total_time <= 0:
            raise ValueError("Total cycle time must be greater than zero")

        I_rms = math.sqrt(I_sq_t_total / total_time)
        I_rms_per_motor = I_rms / num_motors if num_motors > 0 else 0

        # Apply corrections
        alt_reduction = max(0.0, (elevation_ft - 3300) / 330)
        Tp = Tc * (1 - alt_reduction / 100)
        if ambient_c > 25:
            Tp -= (ambient_c - 25)

        W = math.log(((I1**2 * H2)**0.5 * (Tp / Tc))**2 / I2**2)
        Z = math.log(((I1**2 * H1)**0.5 * (Tp / Tc))**2 / I1**2)

        if abs(Z - W) < 1e-10:
            I_allowed_per_motor = I_rms_per_motor
        else:
            ln_I = ((math.log(HT) - W) * (math.log(I1) - math.log(I2))) / (Z - W) + math.log(I2)
            I_allowed_per_motor = math.exp(ln_I)

        margin = I_allowed_per_motor - I_rms_per_motor
        status = "OK" if margin >= 0 else "OVERHEATING"

        return {
            "segment_details": segment_details,
            "loaded_time_total": loaded_time_total,
            "empty_time_total": empty_time_total,
            "total_cycle_time": total_time,
            "I_rms_per_motor": I_rms_per_motor,
            "I_allowed_per_motor": I_allowed_per_motor,
            "margin": margin,
            "status": status,
            "altitude_reduction_pct": alt_reduction,
            "Tp": Tp,
        }
    except Exception as e:
        raise ValueError(f"Advanced duty cycle calculation error: {e}")


# ─────────────────────────────────────────────
#  MODULE 4 – RAIL WEIGHT SELECTION (Table 8.1)
# ─────────────────────────────────────────────

RAIL_TABLE = {
    6: (30, None),
    8: (30, None),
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


def rail_selection(loco_weight_tons):
    """
    Select appropriate rail weight based on locomotive weight.
    
    Args:
        loco_weight_tons: Locomotive weight (tons)
    
    Returns:
        dict with keys: selected_weight, four_wheel_rail, six_wheel_rail, table
    """
    try:
        keys = sorted(RAIL_TABLE.keys())
        closest = min(keys, key=lambda k: abs(k - loco_weight_tons))
        four_whl, six_whl = RAIL_TABLE[closest]

        return {
            "selected_weight": closest,
            "four_wheel_rail": four_whl,
            "six_wheel_rail": six_whl,
            "table": RAIL_TABLE,
        }
    except Exception as e:
        raise ValueError(f"Rail selection calculation error: {e}")


def calc_tractive_effort(WL, FL, WT, FT, g, a, adhesion, direction, V, efficiency):
    grade_favor = str(direction).strip().lower() in ['brake', 'down', 'favour', 'favor']
    result = locomotive_tractive_effort(WL, FL, WT, FT, g, a, adhesion, grade_favor, velocity_mph=V, eff=efficiency)
    return {
        "TE_available": result["available_te"],
        "TE_required": result["required_te"],
        "pass_fail": result["pass_fail"],
        "HP": result["horsepower"],
        "surplus": result["te_excess"],
    }


def calc_fleet_sizing(WL, adhesion, FR, g, a, car_capacity, car_tare,
                      num_cars, distance, speed, turnaround,
                      shift_tonnage, hours):
    result = fleet_sizing(WL, adhesion, FR, g, a, car_capacity, car_tare,
                          num_cars, speed, turnaround, distance,
                          shift_tonnage, hours)
    return {
        "payload_per_trip": result["payload_per_trip"],
        "round_trip_time": result["round_trip_time"],
        "trips_per_shift": result["trips_per_shift"],
        "tons_per_loco": result["tons_per_loco_per_shift"],
        "locomotives_required": result["locos_needed"],
        "TE_available": result["available_te"],
        "TE_required": result["required_te"],
        "TE_pass": result["pass_fail"],
    }


def calc_braking(WL, num_cars, car_weight, rolling_res, grade,
                 initial_speed, target_speed, adhesion,
                 available_distance=None):
    result = braking_distance(WL, num_cars, car_weight,
                              rolling_res, grade,
                              initial_speed, target_speed,
                              adhesion, available_distance)
    decel_mphps = result["decel_ft_s2"] * 3600 / 5280
    return {
        "total_weight": result["total_weight_tons"],
        "net_braking_force": result["net_braking_force"],
        "decel_fps2": result["decel_ft_s2"],
        "decel_mphps": decel_mphps,
        "stopping_distance": result["stopping_distance_ft"],
        "stop_time": result["time_to_stop_sec"],
        "can_stop": result["can_stop"],
        "speed_at_available": result["speed_end_mph"],
    }


def calc_max_grade(WL, WT, FL, FT, adhesion, mode='pull'):
    if isinstance(mode, str):
        mode_key = 'A' if mode.strip().lower() == 'pull' else 'B'
    else:
        mode_key = 'A'
    result = max_grade_analysis(WL, WT, FL, FT, adhesion, mode=mode_key)
    return {
        "TE_available": result["available_te"],
        "max_grade": result["max_grade_pct"],
        "mode": result["mode"],
        "interpretation": result["interpretation"],
    }


def calc_duty_cycle(segments, loading_time, loading_amp,
                    unloading_time, unloading_amp,
                    elevation, ambient_temp, Tc):
    if segments and isinstance(segments, list) and isinstance(segments[0], dict) and 'amperage' in segments[0] and 'time' in segments[0]:
        segment_data = [(float(s['amperage']), float(s['time'])) for s in segments]
    else:
        segment_data = [
            (float(loading_amp), float(loading_time)),
            (float(unloading_amp), float(unloading_time)),
        ]
    duty = motor_duty_cycle(segment_data)
    corrected = motor_duty_cycle_corrected(duty['I_rms'], elevation, ambient_temp, Tc, H1=1, I1=200, H2=4, I2=150, HT=max(float(loading_time) + float(unloading_time), 1))
    return {
        "I_rms": duty["I_rms"],
        "total_time": duty["total_time"],
        "alt_reduction": corrected["altitude_reduction_pct"],
        "Tp": corrected["Tp"],
        "motor_status": corrected["pass_fail"],
        "I_allowed": corrected["I_allowed"],
        "margin": corrected["margin"],
    }


def calc_rail_weight(loco_weight, wheel_type=4):
    result = rail_selection(loco_weight)
    return {
        "matched_weight": result["selected_weight"],
        "suggested_rail": {
            "four_wheel": result["four_wheel_rail"],
            "six_wheel": result["six_wheel_rail"],
        },
        "four_wheel": result["four_wheel_rail"],
        "six_wheel": result["six_wheel_rail"],
    }


def calc_advanced_duty_cycle(WL, num_cars, car_weight_loaded,
                             rolling_res, max_speed,
                             num_motors, rated_amp,
                             segments, loading_time,
                             loading_amp, unloading_time,
                             unloading_amp, elevation,
                             ambient_temp, Tc,
                             H1, I1, H2, I2):
    segment_data = []
    if segments and isinstance(segments, list):
        for seg in segments:
            if isinstance(seg, dict):
                segment_data.append((float(seg.get('length', 0)), float(seg.get('grade', 0)), str(seg.get('direction', 'Loaded'))))
            else:
                segment_data.append(tuple(seg))
    result = advanced_duty_cycle(
        WL, num_cars, car_weight_loaded, rolling_res,
        max_speed, num_motors, rated_amp,
        segment_data, loading_time, loading_amp,
        unloading_time, unloading_amp,
        elevation, ambient_temp, Tc,
        H1, I1, H2, I2, HT=max(float(loading_time) + float(unloading_time), 8)
    )
    return {
        "segment_results": result["segment_details"],
        "I_rms": result["I_rms_per_motor"],
        "corrected_allowable": result["I_allowed_per_motor"],
        "motor_status": result["status"],
        "total_cycle_time": result["total_cycle_time"],
    }
