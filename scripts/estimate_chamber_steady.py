"""Steady enclosure heat-loss scenarios; inputs are explicit, never CAD defaults.

The model uses conduction, nonlinear radiation and prescribed convection.
It is a selection estimate, not a CFD model or a prediction of measured duty.
Run with uv run scripts/estimate_chamber_steady.py INPUT.json [--output OUT.json].
"""
import argparse
import copy
import json
from pathlib import Path

SIGMA = 5.670374419e-8


def root(function, lower, upper):
    """Bisection for a bracketed monotonically increasing residual."""
    if function(lower) > 1e-8 or function(upper) < -1e-8:
        raise ValueError("Unbracketed heat-balance root")
    for _ in range(85):
        middle = (lower + upper) / 2
        if function(middle) > 0:
            upper = middle
        else:
            lower = middle
    return (lower + upper) / 2


def boundary_flux(surface_k, bath_k, h, emissivity):
    return h * (surface_k - bath_k) + emissivity * SIGMA * (surface_k**4 - bath_k**4)


def panel(hot_c, cold_c, resistance, h_in, h_out, eps_in, eps_out):
    """Per-area balance; R is solid-layer resistance in m2 K/W."""
    hot, cold = hot_c + 273.15, cold_c + 273.15

    def residual(t_out):
        q = boundary_flux(t_out, cold, h_out, eps_out)
        t_in = t_out + q * resistance
        return q + boundary_flux(t_in, hot, h_in, eps_in)

    t_out = root(residual, cold, hot)
    q = boundary_flux(t_out, cold, h_out, eps_out)
    t_in = t_out + q * resistance
    assert abs(residual(t_out)) < 1e-6
    return {"flux_W_m2": q, "inside_surface_C": t_in - 273.15,
            "outside_surface_C": t_out - 273.15, "balance_error_W_m2": residual(t_out)}


def glazing(hot_c, cold_c, h_in, h_out, p):
    """Four glass surfaces, gas conduction/convection parallel to gap radiation."""
    hot, cold = hot_c + 273.15, cold_c + 273.15
    e = p["emissivity"]
    ee = 1 / (2 / e - 1)
    r_glass = p["pane_thickness_m"] / p["conductivity_W_mK"]
    h_gap = p["air_conductivity_W_mK"] * p["gap_Nu"] / p["gap_m"]

    def states(q):
        t4 = root(lambda t: boundary_flux(t, cold, h_out, e) - q, cold, hot + 1500)
        t3 = t4 + q * r_glass
        t2 = root(lambda t: h_gap * (t - t3) + ee * SIGMA * (t**4 - t3**4) - q,
                  t3, hot + 2000)
        t1 = t2 + q * r_glass
        return t1, t2, t3, t4

    def residual(q):
        return q + boundary_flux(states(q)[0], hot, h_in, e)

    q = root(residual, 0, boundary_flux(hot, cold, h_out, e))
    temperatures = states(q)
    assert abs(residual(q)) < 1e-6
    return {"flux_W_m2": q, "surfaces_hot_to_cold_C": [t - 273.15 for t in temperatures],
            "balance_error_W_m2": residual(q)}


def calculate(p):
    g, m, b = p["geometry"], p["materials"], p["boundary"]
    w, d, h = g["width_m"], g["depth_m"], g["height_m"]
    glass_area = g["glass_opening_width_m"] * g["glass_opening_height_m"]
    areas = {"side_walls": 2*d*h, "rear_wall": w*h, "front_glass": glass_area,
             "front_metal": w*h-glass_area, "roof": w*d, "bottom": w*d}
    assert areas["front_metal"] > 0
    metal_k = m["steel_conductivity_W_mK"]
    insulation_r = m["aerogel_thickness_m"] / m["aerogel_conductivity_W_mK"]
    resistances = {"side_walls": m["side_steel_m"]/metal_k+insulation_r,
                   "rear_wall": m["rear_steel_m"]/metal_k+insulation_r,
                   "front_metal": (m["front_steel_m"]/metal_k +
                                   m.get("front_aerogel_thickness_m", 0)/m["aerogel_conductivity_W_mK"]),
                   "roof": m["roof_effective_resistance_m2K_W"],
                   "bottom": m["bottom_steel_m"]/metal_k}
    parts = {}
    for name, r in resistances.items():
        h_out = b["h_out_"+name+"_W_m2K"] if name in ("roof", "bottom") else b["h_out_vertical_W_m2K"]
        e_out = b["eps_out_"+name] if name in ("front_metal", "bottom") else b["eps_out_default"]
        part = panel(b["hot_C"], b["ambient_C"], r, b["h_in_W_m2K"], h_out, b["eps_in"], e_out)
        part.update({"area_m2": areas[name], "power_W": part["flux_W_m2"]*areas[name]})
        parts[name] = part
    glass = glazing(b["hot_C"], b["ambient_C"], b["h_in_W_m2K"], b["h_out_vertical_W_m2K"], m["glass"])
    glass.update({"area_m2": glass_area, "power_W": glass["flux_W_m2"]*glass_area})
    parts["front_glass"] = glass
    envelope = sum(v["power_W"] for v in parts.values())
    box = p["heater_boxes"]
    # Five faces per box, excluding the face communicating with the chamber.
    box_area = box["count"]*(2*box["width_m"]*box["height_m"] +
                             2*box["width_m"]*box["depth_m"] + box["height_m"]*box["depth_m"])
    box_r = box["steel_m"]/metal_k + box["assumed_insulation_m"]/m["aerogel_conductivity_W_mK"]
    box_flux = panel(box["mean_air_C"], b["ambient_C"], box_r, b["h_in_W_m2K"],
                     b["h_out_vertical_W_m2K"], b["eps_in"], b["eps_out_default"])
    box_loss = box_area * box_flux["flux_W_m2"]
    extra = p["additional"]
    leakage = extra["leak_flow_ambient_m3_h"] * extra["ambient_air_density_kg_m3"] * extra["air_cp_J_kgK"] * (b["hot_C"]-b["ambient_C"]) / 3600
    bridges = envelope * extra["thermal_bridge_fraction"]
    total = envelope + box_loss + leakage + bridges
    return {"name": p["name"], "geometry": g, "volume_m3": w*d*h, "areas_m2": areas,
            "parts": parts, "envelope_W": envelope, "heater_box_area_m2": box_area,
            "heater_boxes_W": box_loss, "leakage_W": leakage,
            "thermal_bridge_allowance_W": bridges, "total_W": total,
            "installed_W": p["installed_W"], "margin_W": p["installed_W"]-total,
            "ideal_duty_fraction": total/p["installed_W"],
            "maximum_balance_error_W_m2": max(abs(v["balance_error_W_m2"]) for v in parts.values())}


def tests():
    p = panel(200, 25, .2, 20, 5, 0, 0)
    assert abs(p["flux_W_m2"] - 175/(1/20+.2+1/5)) < 1e-8
    assert abs(panel(25, 25, .2, 20, 5, .8, .8)["flux_W_m2"]) < 1e-8
    assert panel(200, 25, .4, 20, 5, .8, .8)["flux_W_m2"] < panel(200, 25, .2, 20, 5, .8, .8)["flux_W_m2"]
    g = {"emissivity": .84, "pane_thickness_m": .005, "conductivity_W_mK": 1,
         "gap_m": .009, "air_conductivity_W_mK": .033, "gap_Nu": 1}
    a = glazing(200, 25, 20, 5, g)
    assert a["surfaces_hot_to_cold_C"] == sorted(a["surfaces_hot_to_cold_C"], reverse=True)
    assert 25 < min(a["surfaces_hot_to_cold_C"]) < max(a["surfaces_hot_to_cold_C"]) < 200
    g["emissivity"] = .1
    assert glazing(200, 25, 20, 5, g)["flux_W_m2"] < a["flux_W_m2"]
    return "six checks passed: analytic resistance, zero gradient, insulation monotonicity, glass ordering, temperature bounds, emissivity sensitivity"


def merge(base, changes):
    result = copy.deepcopy(base)
    for key, value in changes.items():
        if isinstance(value, dict):
            result[key] = merge(result[key], value)
        else:
            result[key] = value
    return result


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("input", type=Path)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    raw = json.loads(args.input.read_text(encoding="utf-8-sig"))
    results = {"verification": tests(), "status": "conditional selection estimate, not measured performance",
               "source_input": str(args.input.resolve()),
               "scenarios": [calculate(merge(raw["base"], s)) for s in raw["scenarios"]]}
    output = json.dumps(results, ensure_ascii=False, indent=2)
    if args.output:
        args.output.write_text(output+"\n", encoding="utf-8")
    print(output)


if __name__ == "__main__":
    main()
