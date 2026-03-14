from pathlib import Path

import fitz  # PyMuPDF


def extract_images_from_pdf(pdf_path, output_folder) -> list[Path]:
    """Extract images from a PDF and return saved image paths."""
    # Convert input values to Path objects.
    pdf_path = Path(pdf_path)
    output_folder = Path(output_folder)

    # Create the output folder if it does not exist.
    output_folder.mkdir(parents=True, exist_ok=True)

    # Keep track of all saved image file paths.
    saved_images = []

    # 1) Open the PDF.
    with fitz.open(pdf_path) as document:
        # 2) Loop through pages.
        for page_index, page in enumerate(document, start=1):
            # 3) Extract all images from the page.
            for image_index, image in enumerate(page.get_images(full=True), start=1):
                xref = image[0]
                image_data = document.extract_image(xref)
                image_bytes = image_data["image"]
                extension = image_data.get("ext", "png")

                # 4) Save each image using page number in the file name.
                image_name = f"page_{page_index:03d}_img_{image_index:03d}.{extension}"
                image_path = output_folder / image_name
                image_path.write_bytes(image_bytes)
                saved_images.append(image_path)

    # Return list of saved image paths.
    return saved_images
