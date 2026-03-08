import time
from pathlib import Path
from openai import OpenAI

MODEL_NAME = "gpt-5.1"
REASONING_EFFORT = "high"  # change to "low"/"medium"/"high" as needed


def call_segment(client, model, pdf_file_id, prompt_text, ontology_text, extra_context=None):
    """
    Helper to call the model for one segment, measure runtime, and return
    (ttl_output, elapsed_seconds, usage_dict).
    extra_context: optional string (e.g., previous TTL) to include before ontology.
    """
    # Build full prompt
    if extra_context:
        full_prompt = (
            f"{prompt_text}\n\n"
            f"EXISTING A-BOX:\n"
            f"```ttl\n{extra_context}\n```\n\n"
            f"ONTOLOGY (Turtle):\n"
            f"```ttl\n{ontology_text}\n```"
        )
    else:
        full_prompt = (
            f"{prompt_text}\n\n"
            f"ONTOLOGY (Turtle):\n"
            f"```ttl\n{ontology_text}\n```"
        )

    start = time.time()
    result = client.responses.create(
        model=model,
        input=[
            {
                "role": "user",
                "content": [
                    {"type": "input_text", "text": full_prompt},
                    {"type": "input_file", "file_id": pdf_file_id},
                ],
            }
        ],
        reasoning={"effort": REASONING_EFFORT},
    )
    end = time.time()
    elapsed = end - start

    ttl_output = result.output_text

    # Extract token usage if available
    usage_info = {"input_tokens": None, "output_tokens": None, "total_tokens": None}
    try:
        usage = result.usage
        usage_info["input_tokens"] = getattr(usage, "input_tokens", None)
        usage_info["output_tokens"] = getattr(usage, "output_tokens", None)
        usage_info["total_tokens"] = getattr(usage, "total_tokens", None)
    except Exception:
        pass

    return ttl_output, elapsed, usage_info


def main():
    base_dir = Path(__file__).resolve().parent

    prompt1_path = base_dir / "prompt_segment_01.txt"
    prompt2_path = base_dir / "prompt_segment_02.txt"
    prompt3_path = base_dir / "prompt_segment_03.txt"
    ontology_path = base_dir / "Ontology_Methods_TREND.ttl"
    papers_dir = base_dir / "Papers"
    output_dir = base_dir / "Output"

    client = OpenAI()  # uses OPENAI_API_KEY from environment

    # Load prompts and ontology once
    prompt1_text = prompt1_path.read_text(encoding="utf-8")
    prompt2_text = prompt2_path.read_text(encoding="utf-8")
    prompt3_text = prompt3_path.read_text(encoding="utf-8")
    ontology_text = ontology_path.read_text(encoding="utf-8")

    output_dir.mkdir(exist_ok=True)

    pdf_files = sorted(papers_dir.glob("*.pdf"))
    if not pdf_files:
        print(f"No PDF files found in {papers_dir}")
        return

    for pdf_path in pdf_files:
        paper_name = pdf_path.stem
        print(f"\n=== Processing: {pdf_path.name} ===")

        # Upload PDF once and reuse the file_id for all 3 segments
        with pdf_path.open("rb") as f:
            uploaded_pdf = client.files.create(
                file=f,
                purpose="user_data",
            )

        total_time = 0.0
        total_tokens = 0

        # ---------- SEGMENT 1: Study + Author ----------
        print("  [1/3] Extracting Study + Author...")

        prompt1_for_paper = prompt1_text.replace("{{paper_name}}", paper_name)
        ttl_seg1, t1, u1 = call_segment(
            client=client,
            model=MODEL_NAME,
            pdf_file_id=uploaded_pdf.id,
            prompt_text=prompt1_for_paper,
            ontology_text=ontology_text,
            extra_context=None,  # no previous A-Box here
        )
        seg1_path = output_dir / f"{paper_name}_seg1.ttl"
        seg1_path.write_text(ttl_seg1, encoding="utf-8")

        total_time += t1
        if u1["total_tokens"] is not None:
            total_tokens += u1["total_tokens"]

        print(
            f"    → Segment 1 saved to {seg1_path}\n"
            f"      Runtime: {t1:.2f}s | tokens: "
            f"in={u1['input_tokens']} out={u1['output_tokens']} total={u1['total_tokens']}"
        )

        # ---------- SEGMENT 2: Methods ----------
        print("  [2/3] Extracting Methods...")

        prompt2_for_paper = prompt2_text.replace("{{paper_name}}", paper_name)
        ttl_seg2, t2, u2 = call_segment(
            client=client,
            model=MODEL_NAME,
            pdf_file_id=uploaded_pdf.id,
            prompt_text=prompt2_for_paper,
            ontology_text=ontology_text,
            extra_context=ttl_seg1,  # use Study+Author A-Box as context
        )
        seg2_path = output_dir / f"{paper_name}_seg2.ttl"
        seg2_path.write_text(ttl_seg2, encoding="utf-8")

        total_time += t2
        if u2["total_tokens"] is not None:
            total_tokens += u2["total_tokens"]

        print(
            f"    → Segment 2 saved to {seg2_path}\n"
            f"      Runtime: {t2:.2f}s | tokens: "
            f"in={u2['input_tokens']} out={u2['output_tokens']} total={u2['total_tokens']}"
        )

        # Merge seg1 + seg2 for context of step 3
        merged_12 = ttl_seg1.rstrip() + "\n\n" + ttl_seg2.lstrip()

        # ---------- SEGMENT 3: Other sections ----------
        print("  [3/3] Extracting Outcome / Analysis / Intervention / Recruitment / Participants / Sample / Blinding / Instrument...")

        prompt3_for_paper = prompt3_text.replace("{{paper_name}}", paper_name)
        ttl_seg3, t3, u3 = call_segment(
            client=client,
            model=MODEL_NAME,
            pdf_file_id=uploaded_pdf.id,
            prompt_text=prompt3_for_paper,
            ontology_text=ontology_text,
            extra_context=merged_12,
        )
        seg3_path = output_dir / f"{paper_name}_seg3.ttl"
        seg3_path.write_text(ttl_seg3, encoding="utf-8")

        total_time += t3
        if u3["total_tokens"] is not None:
            total_tokens += u3["total_tokens"]

        print(
            f"    → Segment 3 saved to {seg3_path}\n"
            f"      Runtime: {t3:.2f}s | tokens: "
            f"in={u3['input_tokens']} out={u3['output_tokens']} total={u3['total_tokens']}"
        )

        # Final merge: seg1 + seg2 + seg3
        final_ttl = (
            ttl_seg1.rstrip() + "\n\n" +
            ttl_seg2.strip() + "\n\n" +
            ttl_seg3.lstrip()
        )

        final_path = output_dir / f"{paper_name}_ontology.ttl"
        final_path.write_text(final_ttl, encoding="utf-8")
        print(
            f"  → Final merged ontology saved to {final_path}\n"
            f"  **Total runtime for {paper_name}: {total_time:.2f}s | "
            f"approx total tokens: {total_tokens}**"
        )


if __name__ == "__main__":
    main()