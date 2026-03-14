from pathlib import Path

from combine_data import combine_inspection_and_thermal_data
from extract_images import extract_images_from_pdf
from extract_text import extract_text_from_pdf
from generate_ddr import generate_ddr_report


def run_workflow() -> None:
    project_root = Path(__file__).resolve().parent.parent
    data_dir = project_root / "data"
    output_dir = project_root / "output"
    output_dir.mkdir(parents=True, exist_ok=True)

    inspection_pdf = data_dir / "inspection_report.pdf"
    thermal_pdf = data_dir / "thermal_report.pdf"

    print("Step 1: Load inspection report PDF")
    if not inspection_pdf.exists():
        print(f"Missing file: {inspection_pdf}")
        return

    print("Step 2: Load thermal report PDF")
    if not thermal_pdf.exists():
        print(f"Missing file: {thermal_pdf}")
        return

    print("Step 3: Extract text from both PDFs")
    inspection_text = extract_text_from_pdf(inspection_pdf)
    thermal_text = extract_text_from_pdf(thermal_pdf)

    print("Step 4: Extract images from both PDFs")
    inspection_image_dir = output_dir / "images" / "inspection_report"
    thermal_image_dir = output_dir / "images" / "thermal_report"

    inspection_images = extract_images_from_pdf(
        inspection_pdf, inspection_image_dir)
    thermal_images = extract_images_from_pdf(thermal_pdf, thermal_image_dir)

    print(
        f"Saved {len(inspection_images)} inspection images and {len(thermal_images)} thermal images"
    )

    print("Step 5: Combine inspection + thermal data")
    structured_data = combine_inspection_and_thermal_data(
        inspection_text, thermal_text)
    structured_data["image_summary"] = {
        "inspection_images": [str(path.relative_to(project_root)) for path in inspection_images],
        "thermal_images": [str(path.relative_to(project_root)) for path in thermal_images],
    }

    print("Step 6: Generate DDR report")
    final_report_markdown = generate_ddr_report(structured_data)

    print("Step 7: Save final report to output/final_ddr_report.md")
    final_report_path = output_dir / "final_ddr_report.md"
    final_report_path.write_text(final_report_markdown, encoding="utf-8")

    print(f"Done. Final DDR report saved at: {final_report_path}")


if __name__ == "__main__":
    run_workflow()
