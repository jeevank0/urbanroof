def _find_observations(text: str) -> list[str]:
    """Find key inspection observations from text."""
    observation_keywords = [
        "dampness",
        "crack",
        "seepage",
        "tile joint gap",
        "tile joint gaps",
        "plumbing",
    ]

    found = []
    lowered_text = text.lower()

    for keyword in observation_keywords:
        if keyword in lowered_text:
            found.append(keyword)

    return found


def _find_thermal_anomalies(text: str) -> list[str]:
    """Find key thermal anomalies from thermal report text."""
    thermal_keywords = ["cold spot", "cold spots",
                        "thermal anomaly", "cool patch"]

    found = []
    lowered_text = text.lower()

    for keyword in thermal_keywords:
        if keyword in lowered_text:
            found.append(keyword)

    return found


def _infer_probable_cause(observations: list[str], thermal_anomalies: list[str]) -> str:
    """Use simple rules to infer a probable cause."""
    has_dampness_or_seepage = "dampness" in observations or "seepage" in observations
    has_cold_spot = "cold spot" in thermal_anomalies or "cold spots" in thermal_anomalies

    if has_dampness_or_seepage and has_cold_spot:
        return "Possible moisture seepage"

    if "plumbing" in observations and has_cold_spot:
        return "Possible concealed plumbing leakage"

    if "crack" in observations:
        return "Possible water ingress through wall/floor cracks"

    if "tile joint gap" in observations or "tile joint gaps" in observations:
        return "Possible seepage through tile joint gaps"

    return "Further inspection required"


def combine_inspection_and_thermal_data(inspection_text, thermal_text) -> dict:
    """Combine inspection and thermal findings into a simple structured dictionary."""
    observations = _find_observations(inspection_text)
    thermal_anomalies = _find_thermal_anomalies(thermal_text)
    probable_cause = _infer_probable_cause(observations, thermal_anomalies)

    area_entry = {
        "area": "Hall",
        "observation": ", ".join(observations) if observations else "No major observation found",
        "thermal_evidence": ", ".join(thermal_anomalies)
        if thermal_anomalies
        else "No thermal anomaly found",
        "probable_cause": probable_cause,
    }

    return {"areas": [area_entry]}
