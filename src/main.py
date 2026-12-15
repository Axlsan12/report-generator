import argparse
import os
import time
from pathlib import Path
from dotenv import load_dotenv
from google import genai
from pydantic import BaseModel, Field
from docx import Document

load_dotenv()


class WeeklyReport(BaseModel):
    executive_summary: str = Field(description="High-level summary of weekly performance.")
    key_achievements: list[str] = Field(description="Completed tasks and major wins.")
    performance_metrics: list[str] = Field(description="Quantifiable results, percentages, or counts.")
    blockers_and_risks: list[str] = Field(description="Current obstacles or delays.")
    next_steps: list[str] = Field(description="Planned tasks for next week.")


def read_notes(input_dir: str) -> str:
    notes = []
    for file_path in sorted(Path(input_dir).glob("*")):
        if file_path.suffix.lower() in {".txt", ".md"}:
            notes.append(f"--- {file_path.name} ---\n{file_path.read_text(encoding='utf-8')}")
    return "\n\n".join(notes)


def generate_report(notes: str) -> WeeklyReport:
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise ValueError("GEMINI_API_KEY not found in .env file.")

    client = genai.Client(api_key=api_key)
    prompt = f"""You are an executive assistant. Consolidate the daily work notes delimited by <<<NOTES>>> into a performance-focused weekly report.

<<<NOTES>>>
{notes}
<<<NOTES>>>
"""
    models_to_try = [
        "gemini-4-hydrogen",
        "gemini-3.5-flash-lite",
        "gemini-4-neon",
        "gemini-3.8-flash",
    ]
    last_error = None

    for model_name in models_to_try:
        try:
            print(f"Trying model: {model_name}...")
            response = client.models.generate_content(
                model=model_name,
                contents=prompt,
                config={
                    "response_mime_type": "application/json",
                    "response_schema": WeeklyReport,
                },
            )
            print(f"Success with {model_name}!")
            return WeeklyReport.model_validate_json(response.text)
        except Exception as e:
            print(f"Model {model_name} unavailable ({type(e).__name__}), switching to fallback...")
            last_error = e
            time.sleep(1)

    raise RuntimeError(f"All fallback models failed: {last_error}")


def save_markdown(report: WeeklyReport, output_path: Path):
    content = (
        "# Weekly Performance Report\n\n"
        f"## Executive Summary\n{report.executive_summary}\n\n"
        "## Key Achievements\n"
        + "\n".join(f"- {item}" for item in report.key_achievements)
        + "\n\n## Performance Metrics\n"
        + "\n".join(f"- {item}" for item in report.performance_metrics)
        + "\n\n## Blockers & Risks\n"
        + "\n".join(f"- {item}" for item in report.blockers_and_risks)
        + "\n\n## Next Steps\n"
        + "\n".join(f"- {item}" for item in report.next_steps)
    )
    output_path.write_text(content, encoding="utf-8")


def save_docx(report: WeeklyReport, output_path: Path):
    doc = Document()
    doc.add_heading("Weekly Performance Report", 0)

    doc.add_heading("Executive Summary", level=1)
    doc.add_paragraph(report.executive_summary)

    sections = [
        ("Key Achievements", report.key_achievements),
        ("Performance Metrics", report.performance_metrics),
        ("Blockers & Risks", report.blockers_and_risks),
        ("Next Steps", report.next_steps),
    ]
    for title, items in sections:
        doc.add_heading(title, level=1)
        for item in items:
            doc.add_paragraph(item, style="List Bullet")

    doc.save(output_path)


def main():
    parser = argparse.ArgumentParser(description="Generate weekly performance reports from daily notes.")
    parser.add_argument("--input", default="data", help="Input directory with .txt/.md notes")
    parser.add_argument("--output", default="output", help="Output directory")
    parser.add_argument("--format", choices=["md", "docx"], default="md", help="Output format")
    args = parser.parse_args()

    notes = read_notes(args.input)
    if not notes:
        print(f"No .txt or .md files found in '{args.input}'.")
        return

    report = generate_report(notes)

    out_dir = Path(args.output)
    out_dir.mkdir(parents=True, exist_ok=True)

    if args.format == "md":
        out_file = out_dir / "weekly_report.md"
        save_markdown(report, out_file)
    else:
        out_file = out_dir / "weekly_report.docx"
        save_docx(report, out_file)

    print(f"Report generated successfully: {out_file}")


if __name__ == "__main__":
    main()