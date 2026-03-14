import json
import os
from google import genai


def _select_related_images(area_data: dict, image_summary: dict) -> list[str]:
    """Pick related images for an area using simple keyword matching."""
    inspection_images = image_summary.get("inspection_images", [])
    thermal_images = image_summary.get("thermal_images", [])

    observation_text = str(area_data.get("observation", "")).lower()
    thermal_text = str(area_data.get("thermal_evidence", "")).lower()
    combined_text = f"{observation_text} {thermal_text}"

    inspection_keywords = ["damp", "seep",
                           "crack", "tile", "plumb", "moisture"]
    thermal_keywords = ["thermal", "cold", "cool", "anomaly", "spot"]

    related = []

    if any(word in combined_text for word in inspection_keywords) and inspection_images:
        related.extend(inspection_images[:2])

    if any(word in combined_text for word in thermal_keywords) and thermal_images:
        related.extend(thermal_images[:2])

    # Remove duplicates while preserving order.
    seen = set()
    deduped = []
    for path in related:
        if path not in seen:
            seen.add(path)
            deduped.append(path)

    return deduped


def _prepare_area_image_data(structured_data: dict) -> list[dict]:
    """Prepare area-wise data that includes related image paths."""
    areas = structured_data.get("areas", [])
    image_summary = structured_data.get("image_summary", {})

    prepared = []
    for area in areas:
        prepared.append(
            {
                "area": area.get("area", "Not Available"),
                "observation": area.get("observation", "Not Available"),
                "thermal_evidence": area.get("thermal_evidence", "Not Available"),
                "probable_cause": area.get("probable_cause", "Not Available"),
                "related_images": _select_related_images(area, image_summary),
            }
        )

    return prepared


def _build_prompt(structured_data: dict, area_image_data: list[dict]) -> str:
    """Create a strict prompt for generating a client-friendly DDR report."""
    return f"""
You are an assistant that writes client-friendly DDR reports.

Use only the facts present in the input data.
If any information is missing, write exactly: Not Available.
Use simple language and avoid technical jargon.
Do not invent facts.

Output must be in markdown and include these sections in this exact order:
1. Property Issue Summary
2. Area-wise Observations
3. Probable Root Cause
4. Severity Assessment (with reasoning)
5. Recommended Actions
6. Additional Notes
7. Missing or Unclear Information

In section 2 (Area-wise Observations), for each area:
- Show observation details.
- Show thermal evidence.
- Add a small "Images" sub-part right under that area observation.
- If related_images is available, use markdown image format:
  ![Observation Image](path)
- Only include related images for that area.
- If no related image is available, write exactly: Image Not Available

Input structured data:
{json.dumps(structured_data, indent=2)}

Area-wise related images:
{json.dumps(area_image_data, indent=2)}
""".strip()


def _build_observation_images_fallback(area_image_data: list[dict]) -> str:
    """Fallback markdown block in case the model misses image insertion."""
    lines = ["", "### Observation Images (Fallback)"]

    for entry in area_image_data:
        area_name = entry.get("area", "Not Available")
        lines.append(f"#### {area_name}")
        images = entry.get("related_images", [])

        if images:
            for image_path in images:
                lines.append(f"![Observation Image]({image_path})")
        else:
            lines.append("Image Not Available")

    return "\n".join(lines)


def _generate_with_gemini(prompt: str) -> str:
    """Generate report text using Google Gemini API."""
    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        raise ValueError("GEMINI_API_KEY not found")

    client = genai.Client(api_key=api_key)

    response = client.models.generate_content(
        model="gemini-2.0-flash",
        contents=prompt
    )

    return response.text


def _generate_rule_based_ddr(structured_data: dict, area_image_data: list[dict]) -> str:
    """Build a simple DDR markdown report without external API calls."""
    areas = structured_data.get("areas", [])

    summary_line = "Not Available"
    if areas:
        key_points = []
        for area in areas:
            area_name = area.get("area", "Not Available")
            observation = area.get("observation", "Not Available")
            key_points.append(f"{area_name}: {observation}")
        summary_line = "; ".join(key_points)

    probable_causes = []
    for area in areas:
        cause = area.get("probable_cause", "Not Available")
        if cause and cause != "Not Available" and cause not in probable_causes:
            probable_causes.append(cause)

    probable_root_cause = ", ".join(
        probable_causes) if probable_causes else "Not Available"

    severity = "Medium"
    severity_reason = "Multiple observations are present and need timely attention."
    joined_observation_text = " ".join(
        str(area.get("observation", "")).lower() for area in areas
    )
    if "seepage" in joined_observation_text or "damp" in joined_observation_text:
        severity = "High"
        severity_reason = "Moisture-related signs suggest risk of ongoing water damage."
    elif not areas:
        severity = "Not Available"
        severity_reason = "Not Available"

    lines = [
        "## Property Issue Summary",
        summary_line,
        "",
        "## Area-wise Observations",
    ]

    if area_image_data:
        for entry in area_image_data:
            lines.append(f"### {entry.get('area', 'Not Available')}")
            lines.append(
                f"- Observation: {entry.get('observation', 'Not Available')}")
            lines.append(
                f"- Thermal Evidence: {entry.get('thermal_evidence', 'Not Available')}"
            )

            images = entry.get("related_images", [])
            lines.append("- Images:")
            if images:
                for image_path in images:
                    lines.append(f"  ![Observation Image]({image_path})")
            else:
                lines.append("  Image Not Available")
            lines.append("")
    else:
        lines.append("Not Available")
        lines.append("")

    lines.extend(
        [
            "## Probable Root Cause",
            probable_root_cause,
            "",
            "## Severity Assessment",
            f"{severity} - {severity_reason}",
            "",
            "## Recommended Actions",
            "1. Verify all observed areas with a physical on-site check.",
            "2. Prioritize moisture-affected zones for immediate repair.",
            "3. Re-check repaired areas with thermal scan after completion.",
            "",
            "## Additional Notes",
            "This report is generated using simple rule-based logic when API generation is unavailable.",
            "",
            "## Missing or Unclear Information",
            "Exact defect dimensions, timeline of issue progression, and maintenance history are Not Available.",
        ]
    )

    return "\n".join(lines)


def generate_ddr_report(structured_data):
    """Generate and return a client-friendly DDR report in markdown format."""
    area_image_data = _prepare_area_image_data(structured_data)
    prompt = _build_prompt(structured_data, area_image_data)

    # Prefer Gemini generation, but always fall back to rule-based output on failure.
    try:
        report_markdown = _generate_with_gemini(prompt)
    except Exception:
        report_markdown = _generate_rule_based_ddr(
            structured_data, area_image_data)

    # If the model missed image markdown entirely, append a small fallback block.
    if "![Observation Image](" not in report_markdown:
        fallback = _build_observation_images_fallback(area_image_data)
        report_markdown = f"{report_markdown}\n\n{fallback}"

    return report_markdown
