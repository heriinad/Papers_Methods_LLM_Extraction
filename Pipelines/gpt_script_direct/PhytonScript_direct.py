# run_extraction.py

import os
import time
from pathlib import Path
from openai import OpenAI

MODEL_NAME = "gpt-5.1"


def main():
    base_dir = Path(__file__).resolve().parent

    prompt_path = base_dir / "prompt_direct.txt"
    ontology_path = base_dir / "Ontology_Methods_TREND.ttl"
    papers_dir = base_dir / "Papers"
    output_dir = base_dir / "Output"

    client = OpenAI()  # uses OPENAI_API_KEY from environment

    # Load prompt and ontology once
    prompt_text = prompt_path.read_text(encoding="utf-8")
    ontology_text = ontology_path.read_text(encoding="utf-8")

    output_dir.mkdir(exist_ok=True)

    pdf_files = sorted(papers_dir.glob("*.pdf"))
    if not pdf_files:
        print(f"No PDF files found in {papers_dir}")
        return

    for pdf_path in pdf_files:
        paper_name = pdf_path.stem
        print(f"\nProcessing: {pdf_path.name}")

        # Replace placeholder {{paper_name}} in the prompt if present
        prompt_for_paper = prompt_text.replace("{{paper_name}}", paper_name)

        # Attach ontology text at the end of the prompt
        full_prompt = (
            f"{prompt_for_paper}\n\n"
            f"ONTOLOGY (Turtle):\n"
            f"```ttl\n{ontology_text}\n```"
        )

        # Upload PDF as a file for the model to read
        with pdf_path.open("rb") as f:
            uploaded_pdf = client.files.create(
                file=f,
                purpose="user_data",
            )

        # Call the Responses API with reasoning enabled
        start = time.time()
        result = client.responses.create(
            model=MODEL_NAME,
            input=[
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "input_text",
                            "text": full_prompt,
                        },
                        {
                            "type": "input_file",
                            "file_id": uploaded_pdf.id,
                        },
                    ],
                }
            ],
            reasoning={"effort": "high"},  # change to "low"/"medium"/"high" as needed
        )
        end = time.time()
        elapsed = end - start

        # Get text output
        ttl_output = result.output_text

        # Token usage (if available)
        try:
            usage = result.usage
            input_tokens = usage.input_tokens
            output_tokens = usage.output_tokens
            total_tokens = usage.total_tokens
            print(
                f"  Runtime: {elapsed:.2f}s | "
                f"tokens: input={input_tokens}, output={output_tokens}, total={total_tokens}"
            )
        except Exception:
            print(f"  Runtime: {elapsed:.2f}s | (usage details not available)")

        # Save output
        out_path = output_dir / f"{paper_name}_ontology.ttl"
        out_path.write_text(ttl_output, encoding="utf-8")
        print(f"  → Saved extraction to {out_path}")


if __name__ == "__main__":
    main()
