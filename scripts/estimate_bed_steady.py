"""复算SSOT中的双面等温热床稳态选型假设；不修改原始数据。"""
import json

from ssot_manager import load_ssot


def losses(temperature_c, ambient_c, area, top_h, bottom_h, emissivity, sigma):
    """返回自然对流及向等温大环境辐射的热损失，单位W。"""
    convection = area * (top_h + bottom_h) * (temperature_c - ambient_c)
    radiation = 2 * emissivity * sigma * area * (
        (temperature_c + 273.15) ** 4 - (ambient_c + 273.15) ** 4
    )
    return convection, radiation


def main():
    tree = load_ssot()
    params = {key: entry["value"] for key, entry in tree["bed_steady_estimate"].items()}
    hardware = tree["confirmed_hardware"]
    power = hardware["bed_power"]["value"]
    area = hardware["bed_al_length"]["value"] * hardware["bed_al_width"]["value"] / 1e6
    assert abs(area - params["face_area"]) < 1e-12
    arguments = [params[key] for key in (
        "ambient_temperature", "face_area", "top_h", "bottom_h", "emissivity", "sigma"
    )]
    low = params["ambient_temperature"]
    high = low + 1
    while sum(losses(high, *arguments)) < power:
        high = low + 2 * (high - low)
    for _ in range(100):
        middle = (low + high) / 2
        if sum(losses(middle, *arguments)) < power:
            low = middle
        else:
            high = middle
    equilibrium = (low + high) / 2
    convection, radiation = losses(params["check_temperature"], *arguments)
    results = {
        "equilibrium_temperature": equilibrium,
        "check_convection": convection,
        "check_radiation": radiation,
        "check_loss": convection + radiation,
        "check_margin": power - convection - radiation,
    }
    for key, result in results.items():
        assert abs(result - params[key]) <= 0.5, (key, result, params[key])
    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()
