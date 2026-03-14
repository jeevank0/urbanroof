# DDR Report Generator

## What problem this project solves

This project helps convert two types of site reports into one clear DDR report:

- Inspection report (visual findings)
- Thermal report (temperature pattern findings)

The goal is to make the final report easier to read for clients

## Simple approach

The workflow is straightforward:

1. Extract text and images from both PDF reports.
2. Identify important observations (like dampness, cracks, seepage, tile joint gaps, plumbing issues, and thermal cold spots).
3. Combine inspection and thermal findings to infer likely causes.
4. Generate a structured DDR report using an LLM in clean markdown format.

## Project structure

- `data/` -> input PDFs
- `src/` -> Python scripts
- `output/` -> extracted images and final DDR report

## Input files expected

Place these files in `data/`:

- `inspection_report.pdf`
- `thermal_report.pdf`

## How to run

1. Install dependencies:
   `pip install -r requirements.txt`
2. (Optional) Set Gemini API key:
   - `GEMINI_API_KEY`

   If you do not set an API key, the project will still run and will generate a simple rule-based DDR report.

3. Run:
   `python src/main.py`

Final report is saved at:

- `output/final_ddr_report.md`

## Limitations

- Output quality depends heavily on the quality and clarity of input reports.
- Data merging is currently simple and rule-based, so some context can be missed.
- When Gemini is used, LLM-generated text can still make mistakes, so manual validation is recommended.
- If the Gemini API fails (quota, network, etc.), the system falls back to a rule-based generator.
